# Mini Browser

跟着 [*Web Browser Engineering*](https://browser.engineering/http.html) 一步步用 Python 实现一个简易浏览器。

## 环境要求

- Python 3.13+
- 内置 `tkinter`（用于第 2 章起的窗口与画布绘制）

## 常用命令

运行浏览器：

```bash
python3 -m mini_browser http://example.org/
```

运行测试：

```bash
python3 -m unittest discover -s tests -v
```

## 章节与模块演进路线

| 章节 | 主题 | 对应模块 |
| --- | --- | --- |
| Part 1 · Ch 1 | 下载网页（URL 解析、Socket、HTTP 请求） | `mini_browser/url.py`, `mini_browser/browser.py` |
| Part 1 · Ch 2 | 绘制到屏幕（`tkinter` 窗口与画布、滚动） | `mini_browser/browser.py` |
| Part 1 · Ch 3 | 文本排版（自动换行、字体与行距） | `mini_browser/browser.py` / `mini_browser/layout.py` |
| Part 2 · Ch 4 | 构建 HTML 树（Tokenizer、DOM 解析与容错） | `mini_browser/html_parser.py` |
| Part 2 · Ch 5 | 页面布局（Block / Inline 布局树） | `mini_browser/layout.py` |
| Part 2 · Ch 6 | 应用样式（CSS 解析、选择器与继承） | `mini_browser/css.py` |
| Part 2 · Ch 7 | 按钮与链接（浏览器导航栏、超链接跳转、历史记录） | `mini_browser/browser.py` |
| Part 3 · Ch 8-10 | 表单提交、JS 交互脚本、Cookie 与安全 | `mini_browser/js.py` 等扩展模块 |
| Part 4 · Ch 11-16 | 视觉效果、事件循环、合成动画、无障碍与嵌入式内容 | 按章节逐步拆分 |
