#!/usr/bin/env python3
"""Download the images of a IIIF (v3) manifest at native resolution.

Usage: iiif_get.py MANIFEST_URL OUTDIR [--half] [--canvases 1,2,5] [--tile 1400]

BnF (openapi.bnf.fr) serves `full/max` at only half the native size, and at most
1500 px for an explicit size, but regions up to ~1400 px at 1:1. So we fetch
tiles at 1:1 and stitch them with PIL. --half just takes `full/max`.
Gallica (gallica.bnf.fr) is behind a Cloudflare check; use
https://openapi.bnf.fr/iiif/presentation/v3/ark:/12148/<ark>/manifest.json instead.
"""
import io, json, os, sys, time, urllib.request
from PIL import Image

Image.MAX_IMAGE_PIXELS = None
UA = {"User-Agent": "Mozilla/5.0 (research downloader)"}


def get(url, tries=4):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=120) as r:
                return r.read()
        except Exception as e:
            if i == tries - 1:
                raise
            time.sleep(3 * (i + 1))


def main():
    args = sys.argv[1:]
    half = "--half" in args
    tile = 1400
    only = None
    if "--tile" in args:
        tile = int(args[args.index("--tile") + 1])
    if "--canvases" in args:
        only = {int(x) for x in args[args.index("--canvases") + 1].split(",")}
    pos = [a for i, a in enumerate(args) if not a.startswith("--") and (i == 0 or args[i - 1] not in ("--tile", "--canvases"))]
    murl, out = pos[0], pos[1]
    os.makedirs(out, exist_ok=True)
    m = json.loads(get(murl))
    with open(os.path.join(out, "manifest.json"), "wb") as f:
        f.write(json.dumps(m, ensure_ascii=False, indent=1).encode())
    for n, c in enumerate(m["items"], 1):
        if only and n not in only:
            continue
        body = c["items"][0]["items"][0]["body"]
        svc = body["service"][0]
        sid = svc.get("id") or svc.get("@id")
        W, H = c["width"], c["height"]
        fn = os.path.join(out, f"f{n:03d}.jpg")
        if os.path.exists(fn):
            continue
        if half:
            data = get(f"{sid}/full/max/0/default.jpg")
            with open(fn, "wb") as f:
                f.write(data)
        else:
            img = Image.new("RGB", (W, H), "white")
            for y in range(0, H, tile):
                for x in range(0, W, tile):
                    w, h = min(tile, W - x), min(tile, H - y)
                    t = Image.open(io.BytesIO(get(f"{sid}/{x},{y},{w},{h}/{w},/0/default.jpg")))
                    img.paste(t.convert("RGB"), (x, y))
            img.save(fn, quality=92)
        print(fn, W, H, flush=True)


if __name__ == "__main__":
    main()
