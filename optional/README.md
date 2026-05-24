# 可选集成

以下开源项目可与 ops-toolkit 配合使用，扩展功能。每个项目独立安装，不影响核心模块。

| 项目 | 用途 | 文档 |
|------|------|------|
| social-auto-upload | 抖音/小红书/快手视频自动发布 | [social-auto-upload.md](social-auto-upload.md) |
| MoneyPrinterTurbo | AI 一键生成短视频 | [money-printer-turbo.md](money-printer-turbo.md) |
| MediaCrawler | 社媒数据采集（小红书/抖音/微博等） | [media-crawler.md](media-crawler.md) |

## 安装方式

所有可选工具安装到 `tools/` 目录（已在 .gitignore 中排除）：

```powershell
mkdir tools
cd tools
git clone <repo-url>
```

详见各工具的文档。
