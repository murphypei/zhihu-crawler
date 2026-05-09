"""CLI entry point for zhihu-crawler."""

import argparse
import sys
from pathlib import Path

from zhihu_crawler.cookies import export_cookies, load_cookies
from zhihu_crawler.crawler import fetch
from zhihu_crawler.html_to_md import to_markdown


def _sanitize_filename(title: str) -> str:
    """Create a safe filename from title."""
    safe = "".join(c if c.isalnum() or c in " _-" else "_" for c in title)
    return safe.strip()[:80] or "zhihu_content"


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Crawl Zhihu answers and articles, export to markdown.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  zhihu-crawler --export-cookies
  zhihu-crawler "https://www.zhihu.com/question/123/answer/456"
  zhihu-crawler "https://zhuanlan.zhihu.com/p/123" -o ./output
  zhihu-crawler <url> --browser safari
        """,
    )
    parser.add_argument("url", nargs="?", help="Zhihu answer or article URL")
    parser.add_argument(
        "-o",
        "--output-dir",
        type=str,
        default=".",
        help="Output directory (default: current directory)",
    )
    parser.add_argument(
        "--browser",
        choices=["chrome", "safari", "firefox", "edge"],
        default="chrome",
        help="Browser to extract cookies from (default: chrome)",
    )
    parser.add_argument(
        "--no-cookies",
        action="store_true",
        help="Skip browser cookies (answers may work, articles will fail)",
    )
    parser.add_argument(
        "--export-cookies",
        action="store_true",
        help="Export browser cookies to local file and exit",
    )

    args = parser.parse_args()

    if args.export_cookies:
        result = export_cookies(browser=args.browser)
        if result["success"]:
            print(f"Cookies exported: {result['output_file']} ({result['cookie_count']} cookies)")
            sys.exit(0)
        else:
            print(f"Cookie export failed: {result['error']}", file=sys.stderr)
            sys.exit(1)

    if not args.url:
        parser.error("No URL provided. Use --export-cookies or provide a URL.")

    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    cookies = None
    if not args.no_cookies:
        try:
            cookies = load_cookies(browser=args.browser)
        except Exception as e:
            print(f"Warning: could not load cookies: {e}", file=sys.stderr)

    print(f"Fetching: {args.url}")
    try:
        content = fetch(args.url, cookies)
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)

    md = to_markdown(content)
    filename = f"{_sanitize_filename(content.title)}.md"
    output_path = output_dir / filename
    output_path.write_text(md, encoding="utf-8")

    print(f"Saved to: {output_path}")
    print(f"  Title: {content.title}")
    print(f"  Author: {content.author}")
    print(f"  Votes: {content.voteup_count}")


if __name__ == "__main__":
    main()
