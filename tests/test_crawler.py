"""Tests for URL parsing and crawler logic."""

import pytest

from zhihu_crawler.crawler import fetch_answer, fetch_article, parse_url


class TestParseUrl:
    """Test URL parsing."""

    def test_answer_url(self):
        url = "https://www.zhihu.com/question/2017049686331127666/answer/2036149386116342692"
        ctype, cid = parse_url(url)
        assert ctype == "answer"
        assert cid == "2036149386116342692"

    def test_answer_url_with_scheme_variants(self):
        urls = [
            "http://www.zhihu.com/question/123/answer/456",
            "https://zhihu.com/question/123/answer/456",
            "http://zhihu.com/question/123/answer/456",
        ]
        for url in urls:
            ctype, cid = parse_url(url)
            assert ctype == "answer"
            assert cid == "456"

    def test_article_url(self):
        url = "https://zhuanlan.zhihu.com/p/2034669267807888405"
        ctype, cid = parse_url(url)
        assert ctype == "article"
        assert cid == "2034669267807888405"

    def test_invalid_url(self):
        with pytest.raises(ValueError):
            parse_url("https://example.com/something")


class TestFetchAnswer:
    """Test fetching real answer from Zhihu."""

    def test_fetch_answer_without_cookies(self):
        """Answers can be fetched without cookies."""
        content = fetch_answer("2036149386116342692")
        assert content.content_type == "answer"
        assert content.title == "为什么 MiniMax 大模型无法识别马嘉祺是谁？"
        assert content.author == "mm叶文洁"
        assert content.voteup_count > 0
        assert "马嘉祺" in content.content_html or "MiniMax" in content.content_html


class TestFetchArticle:
    """Test fetching real article from Zhihu."""

    def test_fetch_article_with_cookies(self):
        """Articles require cookies."""
        from zhihu_crawler.cookies import load_cookies

        cookies = load_cookies()
        content = fetch_article("2034669267807888405", cookies=cookies)
        assert content.content_type == "article"
        assert content.title == "DeepSeek-V4的并行策略和计算通信遮掩"
        assert content.author == "九老师"
        assert content.voteup_count >= 0
        assert "DeepSeek" in content.content_html

    def test_fetch_article_without_cookies_fails(self):
        """Articles should fail without cookies."""
        with pytest.raises(RuntimeError):
            fetch_article("2034669267807888405")
