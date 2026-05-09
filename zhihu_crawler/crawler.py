"""Core crawler: fetch Zhihu answers and articles via API."""

import re
from dataclasses import dataclass

import httpx

ZH_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/135.0.0.0 Safari/537.36"
    ),
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
}

_ANSWER_RE = re.compile(r"https?://(?:www\.)?zhihu\.com/question/(\d+)/answer/(\d+)")
_ARTICLE_RE = re.compile(r"https?://zhuanlan\.zhihu\.com/p/(\d+)")


@dataclass(frozen=True)
class ZhihuContent:
    """Crawled Zhihu content."""

    title: str
    author: str
    content_html: str
    url: str
    content_type: str  # "answer" or "article"
    voteup_count: int = 0
    comment_count: int = 0


def parse_url(url: str) -> tuple[str, str]:
    """Parse Zhihu URL to determine type and ID.

    Args:
        url: Zhihu answer or article URL.

    Returns:
        Tuple of (content_type, id_string).

    Raises:
        ValueError: If URL is not a supported Zhihu URL.
    """
    if m := _ANSWER_RE.match(url):
        return "answer", m.group(2)
    if m := _ARTICLE_RE.match(url):
        return "article", m.group(1)
    raise ValueError(f"Unsupported URL: {url}")


def _client(cookies: dict[str, str] | None = None) -> httpx.Client:
    """Create HTTP client with cookies and headers."""
    return httpx.Client(
        cookies=cookies,
        headers=ZH_HEADERS,
        follow_redirects=True,
        timeout=30.0,
    )


def fetch_answer(answer_id: str, cookies: dict[str, str] | None = None) -> ZhihuContent:
    """Fetch a Zhihu answer by ID.

    Args:
        answer_id: The answer ID from URL.
        cookies: Cookie dict for authentication.

    Returns:
        ZhihuContent with answer data.

    Raises:
        RuntimeError: If API request fails.
    """
    url = (
        f"https://www.zhihu.com/api/v4/answers/{answer_id}"
        "?include=content,author,voteup_count,comment_count,created_time"
    )
    with _client(cookies) as client:
        resp = client.get(url)
    if resp.status_code != 200:
        raise RuntimeError(f"Failed to fetch answer {answer_id}: HTTP {resp.status_code}")

    data = resp.json()
    question = data.get("question", {})
    author = data.get("author", {})

    return ZhihuContent(
        title=question.get("title", ""),
        author=author.get("name", ""),
        content_html=data.get("content", ""),
        url=f"https://www.zhihu.com/question/{question.get('id', '')}/answer/{answer_id}",
        content_type="answer",
        voteup_count=data.get("voteup_count", 0),
        comment_count=data.get("comment_count", 0),
    )


def fetch_article(article_id: str, cookies: dict[str, str] | None = None) -> ZhihuContent:
    """Fetch a Zhihu article by ID.

    Args:
        article_id: The article ID from URL.
        cookies: Cookie dict for authentication (required for articles).

    Returns:
        ZhihuContent with article data.

    Raises:
        RuntimeError: If API request fails.
    """
    url = f"https://zhuanlan.zhihu.com/api/articles/{article_id}"
    with _client(cookies) as client:
        resp = client.get(url)
    if resp.status_code != 200:
        raise RuntimeError(f"Failed to fetch article {article_id}: HTTP {resp.status_code}")

    data = resp.json()
    author = data.get("author", {})

    return ZhihuContent(
        title=data.get("title", ""),
        author=author.get("name", ""),
        content_html=data.get("content", ""),
        url=f"https://zhuanlan.zhihu.com/p/{article_id}",
        content_type="article",
        voteup_count=data.get("voteup_count", 0),
        comment_count=data.get("comment_count", 0),
    )


def fetch(url: str, cookies: dict[str, str] | None = None) -> ZhihuContent:
    """Fetch content from a Zhihu URL.

    Args:
        url: Zhihu answer or article URL.
        cookies: Cookie dict for authentication.

    Returns:
        ZhihuContent with fetched data.
    """
    content_type, content_id = parse_url(url)
    if content_type == "answer":
        return fetch_answer(content_id, cookies)
    return fetch_article(content_id, cookies)
