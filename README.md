# zhihu-crawler

Crawl Zhihu answers and articles, export to Markdown with preserved formatting and images.

## Features

- Fetch **answers** and **articles** from Zhihu via official API
- Export content to Markdown with images, links, headings, and formatting preserved
- Authenticate using browser cookies to bypass anti-crawling measures
- Cookie export-to-file workflow: extract once from browser, reuse without re-authentication
- Support Chrome, Safari, Firefox, and Edge
- Simple CLI interface

## Requirements

- Python >= 3.10
- [uv](https://docs.astral.sh/uv/) for dependency management
- A browser with Zhihu login session (for articles)

## Installation

```bash
# Clone the repository
git clone <repo-url>
cd zhihu-crawler

# Install dependencies with uv
uv sync --extra dev
```

## Usage

### 1. Export Cookies (one-time setup)

Articles require authentication. Export your browser cookies once:

```bash
# Default: Chrome
uv run python -m zhihu_crawler --export-cookies

# Or specify a different browser
uv run python -m zhihu-crawler --export-cookies --browser safari
```

Cookies are saved to `~/.config/zhihu-crawler/cookies.json`. After export, all subsequent runs use this file directly — no more browser access needed.

### 2. Fetch Content

```bash
# Fetch an answer
uv run python -m zhihu-crawler \
  "https://www.zhihu.com/question/2017049686331127666/answer/2036149386116342692"

# Fetch an article
uv run python -m zhihu-crawler \
  "https://zhuanlan.zhihu.com/p/2034669267807888405"

# Specify output directory
uv run python -m zhihu-crawler <url> -o ./output
```

The output is a `.md` file named after the content title.

### URL Formats Supported

| Type | URL Pattern | Example |
|------|-------------|---------|
| Answer | `zhihu.com/question/{qid}/answer/{aid}` | `https://www.zhihu.com/question/123/answer/456` |
| Article | `zhuanlan.zhihu.com/p/{pid}` | `https://zhuanlan.zhihu.com/p/123` |

## Programmatic Usage

```python
from zhihu_crawler.cookies import load_cookies
from zhihu_crawler.crawler import fetch
from zhihu_crawler.html_to_md import to_markdown

# Load cookies (from file or browser)
cookies = load_cookies()

# Fetch content
content = fetch("https://www.zhihu.com/question/123/answer/456", cookies=cookies)

# Convert to markdown
md = to_markdown(content)
print(md)
```

## Project Structure

```
zhihu-crawler/
├── pyproject.toml           # uv project config, dependencies, ruff
├── zhihu_crawler/
│   ├── __init__.py
│   ├── __main__.py          # CLI entry point
│   ├── cookies.py           # Cookie extraction & loading
│   ├── crawler.py           # API fetching for answers & articles
│   └── html_to_md.py        # HTML to Markdown conversion
├── tests/
│   ├── test_crawler.py      # URL parsing & API tests
│   └── test_html_to_md.py   # HTML-to-markdown conversion tests
└── README.md
```

## Development

```bash
# Run tests
uv run pytest -v

# Format code
uv run ruff format .

# Run linter
uv run ruff check .
```

## Notes

- **Answers** can often be fetched without cookies.
- **Articles** always require authentication (cookies).
- Cookies are read from the browser's secure storage. The first export may require your system password.
- Exported cookies are stored in plain JSON at `~/.config/zhihu-crawler/cookies.json`.
