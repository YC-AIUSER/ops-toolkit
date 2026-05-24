# social-auto-upload 集成指南

多平台视频/图文自动发布工具，支持抖音、小红书、快手。

## 项目信息
- GitHub: https://github.com/dreammis/social-auto-upload
- 技术栈: Python + Playwright (patchright)
- 支持平台: 抖音、小红书、快手（B站已移除）

## 安装

```powershell
cd ops-toolkit
mkdir -p tools
git clone https://github.com/dreammis/social-auto-upload.git tools/social-auto-upload
cd tools/social-auto-upload
pip install -e .
patchright install chromium
```

## 登录各平台（手动扫码，只需一次）

```powershell
sau douyin login --account main
sau xiaohongshu login --account main
sau kuaishou login --account main
```

## 与 ops-toolkit 集成

发布脚本可以调用 sau CLI：
```python
import subprocess
subprocess.run(["sau", "xiaohongshu", "upload-note",
    "--account", "main",
    "--images", "cover.png",
    "--title", "标题",
    "--tags", "AI工具,效率"])
```

## 注意事项
- 所有平台需要手动扫码登录，cookie 会过期需重新登录
- 抖音/小红书/快手发布功能未端到端验证，可能需要调试
- Windows 下 patchright 安装可能需要配置镜像
- 视频号（shipinhao）不支持 CLI 自动发布
