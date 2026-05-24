# MediaCrawler 集成指南

社交媒体数据采集工具，支持小红书、抖音、快手、B站、微博、知乎等。

## 项目信息
- GitHub: https://github.com/NanmiCoder/MediaCrawler
- 技术栈: Python + Playwright
- 支持平台: 小红书、抖音、快手、B站、微博、贴吧、知乎

## 安装

```powershell
cd ops-toolkit
mkdir -p tools
git clone https://github.com/NanmiCoder/MediaCrawler.git tools/MediaCrawler
cd tools/MediaCrawler
pip install -r requirements.txt
playwright install chromium
```

## 与 ops-toolkit 集成

用于竞品监测和选题发现：
1. 爬取竞品笔记数据 → 分析热门话题
2. 输出可导入 CRM 的线索数据
3. 为内容生产提供选题参考

## 注意事项
- 需要对应平台的登录 cookie
- 遵守各平台使用条款和爬虫频率限制
- 建议配置代理使用
