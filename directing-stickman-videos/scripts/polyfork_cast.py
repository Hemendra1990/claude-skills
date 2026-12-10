#!/usr/bin/env python3
"""Polyfork cast tool: find, download and register rigged characters (stdlib only).

  polyfork_cast.py search [words] [--limit 20]        list rigged characters
  polyfork_cast.py clips  [words]                      list extra CC0 clips
  polyfork_cast.py add ID [ID...] --project DIR [--clip "Wave"]...
  polyfork_cast.py list --project DIR                  show cast.json
  polyfork_cast.py credits --project DIR               CC BY credit lines

GLBs need no key. POLYFORK_API_KEY (env) is optional and only raises limits.
"""
import argparse, json, os, ssl, sys, urllib.parse, urllib.request

BASE = "https://polyfork.dev"


def _ctx():
    try:
        import certifi
        return ssl.create_default_context(cafile=certifi.where())
    except Exception:
        return ssl.create_default_context()


def get(url, binary=False):
    req = urllib.request.Request(url, headers={"User-Agent": "stickman-skill-polyfork/1"})
    key = os.environ.get("POLYFORK_API_KEY")
    if key and url.startswith(BASE):
        req.add_header("Authorization", "Bearer " + key)
    with urllib.request.urlopen(req, timeout=60, context=_ctx()) as r:
        data = r.read()
    return data if binary else json.loads(data)


def search(a):
    q = urllib.parse.urlencode({"class": "character", "q": " ".join(a.words), "per_page": min(a.limit, 100)})
    d = get(f"{BASE}/api/assets?{q}")
    n = 0
    for x in d["assets"]:
        if not x.get("has_skeleton"):
            continue  # rigged = full retargetable skeleton, not just named parts
        n += 1
        print(f'{x["id"]:40} {x["title"][:28]:28} {x["triangles"]:>5} tris  h={x["size_m"]["y"]}m  free={x["free"]}')
    print(f"{n} rigged of {d['total']} characters matching", file=sys.stderr)


def clips(a):
    d = get(f"{BASE}/cdn/anim-index.json")
    w = " ".join(a.words).lower()
    for c in d["clips"]:
        if w in c["name"].lower():
            print(f'{c["name"]:28} {c["seconds"]}s')


def add(a):
    cast_dir = os.path.join(a.project, "cast")
    os.makedirs(cast_dir, exist_ok=True)
    mpath = os.path.join(cast_dir, "cast.json")
    man = json.load(open(mpath)) if os.path.exists(mpath) else {"characters": {}}
    names = {c["name"].lower(): c["name"] for c in get(f"{BASE}/cdn/anim-index.json")["clips"]}
    wanted = []
    for c in a.clip or []:  # unknown names silently return the base GLB, so check first
        if c.lower() not in names:
            sys.exit(f'unknown clip "{c}". Run: polyfork_cast.py clips {c.split()[0]}')
        wanted.append(names[c.lower()])
    for cid in a.ids:
        d = get(f"{BASE}/api/assets/{cid}")
        if d.get("class") != "character" or not d.get("has_skeleton"):
            sys.exit(f"{cid}: not a rigged character (class={d.get('class')}, has_skeleton={d.get('has_skeleton')})")
        if not d.get("free", False) or d.get("owned") is False:
            sys.exit(f"{cid}: not free/owned; skill uses free assets only")
        glb = os.path.join(cast_dir, f"{cid}.glb")
        open(glb, "wb").write(get(f"{BASE}/dl/{cid}.glb", binary=True))
        files = {"base": os.path.relpath(glb, a.project)}
        for c in wanted:
            p = os.path.join(cast_dir, f"{cid}__{c.replace(' ', '_')}.glb")
            open(p, "wb").write(get(f"{BASE}/dl/{cid}.glb?clip={urllib.parse.quote(c)}", binary=True))
            files[c] = os.path.relpath(p, a.project)
        man["characters"][cid] = {
            "title": d["title"], "height_m": d["size_m"]["y"], "triangles": d["triangles"],
            "bones": d["skeleton"]["bones"], "clips": [c["name"] for c in d["clips"]] + wanted,
            "files": files, "page": d["page"], "credit": d["credit"], "licence": "CC BY 4.0 (credit) or Polyfork licence",
        }
        print(f'added {cid}: {d["title"]}, {d["skeleton"]["bones"]} bones, clips {[c["name"] for c in d["clips"]]}')
    json.dump(man, open(mpath, "w"), indent=1)


def lst(a):
    man = json.load(open(os.path.join(a.project, "cast", "cast.json")))
    for cid, c in man["characters"].items():
        print(cid, c["title"], c["clips"], list(c["files"]))


def credits(a):
    man = json.load(open(os.path.join(a.project, "cast", "cast.json")))
    for c in man["characters"].values():
        print(c["credit"])


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    s = p.add_subparsers(dest="cmd", required=True)
    for name, fn in (("search", search), ("clips", clips)):
        sp = s.add_parser(name); sp.add_argument("words", nargs="*"); sp.add_argument("--limit", type=int, default=20); sp.set_defaults(fn=fn)
    sp = s.add_parser("add"); sp.add_argument("ids", nargs="+"); sp.add_argument("--project", required=True); sp.add_argument("--clip", action="append"); sp.set_defaults(fn=add)
    for name, fn in (("list", lst), ("credits", credits)):
        sp = s.add_parser(name); sp.add_argument("--project", required=True); sp.set_defaults(fn=fn)
    a = p.parse_args(); a.fn(a)
