#!/usr/bin/env python3
"""Download the published Mountain Stronghold build into ./www for the Android wrapper.

The game is a static site of ES modules plus 27 WebP sprite sheets and 2 GIFs.
Nothing here is cached: the newest published build wins.
"""
import os
import re
import sys
import urllib.request

SITE = os.environ.get("MS_SITE", "https://mountain-stronghold-gr7uu6-preview.freebuff.site/")
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "www")

ENEMIES = ["scout", "raider", "runner", "shield-bearer", "berserker", "champion", "ogre", "shaman", "standard-bearer"]
BOSSES = ["kaj", "stonehide", "redbanner", "eldershaman", "ironjaw", "firebrand", "ridgereaver", "siege", "winter", "highwarchief"]
TOWERS = ["archer", "spearman", "veteran", "repeating-crossbow", "musketeer", "catapult", "ballista", "fire-catapult"]


def fetch(path):
    url = SITE + path.lstrip("/")
    req = urllib.request.Request(url, headers={"User-Agent": "mountain-stronghold-build/1.0"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def save(path, data):
    target = os.path.join(OUT, path)
    os.makedirs(os.path.dirname(target), exist_ok=True)
    with open(target, "wb") as f:
        f.write(data)


def main():
    if not os.path.isdir(OUT):
        os.makedirs(OUT)

    total = 0
    seen = set()
    queue = ["index.html", "styles.css", "favicon.svg", "src/main.js", "assets/309.gif", "assets/312.gif"]
    for slug in ENEMIES:
        queue.append("assets/enemy-%s.webp" % slug)
    for slug in BOSSES:
        queue.append("assets/boss-%s.webp" % slug)
    for slug in TOWERS:
        queue.append("assets/tower-%s.webp" % slug)

    while queue:
        path = queue.pop(0)
        path = os.path.normpath(path)
        if path in seen:
            continue
        seen.add(path)
        try:
            data = fetch(path)
        except Exception as exc:  # noqa: BLE001
            print("FAILED %s: %s" % (path, exc), file=sys.stderr)
            return 1
        total += len(data)
        if path == "index.html":
            # Drop the analytics beacon the host injects: the app runs offline.
            text = data.decode("utf-8")
            text = re.sub(r'\s*<script[^>]*cloudflareinsights[^>]*>\s*</script>', "", text)
            data = text.encode("utf-8")
        if path == "index.html" or path.endswith(".js"):
            text = data.decode("utf-8")
            base = os.path.dirname(path)
            for m in re.finditer(r"(?:from|import)\s*\(?\s*['\"]([^'\"]+\.js)['\"]", text):
                queue.append(os.path.join(base, m.group(1)))
        save(path, data)

    files = []
    for root, _dirs, names in os.walk(OUT):
        for name in names:
            files.append(os.path.join(root, name))
    assets = [f for f in files if os.sep + "assets" + os.sep in f]
    print("www ready: %d files, %d bytes (assets: %d files, %d bytes)"
          % (len(files), sum(os.path.getsize(f) for f in files), len(assets), sum(os.path.getsize(f) for f in assets)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
