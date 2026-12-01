# Mini Browser

跟着 [*Web Browser Engineering*](https://browser.engineering/http.html) 一步步用 Python 实现一个简易浏览器。

## 环境要求

- Python 3.13+
- 内置 `tkinter`（用于窗口与画布绘制）
- 推荐使用 `uv` 管理虚拟环境与命令

## 常用命令

运行浏览器（不传 URL 时默认打开 `test.html`）：

```bash
uv run python -m mini_browser
uv run python -m mini_browser http://example.org/
uv run python -m mini_browser http://example.org/ --direction right
```

也支持 `http://`、`https://`、`file://`、`data:`、`view-source:` 与 `about:blank`（畸形 URL 会自动回退为空白页）。

运行测试：

```bash
uv run python -m unittest discover -s tests -v
```

## 当前项目结构

- `mini_browser/__main__.py`：CLI 入口与参数解析（URL、`--direction`）
- `mini_browser/browser.py`：窗口、事件循环（键盘/滚轮/缩放）、文本排版与绘制
- `mini_browser/url/`：URL 解析、缓存与 HTTP 请求包（`core.py`、`parser.py`、`models.py`、`http_client.py`、`cache.py`）
- `mini_browser/openmoji/`：OpenMoji Emoji PNG 资源
- `tests/`：单元测试

## 章节演进路线

| 章节 | 状态 | 核心能力 |
| --- | --- | --- |
| Part 1 · Ch 1 | ✅ 已完成 | URL 解析（`http`/`https`/`file`/`data`/`view-source`/`about:blank`）、Socket/TLS、重定向、缓存、Gzip/Chunked |
| Part 1 · Ch 2 | ✅ 已完成 | `tkinter` 窗口与画布、跨平台滚轮与键盘滚动、窗口缩放重排、滚动条、Emoji、`--direction` 排版方向 |
| Part 1 · Ch 3 | ⏳ 待实现 | 文本排版（字体度量、样式与行内对齐） |
| Part 2 · Ch 4 | ⏳ 待实现 | 构建 HTML 树（Tokenizer、DOM 解析与容错） |
| Part 2 · Ch 5 | ⏳ 待实现 | 页面布局（Block / Inline 布局树） |
| Part 2 · Ch 6 | ⏳ 待实现 | 应用样式（CSS 解析、选择器与继承） |
| Part 2 · Ch 7 | ⏳ 待实现 | 按钮与链接（导航栏、超链接跳转、历史记录） |
| Part 3 · Ch 8-10 | ⏳ 待实现 | 表单提交、JS 交互脚本、Cookie 与安全 |
| Part 4 · Ch 11-16 | ⏳ 待实现 | 视觉效果、事件循环、合成动画、无障碍与嵌入式内容 |
