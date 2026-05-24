-- 核心业务数据库

CREATE TABLE IF NOT EXISTS leads (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    created_at TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
    name TEXT NOT NULL,
    wechat_id TEXT,
    industry TEXT NOT NULL,
    source TEXT NOT NULL,
    source_detail TEXT,
    team_size INTEGER DEFAULT 1,
    interest TEXT,
    status TEXT NOT NULL DEFAULT 'new',
    lost_reason TEXT,
    notes TEXT,
    next_followup TEXT
);

CREATE TABLE IF NOT EXISTS quotes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    created_at TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
    lead_id INTEGER NOT NULL REFERENCES leads(id),
    products TEXT NOT NULL,
    total_price REAL NOT NULL,
    margin REAL NOT NULL,
    status TEXT NOT NULL DEFAULT 'pending',
    valid_until TEXT,
    notes TEXT
);

CREATE TABLE IF NOT EXISTS orders (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    created_at TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
    quote_id INTEGER REFERENCES quotes(id),
    lead_id INTEGER NOT NULL REFERENCES leads(id),
    product TEXT NOT NULL,
    region TEXT NOT NULL,
    payment_method TEXT NOT NULL,
    amount_received REAL NOT NULL,
    cost REAL NOT NULL,
    profit REAL NOT NULL,
    status TEXT NOT NULL DEFAULT 'paid',
    delivery_evidence TEXT,
    delivered_at TEXT,
    notes TEXT
);

CREATE TABLE IF NOT EXISTS deliveries (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id INTEGER NOT NULL REFERENCES orders(id),
    step TEXT NOT NULL,
    timestamp TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
    evidence TEXT,
    operator TEXT DEFAULT 'self'
);

CREATE TABLE IF NOT EXISTS refunds (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id INTEGER NOT NULL REFERENCES orders(id),
    created_at TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
    reason TEXT NOT NULL,
    amount REAL NOT NULL,
    status TEXT NOT NULL DEFAULT 'pending',
    completed_at TEXT
);

-- 渠道归因视图
CREATE VIEW IF NOT EXISTS v_channel_performance AS
SELECT
    l.source,
    COUNT(DISTINCT l.id) as total_leads,
    COUNT(DISTINCT CASE WHEN l.status = 'converted' THEN l.id END) as conversions,
    ROUND(COUNT(DISTINCT CASE WHEN l.status = 'converted' THEN l.id END) * 100.0 / COUNT(DISTINCT l.id), 1) as conversion_rate,
    COALESCE(SUM(o.profit), 0) as total_profit
FROM leads l
LEFT JOIN orders o ON o.lead_id = l.id AND o.status = 'delivered'
GROUP BY l.source;

-- 月度业绩视图
CREATE VIEW IF NOT EXISTS v_monthly_stats AS
SELECT
    strftime('%Y-%m', o.created_at) as month,
    COUNT(*) as order_count,
    SUM(o.amount_received) as revenue,
    SUM(o.profit) as profit,
    ROUND(AVG(o.profit), 0) as avg_profit_per_order
FROM orders o
WHERE o.status IN ('delivered', 'processing')
GROUP BY strftime('%Y-%m', o.created_at);
