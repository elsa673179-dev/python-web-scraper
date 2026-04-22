# python-web-scraper

一个用于读取网站信息的 Python 程序。

## 功能

- 读取网页标题（`<title>`）
- 读取网页描述（`<meta name="description">`）
- 提取所有一级标题（`<h1>`）
- 统计网页链接数量（`<a href="...">`）
- 输出最多 10 条示例链接（会自动补全相对路径）

## 使用方法

```bash
python scraper.py https://example.com
```

可选参数：

```bash
python scraper.py https://example.com --timeout 15
```

## 示例输出

```text
URL: https://example.com
Title: Example Domain
Meta description: (No meta description found)
H1 headings (1):
  - Example Domain
Total links: 1
Sample links:
  - https://www.iana.org/domains/example
```

## 说明

该工具使用 Python 标准库实现，无需额外安装第三方依赖。
