import json
import os
import sqlite3
from datetime import datetime, timedelta

DB_PATH = os.environ.get(
    "OPS_DB_PATH",
    os.path.join(os.path.dirname(__file__), "..", "..", "db", "ops.db"),
)
SCHEMA_PATH = os.environ.get(
    "OPS_SCHEMA_PATH",
    os.path.join(os.path.dirname(__file__), "..", "..", "db", "schema.sql"),
)


def get_db(db_path=None):
    path = db_path or DB_PATH
    os.makedirs(os.path.dirname(path), exist_ok=True)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    return conn


def init_db(db_path=None):
    conn = get_db(db_path)
    with open(SCHEMA_PATH, "r", encoding="utf-8") as f:
        conn.executescript(f.read())
    conn.close()


def add_lead(
    name,
    industry,
    source,
    source_detail="",
    wechat_id="",
    team_size=1,
    interest="",
    db_path=None,
):
    conn = get_db(db_path)
    cur = conn.execute(
        """INSERT INTO leads (name, industry, source, source_detail, wechat_id, team_size, interest)
           VALUES (?, ?, ?, ?, ?, ?, ?)""",
        (name, industry, source, source_detail, wechat_id, team_size, interest),
    )
    conn.commit()
    lead_id = cur.lastrowid
    conn.close()
    return lead_id


def add_quote(lead_id, products, total_price, margin, valid_days=7, db_path=None):
    conn = get_db(db_path)
    valid_until = (datetime.now() + timedelta(days=valid_days)).strftime("%Y-%m-%d")
    cur = conn.execute(
        """INSERT INTO quotes (lead_id, products, total_price, margin, valid_until)
           VALUES (?, ?, ?, ?, ?)""",
        (lead_id, json.dumps(products, ensure_ascii=False), total_price, margin, valid_until),
    )
    conn.execute("UPDATE leads SET status='quoted' WHERE id=? AND status='new'", (lead_id,))
    conn.commit()
    quote_id = cur.lastrowid
    conn.close()
    return quote_id


def add_order(
    lead_id,
    product,
    region,
    payment_method,
    amount_received,
    cost,
    quote_id=None,
    db_path=None,
):
    conn = get_db(db_path)
    profit = amount_received - cost
    cur = conn.execute(
        """INSERT INTO orders (quote_id, lead_id, product, region, payment_method,
                              amount_received, cost, profit)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
        (quote_id, lead_id, product, region, payment_method, amount_received, cost, profit),
    )
    conn.execute("UPDATE leads SET status='converted' WHERE id=?", (lead_id,))
    if quote_id:
        conn.execute("UPDATE quotes SET status='accepted' WHERE id=?", (quote_id,))
    conn.commit()
    order_id = cur.lastrowid
    conn.close()
    return order_id


def record_delivery_step(order_id, step, evidence="", db_path=None):
    conn = get_db(db_path)
    conn.execute(
        "INSERT INTO deliveries (order_id, step, evidence) VALUES (?, ?, ?)",
        (order_id, step, evidence),
    )
    if step == "verified":
        conn.execute(
            "UPDATE orders SET status='delivered', delivered_at=datetime('now','localtime') WHERE id=?",
            (order_id,),
        )
    elif step in {"payment_confirmed", "gift_card_purchased", "redeemed"}:
        conn.execute("UPDATE orders SET status='processing' WHERE id=? AND status='paid'", (order_id,))
    conn.commit()
    conn.close()


def get_stats(db_path=None):
    conn = get_db(db_path)
    stats = {}
    row = conn.execute("SELECT COUNT(*) as c FROM leads").fetchone()
    stats["total_leads"] = row["c"]
    row = conn.execute("SELECT COUNT(*) as c FROM orders WHERE status='delivered'").fetchone()
    stats["total_orders"] = row["c"]
    row = conn.execute("SELECT COALESCE(SUM(profit),0) as p FROM orders WHERE status='delivered'").fetchone()
    stats["total_profit"] = row["p"]
    row = conn.execute("SELECT COALESCE(AVG(profit),0) as p FROM orders WHERE status='delivered'").fetchone()
    stats["avg_profit_per_order"] = round(row["p"], 0)
    conn.close()
    return stats


def get_channel_performance(db_path=None):
    conn = get_db(db_path)
    rows = conn.execute("SELECT * FROM v_channel_performance ORDER BY total_profit DESC").fetchall()
    conn.close()
    return [dict(r) for r in rows]
