# MoneyPrinterTurbo 集成指南

AI 一键生成短视频（文字→脚本→素材→配音→字幕→成片）。

## 项目信息
- GitHub: https://github.com/harry0703/MoneyPrinterTurbo
- 推荐版本: v1.2.7
- 依赖: ffmpeg, ImageMagick

## 安装

```powershell
cd ops-toolkit
mkdir -p tools
git clone https://github.com/harry0703/MoneyPrinterTurbo.git tools/MoneyPrinterTurbo
cd tools/MoneyPrinterTurbo
git checkout v1.2.7
uv sync --frozen
```

另需安装 ffmpeg 和 ImageMagick 并加入 PATH。

## 启动 API 服务

```powershell
cd tools/MoneyPrinterTurbo
uv run python main.py
# API 端口 8080，验证: curl http://127.0.0.1:8080/ping
```

## 与 ops-toolkit 集成

ops-toolkit 的 core/article/generate.py 可以复用选题数据生成视频脚本。MPT 通过 HTTP API 调用：

```python
import requests
payload = {
    "video_subject": "标题",
    "video_language": "zh",
    "video_aspect": "portrait",
    "voice_name": "zh-CN-YunxiNeural",
}
resp = requests.post("http://127.0.0.1:8080/api/v1/videos", json=payload)
```

## 注意事项
- 需要 OpenAI/DeepSeek API key 用于脚本生成
- 需要 Pexels API key 用于素材获取
- 视频生成质量需人工审核后再发布
