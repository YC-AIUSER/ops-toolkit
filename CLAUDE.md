# Ops Toolkit — 小型业务运营自动化工具箱

CRM + 公众号发布 + AI客服模板 + AIGC合规 + 健康检查，Claude Code 一键激活。

## 快速开始

```powershell
# 1. 安装依赖
uv sync

# 2. 复制 example 配置
cp -r examples/ai-subscription my-business

# 3. 加载配置（PowerShell）
. my-business/setup.ps1

# 4. 编辑 .env
cp .env.example .env
# 填入 API key 和微信公众号凭证

# 5. 初始化数据库
uv run python db/seed.py

# 6. 验证
uv run pytest -v
uv run python -m core.health.health_check
```

## 模块

| 模块 | 说明 | 入口 |
|------|------|------|
| CRM | 线索→报价→订单→交付→售后 | `python -m core.crm.cli` |
| 公众号发布 | MD→微信HTML→API上传草稿→发布 | `python -m core.article.publish` |
| AI内容生成 | 选题JSON→AI批量生成文章 | `python -m core.article.generate` |
| AIGC合规 | 自动注入AI生成内容标识 | `core.compliance.aigc_marker` |
| 供应链 | 渠道选择+利润计算 | `core.supply.inventory` |
| 资产生成 | PDF/Excel报告 | `core.assets.generators` |
| 客服模板 | AGENTS.md模板+防注入规则 | `core/chatbot/AGENTS.template.md` |
| 健康检查 | 可配置的系统状态检查 | `python -m core.health.health_check` |

## 配置方式

通过环境变量指向你的业务数据目录：

| 变量 | 用途 | 默认值 |
|------|------|--------|
| `OPS_DB_PATH` | SQLite 数据库 | `db/ops.db` |
| `OPS_CONFIG_DIR` | 配置目录 | `config/` |
| `OPS_CHANNELS_PATH` | 供货渠道数据 | 无 |
| `OPS_TOPICS_DIR` | 文章选题目录 | 无 |
| `OPS_KNOWLEDGE_DIR` | 知识库目录 | 无 |
| `OPS_AIGC_LABELS` | AIGC标签JSON | 无（用中文默认值） |
| `OPS_DELIVERY_STEPS` | 交付步骤JSON | 无（用默认2步） |

## 可选集成

见 `optional/` 目录：
- **social-auto-upload** — 抖音/小红书/快手视频发布
- **MoneyPrinterTurbo** — AI短视频生成
- **MediaCrawler** — 社媒数据采集

## 创建新业务配置

1. 复制 `examples/ai-subscription/` 为模板
2. 修改 `supply/channels.json`（你的产品和成本）
3. 修改 `chatbot/knowledge/`（你的FAQ和定价）
4. 修改 `article/topics/`（你的内容选题）
5. 运行 `setup.ps1` 加载环境变量
