#!/usr/bin/env python3
"""Find sound we already made, so a new film reuses it instead of building it again.

    python3 audio_library.py --build            rescan every film and write references/audio_library.json
    python3 audio_library.py door stamp         list sounds whose name holds any of these words
    python3 audio_library.py --kind music tense only music

Sounds stay in each film's own audio folder: the index holds their paths. Take variants (_v1, _v2) are skipped.
"""
import argparse
import json
import re
import wave
from pathlib import Path

INDEX = Path(__file__).resolve().parent.parent / "references" / "audio_library.json"
ROOTS = [Path("/Volumes/Learning/KevitChannel2DAnimation/cartoon/projects"), Path.home()]
KINDS = ("sfx", "music", "ambience")


def seconds(p):
    try:
        with wave.open(str(p)) as w:
            return round(w.getnframes() / w.getframerate(), 2)
    except (wave.Error, EOFError):
        return None   # float or 24-bit wav: still usable, length unknown


def films():
    for d in sorted(ROOTS[0].glob("*/audio")):
        yield d.parent.name, d
    for d in sorted(ROOTS[1].glob("*-film/audio")):
        yield d.parent.name, d


def build():
    rows = []
    for film, audio in films():
        for kind in KINDS:
            for p in sorted((audio / kind).rglob("*.wav")):
                if re.search(r"_v\d+$", p.stem):
                    continue
                rows.append({"name": p.stem, "kind": kind, "film": film, "seconds": seconds(p), "path": str(p)})
    INDEX.write_text(json.dumps(rows, ensure_ascii=False, indent=0), encoding="utf-8")
    count = {}
    for r in rows:
        count[(r["film"], r["kind"])] = count.get((r["film"], r["kind"]), 0) + 1
    for k, v in sorted(count.items()):
        print(k[0], k[1], v)
    print("total", len(rows), "->", INDEX)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("words", nargs="*")
    ap.add_argument("--build", action="store_true")
    ap.add_argument("--kind", choices=KINDS)
    a = ap.parse_args()
    if a.build:
        build()
        return
    rows = json.loads(INDEX.read_text(encoding="utf-8"))
    for r in rows:
        if a.kind and r["kind"] != a.kind:
            continue
        if not a.words or any(w.lower() in r["name"].lower() for w in a.words):
            print(f'{r["kind"]:<9}{r["name"]:<32}{r["seconds"]}s  {r["path"]}')


if __name__ == "__main__":
    main()
