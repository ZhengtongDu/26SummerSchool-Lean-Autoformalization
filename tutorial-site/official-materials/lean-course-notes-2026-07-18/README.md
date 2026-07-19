# Lean Course Notes 网站快照

- **源站：** <https://files-permissions-thomas-island.trycloudflare.com/>
- **抓取时间：** 2026-07-18 15:39–15:40 +0800
- **范围：** 从首页出发、同域公开可达的页面与显示资源；未递归抓取站外链接。
- **结果：** 23 个 HTML 页面、10 份独立 Lean 源码、15 个样式/字体/脚本资源。

站点包含两本英文讲义：

1. *The Journey of Source Text: An Overview of the Lean Elaboration Pipeline*（10 章）
2. *Specification-Oriented Programming in Lean: An Algebraic JSON Verifier*（10 章）

## 目录

- `site/`：转换过内部链接的离线网站镜像，入口为 `site/index.html`。
- `markdown/`：23 个页面对应的 GitHub-Flavored Markdown，便于全文搜索和 Obsidian 阅读。
- `sources/specification-oriented-programming/`：网站提供下载的 10 份 `.lean` 源码。
- `raw/`：原始 HTTP WARC、CDX URL 索引和 `wget` 抓取日志。
- `URL_MANIFEST.tsv`：50 个 HTTP 响应的 URL、时间、MIME、状态码和 WARC payload digest。
- `MANIFEST.sha256`：快照内文件的 SHA-256 清单。

## 本地阅读

直接打开 `site/index.html` 即可。若浏览器限制本地资源，可在本目录运行：

```bash
python3 -m http.server 8000 --directory site
```

然后访问 <http://127.0.0.1:8000/>。

## 验证与边界

- 48 个请求返回 `200`；`robots.txt` 和 Cloudflare 邮箱保护端点返回 `404`，均已保存在 WARC/CDX 中。
- 已检查 23 个 HTML 的 686 个内部 `href`/`src` 引用，未发现断链。
- Lean elaboration 讲义没有独立 `/source` 下载端点；其代码仍完整保存在 HTML 和 Markdown 中。
- 首页引用的外部 Mathlib Wiki 页面只保留链接，未越域抓取。
- 源站为临时 Cloudflare Tunnel；本目录是 2026-07-18 的历史快照。原站未声明授权条款，请按原课程材料的许可范围使用。
