"""robots.txt helper for polite scraping workflows."""

from __future__ import annotations

import urllib.robotparser
from urllib.parse import urlparse


def robots_url(url: str) -> str:
    """Return the robots.txt URL for a page URL."""

    parsed = urlparse(url)
    return f"{parsed.scheme}://{parsed.netloc}/robots.txt"


def is_allowed_by_robots(url: str, user_agent: str, *, enabled: bool = True) -> bool:
    """Check whether robots.txt allows fetching a URL.

    Network and parsing failures default to allowed because robots.txt is advisory
    and often unavailable on landing page platforms.
    """

    if not enabled:
        return True
    parser = urllib.robotparser.RobotFileParser()
    parser.set_url(robots_url(url))
    try:
        parser.read()
    except Exception:
        return True
    return parser.can_fetch(user_agent, url)
