"""Pure-Python RTVCPlay API client. No Kodi imports, so it runs anywhere."""
import http.client
import json
import re
import urllib.error
import urllib.parse
import urllib.request
from html import unescape
from typing import Any, Dict, Iterator, List, NamedTuple, Optional

BASE_URL = "https://cms.rtvcplay.co"
SEED_CATEGORY = 4
TIMEOUT_S = 15
# Largest real response is ~210 KB; the cap protects the box's RAM.
MAX_BYTES = 5_000_000
ASSET_TOKEN = "[node:field_asset_id]"
LIVE_SLUG = re.compile(r"^/en-vivo/[a-z0-9-]+\Z")


class RtvcError(Exception):
    pass


class Category(NamedTuple):
    id: int
    title: str


class Title(NamedTuple):
    id: int
    title: str
    plot: str
    poster: str
    is_unitary: bool


class Episode(NamedTuple):
    id: int
    title: str
    plot: str
    number: int
    season: int
    thumb: str
    duration_s: int


class Season(NamedTuple):
    number: int
    title: str
    episodes: List[Episode]


class Channel(NamedTuple):
    slug: str
    title: str
    logo: str


def strip_html(text: Optional[str]) -> str:
    if not text:
        return ""
    return re.sub(r"\s+", " ", unescape(re.sub(r"<[^>]+>", " ", text))).strip()


def parse_duration(value: Any) -> int:
    # Best effort: "57m", "1h 20m", "1h". Anything else is ignored.
    if not isinstance(value, str):
        return 0
    match = re.fullmatch(r"\s*(?:(\d+)\s*h)?\s*(?:(\d+)\s*m)?\s*", value)
    if not match or not any(match.groups()):
        return 0
    return int(match.group(1) or 0) * 3600 + int(match.group(2) or 0) * 60


def _dig(data: Any, *path: str) -> Any:
    for key in path:
        if not isinstance(data, dict):
            return None
        data = data.get(key)
    return data


def _int_or_none(value: Any) -> Optional[int]:
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def _walk(node: Any) -> Iterator[Dict[str, Any]]:
    if isinstance(node, dict):
        yield node
        for value in node.values():
            yield from _walk(value)
    elif isinstance(node, list):
        for value in node:
            yield from _walk(value)


def _get(path: str) -> Any:
    query = urllib.parse.urlencode({"_format": "json"})
    separator = "&" if "?" in path else "?"
    request = urllib.request.Request(
        "{}{}{}{}".format(BASE_URL, path, separator, query),
        headers={"Accept": "application/json"},
    )
    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT_S) as response:
            raw = response.read(MAX_BYTES + 1)
            if len(raw) > MAX_BYTES:
                raise RtvcError("Response too large for " + path)
            data = json.loads(raw)
    except urllib.error.HTTPError as exc:
        raise RtvcError("HTTP {} for {}".format(exc.code, path)) from exc
    except (urllib.error.URLError, http.client.HTTPException, OSError, ValueError) as exc:
        raise RtvcError("Network error for {}: {}".format(path, exc)) from exc
    if isinstance(data, dict) and data.get("Error"):
        raise RtvcError(str(data.get("message") or "API error for " + path))
    return data


def categories() -> List[Category]:
    data = _get("/api/v1/taxonomy_term/categories/{}".format(SEED_CATEGORY))
    others = _dig(data, "another_categories")
    if not isinstance(others, dict):
        raise RtvcError("No categories")
    result = []
    for cid, info in others.items():
        category_id = _int_or_none(cid)
        if category_id is None or not isinstance(info, dict):
            continue
        result.append(Category(category_id, info.get("title") or ""))
    return result


def titles(category_id: int) -> List[Title]:
    data = _get("/api/v1/taxonomy_term/categories/{}".format(category_id))
    items = _dig(data, "contents")
    if not isinstance(items, list):
        raise RtvcError("No contents for category {}".format(category_id))
    result = []
    for item in items:
        if not isinstance(item, dict):
            continue
        title_id = _int_or_none(item.get("id"))
        if title_id is None:
            continue
        result.append(
            Title(
                id=title_id,
                title=item.get("title") or "",
                plot=strip_html(item.get("micro_synopsis")),
                poster=_dig(item, "image", "poster", "path") or "",
                is_unitary=bool(item.get("is_unitary")),
            )
        )
    return result


def _episode(raw: Dict[str, Any], season: int) -> Episode:
    return Episode(
        id=_int_or_none(raw.get("id")),
        title=raw.get("title") or "",
        plot=raw.get("subtitle") or "",
        number=_int_or_none(raw.get("chapter_number")) or 0,
        season=season,
        thumb=_dig(raw, "image", "cover", "path") or "",
        duration_s=parse_duration(raw.get("duration")),
    )


def seasons(production_id: int) -> List[Season]:
    data = _get("/api/v1/node/production/{}".format(production_id))
    widgets = _dig(data, "widgets")
    season_list = next(
        (w for w in widgets or [] if isinstance(w, dict) and w.get("type") == "seasonList"),
        None,
    )
    if season_list is None:
        raise RtvcError("No seasons")
    result = []
    for index, raw in enumerate(season_list.get("contents") or [], start=1):
        if not isinstance(raw, dict):
            continue
        number = _int_or_none(raw.get("season")) or index
        episodes = [
            _episode(ep, number)
            for ep in raw.get("contents") or []
            if isinstance(ep, dict)
            and ep.get("content_type") == "video"
            and _int_or_none(ep.get("id")) is not None
        ]
        if not episodes:
            continue
        result.append(Season(number, raw.get("title") or "Temporada {}".format(number), episodes))
    if not result:
        raise RtvcError("No episodes")
    return result


def _require_https(url: str) -> str:
    # https only blocks file:// and http:// from a tampered config; the host
    # stays unpinned so a provider change in app-mobile-config keeps working.
    if urllib.parse.urlparse(url).scheme != "https":
        raise RtvcError("Unsafe stream URL")
    return url


def _stream_url(asset_id: str) -> str:
    config = _get("/api/v1/app-mobile-config")
    template = _dig(config, "base_url_hls")
    if not isinstance(template, str) or ASSET_TOKEN not in template:
        raise RtvcError("No stream template")
    return _require_https(template.replace(ASSET_TOKEN, urllib.parse.quote(asset_id, safe="")))


def _asset_id(node: Any) -> str:
    asset_id = _dig(node, "video", "assetid")
    if asset_id in (None, ""):
        raise RtvcError("no video")
    return str(asset_id)


def stream_url_for_production(production_id: int) -> str:
    node = _get("/api/v1/node/production/{}".format(production_id))
    return _stream_url(_asset_id(node))


def stream_url_for_episode(episode_id: int) -> str:
    node = _get("/api/v1/node/video/{}".format(episode_id))
    return _stream_url(_asset_id(node))


def live_channels() -> List[Channel]:
    # Walk the whole menu: the channel position in the JSON is not stable.
    data = _get("/api/v1/ott_services/cross_blocks")
    channels: Dict[str, Channel] = {}
    for node in _walk(data):
        slug = node.get("url")
        if not isinstance(slug, str) or not LIVE_SLUG.match(slug) or slug in channels:
            continue
        channels[slug] = Channel(slug=slug, title=node.get("title") or "", logo=node.get("image") or "")
    if not channels:
        raise RtvcError("No live channels")
    return list(channels.values())


def stream_url_for_live(slug: str) -> str:
    if not LIVE_SLUG.match(slug):
        raise RtvcError("Bad channel")
    route = _get("/router/translate-path?path={}".format(urllib.parse.quote(slug, safe="/")))
    entity = _dig(route, "entity")
    entity_id = _int_or_none(_dig(entity, "id"))
    if _dig(entity, "bundle") != "streaming" or entity_id is None:
        raise RtvcError("Channel not found")
    term = _get("/api/v1/taxonomy_term/streaming/{}".format(entity_id))
    hls = _dig(term, "channel", "hls")
    if not isinstance(hls, str) or not hls:
        raise RtvcError("No live signal")
    return _require_https(hls)
