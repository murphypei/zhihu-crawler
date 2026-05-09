"""Cookie management: export from browser to local file, load for requests."""

import json
from pathlib import Path

import browser_cookie3

DEFAULT_COOKIE_DIR = Path.home() / ".config" / "zhihu-crawler"
DEFAULT_COOKIE_FILE = DEFAULT_COOKIE_DIR / "cookies.json"

BROWSER_MAP = {
    "chrome": browser_cookie3.chrome,
    "safari": browser_cookie3.safari,
    "firefox": browser_cookie3.firefox,
    "edge": browser_cookie3.edge,
}


def _ensure_dir() -> None:
    """Ensure cookie directory exists."""
    DEFAULT_COOKIE_DIR.mkdir(parents=True, exist_ok=True)


def export_cookies(
    output_file: str | None = None,
    browser: str = "chrome",
) -> dict:
    """Export Zhihu cookies from browser to a local JSON file.

    Args:
        output_file: Path to save cookies. Defaults to ~/.config/zhihu-crawler/cookies.json
        browser: Browser to extract from (chrome, safari, firefox, edge).

    Returns:
        Dict with success, output_file, cookie_count, error.
    """
    result = {
        "success": False,
        "output_file": None,
        "cookie_count": 0,
        "error": None,
    }

    out_path = Path(output_file) if output_file else DEFAULT_COOKIE_FILE
    out_path.parent.mkdir(parents=True, exist_ok=True)

    if browser not in BROWSER_MAP:
        result["error"] = f"Unsupported browser: {browser}"
        return result

    try:
        cj = BROWSER_MAP[browser](domain_name="zhihu.com")
        cookies = {c.name: c.value for c in cj}
        with open(out_path, "w", encoding="utf-8") as f:
            json.dump(cookies, f, ensure_ascii=False, indent=2)
        result["cookie_count"] = len(cookies)
        result["output_file"] = str(out_path.resolve())
        result["success"] = True
    except Exception as e:
        result["error"] = f"{type(e).__name__}: {e}"

    return result


def load_cookies(
    cookie_file: str | None = None,
    browser: str = "chrome",
) -> dict[str, str]:
    """Load Zhihu cookies.

    Priority:
    1. Explicitly provided cookie_file if it exists
    2. Default local cookie file if it exists
    3. Live browser extraction as fallback

    Args:
        cookie_file: Explicit cookie file path.
        browser: Browser fallback if no file exists.

    Returns:
        Dict of cookie name -> value.

    Raises:
        RuntimeError: If all methods fail.
    """
    # Priority 1: explicit file
    if cookie_file:
        p = Path(cookie_file)
        if p.exists():
            with open(p, encoding="utf-8") as f:
                return json.load(f)
        raise RuntimeError(f"Cookie file not found: {cookie_file}")

    # Priority 2: default local file
    if DEFAULT_COOKIE_FILE.exists():
        with open(DEFAULT_COOKIE_FILE, encoding="utf-8") as f:
            return json.load(f)

    # Priority 3: live browser
    if browser not in BROWSER_MAP:
        raise ValueError(f"Unsupported browser: {browser}")

    try:
        cj = BROWSER_MAP[browser](domain_name="zhihu.com")
        return {c.name: c.value for c in cj}
    except Exception as e:
        raise RuntimeError(f"Failed to load cookies from {browser}: {e}") from e
