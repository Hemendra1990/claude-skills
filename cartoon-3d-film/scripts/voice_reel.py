#!/usr/bin/env python3
"""Build the voice reel the producer hears at the gate: one card per candidate (character picture, role, candidate letter,
pitch and pace) with that candidate's test line, so it plays on a phone and every voice is named on screen.

usage: voice_reel.py VOICES_DIR PICS.json OUT.mp4 [--tempo-sample ROLE:KEY,ROLE:KEY]
VOICES_DIR  output of voice_audition.py (auditions.json + ROLE/KEY_test.wav, KEY_test_tempo.wav)
PICS.json   {"ROLE": "picture.png", ...} one picture per role (crop them from the main cast sheet)
--tempo-sample  after the reel, replay these candidates at the faster tempo so the producer can choose the pace"""
import argparse, json, os, subprocess, tempfile
from PIL import Image, ImageDraw, ImageFont

def font(sz, bold=True):
    for p in ["/System/Library/Fonts/Supplemental/Arial Rounded Bold.ttf", "/System/Library/Fonts/Supplemental/Arial Bold.ttf", "/System/Library/Fonts/Helvetica.ttc"]:
        if os.path.exists(p): return ImageFont.truetype(p, sz)
    return ImageFont.load_default()

def card(pic, role, key, note, out, tint="#FFD21E"):
    im = Image.new("RGB", (1280, 720), "#F4EEE2"); d = ImageDraw.Draw(im)
    if pic and os.path.exists(pic):
        p = Image.open(pic).convert("RGB"); k = min(560 / p.width, 640 / p.height); p = p.resize((int(p.width * k), int(p.height * k))); im.paste(p, (60 + (560 - p.width) // 2, 40 + (640 - p.height) // 2))
    d.rounded_rectangle((680, 150, 1220, 570), 36, fill="#14101c")
    d.text((950, 230), role, font=font(84), fill="#FFFFFF", anchor="mm")
    d.rounded_rectangle((820, 300, 1080, 420), 28, fill=tint); d.text((950, 360), f"VOICE {key}", font=font(46 if len(key) > 1 else 60), fill="#14101c", anchor="mm")
    d.text((950, 490), note, font=font(34), fill="#C8C4D8", anchor="mm")
    im.save(out)

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("voices"); ap.add_argument("pics"); ap.add_argument("out"); ap.add_argument("--tempo-sample", default=""); a = ap.parse_args()
    A = json.load(open(os.path.join(a.voices, "auditions.json"), encoding="utf8")); pics = json.load(open(a.pics)); tmp = tempfile.mkdtemp(); segs = []
    def seg(role, key, wav, note, tint="#FFD21E"):
        png = os.path.join(tmp, f"{len(segs):02d}.png"); mp4 = os.path.join(tmp, f"{len(segs):02d}.mp4"); card(pics.get(role), role, key, note, png, tint)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-i", png, "-i", wav, "-af", "apad=pad_dur=0.5,loudnorm=I=-16:TP=-1.5", "-shortest", "-r", "30", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-c:a", "aac", "-ar", "48000", "-ac", "2", "-b:a", "192k", mp4], check=True); segs.append(mp4)
    for role, cs in A.items():
        for key, c in cs.items():
            if c["match"] < 0.8: continue
            seg(role, key, os.path.join(a.voices, role, f"{key}_test.wav"), f"{c['f0']} Hz   {c['wps']} words/s")
    for rk in [x for x in a.tempo_sample.split(",") if x]:
        role, key = rk.split(":"); c = A[role][key]; seg(role, key + " FAST", os.path.join(a.voices, role, f"{key}_test_tempo.wav"), f"same voice at {c['wps_tempo']} words/s", "#FF8AC0")
    lst = os.path.join(tmp, "l.txt"); open(lst, "w").write("".join(f"file '{s}'\n" for s in segs))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", a.out], check=True); print("wrote", a.out, len(segs), "voices")

if __name__ == "__main__":
    main()
