"""Tell company websites apart from portals, social media and app stores."""

from __future__ import annotations

from urllib.parse import urlsplit

PLATFORM_DOMAINS = (
    "apps.apple.com",
    "bit.ly",
    "business.safety.google",
    "facebook.com",
    "goo.gl",
    "instagram.com",
    "itunes.apple.com",
    "linkedin.com",
    "oferteo.pl",
    "play.google.com",
    "policies.google.com",
    "tiktok.com",
    "twitter.com",
    "x.com",
    "youtube.com",
)


def is_company_website(url: str) -> bool:
    """Whether the host of the address is not a known platform or its subdomain."""
    try:
        host = urlsplit(url if "//" in url else f"//{url}").hostname
    except ValueError:
        return False
    if not host:
        return False
    host = host.rstrip(".")
    return not any(host == domain or host.endswith(f".{domain}") for domain in PLATFORM_DOMAINS)
