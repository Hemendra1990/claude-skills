#!/usr/bin/env python3
"""Read public YouTube data. Only reads; nothing here can post or change anything.

No key needed:  feeds, transcripts (and thumbnails).
Key needed:     check-key, search, channels, comments (YouTube Data API v3).
The key comes from YOUTUBE_API_KEY or cartoon/.env and is never printed.
Official docs: https://developers.google.com/youtube/v3/docs
"""
import argparse
import datetime as dt
import os
import re
import sys
import time
import xml.etree.ElementTree as ET
from pathlib import Path

import requests

from outliers import load, lists_for, save, script_of, write_search

API = "https://www.googleapis.com/youtube/v3/"
ENV_FILE = Path("/Volumes/Learning/KevitChannel2DAnimation/cartoon/.env")
MY_CHANNEL = "UC9nNGrq-u77JbPIpaTxZM_A"
CODES = {"odia": "or", "hindi": "hi", "bengali": "bn", "english": "en"}
DATA_API = "YouTube Data API v3"
NS = {"a": "http://www.w3.org/2005/Atom", "yt": "http://www.youtube.com/xml/schemas/2015",
      "m": "http://search.yahoo.com/mrss/"}


class ApiError(Exception):
    def __init__(self, reason, message):
        super().__init__(f"{reason}: {message}")
        self.reason = reason


def api_key():
    key = os.environ.get("YOUTUBE_API_KEY", "").strip()
    if not key and ENV_FILE.exists():
        for line in ENV_FILE.read_text(encoding="utf-8-sig", errors="ignore").splitlines():
            m = re.match(r"\s*(?:export\s+)?YOUTUBE_API_KEY\s*=\s*(.*)", line)
            if m:
                key = m.group(1).strip().strip("\"'")
    return key


def api(resource, **params):
    key = api_key()
    if not key:
        raise ApiError("noKey", "No YouTube key yet. See 'The free key' in SKILL.md.")
    try:  # key goes in a header so it can never show up in a web address or error text
        r = requests.get(API + resource, params=params, headers={"X-goog-api-key": key}, timeout=30)
    except requests.RequestException as e:
        raise ApiError("network", type(e).__name__) from None
    if r.status_code != 200:
        try:
            error = r.json()["error"]
            reason = (error.get("errors") or [{}])[0].get("reason", str(r.status_code))
            message = error.get("message", "")
        except (ValueError, KeyError):
            reason, message = str(r.status_code), "unreadable reply"
        raise ApiError(reason, message.replace(key, "<key>")[:300])
    return r.json()


def chunks(items, size=50):
    return [items[i:i + size] for i in range(0, len(items), size)]


def video_id(text):
    m = re.search(r"(?:v=|shorts/|youtu\.be/|live/)([\w-]{11})", text)
    vid = m.group(1) if m else text.strip()
    if not re.fullmatch(r"[\w-]{11}", vid):
        sys.exit(f"Not a video link or id: {text}")
    return vid


def channel_id(text):
    m = re.search(r"UC[\w-]{22}", text)
    if m:
        return m.group(0)
    m = re.search(r"@[^/?\s]+", text)
    if not m:
        sys.exit(f"Not a channel id, link or @name: {text}")
    items = api("channels", part="id", forHandle=m.group(0)).get("items")
    if not items:
        sys.exit(f"No channel found for {m.group(0)}")
    return items[0]["id"]


def seconds(duration):
    m = re.fullmatch(r"P(?:(\d+)D)?(?:T(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?)?", duration or "")
    if not m:
        return None
    d, h, mi, s = (int(x or 0) for x in m.groups())
    return d * 86400 + h * 3600 + mi * 60 + s


def video_row(item):
    s, stats = item.get("snippet", {}), item.get("statistics", {})
    thumbs = s.get("thumbnails", {})
    best = next((thumbs[k]["url"] for k in ("maxres", "standard", "high", "medium", "default") if k in thumbs), None)

    def number(name):
        return int(stats[name]) if name in stats else None

    return {"id": item["id"], "from": "api", "fetched": dt.date.today().isoformat(),
            "title": s.get("title", ""), "channel_id": s.get("channelId"), "channel": s.get("channelTitle", ""),
            "published": s.get("publishedAt"), "seconds": seconds(item.get("contentDetails", {}).get("duration")),
            "views": number("viewCount"), "likes": number("likeCount"), "comments": number("commentCount"),
            "tags": s.get("tags"), "description": s.get("description", ""),
            "audio_lang": s.get("defaultAudioLanguage") or s.get("defaultLanguage"),
            "thumbnail": best, "live": s.get("liveBroadcastContent", "none") != "none"}


def video_details(ids):
    rows = []
    for batch in chunks(ids):
        res = api("videos", part="snippet,contentDetails,statistics", id=",".join(batch))
        rows += [video_row(item) for item in res.get("items", [])]
    by_id = {r["id"]: r for r in rows}
    return [by_id[i] for i in ids if i in by_id]


def round_robin(lists):
    """One from each list in turn, so no single search phrase fills the 40."""
    out = []
    for rank in range(max(map(len, lists), default=0)):
        out += [items[rank] for items in lists if rank < len(items)]
    return list(dict.fromkeys(out))


def read_phrases(text):
    group, out = "odia", []
    for line in (raw.strip() for raw in text.splitlines()):
        if line.startswith("[") and line.endswith("]"):
            group = line[1:-1].strip().lower()
        elif line and not line.startswith("#"):
            out.append((group, line))
    return out


def cmd_search(a):
    folder, raw = Path(a.out), Path(a.out) / "raw"
    cache = load(raw / "search.json", {})
    since = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=30)).strftime("%Y-%m-%dT00:00:00Z")
    todo = [(f"{g}|{w}|{q}", g, w, q) for g, q in read_phrases(Path(a.phrases).read_text(encoding="utf-8"))
            for w in ("30d", "all")]
    todo = [t for t in todo if t[0] not in cache]
    if len(todo) > a.max_calls:
        print(f"{len(todo)} searches wanted, doing {a.max_calls}. The daily limit is 100.")
    calls = 0
    for key, group, window, phrase in todo[:a.max_calls]:
        params = {"part": "snippet", "q": phrase, "type": "video", "order": "viewCount",
                  "maxResults": 25, "regionCode": "IN"}
        if group in CODES:
            params["relevanceLanguage"] = CODES[group]
        if window == "30d":
            params["publishedAfter"] = since
        try:
            res = api("search", **params)
        except ApiError as e:
            if not cache:
                raise  # nothing at all came back: an error, not an empty niche
            print(f"Search stopped early, so the results are INCOMPLETE: {e}")
            break
        calls += 1
        cache[key] = [i["id"]["videoId"] for i in res.get("items", []) if i.get("id", {}).get("videoId")]
        save(raw / "search.json", DATA_API, cache)  # saved each time, so a re-run does not pay twice
    ids = round_robin(list(cache.values()))
    old = load(raw / "videos.json", [])
    have = {v["id"] for v in old}
    save(raw / "videos.json", DATA_API, old + video_details([i for i in ids if i not in have]))
    lists = lists_for(folder, a.lang, a.format)
    write_search(folder, lists, a.lang)
    print(f"Search calls used now: {calls}. Videos found: {len(ids)}. "
          f"In the {a.lang} list: {len(lists[a.lang])}. See {folder / 'search.txt'}")


def channel_record(item):
    stats = item.get("statistics", {})
    subs = None if stats.get("hiddenSubscriberCount") or "subscriberCount" not in stats else int(stats["subscriberCount"])
    return {"title": item.get("snippet", {}).get("title", ""), "subs": subs,
            "uploads": item.get("contentDetails", {}).get("relatedPlaylists", {}).get("uploads"), "recent": []}


def cmd_channels(a):
    folder, raw = Path(a.out), Path(a.out) / "raw"
    done = load(raw / "channels.json", {})
    wanted = {v["channel_id"] for group in lists_for(folder, a.lang, a.format).values()
              for v in group if v.get("from") == "api"}
    todo = sorted(c for c in wanted if c and c not in done)
    for batch in chunks(todo):
        res = api("channels", part="snippet,statistics,contentDetails", id=",".join(batch), maxResults=50)
        for item in res.get("items", []):
            record = channel_record(item)
            try:
                if not record["uploads"]:
                    raise ApiError("playlistNotFound", "no uploads list")
                page = api("playlistItems", part="contentDetails", playlistId=record["uploads"], maxResults=20)
                ids = [i["contentDetails"]["videoId"] for i in page.get("items", [])]
                record["recent"] = video_details(ids)
            except ApiError as e:
                if e.reason != "playlistNotFound":
                    raise
            done[item["id"]] = record
            save(raw / "channels.json", DATA_API, done)
    print(f"Channel numbers ready for {len(wanted & set(done))} of {len(wanted)} channels. Now run outliers.py.")


def parse_feed(xml_text):
    root = ET.fromstring(xml_text)
    name = root.findtext("a:title", "", NS)
    rows = []
    for e in root.findall("a:entry", NS):
        stats = e.find("m:group/m:community/m:statistics", NS)
        thumb = e.find("m:group/m:thumbnail", NS)
        link = e.find("a:link", NS)
        rows.append({
            "id": e.findtext("yt:videoId", None, NS), "from": "feed", "fetched": dt.date.today().isoformat(),
            "title": e.findtext("a:title", "", NS), "channel_id": e.findtext("yt:channelId", None, NS),
            "channel": name, "published": e.findtext("a:published", None, NS), "seconds": None,
            "views": int(stats.get("views")) if stats is not None else None, "likes": None, "comments": None,
            "tags": None, "description": e.findtext("m:group/m:description", "", NS), "audio_lang": None,
            "thumbnail": thumb.get("url") if thumb is not None else None, "live": False,
            "short": link is not None and "/shorts/" in link.get("href", "")})
    return name, rows


def cmd_feeds(a):
    raw = Path(a.out) / "raw"
    source = "YouTube public channel feed (RSS), last 15 videos"
    feeds = {}
    if not a.channels and not a.own:
        sys.exit("Give at least one channel, or use --own for your own channel.")
    for text in (a.channels or [MY_CHANNEL]):
        cid = channel_id(text)
        r = requests.get(f"https://www.youtube.com/feeds/videos.xml?channel_id={cid}", timeout=30)
        if r.status_code != 200:
            print(f"{cid}: feed not available (HTTP {r.status_code})")
            continue
        name, rows = parse_feed(r.content)
        feeds[cid] = (name, rows)
        print(f"{name}: {len(rows)} videos")
    if a.own:
        for cid, (name, rows) in feeds.items():
            subs = None
            if api_key():
                try:
                    items = api("channels", part="statistics", id=cid).get("items")
                    subs = channel_record(items[0])["subs"] if items else None
                except ApiError as e:
                    print(f"Subscriber count not available ({e.reason})")
            save(raw / "own.json", source, {"channel_id": cid, "title": name, "subs": subs, "videos": rows})
            for v in rows:
                print(f"  {v['id']}  {v['published'][:10]}  views {v['views']}  {v['title']}")
        return
    videos, channels = load(raw / "videos.json", []), load(raw / "channels.json", {})
    have = {v["id"] for v in videos}
    for cid, (name, rows) in feeds.items():
        channels.setdefault(cid, {"title": name, "subs": None, "recent": rows})
        videos += [v for v in rows if v["id"] not in have]
    save(raw / "videos.json", source, videos)
    save(raw / "channels.json", source, channels)


def get_transcript(vid, want="odia", client=None):
    """Return the caption track written in the wanted script. The track's language label is not trusted."""
    try:
        if client is None:
            from youtube_transcript_api import YouTubeTranscriptApi
            client = YouTubeTranscriptApi()
        tracks = list(client.list(vid))
        manual = sorted((t for t in tracks if not t.is_generated), key=lambda t: t.language_code != CODES.get(want))
        first = None
        for track in manual[:3] + [t for t in tracks if t.is_generated][:2]:
            snippets = [{"start": round(s.start, 1), "text": s.text} for s in track.fetch()]
            got = {"id": vid, "status": "ok", "track_label": track.language_code, "auto": track.is_generated,
                   "script": script_of(" ".join(s["text"] for s in snippets)), "snippets": snippets}
            first = first or got
            if got["script"] == want:
                return got
        return first or {"id": vid, "status": "not available", "reason": "no caption track"}
    except Exception as e:  # any failure means "not available", never a guess
        return {"id": vid, "status": "not available", "reason": type(e).__name__}


def get_comments(vid, cap=500):
    """Comment texts only. Commenter names are not stored."""
    rows, token = [], None
    while len(rows) < cap:
        params = {"part": "snippet,replies", "videoId": vid, "maxResults": 100,
                  "order": "relevance", "textFormat": "plainText"}
        if token:
            params["pageToken"] = token
        res = api("commentThreads", **params)
        for item in res.get("items", []):
            top = item["snippet"]["topLevelComment"]["snippet"]
            rows.append({"text": top.get("textDisplay", ""), "likes": top.get("likeCount", 0),
                         "published": top.get("publishedAt"), "reply_count": item["snippet"].get("totalReplyCount", 0),
                         "replies": [r["snippet"].get("textDisplay", "")
                                     for r in item.get("replies", {}).get("comments", [])]})
        token = res.get("nextPageToken")
        if not token:
            break
    return {"id": vid, "status": "ok", "more_not_read": bool(token), "comments": rows}


def cmd_videos(a):
    """transcripts: captions only. teardown: captions, thumbnail picture and comments."""
    raw = Path(a.out) / "raw"
    folder = raw / ("own_transcripts" if getattr(a, "own", False) else "transcripts")
    known = {v["id"]: v for v in load(raw / "videos.json", [])}
    for vid in map(video_id, a.videos):
        got = load(folder / f"{vid}.json")
        if not got or got["status"] != "ok":
            got = get_transcript(vid, a.lang)
            save(folder / f"{vid}.json", "YouTube captions via youtube-transcript-api", got)
            time.sleep(2)
        line = (f"{got['script']} script, track labelled '{got['track_label']}', {'auto' if got['auto'] else 'manual'}"
                if got["status"] == "ok" else f"not available ({got['reason']})")
        print(f"{vid} transcript: {line}")
        if got.get("reason") in ("IpBlocked", "RequestBlocked"):
            sys.exit("YouTube is blocking transcript requests from this connection. Stop and try again later.")
        if a.command != "teardown":
            continue
        picture = raw / "thumbs" / f"{vid}.jpg"
        if not picture.exists():
            url = known.get(vid, {}).get("thumbnail") or f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg"
            r = requests.get(url, timeout=30)
            if r.status_code == 200:
                picture.parent.mkdir(parents=True, exist_ok=True)
                picture.write_bytes(r.content)
        print(f"{vid} thumbnail: {picture if picture.exists() else 'not available'}")
        target = raw / "comments" / f"{vid}.json"
        if target.exists() and load(target)["status"] == "ok":
            continue
        try:
            found = get_comments(vid)
        except ApiError as e:
            found = {"id": vid, "status": "not available", "reason": e.reason, "comments": []}
        save(target, DATA_API + " commentThreads", found)
        print(f"{vid} comments: {len(found['comments'])}" if found["status"] == "ok"
              else f"{vid} comments: not available ({found['reason']})")


def cmd_check_key(a):
    items = api("channels", part="snippet,statistics", id=MY_CHANNEL).get("items")
    if not items:
        sys.exit("The key was accepted but the channel was not returned.")
    print(f"The key works. Channel: {items[0]['snippet']['title']}, "
          f"subscribers: {channel_record(items[0])['subs']}")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="command", required=True)
    sub.add_parser("check-key").set_defaults(run=cmd_check_key)
    for name, run in (("search", cmd_search), ("channels", cmd_channels), ("feeds", cmd_feeds),
                      ("transcripts", cmd_videos), ("teardown", cmd_videos)):
        s = sub.add_parser(name)
        s.set_defaults(run=run)
        s.add_argument("--out", required=True, help="research folder")
        s.add_argument("--lang", default="odia")
        if name in ("search", "channels"):
            s.add_argument("--format", default="both", choices=["both", "shorts", "long"])
        if name == "search":
            s.add_argument("--phrases", required=True)
            s.add_argument("--max-calls", type=int, default=90)
        if name in ("feeds", "transcripts"):
            s.add_argument("--own", action="store_true", help="this is the owner's own channel")
        if name == "feeds":
            s.add_argument("channels", nargs="*")
        if name in ("transcripts", "teardown"):
            s.add_argument("videos", nargs="+", help="video links or ids")
    a = p.parse_args()
    try:
        a.run(a)
    except ApiError as e:
        sys.exit(f"YouTube request failed. {e}")


if __name__ == "__main__":
    main()
