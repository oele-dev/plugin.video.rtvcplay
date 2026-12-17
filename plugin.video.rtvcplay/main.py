"""Kodi entry point: stateless router over resources.lib.rtvc."""
import sys
import urllib.parse
from typing import Dict, List

import xbmc
import xbmcgui
import xbmcplugin

from resources.lib import rtvc

BASE = sys.argv[0]
HANDLE = int(sys.argv[1])
MIME_HLS = "application/vnd.apple.mpegurl"


def url_for(**params: object) -> str:
    return "{}?{}".format(BASE, urllib.parse.urlencode(params))


def add(item: xbmcgui.ListItem, url: str, is_folder: bool) -> None:
    xbmcplugin.addDirectoryItem(HANDLE, url, item, isFolder=is_folder)


def folder(label: str, url: str, art: Dict[str, str] = None, plot: str = "", media: str = "") -> None:
    item = xbmcgui.ListItem(label=label)
    if art:
        item.setArt(art)
    tag = item.getVideoInfoTag()
    tag.setTitle(label)
    if plot:
        tag.setPlot(plot)
    if media:
        tag.setMediaType(media)
    add(item, url, True)


def poster_art(poster: str) -> Dict[str, str]:
    return {"poster": poster, "thumb": poster, "icon": poster} if poster else {}


def show_categories() -> None:
    folder("En vivo", url_for(action="live"))
    for category in rtvc.categories():
        folder(category.title, url_for(action="category", id=category.id))
    finish("files")


def show_live() -> None:
    for channel in rtvc.live_channels():
        item = xbmcgui.ListItem(label=channel.title)
        if channel.logo:
            item.setArt({"icon": channel.logo, "thumb": channel.logo, "poster": channel.logo})
        tag = item.getVideoInfoTag()
        tag.setTitle(channel.title)
        tag.setMediaType("video")
        item.setProperty("IsPlayable", "true")
        add(item, url_for(action="play_live", slug=channel.slug), False)
    finish("videos")


def show_titles(category_id: int) -> None:
    for title in rtvc.titles(category_id):
        art = poster_art(title.poster)
        if not title.is_unitary:
            folder(title.title, url_for(action="series", id=title.id), art, title.plot, "tvshow")
            continue
        item = xbmcgui.ListItem(label=title.title)
        item.setArt(art)
        tag = item.getVideoInfoTag()
        tag.setTitle(title.title)
        tag.setPlot(title.plot)
        tag.setMediaType("movie")
        item.setProperty("IsPlayable", "true")
        add(item, url_for(action="play_production", id=title.id), False)
    finish("movies")


def show_series(production_id: int) -> None:
    seasons = rtvc.seasons(production_id)
    if len(seasons) == 1:
        list_episodes(seasons[0].episodes)
        return
    for position, season in enumerate(seasons, start=1):
        folder(
            season.title,
            url_for(action="season", id=production_id, season=position),
            media="season",
        )
    finish("tvshows")


def show_season(production_id: int, position: int) -> None:
    seasons = rtvc.seasons(production_id)
    if not 1 <= position <= len(seasons):
        raise rtvc.RtvcError("Season not found")
    list_episodes(seasons[position - 1].episodes)


def list_episodes(episodes: List[rtvc.Episode]) -> None:
    for episode in episodes:
        label = "{} - {}".format(episode.title, episode.plot) if episode.plot else episode.title
        item = xbmcgui.ListItem(label=label)
        item.setArt({"thumb": episode.thumb, "icon": episode.thumb} if episode.thumb else {})
        tag = item.getVideoInfoTag()
        tag.setTitle(label)
        tag.setPlot(episode.plot)
        tag.setMediaType("episode")
        if episode.season > 0:
            tag.setSeason(episode.season)
        if episode.number > 0:
            tag.setEpisode(episode.number)
        if episode.duration_s:
            tag.setDuration(episode.duration_s)
        item.setProperty("IsPlayable", "true")
        add(item, url_for(action="play_episode", id=episode.id), False)
    finish("episodes")


def play(url: str) -> None:
    item = xbmcgui.ListItem(path=url, offscreen=True)
    item.setMimeType(MIME_HLS)
    item.setContentLookup(False)
    item.setProperty("inputstream", "inputstream.adaptive")
    xbmcplugin.setResolvedUrl(HANDLE, True, item)


def finish(content: str, succeeded: bool = True) -> None:
    xbmcplugin.setContent(HANDLE, content)
    xbmcplugin.endOfDirectory(HANDLE, succeeded=succeeded)


def fail(message: str, playing: bool) -> None:
    xbmc.log("[RTVCPlay] {}".format(message), xbmc.LOGERROR)
    xbmcgui.Dialog().notification("RTVCPlay", message, xbmcgui.NOTIFICATION_ERROR)
    if playing:
        xbmcplugin.setResolvedUrl(HANDLE, False, xbmcgui.ListItem())
        return
    xbmcplugin.endOfDirectory(HANDLE, succeeded=False)


def route(params: Dict[str, str]) -> None:
    action = params.get("action", "")
    if action == "live":
        show_live()
    elif action == "category":
        show_titles(int(params["id"]))
    elif action == "series":
        show_series(int(params["id"]))
    elif action == "season":
        show_season(int(params["id"]), int(params["season"]))
    elif action == "play_production":
        play(rtvc.stream_url_for_production(int(params["id"])))
    elif action == "play_episode":
        play(rtvc.stream_url_for_episode(int(params["id"])))
    elif action == "play_live":
        play(rtvc.stream_url_for_live(params["slug"]))
    else:
        show_categories()


def main() -> None:
    params = dict(urllib.parse.parse_qsl(sys.argv[2][1:]))
    playing = params.get("action", "").startswith("play_")
    try:
        route(params)
    except rtvc.RtvcError as exc:
        fail(str(exc), playing)
    except (KeyError, ValueError):
        fail("Bad parameter", playing)
    except Exception as exc:  # never crash Kodi's invoker
        fail("Unexpected error: {}".format(exc), playing)


main()
