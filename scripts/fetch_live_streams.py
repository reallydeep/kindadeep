#!/usr/bin/env python3
"""Build data/live-streams.json: the current live video for each Live News channel.

YouTube live broadcasts end and get new video IDs, so links pinned in index.html go
dead over time. This script opens each channel's public /live page, takes the video
it points to, and keeps it only if YouTube says that video is live right now and
can be embedded. The site uses these IDs first and falls back to the ones in
index.html. No API key, no login.
"""
import json
import os
import re
import sys
import time
from datetime import datetime, timezone

import requests

# Keys must match the `name` values in window.NEWS_SOURCES in index.html.
CHANNELS = {
    "BBC": "UC16niRr50-MSBwiO3YDb3RA",
    "AL JAZEERA": "UCNye-wNBqNL5ZzHSJj3l8Bg",
    "NBC": "UCeY0bbntWzzVIaj2z3QigXg",
    "ABC": "UCBi2mrWuNuyYy4gbM6fU18Q",
    "REUTERS": "UChqUTb7kYRX8-EiaN3XFrSQ",
    "SKY NEWS": "UCkFclpi8U9VJjfxLYoms7Aw",
    "FRANCE 24": "UCCCPCZNChQdGa9EkATeye4g",
    "INDIA TV": "UCt4t-jeY85JegMlZ-E5UWtA",
    "BLOOMBERG": "UCIALMKvObZNtJ6AmdCLP7Lg",
    "FOX": "UCJg9wBPyKMNA5sRDnvzmkdg",
    "🔴 ME CAMS": "UCper-NWj8xdXacSpFtF4Mgg",
    "🔵 UA CAMS": "UCzpQxPIFPy4PgpULtRsE-nA",
}

OUT = os.path.join(os.path.dirname(__file__), "..", "data", "live-streams.json")
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/131.0 Safari/537.36",
    "Accept-Language": "en-US,en;q=0.9",
    # Skips the EU cookie-consent interstitial so the real page comes back.
    "Cookie": "CONSENT=YES+1",
}
TIMEOUT = 20
VIDEO_ID = re.compile(r"^[A-Za-z0-9_-]{11}$")


def get(url):
    resp = requests.get(url, headers=HEADERS, timeout=TIMEOUT)
    resp.raise_for_status()
    return resp.text


def live_video_for(channel_id):
    """Return the channel's current live video ID, or None if nothing is live."""
    page = get(f"https://www.youtube.com/channel/{channel_id}/live")
    m = re.search(r'<link rel="canonical" href="https://www\.youtube\.com/watch\?v=([\w-]{11})"', page)
    if not m:
        return None
    vid = m.group(1)
    watch = get(f"https://www.youtube.com/watch?v={vid}")
    is_live = '"isLiveNow":true' in watch
    embeddable = '"playableInEmbed":true' in watch
    return vid if (is_live and embeddable and VIDEO_ID.match(vid)) else None


def main():
    try:
        with open(OUT, encoding="utf-8") as f:
            previous = json.load(f).get("streams", {})
    except (OSError, ValueError):
        previous = {}

    streams, found = {}, 0
    for name, channel_id in CHANNELS.items():
        try:
            vid = live_video_for(channel_id)
        except requests.RequestException as e:
            print(f"{name}: request failed ({e}); keeping previous value", file=sys.stderr)
            vid = previous.get(name)
        else:
            print(f"{name}: {vid or 'not live'}")
        if vid:
            streams[name] = vid
            found += 1
        time.sleep(1)

    # If YouTube blocked every request, keep the last good file instead of wiping it.
    if found == 0:
        print("No live streams resolved; leaving the existing file untouched.", file=sys.stderr)
        return

    payload = {
        "generated_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "streams": streams,
    }
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=1)
        f.write("\n")
    print(f"Wrote {found} live streams to {OUT}")


if __name__ == "__main__":
    main()
