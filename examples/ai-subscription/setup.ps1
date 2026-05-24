# AI 订阅代办业务 — 环境变量设置
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$env:OPS_CONFIG_DIR = "$root\config"
$env:OPS_CHANNELS_PATH = "$root\supply\channels.json"
$env:OPS_TOPICS_DIR = "$root\article\topics"
$env:OPS_KNOWLEDGE_DIR = "$root\knowledge"
$env:OPS_AIGC_LABELS = "$root\compliance\labels.json"
$env:OPS_DELIVERY_STEPS = "$root\crm\delivery_steps.json"
$env:OPS_DB_PATH = "$root\db\ops.db"
$env:OPS_ASSETS_DATA_DIR = "$root\assets\data"
$env:WECHAT_MP_AUTHOR = "AI订阅顾问"
Write-Host "ops-toolkit 环境变量已加载 (ai-subscription example)"
