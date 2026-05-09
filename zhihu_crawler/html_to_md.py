"""Convert Zhihu HTML content to Markdown."""

from bs4 import BeautifulSoup, NavigableString, Tag


def _img_src(img: Tag) -> str:
    """Extract best available image URL from img tag."""
    for attr in ("data-original", "data-actualsrc", "src"):
        if (val := img.get(attr)) and val.startswith("http"):
            return val
    return ""


def _convert_inline(elem: Tag) -> str:
    """Convert inline elements (b, a, i, code)."""
    text = ""
    for child in elem.children:
        if isinstance(child, NavigableString):
            text += str(child)
        elif isinstance(child, Tag):
            match child.name:
                case "b" | "strong":
                    text += f"**{_convert_inline(child)}**"
                case "i" | "em":
                    text += f"*{_convert_inline(child)}*"
                case "a":
                    href = child.get("href", "")
                    text += f"[{_convert_inline(child)}]({href})"
                case "code" | "span":
                    text += _convert_inline(child)
                case "br":
                    text += "\n"
                case _:
                    text += _convert_inline(child)
    return text


def _convert_block(elem: Tag) -> str:
    """Convert a block-level element to markdown."""
    match elem.name:
        case "p":
            return _convert_inline(elem) + "\n\n"
        case "h2":
            return f"## {_convert_inline(elem)}\n\n"
        case "h3":
            return f"### {_convert_inline(elem)}\n\n"
        case "h4":
            return f"#### {_convert_inline(elem)}\n\n"
        case "blockquote":
            inner = ""
            for child in elem.children:
                if isinstance(child, NavigableString):
                    inner += str(child)
                elif isinstance(child, Tag):
                    inner += _convert_block(child).strip()
            lines = inner.strip().split("\n")
            return "> " + "\n> ".join(lines) + "\n\n"
        case "pre":
            code = elem.get_text()
            return f"```\n{code}\n```\n\n"
        case "ul":
            items = []
            for li in elem.find_all("li", recursive=False):
                items.append(f"- {_convert_inline(li).strip()}")
            return "\n".join(items) + "\n\n"
        case "ol":
            items = []
            for i, li in enumerate(elem.find_all("li", recursive=False), 1):
                items.append(f"{i}. {_convert_inline(li).strip()}")
            return "\n".join(items) + "\n\n"
        case "figure":
            # Zhihu images: noscript has the real img, or lazy-loaded img with data-original
            imgs = []
            for noscript in elem.find_all("noscript"):
                for img in noscript.find_all("img"):
                    if src := _img_src(img):
                        imgs.append(src)
            if not imgs:
                for img in elem.find_all("img"):
                    if src := _img_src(img):
                        imgs.append(src)
            caption = elem.get("data-caption", "") or ""
            if imgs:
                md = ""
                for src in imgs:
                    md += f"![{caption}]({src})\n\n"
                return md
            return ""
        case "img":
            if src := _img_src(elem):
                caption = elem.get("data-caption", "") or ""
                return f"![{caption}]({src})\n\n"
            return ""
        case "div":
            result = ""
            for child in elem.children:
                if isinstance(child, Tag):
                    result += _convert_block(child)
            return result
        case _:
            return _convert_inline(elem) + "\n\n"


def html_to_markdown(html: str) -> str:
    """Convert Zhihu HTML content to Markdown.

    Args:
        html: Raw HTML string from Zhihu API.

    Returns:
        Clean Markdown string.
    """
    soup = BeautifulSoup(html, "lxml")
    body = soup.find("body") or soup
    result = ""
    for elem in body.children:
        if isinstance(elem, Tag):
            result += _convert_block(elem)
    return result.strip()


def to_markdown(content) -> str:
    """Format ZhihuContent as a complete Markdown document.

    Args:
        content: ZhihuContent dataclass instance.

    Returns:
        Full markdown document with front matter.
    """
    lines = [
        f"# {content.title}",
        "",
        f"- **Author**: {content.author}",
        f"- **URL**: {content.url}",
        f"- **Type**: {content.content_type}",
        f"- **Votes**: {content.voteup_count}",
        f"- **Comments**: {content.comment_count}",
        "",
        "---",
        "",
        html_to_markdown(content.content_html),
    ]
    return "\n".join(lines)
