#!/usr/bin/env python3
"""Download archival stills (Wikimedia Commons or any direct URL) listed in a visuals.json, convert to high-quality JPEG
(<= 6000 px long side), and keep a credits file for the YouTube description.

visuals.json: [{"id": "wadia_portrait", "subject": ..., "title": ..., "creator_date": ..., "licence": ..., "file_url": ..., "page_url": ...}]
(entries without "id" get a slug from the subject)

usage: archive_fetch.py visuals.json OUT_DIR [--only id1,id2]
Never put personal details in the User-Agent (user privacy rule); Commons accepts a generic tool name.
"""
import argparse, json, os, re, subprocess, sys, time

UA = "history-doc-long/1.0 (educational documentary research)"


def slug(s): return re.sub(r"[^a-z0-9]+", "_", s.lower()).strip("_")[:48]


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("visuals"); ap.add_argument("out"); ap.add_argument("--only", default=""); ap.add_argument("--sleep", type=float, default=4.0)
    ap.add_argument("--width", type=int, default=0, help="fetch Commons cached thumbnails this wide (Special:FilePath) instead of originals: far fewer 429s")
    a = ap.parse_args(); os.makedirs(a.out, exist_ok=True)
    V = json.load(open(a.visuals)); only = set(x for x in a.only.split(",") if x)
    credits = []
    for v in V:
        vid = v.get("id") or slug(v.get("subject", v.get("title", "img"))); v["id"] = vid
        if only and vid not in only: continue
        dst = os.path.join(a.out, vid + ".jpg")
        if not os.path.exists(dst):
            url = v["file_url"].split("?utm_")[0]
            if a.width and "wikimedia.org" in url:
                import urllib.parse
                fname = urllib.parse.unquote(url.rsplit("/", 1)[-1])
                url = "https://commons.wikimedia.org/wiki/Special:FilePath/" + urllib.parse.quote(fname) + f"?width={a.width}"
            ext = os.path.splitext(url.split("?")[0])[1].lower() or ".bin"
            tmp = os.path.join(a.out, vid + "_src" + ext)
            r = subprocess.run(["curl", "-sfL", "--retry", "5", "--retry-all-errors", "--retry-delay", "20", "--max-time", "600", "-A", UA, "-o", tmp, url])
            if r.returncode != 0 or not os.path.exists(tmp):
                print(f"FAIL {vid} (curl {r.returncode})"); continue
            # convert (tiff/png/jpg) -> jpg, limit long side 6000
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-vf", "scale='min(6000,iw)':'min(6000,ih)':force_original_aspect_ratio=decrease",
                            "-q:v", "2", "-frames:v", "1", dst], check=False)
            if os.path.exists(dst): os.remove(tmp)
            else: print(f"convert failed {vid} (kept {tmp})"); continue
            time.sleep(a.sleep)
        try:
            wh = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", dst],
                                capture_output=True, text=True).stdout.strip()
        except Exception: wh = "?"
        credits.append({"id": vid, "file": dst, "size": wh, "title": v.get("title"), "creator_date": v.get("creator_date"),
                        "licence": v.get("licence"), "page_url": v.get("page_url")})
        print(f"{vid:32s} {wh:12s} {v.get('licence', '')[:30]}")
    json.dump(credits, open(os.path.join(a.out, "credits.json"), "w"), indent=1)
    print(f"{len(credits)} images; credits -> {os.path.join(a.out, 'credits.json')}")


if __name__ == "__main__":
    main()
