# AI 订阅代办业务 — ops-toolkit 示例

这是 ops-toolkit 的一个完整业务配置示例，用于 AI 工具订阅代办服务。

## 快速开始

```powershell
cd ops-toolkit
. examples/ai-subscription/setup.ps1
uv run python db/seed.py
uv run python -m core.health.health_check
```

## 包含内容

- config/ — 平台配置和发布排期
- supply/channels.json — 供货通道（Claude Max/ChatGPT Pro/Cursor）
- chatbot/ — AI客服知识库和AGENTS.md
- compliance/ — AIGC标签和服务条款
- assets/data/ — 定价和风险数据
- crm/delivery_steps.json — 4步交付流程

## 自定义

复制本目录为你的业务配置，修改以上文件即可。
