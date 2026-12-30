#!/usr/bin/env python3
"""Keep data/videos.json in step with the public videos on the YouTube channel.

Reads the channel's public feed: no key, no sign-in. The feed holds only public videos, so an unlisted or private one
never reaches the site. It lists the newest 15, so what was found before is kept; a video that YouTube no longer shows
(deleted or private) is dropped. A public video that goes back to unlisted has to be taken out by hand.

    python3 scripts/channel_videos.py            update the file
    python3 scripts/channel_videos.py --test     run the checks below, without the network
"""
import datetime
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

CHANNEL = "UC2Xm47xxnVs-AUERdJzNKBQ"
# the channel's own feed (channel_id=) is sometimes empty; the playlist of all its uploads is not
FEED = "https://www.youtube.com/feeds/videos.xml?playlist_id=UU" + CHANNEL[2:]
FILE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "videos.json")
NS = {"a": "http://www.w3.org/2005/Atom", "yt": "http://www.youtube.com/xml/schemas/2015"}
CITIES = {"sf": "San Francisco", "ghent": "Ghent", "amsterdam": "Amsterdam", "paris": "Paris", "nyc": "New York",
          "chicago": "Chicago", "london": "London", "tokyo": "Tokyo", "barcelona": "Barcelona", "hongkong": "Hong Kong",
          "mexicocity": "Mexico City", "venice": "Venice", "singapore": "Singapore", "lisbon": "Lisbon", "sydney": "Sydney",
          "rio": "Rio de Janeiro", "kyoto": "Kyoto", "capetown": "Cape Town", "prague": "Prague", "rome": "Rome"}


def parse(xml):
    out = []
    for e in ET.fromstring(xml).findall("a:entry", NS):
        ident, title = e.findtext("yt:videoId", "", NS), e.findtext("a:title", "", NS).strip()
        if not re.fullmatch(r"[\w-]{11}", ident) or not title:
            continue
        links = " ".join(l.get("href", "") for l in e.findall("a:link", NS))
        short = "/shorts/" in links or "#shorts" in title.lower()
        # the titles end in "· San Francisco" or "· San Francisco City Tour"; otherwise the city's name anywhere in the title
        city = next((c for c, n in CITIES.items() if title.endswith("· " + n)), None) or \
            next((c for c, n in CITIES.items() if f"{n} City Tour" in title), None) or \
            next((c for c, n in CITIES.items() if re.search(rf"\b{re.escape(n)}\b", title)), None)
        name = re.sub(r"\s*#\w+", "", title)
        if short:
            name = re.sub(r"\s*·[^·]*City Tour\s*$", "", name)
            name = re.sub(r"\s+from above$", "", name)
            name = name.removesuffix("· " + CITIES.get(city, "-")).strip()
        out.append({"id": ident, "title": name.strip(), "city": city, "kind": "short" if short else "tour",
                    "published": e.findtext("a:published", "", NS)[:16]})
    return out


def merge(old, new, there):
    rows = {v["id"]: v for v in old}
    rows.update((v["id"], v) for v in new)
    fresh = {v["id"] for v in new}
    kept = [v for v in rows.values() if v["id"] in fresh or there(v["id"])]
    return sorted(kept, key=lambda v: (v["published"], v["id"]), reverse=True)


def still_there(ident):
    q = urllib.parse.urlencode({"url": "https://www.youtube.com/watch?v=" + ident, "format": "json"})
    try:
        urllib.request.urlopen("https://www.youtube.com/oembed?" + q, timeout=20).close()
    except urllib.error.HTTPError as e:
        return e.code not in (400, 401, 403, 404)
    except OSError:
        pass
    return True                 # a network problem is no reason to drop a video


def test():
    def entry(i, t, link):
        return (f'<entry><yt:videoId>{i}</yt:videoId><title>{t}</title><link rel="alternate" href="{link}"/>'
                "<published>2027-01-11T10:00:00+00:00</published></entry>")
    xml = ('<feed xmlns:yt="http://www.youtube.com/xml/schemas/2015" xmlns="http://www.w3.org/2005/Atom">'
           + entry("aaaaaaaaaaa", "Golden Gate Bridge from above · San Francisco City Tour #Shorts", "https://www.youtube.com/shorts/aaaaaaaaaaa")
           + entry("bbbbbbbbbbb", "Rome from Above · 15 Landmarks City Tour (4K)", "https://www.youtube.com/watch?v=bbbbbbbbbbb")
           + entry("eeeeeeeeeee", "The copy of San Francisco's bridge · Lisbon", "https://www.youtube.com/shorts/eeeeeeeeeee")
           + entry("bad id", "x", "") + "</feed>")
    a, b, e = parse(xml)
    assert (a["title"], a["city"], a["kind"]) == ("Golden Gate Bridge", "sf", "short"), a
    assert (e["title"], e["city"], e["kind"]) == ("The copy of San Francisco's bridge", "lisbon", "short"), e
    assert (b["city"], b["kind"]) == ("rome", "tour") and b["title"].startswith("Rome from Above"), b
    assert parse('<feed xmlns="http://www.w3.org/2005/Atom"></feed>') == []
    assert a["published"] == "2027-01-11T10:00", a           # with the time: several films can come on one day
    old = [{"id": "ccccccccccc", "published": "2026-01-01"}, {"id": "ddddddddddd", "published": "2026-01-02"}]
    assert [v["id"] for v in merge(old, [a], lambda i: i == "ccccccccccc")] == ["aaaaaaaaaaa", "ccccccccccc"]
    print("all good")


def main():
    if "--test" in sys.argv:
        return test()
    with open(FILE, encoding="utf-8") as fh:
        have = json.load(fh)
    try:
        with urllib.request.urlopen(FEED, timeout=30) as r:
            new = parse(r.read())
    except (OSError, ET.ParseError) as e:       # YouTube's feed has bad moments: try again at the next run
        print(f"feed not readable now ({type(e).__name__}); nothing changed")
        return
    videos = merge(have["videos"], new, still_there)
    if videos == have["videos"]:
        print(f"no change: {len(videos)} videos")
        return
    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%MZ")
    with open(FILE, "w", encoding="utf-8") as fh:
        json.dump({"updated": now, "videos": videos}, fh, ensure_ascii=False, indent=2)
        fh.write("\n")
    print(f"{len(videos)} videos")


if __name__ == "__main__":
    main()
