# # python
"""URL 校验工具。"""

from urllib.parse import urlparse

def is_url(value: str) -> bool:
    """
    判断 value 是否为合法的 HTTP/HTTPS URL。

    返回 True 的条件：
    - value 为非空字符串
    - scheme 为 http 或 https
    - netloc 非空

    示例:
        is_url("https://example.com") -> True
        is_url("ftp://example.com") -> False
        is_url("not a url") -> False
    """
    value = value.strip()
    if not value:
        return False

    parsed = urlparse(value)
    if parsed.scheme.lower() not in ("http", "https"):
        return False
    if not parsed.netloc:
        return False
    return True