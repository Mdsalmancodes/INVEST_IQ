"""Reusable verified company logo resolver & safe persistent asset store.

Strict safety rules:
- Looks up verified logos strictly by exact canonical symbol (e.g. ``BAJFINANCE.NS``).
- Never assigns a logo from an ambiguous company-name match or unverified source.
- Never generates fake logos or substitutes another company's logo.
- Validates MIME types, magic bytes, and rejects unsafe SVG constructs
  (``<script>``, inline event handlers, ``<foreignObject>``, ``javascript:``).
- Stores newly resolved logos under ``data/symbols/`` (shared Docker volume) and
  records verification status in ``data/symbols/manifest.json``.
"""

from __future__ import annotations

import asyncio
import json
import os
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import httpx
from observability import get_logger

logger = get_logger(__name__)

_USER_AGENT = "INVEST-IQ-AssetResolver/1.0 (https://github.com/Mdsalmancodes/INVEST_IQ)"
_WIKIMEDIA_API_URL = "https://commons.wikimedia.org/w/api.php"
_WIKIDATA_API_URL = "https://www.wikidata.org/w/api.php"
_ENWIKIPEDIA_API_URL = "https://en.wikipedia.org/w/api.php"
_FREE_LICENSE_RE = re.compile(r"\b(public domain|pd|cc0|cc[\s-]by)\b", re.IGNORECASE)
_WIKI_LINK_TITLE_RE = re.compile(r'<a[^>]+title="([^"]+)"', re.IGNORECASE)
_DISALLOWED_LICENSE_RE = re.compile(r"\b(fair\s*use|non[\s-]?free|all rights reserved)\b", re.IGNORECASE)
_RETRYABLE_HTTP_STATUSES = frozenset({429, 500, 502, 503, 504})
_HTTP_MAX_ATTEMPTS = 3
_HTTP_RETRY_BASE_DELAY = 0.5
_MAX_RETRY_AFTER_SECONDS = 5.0


async def _http_get_with_retry(
    client: httpx.AsyncClient,
    url: str,
    params: dict[str, Any] | None = None,
    *,
    max_attempts: int = _HTTP_MAX_ATTEMPTS,
    base_delay: float = _HTTP_RETRY_BASE_DELAY,
) -> httpx.Response:
    """GET with bounded exponential-backoff retries for transient DNS, TLS, timeout, and HTTP errors."""
    for attempt in range(1, max_attempts + 1):
        try:
            resp = await client.get(url, params=params)
        except (httpx.TransportError, httpx.TimeoutException) as exc:
            logger.warning(
                "market_data.logo_http_retry",
                url=url,
                attempt=attempt,
                error=str(exc),
            )
            if attempt < max_attempts:
                await asyncio.sleep(base_delay * (2 ** (attempt - 1)))
                continue
            raise

        if resp.status_code in _RETRYABLE_HTTP_STATUSES and attempt < max_attempts:
            retry_after_raw = resp.headers.get("Retry-After", "").strip()
            delay = base_delay * (2 ** (attempt - 1))
            if retry_after_raw.isdigit():
                delay = min(float(retry_after_raw), _MAX_RETRY_AFTER_SECONDS)
            logger.warning(
                "market_data.logo_http_retry",
                url=url,
                attempt=attempt,
                status_code=resp.status_code,
                delay=delay,
            )
            await asyncio.sleep(delay)
            continue

        resp.raise_for_status()
        return resp

    raise RuntimeError(f"Exhausted HTTP retries for {url}")
_EXCHANGE_TO_WIKIDATA_QIDS: dict[str, frozenset[str]] = {
    "NSE": frozenset({"Q638740"}),  # National Stock Exchange of India
    "BSE": frozenset({"Q638398"}),  # Bombay Stock Exchange
}
_INDIAN_EXCHANGE_QIDS = frozenset({"Q638740", "Q638398"})
_INDIAN_ISIN_RE = re.compile(r"^INE[A-Z0-9]{9}$")
_ALLOWED_ASSET_FILENAME_RE = re.compile(r"^[A-Za-z0-9&._-]+\.(svg|png|jpg|jpeg)$", re.IGNORECASE)
_ALLOWED_REMOTE_LOGO_EXT_RE = re.compile(r"\.(svg|png|jpg|jpeg)$", re.IGNORECASE)
_UNSAFE_SVG_RE = re.compile(
    r"(<script\b|<foreignObject\b|\bon[a-z]+\s*=|javascript:)",
    re.IGNORECASE,
)
_GENERIC_COMPANY_SUFFIXES = frozenset(
    {"limited", "ltd", "india", "indian", "corporation", "corp", "inc", "company", "co", "the", "of", "and"}
)
_LOGO_KEYWORDS = ("logo", "wordmark", "emblem", "symbol")
_LOGO_DESCRIPTOR_WORDS = frozenset(
    {
        "logo",
        "wordmark",
        "emblem",
        "symbol",
        "primary",
        "secondary",
        "color",
        "colour",
        "rgb",
        "cmyk",
        "vector",
        "new",
        "official",
        "brand",
        "svg",
        "png",
        "jpg",
        "jpeg",
        "file",
    }
)
_ALLOWED_MIME_TO_EXT = {
    "image/svg+xml": ".svg",
    "image/png": ".png",
    "image/jpeg": ".jpg",
}


@dataclass(frozen=True, slots=True)
class LogoMetadata:
    logo_url: str | None
    logo_status: str  # "verified" | "needs_verification"
    logo_bg: str | None = None
    logo_padding: str | None = None
    source: str | None = None
    failure_reason: str | None = None


def get_symbols_asset_dir() -> Path:
    configured = os.environ.get("SYMBOLS_ASSET_DIR", "").strip()
    if configured:
        return Path(configured)
    docker_path = Path("/app/data/symbols")
    if docker_path.parent.exists():
        return docker_path
    return Path("data/symbols")


def _manifest_path() -> Path:
    return get_symbols_asset_dir() / "manifest.json"


def load_logo_manifest() -> dict[str, dict[str, Any]]:
    path = _manifest_path()
    if not path.is_file():
        return {}
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
        if isinstance(raw, dict):
            return {
                str(k).upper().strip(): v
                for k, v in raw.items()
                if isinstance(v, dict)
            }
    except Exception as exc:  # noqa: BLE001 — manifest read failure degrades to monogram
        logger.warning("market_data.logo_manifest_read_failed", path=str(path), error=str(exc))
    return {}


def _save_logo_manifest(manifest: dict[str, dict[str, Any]]) -> None:
    asset_dir = get_symbols_asset_dir()
    asset_dir.mkdir(parents=True, exist_ok=True)
    path = _manifest_path()
    tmp_path = path.with_suffix(".json.tmp")
    tmp_path.write_text(json.dumps(manifest, indent=2, sort_keys=False) + "\n", encoding="utf-8")
    tmp_path.replace(path)


def get_logo_metadata(symbol: str) -> LogoMetadata:
    canonical = symbol.upper().strip()
    manifest = load_logo_manifest()
    entry = manifest.get(canonical)
    if entry and entry.get("verified") is True and entry.get("logo_url"):
        return LogoMetadata(
            logo_url=str(entry["logo_url"]),
            logo_status="verified",
            logo_bg=str(entry["bg"]) if entry.get("bg") else None,
            logo_padding=str(entry["padding"]) if entry.get("padding") else None,
            source=str(entry["source"]) if entry.get("source") else None,
        )
    return LogoMetadata(logo_url=None, logo_status="needs_verification")


def get_symbol_asset_path(filename: str) -> Path | None:
    """Safely resolve a stored logo filename inside ``SYMBOLS_ASSET_DIR``."""
    clean = filename.strip()
    if not clean or "/" in clean or "\\" in clean or ".." in clean:
        return None
    if not _ALLOWED_ASSET_FILENAME_RE.match(clean):
        return None
    base_dir = get_symbols_asset_dir().resolve()
    candidate = (base_dir / clean).resolve()
    if candidate.parent != base_dir or not candidate.is_file():
        return None
    return candidate


def _significant_tokens(name: str) -> list[str]:
    tokens = re.findall(r"[a-z0-9]+", name.lower())
    meaningful = [t for t in tokens if len(t) >= 2 and t not in _GENERIC_COMPANY_SUFFIXES]
    return meaningful


def _is_unambiguous_match(company_name: str, candidate_title: str) -> bool:
    """Require exact word-boundary match of all significant company tokens,
    an explicit logo keyword, and no unexpected extra entity/subsidiary words.

    Prevents false positives such as ``File:ITC Hotels logo.svg`` matching
    ``ITC Limited`` or ``File:Bajaj Auto Logo.svg`` matching ``Bajaj Finance Limited``.
    """
    tokens = _significant_tokens(company_name)
    if not tokens:
        return False

    clean_title = candidate_title.lower().strip()
    if clean_title.startswith("file:"):
        clean_title = clean_title[5:]
    title_words = re.findall(r"[a-z0-9]+", clean_title)
    if not title_words:
        return False
    title_word_set = set(title_words)

    if not any(kw in title_word_set for kw in _LOGO_KEYWORDS):
        return False
    if not all(tok in title_word_set for tok in tokens):
        return False

    allowed_words = set(tokens) | _GENERIC_COMPANY_SUFFIXES | _LOGO_DESCRIPTOR_WORDS
    for word in title_words:
        if word in allowed_words:
            continue
        if word.isdigit() and len(word) == 4:
            continue
        # Reject extra words (e.g. "hotels", "infotech", "auto", "finserv", "housing")
        return False
    return True


def _validate_asset_bytes(content: bytes, mime: str) -> bool:
    if not content or len(content) > 2_000_000:
        return False
    if mime == "image/svg+xml":
        try:
            text = content.decode("utf-8")
        except UnicodeDecodeError:
            return False
        lower = text.lower()
        if "<svg" not in lower or "</svg>" not in lower:
            return False
        if _UNSAFE_SVG_RE.search(text):
            return False
        return True
    if mime == "image/png":
        return content.startswith(b"\x89PNG\r\n\x1a\n")
    if mime == "image/jpeg":
        return content.startswith(b"\xff\xd8\xff")
    return False


def _extract_wikidata_exchange_tickers(entity: dict[str, Any]) -> list[tuple[str, str | None]]:
    """Return ``(exchange_qid, upper_ticker_or_none)`` pairs from Wikidata P414/P249 claims."""
    results: list[tuple[str, str | None]] = []
    claims = entity.get("claims") or {}
    for stmt in claims.get("P414") or []:
        if not isinstance(stmt, dict):
            continue
        exchange_val = ((stmt.get("mainsnak") or {}).get("datavalue") or {}).get("value") or {}
        exchange_qid = str(exchange_val.get("id") or "").strip().upper()
        if not exchange_qid:
            continue
        qualifiers = (stmt.get("qualifiers") or {}).get("P249") or []
        tickers = [
            str(((q.get("datavalue") or {}).get("value")) or "").strip().upper()
            for q in qualifiers
            if isinstance(q, dict)
        ]
        tickers = [t for t in tickers if t]
        if tickers:
            for ticker in tickers:
                results.append((exchange_qid, ticker))
        else:
            results.append((exchange_qid, None))
    return results


def _has_indian_equity_isin(entity: dict[str, Any]) -> bool:
    """Return True if Wikidata entity carries a valid Indian equity ISIN (P946 ``INE...``)."""
    claims = entity.get("claims") or {}
    for stmt in claims.get("P946") or []:
        if not isinstance(stmt, dict):
            continue
        val = str(((stmt.get("mainsnak") or {}).get("datavalue") or {}).get("value") or "").strip().upper()
        if _INDIAN_ISIN_RE.match(val):
            return True
    return False


def _matches_wikidata_entity(
    symbol: str,
    exchange: str,
    company_name: str,
    entity: dict[str, Any],
) -> bool:
    """Strictly verify a Wikidata entity belongs to the exact parent company."""
    canonical = symbol.upper().strip()
    base_symbol = canonical.replace(".NS", "").replace(".BO", "").strip()
    exch_upper = exchange.upper().strip()
    expected_qids = _EXCHANGE_TO_WIKIDATA_QIDS.get(exch_upper, frozenset())
    exchange_tickers = _extract_wikidata_exchange_tickers(entity)

    if expected_qids:
        expected_entries = [(qid, tk) for qid, tk in exchange_tickers if qid in expected_qids]
        # Rule A (strongest): exact exchange + exact ticker match (e.g. NSE:SUNPHARMA)
        if any(tk == base_symbol for _, tk in expected_entries):
            return True
        # Fail closed if the entity carries a DIFFERENT ticker on the target exchange
        if any(tk is not None and tk != base_symbol for _, tk in expected_entries):
            return False

    # Rule B: entity is listed on the relevant exchange (or Indian exchange / valid INE ISIN
    # for NSE/BSE when Wikidata leaves P414 empty, e.g. NTPC.NS & ASIANPAINT.NS) AND its
    # English label matches all significant company-name tokens with no extras.
    allowed_exchange_qids = (
        _INDIAN_EXCHANGE_QIDS if exch_upper in {"NSE", "BSE"} else expected_qids
    )
    has_exchange_listing = any(qid in allowed_exchange_qids for qid, _ in exchange_tickers)
    has_indian_isin = exch_upper in {"NSE", "BSE"} and _has_indian_equity_isin(entity)
    if allowed_exchange_qids and not (has_exchange_listing or has_indian_isin):
        return False

    label = str(((entity.get("labels") or {}).get("en") or {}).get("value") or "").strip()
    target_tokens = _significant_tokens(company_name)
    label_tokens = _significant_tokens(label)
    return bool(target_tokens) and label_tokens == target_tokens


def _extract_wikidata_logo_filenames(entity: dict[str, Any]) -> list[str]:
    """Return allowed ``commonsMedia`` logo filenames from Wikidata P154 claims."""
    claims = entity.get("claims") or {}
    filenames: list[str] = []
    for stmt in claims.get("P154") or []:
        if not isinstance(stmt, dict):
            continue
        val = str(((stmt.get("mainsnak") or {}).get("datavalue") or {}).get("value") or "").strip()
        if val and _ALLOWED_REMOTE_LOGO_EXT_RE.search(val):
            filenames.append(val)
    # Prefer SVG vector logos first
    filenames.sort(key=lambda name: (0 if name.lower().endswith(".svg") else 1, len(name)))
    return filenames


async def _resolve_wikidata_entity(
    client: httpx.AsyncClient,
    symbol: str,
    company_name: str,
    exchange: str,
) -> dict[str, Any] | None:
    """Return the first Wikidata entity strictly verified to match the parent company."""
    candidates = [company_name.strip()]
    stripped_tokens = _significant_tokens(company_name)
    if stripped_tokens:
        stripped = " ".join(stripped_tokens)
        if stripped.lower() != company_name.strip().lower():
            candidates.append(stripped)

    seen_qids: list[str] = []
    for query_text in candidates:
        if not query_text:
            continue
        search_resp = await _http_get_with_retry(
            client,
            _WIKIDATA_API_URL,
            params={
                "action": "wbsearchentities",
                "search": query_text,
                "language": "en",
                "limit": "5",
                "format": "json",
            },
        )
        batch_qids: list[str] = []
        for item in search_resp.json().get("search", []):
            qid = str((item or {}).get("id") or "").strip()
            if qid and qid not in seen_qids:
                seen_qids.append(qid)
                batch_qids.append(qid)
        if not batch_qids:
            continue
        ent_resp = await _http_get_with_retry(
            client,
            _WIKIDATA_API_URL,
            params={
                "action": "wbgetentities",
                "ids": "|".join(batch_qids[:5]),
                "props": "labels|claims|sitelinks",
                "languages": "en",
                "format": "json",
            },
        )
        entities = ent_resp.json().get("entities") or {}
        for qid in batch_qids[:5]:
            entity = entities.get(qid)
            if not isinstance(entity, dict):
                continue
            if _matches_wikidata_entity(symbol, exchange, company_name, entity):
                return entity
    return None


def _is_license_permitted(extmeta: dict[str, Any]) -> tuple[bool, str]:
    """Verify Wikimedia/Wikipedia file metadata explicitly indicates a free/PD license."""
    non_free = str((extmeta.get("NonFree") or {}).get("value") or "").strip().lower()
    if non_free == "true":
        return False, "non-free"
    license_name = str((extmeta.get("LicenseShortName") or {}).get("value") or "").strip()
    usage_terms = str((extmeta.get("UsageTerms") or {}).get("value") or "").strip()
    combined = f"{license_name} {usage_terms}".strip()
    if combined and _DISALLOWED_LICENSE_RE.search(combined):
        return False, license_name or "non-free"
    if not license_name:
        return False, ""
    if not _FREE_LICENSE_RE.search(license_name):
        return False, license_name
    return True, license_name


def _is_safe_enwiki_logo_title(company_name: str, entity_label: str, candidate_title: str) -> bool:
    """Allow parent company/group logo titles while strictly rejecting subsidiaries."""
    base_tokens = set(_significant_tokens(entity_label)) or set(_significant_tokens(company_name))
    if not base_tokens:
        return False
    company_tokens = set(_significant_tokens(company_name))
    allowed_words = base_tokens | company_tokens | _GENERIC_COMPANY_SUFFIXES | _LOGO_DESCRIPTOR_WORDS | {"group"}

    clean_title = candidate_title.lower().strip()
    if clean_title.startswith("file:"):
        clean_title = clean_title[5:]
    title_words = re.findall(r"[a-z0-9]+", clean_title)
    if not title_words:
        return False
    if not any(kw in title_words for kw in _LOGO_KEYWORDS):
        return False
    core_tokens = _significant_tokens(entity_label) or _significant_tokens(company_name)
    required = set(core_tokens[:2]) if len(core_tokens) >= 2 else set(core_tokens)
    if not required.issubset(set(title_words)):
        return False
    for word in title_words:
        if word in allowed_words:
            continue
        if word.isdigit() and len(word) == 4:
            continue
        return False
    return True


async def _enwiki_description_targets_article(
    client: httpx.AsyncClient,
    extmeta: dict[str, Any],
    target_article_title: str,
    *,
    company_name: str = "",
    chosen_title: str = "",
) -> bool:
    """Verify a Wikipedia file's ImageDescription links to (or redirects to) ``target_article_title``.

    When ``ImageDescription`` is plain text without an HTML anchor (common on PD-textlogo
    uploads such as ``"Logo of Asian Paints"``), accept only when the file title passes the
    strict exact-match guard (no extra/subsidiary words) and the description contains all
    significant tokens of the verified article title.
    """
    desc_html = str((extmeta.get("ImageDescription") or {}).get("value") or "").strip()
    linked_titles = [
        t.strip()
        for t in _WIKI_LINK_TITLE_RE.findall(desc_html)
        if t.strip() and not t.strip().lower().startswith(("file:", "category:", "wikipedia:", "template:"))
    ]
    if not linked_titles:
        if not company_name or not chosen_title:
            return False
        if not _is_unambiguous_match(company_name, chosen_title):
            return False
        plain_text = re.sub(r"<[^>]+>", " ", desc_html).lower()
        plain_words = set(re.findall(r"[a-z0-9]+", plain_text))
        target_tokens = _significant_tokens(target_article_title)
        return bool(target_tokens) and all(tok in plain_words for tok in target_tokens)
    target_norm = target_article_title.strip().lower().replace("_", " ")
    for linked in linked_titles[:3]:
        if linked.lower().replace("_", " ") == target_norm:
            return True
    rd_resp = await _http_get_with_retry(
        client,
        _ENWIKIPEDIA_API_URL,
        params={
            "action": "query",
            "redirects": "1",
            "titles": "|".join(linked_titles[:3]),
            "format": "json",
        },
    )
    pages = (rd_resp.json().get("query") or {}).get("pages") or {}
    for page in pages.values():
        resolved_title = str((page or {}).get("title") or "").strip().lower().replace("_", " ")
        if resolved_title == target_norm:
            return True
    return False


async def _fetch_and_store_media_file(
    client: httpx.AsyncClient,
    canonical: str,
    clean_name: str,
    exchange: str,
    currency: str,
    chosen_title: str,
    source_label: str,
    media_api_url: str = _WIKIMEDIA_API_URL,
    verify_enwiki_owner: str | None = None,
) -> LogoMetadata | None:
    """Validate license, ownership, format, and safety for a Wikimedia/Wikipedia file and persist atomically."""
    info_resp = await _http_get_with_retry(
        client,
        media_api_url,
        params={
            "action": "query",
            "titles": chosen_title,
            "prop": "imageinfo",
            "iiprop": "url|mime|extmetadata",
            "format": "json",
        },
    )
    pages = info_resp.json().get("query", {}).get("pages", {})
    page = next(iter(pages.values()), {})
    imageinfo = (page.get("imageinfo") or [{}])[0]
    mime = str(imageinfo.get("mime") or "").lower().strip()
    download_url = str(imageinfo.get("url") or "").strip()
    extmeta = imageinfo.get("extmetadata") or {}

    if mime not in _ALLOWED_MIME_TO_EXT or not download_url.startswith("https://"):
        return None

    permitted, license_name = _is_license_permitted(extmeta)
    if not permitted:
        logger.info(
            "market_data.logo_skipped_license",
            symbol=canonical,
            title=chosen_title,
            license=license_name,
        )
        return None

    if verify_enwiki_owner:
        owned = await _enwiki_description_targets_article(
            client,
            extmeta,
            verify_enwiki_owner,
            company_name=clean_name,
            chosen_title=chosen_title,
        )
        if not owned:
            logger.info(
                "market_data.logo_skipped_ownership",
                symbol=canonical,
                title=chosen_title,
                expected_article=verify_enwiki_owner,
            )
            return None

    asset_resp = await _http_get_with_retry(client, download_url)
    content = asset_resp.content
    if not _validate_asset_bytes(content, mime):
        logger.warning(
            "market_data.logo_validation_failed",
            symbol=canonical,
            title=chosen_title,
            mime=mime,
        )
        return None

    safe_base = re.sub(r"[^A-Z0-9_-]", "_", canonical.replace(".NS", "").replace(".BO", ""))
    ext = _ALLOWED_MIME_TO_EXT[mime]
    filename = f"{safe_base.lower()}-logo{ext}"
    asset_dir = get_symbols_asset_dir()
    asset_dir.mkdir(parents=True, exist_ok=True)
    target_path = asset_dir / filename
    tmp_path = asset_dir / f"{filename}.tmp"
    tmp_path.write_bytes(content)
    tmp_path.replace(target_path)

    logo_url = f"/api/v1/instruments/symbols/{filename}"
    manifest = load_logo_manifest()
    manifest[canonical] = {
        "symbol": canonical,
        "company_name": clean_name,
        "exchange": exchange.upper().strip(),
        "currency": currency.upper().strip(),
        "logo_url": logo_url,
        "bg": "bg-white",
        "padding": "p-1",
        "label": f"{clean_name} Official Logo",
        "source": source_label,
        "license": license_name,
        "verified": True,
    }
    _save_logo_manifest(manifest)
    return LogoMetadata(
        logo_url=logo_url,
        logo_status="verified",
        logo_bg="bg-white",
        logo_padding="p-1",
        source=source_label,
    )


async def resolve_enwiki_free_logo(
    client: httpx.AsyncClient,
    canonical: str,
    clean_name: str,
    exchange: str,
    currency: str,
    entity: dict[str, Any],
) -> LogoMetadata | None:
    """Stage 4: Check English Wikipedia for a PD/CC logo strictly linked to the verified parent article."""
    enwiki_title = str(((entity.get("sitelinks") or {}).get("enwiki") or {}).get("title") or "").strip()
    if not enwiki_title:
        return None
    entity_label = str(((entity.get("labels") or {}).get("en") or {}).get("value") or enwiki_title).strip()

    candidate_titles: list[str] = []
    art_resp = await _http_get_with_retry(
        client,
        _ENWIKIPEDIA_API_URL,
        params={
            "action": "query",
            "titles": enwiki_title,
            "prop": "images",
            "imlimit": "30",
            "format": "json",
        },
    )
    art_page = next(iter(((art_resp.json().get("query") or {}).get("pages") or {}).values()), {})
    for img in art_page.get("images") or []:
        t = str((img or {}).get("title") or "").strip()
        if t and _ALLOWED_REMOTE_LOGO_EXT_RE.search(t) and _is_safe_enwiki_logo_title(clean_name, entity_label, t):
            candidate_titles.append(t)

    core_tokens = _significant_tokens(entity_label) or _significant_tokens(clean_name)
    search_phrases = [f"{enwiki_title} logo"]
    if len(core_tokens) >= 2:
        short_phrase = " ".join(core_tokens[:2]) + " logo"
        if short_phrase.lower() != search_phrases[0].lower():
            search_phrases.append(short_phrase)

    for phrase in search_phrases:
        sr_resp = await _http_get_with_retry(
            client,
            _ENWIKIPEDIA_API_URL,
            params={
                "action": "query",
                "list": "search",
                "srnamespace": "6",
                "srlimit": "8",
                "srsearch": phrase,
                "format": "json",
            },
        )
        for item in (sr_resp.json().get("query") or {}).get("search") or []:
            t = str((item or {}).get("title") or "").strip()
            if (
                t
                and t not in candidate_titles
                and _ALLOWED_REMOTE_LOGO_EXT_RE.search(t)
                and _is_safe_enwiki_logo_title(clean_name, entity_label, t)
            ):
                candidate_titles.append(t)

    candidate_titles.sort(key=lambda t: (0 if t.lower().endswith(".svg") else 1, len(t)))
    for chosen_title in candidate_titles:
        stored = await _fetch_and_store_media_file(
            client,
            canonical=canonical,
            clean_name=clean_name,
            exchange=exchange,
            currency=currency,
            chosen_title=chosen_title,
            source_label=f"English Wikipedia {chosen_title} (verified via {enwiki_title})",
            media_api_url=_ENWIKIPEDIA_API_URL,
            verify_enwiki_owner=enwiki_title,
        )
        if stored is not None:
            return stored
    return None


async def resolve_and_store_logo(
    symbol: str,
    company_name: str,
    exchange: str = "NSE",
    currency: str = "INR",
) -> LogoMetadata:
    """Resolve and cache a genuine logo for a canonical symbol.

    Resolution order (strict, fails closed to ``needs_verification``):
    1. Existing verified entry in ``data/symbols/manifest.json``.
    2. Wikimedia Commons exact-name search with strict anti-subsidiary token matching.
    3. Wikidata ``P154`` (logo image on Commons) verified strictly against exchange/ticker
       ``P414``/``P249`` or exact normalized company label on the target exchange.
    4. English Wikipedia free/PD logo strictly matching and linking/redirecting to the
       verified Wikidata entity's ``enwiki`` article (rejects ``NonFree`` / Fair use).
    """
    canonical = symbol.upper().strip()
    existing = get_logo_metadata(canonical)
    if existing.logo_status == "verified":
        return existing

    clean_name = company_name.strip()
    base_sym = canonical.replace(".NS", "").replace(".BO", "")
    is_placeholder = clean_name.upper() in {
        canonical,
        base_sym,
        f"{canonical} STOCK",
        f"{base_sym} STOCK",
        f"{canonical} EQUITY",
        f"{base_sym} EQUITY",
    }
    if not clean_name or is_placeholder or len(_significant_tokens(clean_name)) == 0:
        return LogoMetadata(
            logo_url=None,
            logo_status="needs_verification",
            failure_reason="invalid_identity",
        )

    headers = {"User-Agent": _USER_AGENT}
    search_query = f'"{clean_name}" logo filetype:bitmap|drawing'

    try:
        async with httpx.AsyncClient(timeout=15.0, headers=headers, follow_redirects=True) as client:
            # Stage 2: Wikimedia Commons strict exact-name logo search
            search_resp = await _http_get_with_retry(
                client,
                _WIKIMEDIA_API_URL,
                params={
                    "action": "query",
                    "list": "search",
                    "srnamespace": "6",
                    "srlimit": "8",
                    "srsearch": search_query,
                    "format": "json",
                },
            )
            search_items = search_resp.json().get("query", {}).get("search", [])

            matched_titles = [
                str(item["title"])
                for item in search_items
                if isinstance(item, dict)
                and item.get("title")
                and _is_unambiguous_match(clean_name, str(item["title"]))
            ]
            # Prefer SVG corporate logo files first; fail closed if none match unambiguously
            matched_titles.sort(key=lambda t: (0 if t.lower().endswith(".svg") else 1, len(t)))
            for chosen_title in matched_titles:
                stored = await _fetch_and_store_media_file(
                    client,
                    canonical=canonical,
                    clean_name=clean_name,
                    exchange=exchange,
                    currency=currency,
                    chosen_title=chosen_title,
                    source_label=f"Wikimedia Commons {chosen_title}",
                )
                if stored is not None:
                    return stored

            # Stage 3: Wikidata P154 verified strictly by exchange ticker (P414/P249)
            entity = await _resolve_wikidata_entity(
                client,
                symbol=canonical,
                company_name=clean_name,
                exchange=exchange,
            )
            if entity is not None:
                for filename in _extract_wikidata_logo_filenames(entity):
                    chosen_title = f"File:{filename}"
                    stored = await _fetch_and_store_media_file(
                        client,
                        canonical=canonical,
                        clean_name=clean_name,
                        exchange=exchange,
                        currency=currency,
                        chosen_title=chosen_title,
                        source_label=f"Wikidata P154 / Wikimedia Commons {chosen_title}",
                    )
                    if stored is not None:
                        return stored

                # Stage 4: English Wikipedia free/PD logo verified to target the exact parent article
                stored = await resolve_enwiki_free_logo(
                    client,
                    canonical=canonical,
                    clean_name=clean_name,
                    exchange=exchange,
                    currency=currency,
                    entity=entity,
                )
                if stored is not None:
                    return stored

            logger.info(
                "market_data.logo_needs_verification",
                symbol=canonical,
                company_name=clean_name,
                reason="no_unambiguous_match",
            )
            return LogoMetadata(
                logo_url=None,
                logo_status="needs_verification",
                failure_reason="no_unambiguous_match",
            )
    except Exception as exc:  # noqa: BLE001 — logo lookup must never block onboarding
        is_temp = isinstance(exc, (httpx.TransportError, httpx.TimeoutException)) or (
            isinstance(exc, httpx.HTTPStatusError)
            and exc.response.status_code in _RETRYABLE_HTTP_STATUSES
        )
        logger.warning(
            "market_data.logo_resolution_failed",
            symbol=canonical,
            company_name=clean_name,
            temporary=is_temp,
            error=str(exc),
        )
        return LogoMetadata(
            logo_url=None,
            logo_status="needs_verification",
            failure_reason="temporary_failure" if is_temp else "no_unambiguous_match",
        )
