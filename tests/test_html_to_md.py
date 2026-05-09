"""Tests for HTML to Markdown conversion."""

from zhihu_crawler.html_to_md import html_to_markdown


class TestHtmlToMarkdown:
    """Test HTML to Markdown conversion."""

    def test_paragraph(self):
        html = '<p data-pid="abc">Hello world</p>'
        md = html_to_markdown(html)
        assert md == "Hello world"

    def test_bold(self):
        html = "<p><b>bold text</b></p>"
        md = html_to_markdown(html)
        assert md == "**bold text**"

    def test_link(self):
        html = '<p><a href="https://example.com">click me</a></p>'
        md = html_to_markdown(html)
        assert md == "[click me](https://example.com)"

    def test_heading(self):
        html = "<h2>Section Title</h2>"
        md = html_to_markdown(html)
        assert md == "## Section Title"

    def test_blockquote(self):
        html = '<blockquote data-pid="x">A quote</blockquote>'
        md = html_to_markdown(html)
        assert md == "> A quote"

    def test_code_block(self):
        html = "<pre><code>print('hello')</code></pre>"
        md = html_to_markdown(html)
        assert md == "```\nprint('hello')\n```"

    def test_unordered_list(self):
        html = "<ul><li>item 1</li><li>item 2</li></ul>"
        md = html_to_markdown(html)
        assert md == "- item 1\n- item 2"

    def test_ordered_list(self):
        html = "<ol><li>first</li><li>second</li></ol>"
        md = html_to_markdown(html)
        assert md == "1. first\n2. second"

    def test_image_from_figure(self):
        """Extract image URL from figure with noscript."""
        html = (
            '<figure data-size="normal">'
            '<noscript><img src="https://picx.zhimg.com/test.jpg"/></noscript>'
            '<img src="data:image/svg+xml" data-original="https://pic1.zhimg.com/original.jpg"/>'
            "</figure>"
        )
        md = html_to_markdown(html)
        assert "![" in md
        assert "https://picx.zhimg.com/test.jpg" in md

    def test_image_data_original(self):
        """Extract image URL from data-original attribute."""
        html = '<img src="placeholder" data-original="https://pic1.zhimg.com/real.jpg"/>'
        md = html_to_markdown(html)
        assert "https://pic1.zhimg.com/real.jpg" in md

    def test_empty_html(self):
        md = html_to_markdown("")
        assert md == ""

    def test_multiple_paragraphs(self):
        html = "<p>First</p><p>Second</p>"
        md = html_to_markdown(html)
        assert md == "First\n\nSecond"
