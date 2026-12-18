"""Company website extraction for legacy multi-action browser runs."""

from __future__ import annotations

import time
from typing import Any, Literal
from urllib.parse import parse_qs, unquote, urljoin, urlparse

from nlp2cmd.pipeline_runner_browser_multi_state import MultiActionState
from nlp2cmd.pipeline_runner_utils import RunnerResult, _debug
from nlp2cmd.utils.yaml_compat import yaml

ActionOutcome = RunnerResult | Literal["continue"] | None

_DEFAULT_MAX_COMPANIES = 20
_LINK_WAIT_SECONDS = 15.0
_PROFILE_VISIT_SECONDS = 85.0
_ENOUGH_LINKS = 120

# This command is specifically for Gdańsk.
_CITY_LISTING_URL = "https://www.oferteo.pl/firmy/gdansk"
_CITY_LISTING_CANDIDATES = (
    _CITY_LISTING_URL,
    "https://www.oferteo.pl/firmy/gda%C5%84sk",
    "https://www.oferteo.pl/firmy-gdansk",
    "https://www.oferteo.pl/firmy-budowlane/gdansk",
)

# App stores, social media and link shorteners are not company websites.
_NOT_COMPANY_WEBSITES = (
    "apps.apple.com",
    "play.google.com",
    "itunes.apple.com",
    "oferteo.pl",
    "facebook.com",
    "instagram.com",
    "linkedin.com",
    "twitter.com",
    "x.com",
    "youtube.com",
    "tiktok.com",
    "goo.gl",
    "bit.ly",
)

# Number of links that may lead to a company profile.
_COUNT_PROFILE_LINKS_JS = r"""() => Array.from(document.querySelectorAll('a[href]'))
.map(a => (a.getAttribute('href') || '').toLowerCase())
.filter(h => h.includes('/firma')).length"""

# Company profile links from the main listing area.
_PROFILE_LINKS_JS = r"""() => {
    const links = [];
    const seen = new Set();

    // Prefer the main listings area if present
    const roots = document.querySelectorAll('main, [role="main"], .results, .listing, #content, .companies, .firmy');
    const root = roots.length > 0 ? roots[0] : document.body;

    const allLinks = Array.from(root.querySelectorAll('a[href]'));
    for (const el of allLinks) {
        const href = (el.getAttribute('href') || '').trim();
        const text = (el.textContent || '').trim().replace(/\s+/g, ' ');
        if (!href || !text) continue;
        if (text.length < 2 || text.length > 140) continue;
        if (/^(#|javascript:|mailto:|tel:)/i.test(href)) continue;

        const hrefLower = href.toLowerCase();
        // Exclude categories/listings and noise
        // Categories sometimes use /firma-... or /firmy-...
        if (hrefLower.includes('/firma-')) continue;
        if (hrefLower.includes('/firmy-')) continue;
        if (hrefLower.includes('/firmy/')) continue;
        if (hrefLower.includes('/katalog') || hrefLower.includes('/kategorie') || hrefLower.includes('/branze') || hrefLower.includes('/uslugi')) continue;
        if (hrefLower.includes('facebook.com') || hrefLower.includes('instagram.com') || hrefLower.includes('linkedin.com')) continue;

        // Company profiles: be flexible across portals
        const looksLikeCompany = (
            hrefLower.includes('/firma') ||
            hrefLower.includes('/company/') ||
            hrefLower.includes('/wykonawca') ||
            hrefLower.includes('/profil')
        );
        if (!looksLikeCompany) continue;

        if (seen.has(hrefLower)) continue;
        seen.add(hrefLower);
        links.push({name: text, href: href});
    }

    return links;
}"""

# What the page contains when no profile link was found.
_PAGE_SAMPLE_JS = r"""() => {
    const hrefs = Array.from(document.querySelectorAll('a[href]'))
        .map(a => (a.getAttribute('href') || '').trim())
        .filter(h => h);
    const interesting = hrefs.filter(h => /firma|wykonawca|profil/i.test(h));
    const text = (document.body && document.body.innerText) ? document.body.innerText.toLowerCase() : '';
    const maybeBot = (text.includes('captcha') || text.includes('cloudflare') || text.includes('robot'));
    return {
        links_total: hrefs.length,
        interesting_sample: interesting.slice(0, 12),
        maybe_bot: maybeBot,
    };
}"""

# Any links with a reasonable text, for portals other than Oferteo.
_ANY_LINKS_JS = r"""() => {
    const links = [];
    const seen = new Set();
    const allLinks = Array.from(document.querySelectorAll('a[href]'));
    for (const el of allLinks) {
        const href = el.getAttribute('href') || '';
        const text = el.textContent.trim();
        // Look for any non-empty link with reasonable text
        if (!href || href.startsWith('#') || href.startsWith('javascript:')) continue;
        if (!text || text.length < 3 || text.length > 80) continue;
        // Skip common non-company links
        if (href.includes('facebook') || href.includes('twitter') ||
            href.includes('linkedin') || href.includes('instagram')) continue;
        if (seen.has(href)) continue;
        seen.add(href);
        links.push({name: text, href: href});
    }
    return links.slice(0, 50);
}"""

# The company website shown on a profile page.
_EXTERNAL_SITE_JS = r"""() => {
    // Look for external website links (not social media)
    const externalPatterns = [
        'a[href^="http"]:not([href*="oferteo.pl"]):not([href*="facebook.com"]):not([href*="twitter.com"]):not([href*="instagram.com"]):not([href*="linkedin.com"]):not([href*="youtube.com"])',
        // Sometimes Oferteo uses redirect links to external sites
        'a[href*="oferteo.pl"][href*="redirect"]',
        'a[href*="oferteo.pl"][href*="url="]',
        '.website a', '.www a', '.company-website a',
        'a.external-link', 'a[rel="nofollow"]',
        '[data-website] a', '.biz-website a'
    ];
    for (const pattern of externalPatterns) {
        const links = document.querySelectorAll(pattern);
        for (const link of links) {
            const href = link.getAttribute('href');
            if (href && href.startsWith('http') && 
                !href.includes('oferteo.pl') &&
                !href.includes('facebook.com') &&
                !href.includes('google.com')) {
                return href;
            }

            // Allow oferteo redirects (decoded later in Python)
            if (href && href.includes('oferteo.pl') && (href.includes('redirect') || href.includes('url='))) {
                return href;
            }
        }
    }
    // Try to find by text content
    const allLinks = document.querySelectorAll('a[href^="http"]');
    for (const link of allLinks) {
        const href = link.getAttribute('href');
        const text = link.textContent.toLowerCase();
        if (href && !href.includes('oferteo.pl') && 
            (text.includes('www.') || text.includes('strona') || 
             text.includes('website') || text.includes('witryna'))) {
            return href;
        }
    }

    // Last resort: find anything that looks like a domain in visible text
    const bodyText = (document.body && document.body.innerText) ? document.body.innerText : '';
    const m = bodyText.match(/\b([a-z0-9][a-z0-9\-]{0,62}\.)+[a-z]{2,}\b/i);
    if (m && m[0]) {
        return m[0];
    }
    return null;
}"""


def _page_url(page: Any) -> str:
    try:
        return str(page.url or "")
    except Exception:
        return ""


def _page_title(page: Any) -> str:
    try:
        return page.title() or ""
    except Exception:
        return ""


def _url_path(url: str) -> str:
    try:
        return urlparse(url).path or ""
    except Exception:
        return ""


def _on_oferteo(url: str) -> bool:
    return "oferteo.pl" in url


def _print_yaml(state: MultiActionState, payload: dict[str, Any]) -> None:
    try:
        state.console_wrapper.print(
            yaml.safe_dump(payload, sort_keys=False, allow_unicode=True).rstrip(),
            language="yaml",
        )
    except Exception:
        pass


def _count_profile_links(page: Any) -> Any:
    try:
        return page.evaluate(_COUNT_PROFILE_LINKS_JS)
    except Exception:
        return 0


def _wait_for_profile_links(page: Any) -> None:
    """Wait until the page has rendered profile links after the initial load."""
    started = time.time()
    last_seen = 0
    try:
        while (time.time() - started) < _LINK_WAIT_SECONDS:
            count = _count_profile_links(page)
            if isinstance(count, int):
                if count > 0:
                    _debug(f"extract_company_websites_deep: detected {count} '/firma/' links after wait")
                    return
                if count == last_seen:
                    _scroll_one_screen(page)
                last_seen = count
            page.wait_for_timeout(900)
    except Exception:
        pass


def _scroll_one_screen(page: Any) -> None:
    """Trigger lazy loading."""
    try:
        page.evaluate("() => window.scrollBy(0, Math.max(600, window.innerHeight))")
    except Exception:
        pass


def _scroll_to_end(page: Any) -> bool:
    try:
        page.evaluate("() => window.scrollTo(0, document.body.scrollHeight)")
        page.wait_for_timeout(900)
        return True
    except Exception:
        return False


def _link_fields(link: Any, base_url: str) -> tuple[str, str]:
    """Name and absolute address of a link; the address is empty if missing."""
    name = str(link.get("name", "")).strip()
    href = str(link.get("href", "")).strip()
    if href and not href.startswith("http"):
        href = urljoin(base_url, href)
    return name, href


def _collect_company_links(page: Any, base_url: str) -> list[dict[str, str]]:
    """Collect unique profile links, scrolling to load more results."""
    found: dict[str, dict[str, str]] = {}
    try:
        for _ in range(4):
            batch = page.evaluate(_PROFILE_LINKS_JS)
            for link in batch if isinstance(batch, list) else []:
                if not isinstance(link, dict):
                    continue
                name, href = _link_fields(link, base_url)
                if name and href:
                    found.setdefault(href.lower(), {"name": name, "href": href})
            if len(found) >= _ENOUGH_LINKS or not _scroll_to_end(page):
                break
    except Exception:
        pass
    return list(found.values())


def _no_oferteo_links(state: MultiActionState, attempts: list[dict[str, object]]) -> RunnerResult:
    """Fail instead of saving the category links that a generic search would find."""
    url, title = _page_url(state.page), _page_title(state.page)
    try:
        sample = state.page.evaluate(_PAGE_SAMPLE_JS)
    except Exception:
        sample = None
    details = {"url": url, "title": title, "attempts": attempts, "sample": sample}
    _print_yaml(state, {"status": "oferteo_no_profile_links", **details})
    state.console_wrapper.print("⚠️  No /firma/ links found on Oferteo listing state.page", language="text")
    return RunnerResult(
        success=False,
        kind="dom",
        error="No company profile links found on Oferteo",
        data=details,
    )


def _company_limits(max_companies: Any) -> tuple[int, int]:
    """Return how many companies to save and how many profiles to visit at most."""
    target = int(max_companies) if isinstance(max_companies, int) else _DEFAULT_MAX_COMPANIES
    try:
        limit = int(max_companies)
    except Exception:
        limit = _DEFAULT_MAX_COMPANIES
    return max(1, min(limit, 200)), max(10, min(target, 25))


def _profile_rows(links: list[Any], base_url: str) -> list[dict[str, str]]:
    """Rows with profile addresses only, for portals that hide company websites."""
    rows: list[dict[str, str]] = []
    for link in links:
        try:
            name, href = _link_fields(link, base_url)
        except Exception:
            continue
        if href:
            rows.append({"name": name, "oferteo_url": href, "website": ""})
    return rows


def _redirect_target(url: str) -> str | None:
    """The address inside an Oferteo redirect link."""
    try:
        parsed = urlparse(url)
        if not _on_oferteo(parsed.netloc or ""):
            return None
        query = parse_qs(parsed.query or "")
        for key in ("url", "u", "target", "redirect"):
            target = unquote(str(query[key][0])) if query.get(key) else ""
            if target.startswith("http"):
                return target
    except Exception:
        pass
    return None


def _company_website(found: Any) -> str:
    """Normalize the address found on a profile; empty if it is not a company website."""
    if not found or not isinstance(found, str):
        return ""
    url = found.strip()
    lowered = url.lower()
    if lowered and not lowered.startswith("http") and "." in lowered and "/" not in lowered:
        url = f"https://{url}"  # a bare domain found in the page text
    url = _redirect_target(url) or url
    if any(domain in url.lower() for domain in _NOT_COMPANY_WEBSITES):
        return ""
    return url


def _return_to_catalog(page: Any, base_url: str) -> None:
    try:
        page.go_back(wait_until="domcontentloaded", timeout=9000)
        page.wait_for_timeout(200)
    except Exception:
        page.goto(base_url, wait_until="domcontentloaded", timeout=15000)
        page.wait_for_timeout(300)


def _print_companies(state: MultiActionState, companies: list[dict[str, str]]) -> None:
    out = state.console_wrapper
    out.print(f"\n✅ Extracted {len(companies)} companies with websites:", language="text")
    for company in companies[:10]:
        out.print(f"  • {company['name']}: {company.get('website', 'N/A')}", language="text")
    if len(companies) > 10:
        out.print(f"  ... and {len(companies) - 10} more", language="text")


class BrowserMultiExtractMixin:
    """Company website extraction legacy actions."""

    def _legacy_multi_extract_companies(
        self,
        state: MultiActionState,
        action_spec: dict[str, Any],
        action_index: int,
    ) -> ActionOutcome:
        """Visit the company profiles of a catalog page and collect their websites."""
        try:
            return self._extract_companies(state, action_spec.get("max_companies", _DEFAULT_MAX_COMPANIES))
        except Exception as e:
            return RunnerResult(success=False, kind="dom", error=f"Action {action_index}: Deep company extraction failed: {e}")

    def _extract_companies(self, state: MultiActionState, max_companies: Any) -> ActionOutcome:
        out = state.console_wrapper
        _debug("extract_company_websites_deep: starting deep extraction")
        self._settle_catalog_page(state)
        base_url, attempts = self._open_company_listing(state)
        _wait_for_profile_links(state.page)

        links: Any = _collect_company_links(state.page, base_url)
        if not links:
            if _on_oferteo(_page_url(state.page)):
                return _no_oferteo_links(state, attempts)
            _debug("extract_company_websites_deep: no company links found, trying fallback")
            links = state.page.evaluate(_ANY_LINKS_JS)
        if not isinstance(links, list) or not links:
            out.print("⚠️  No company links found on catalog state.page", language="text")
            return RunnerResult(success=False, kind="dom", error="No company links found")

        for _ in range(2):  # the legacy output shows this line twice
            out.print(f"🔍 Found {len(links)} company profiles to check", language="text")

        companies = self._visit_company_profiles(state, links, base_url, max_companies)
        _debug(f"extract_company_websites_deep: extracted {len(companies)} companies with websites")
        if not companies:
            out.print("⚠️  No company website data extracted", language="text")
            return RunnerResult(success=False, kind="dom", error="No company website data extracted")

        state.extracted_data.extend(companies)
        _print_companies(state, companies)
        return None

    def _settle_catalog_page(self, state: MultiActionState) -> None:
        # Oferteo renders results dynamically; wait more robustly than domcontentloaded.
        try:
            state.page.wait_for_load_state("networkidle", timeout=8000)
        except Exception:
            state.page.wait_for_load_state("domcontentloaded", timeout=10000)
        state.page.wait_for_timeout(1200)
        self._dismiss_popups(state.page, state.schema_loader)

    def _open_company_listing(self, state: MultiActionState) -> tuple[str, list[dict[str, object]]]:
        """Leave the Oferteo homepage or global catalog, which show categories only."""
        base_url = state.page.url
        start_url = _page_url(state.page)
        start_path = _url_path(start_url)
        on_homepage = _on_oferteo(start_url) and start_path in {"", "/"}
        attempts: list[dict[str, object]] = []
        if on_homepage:
            base_url = self._try_city_listings(state, attempts) or base_url

        _print_yaml(
            state,
            {
                "status": "oferteo_nav_attempts",
                "start_url": start_url,
                "start_path": start_path,
                "current_url": _page_url(state.page),
                "condition": on_homepage,
                "attempts": attempts,
            },
        )

        url = _page_url(state.page)
        if _on_oferteo(url) and "/katalog-firm" in _url_path(url):
            base_url = self._open_city_listing(state, settle_ms=1200) or base_url
        url = _page_url(state.page)
        if _on_oferteo(url) and not _url_path(url).strip("/"):
            base_url = self._open_city_listing(state, settle_ms=900) or base_url
        return base_url, attempts

    def _try_city_listings(self, state: MultiActionState, attempts: list[dict[str, object]]) -> str | None:
        """Open the first city listing that works and record every attempt."""
        for candidate in _CITY_LISTING_CANDIDATES:
            attempt: dict[str, object] = {"candidate": candidate}
            attempts.append(attempt)
            try:
                if self._try_city_listing(state, attempt):
                    return state.page.url
            except Exception as e:
                attempt["error"] = str(e)
        return None

    def _try_city_listing(self, state: MultiActionState, attempt: dict[str, object]) -> bool:
        page = state.page
        response = page.goto(attempt["candidate"], wait_until="domcontentloaded", timeout=15000)
        page.wait_for_timeout(900)
        self._dismiss_popups(page, state.schema_loader)
        try:
            status = int(response.status) if response is not None else None
        except Exception:
            status = None
        url = _page_url(page)
        profile_links = _count_profile_links(page)
        attempt["status"] = status
        attempt["final_url"] = url
        attempt["title"] = _page_title(page)
        attempt["firma_links"] = profile_links
        attempt["error"] = None
        return (status is None or status < 400) and urlparse(url).path.strip("/") != ""

    def _open_city_listing(self, state: MultiActionState, *, settle_ms: int) -> str | None:
        try:
            state.page.goto(_CITY_LISTING_URL, wait_until="domcontentloaded", timeout=15000)
            state.page.wait_for_timeout(settle_ms)
            self._dismiss_popups(state.page, state.schema_loader)
            return state.page.url
        except Exception:
            return None

    def _visit_company_profiles(
        self,
        state: MultiActionState,
        links: list[Any],
        base_url: str,
        max_companies: Any,
    ) -> list[dict[str, str]]:
        """Return companies with websites, or profile addresses if no website was found."""
        limit, max_profiles = _company_limits(max_companies)
        total = min(len(links), max_profiles)
        # Keep the run bounded, so that it can finish before the CLI timeout.
        deadline = time.time() + _PROFILE_VISIT_SECONDS
        companies: list[dict[str, str]] = []
        websites = 0
        for index, link in enumerate(links[: min(max_profiles, limit)], 1):
            if time.time() >= deadline:
                _debug("extract_company_websites_deep: time budget exceeded; stopping early")
                break
            try:
                company = self._read_company_profile(state, link, base_url, f"{index}/{total}")
                if company is None:
                    continue
                companies.append(company)
                if company["website"]:
                    websites += 1
                    if websites >= limit:
                        break
                _return_to_catalog(state.page, base_url)
            except Exception as e:
                _debug(f"Error processing company: {e}")
        if websites:
            return companies
        return _profile_rows(links[:limit], base_url) or companies

    def _read_company_profile(
        self,
        state: MultiActionState,
        link: Any,
        base_url: str,
        progress: str,
    ) -> dict[str, str] | None:
        name, href = _link_fields(link, base_url)
        if not name or not href:
            return None
        out = state.console_wrapper
        _debug(f"Processing {progress}: {name}")
        out.print(f"[{progress}] Checking: {name}", language="text")
        state.page.goto(href, wait_until="domcontentloaded", timeout=7000)
        state.page.wait_for_timeout(250)
        self._dismiss_popups(state.page, state.schema_loader)

        website = _company_website(state.page.evaluate(_EXTERNAL_SITE_JS))
        if website:
            out.print(f"   ✓ Found website: {website}", language="text")
        else:
            out.print("   ⚠ No external website found", language="text")
        return {"name": name, "oferteo_url": href, "website": website}
