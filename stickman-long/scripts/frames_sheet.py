#!/usr/bin/env python3
"""Contact sheets of a rendered film: one frame from the middle of every shot (plus first and last frame of the film),
labelled with shot id and line, 12 per sheet, for the full-size visual check before delivery.
usage: frames_sheet.py FILM_DIR [VIDEO] [--at 0.5]   -> FILM_DIR/qa/sheet_NN.jpg"""
import json, os, subprocess, sys
import numpy as np, cv2

def main():
    film = sys.argv[1]; vid = sys.argv[2] if len(sys.argv) > 2 and not sys.argv[2].startswith("--") else None
    at = float(sys.argv[sys.argv.index("--at") + 1]) if "--at" in sys.argv else 0.5
    plan = json.load(open(os.path.join(film, "props.json")))["plan"]; fps = plan["fps"]
    slug = os.path.basename(os.path.abspath(film).rstrip("/")); vid = vid or os.path.join(film, "final", f"{slug}_1080p.mp4")
    qa = os.path.join(film, "qa"); os.makedirs(qa, exist_ok=True)
    cap = cv2.VideoCapture(vid); tiles = []
    for s in plan["shots"]:
        f = int((s["start"] + (s["end"] - s["start"]) * at) * fps); cap.set(cv2.CAP_PROP_POS_FRAMES, f); ok, im = cap.read()
        if not ok: continue
        im = cv2.resize(im, (640, 360)); label = f"{s['id']} {s.get('line', '')[:60]}"
        cv2.rectangle(im, (0, 0), (640, 22), (0, 0, 0), -1); cv2.putText(im, label, (6, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (255, 255, 255), 1)
        tiles.append(im)
    for n in range(0, len(tiles), 12):
        chunk = tiles[n:n + 12] + [np.zeros((360, 640, 3), np.uint8)] * (12 - len(tiles[n:n + 12]))
        rows = [np.hstack(chunk[r * 3:(r + 1) * 3]) for r in range(4)]
        cv2.imwrite(os.path.join(qa, f"sheet_{n // 12 + 1:02d}.jpg"), np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 85])
    print(f"{len(tiles)} shots -> {qa}/sheet_*.jpg ({(len(tiles) + 11) // 12} sheets)")

if __name__ == "__main__":
    main()
