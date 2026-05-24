-- 小红书扩展字段（可选，ALTER TABLE 添加到 leads 表）
ALTER TABLE leads ADD COLUMN xiaohongshu_note_id TEXT;
ALTER TABLE leads ADD COLUMN xiaohongshu_keyword TEXT;
ALTER TABLE leads ADD COLUMN xiaohongshu_content_type TEXT;
ALTER TABLE leads ADD COLUMN xiaohongshu_private_message_stage TEXT DEFAULT 'none';
ALTER TABLE leads ADD COLUMN xiaohongshu_risk_level TEXT DEFAULT 'low';
