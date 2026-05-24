# ops-toolkit

小型业务运营自动化工具箱。面向中国市场，Claude Code 驱动。

## 定位

把 CRM、公众号发布、AI客服、合规标识打包在一个轻量项目里，零外部服务依赖（只需 Python + SQLite），即插即用。

## 包含模块

- **轻量 CRM** — SQLite 销售漏斗（线索→报价→订单→交付→售后）
- **公众号发布链** — Markdown → 微信HTML → API上传草稿/发布
- **AI 内容生成** — 选题驱动的批量文章生成
- **AIGC 合规** — 自动注入 AI 生成内容标识（符合国家网信办规定）
- **供应链管理** — 多通道渠道选择 + 利润计算
- **资产生成器** — PDF/Excel 转化资产
- **客服 Bot 模板** — 带防注入规则的 AGENTS.md 模板
- **健康检查** — 可配置的系统状态仪表盘

## 可选集成（开源项目）

| 项目 | 用途 | 文档 |
|------|------|------|
| [social-auto-upload](https://github.com/dreammis/social-auto-upload) | 抖音/小红书/快手自动发布 | `optional/social-auto-upload.md` |
| [MoneyPrinterTurbo](https://github.com/harry0703/MoneyPrinterTurbo) | AI 短视频生成 | `optional/money-printer-turbo.md` |
| [MediaCrawler](https://github.com/NanmiCoder/MediaCrawler) | 社媒数据采集 | `optional/media-crawler.md` |

## 快速开始

```powershell
uv sync
cp .env.example .env    # 填入 API key
uv run python db/seed.py
uv run pytest -v
```

详见 [CLAUDE.md](CLAUDE.md)。

## 技术栈

- Python 3.11+
- SQLite（零配置数据库）
- wechatpy（微信公众号 API）
- reportlab + openpyxl（PDF/Excel 生成）
- python-markdown（内容转换）

## License

MIT
