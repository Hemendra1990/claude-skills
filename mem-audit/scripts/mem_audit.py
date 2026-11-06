#!/usr/bin/env python3
"""Read-only macOS RAM audit. Kills nothing, changes nothing.

Sections: system pressure, per-app totals, top processes (with cwd for
node/python), browser instances (owner + Claude session for automation
browsers), Chrome settings.

Memory figures are `top` MEM (physical footprint incl. compressed), the same
number Activity Monitor shows. RSS undercounts on macOS because it excludes
compressed pages.

Usage: mem_audit.py [--top N] [--no-chrome-prefs]
"""
import argparse
import json
import os
import re
import subprocess
from collections import defaultdict

BROWSER_MAIN = re.compile(
    r"/(Google Chrome|Google Chrome Canary|Chromium|Microsoft Edge|Brave Browser|Arc|Vivaldi|Opera)"
    r"\.app/Contents/MacOS/\1(\s|$)"
)
AUTOMATION_HINTS = ("ms-playwright", "--remote-debugging-pipe", "--remote-debugging-port",
                    "puppeteer", "--enable-automation")
CHROME_DIR = os.path.expanduser("~/Library/Application Support/Google/Chrome")


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True).stdout


def to_mb(s):
    m = re.match(r"([\d.]+)([BKMG]?)", s)
    if not m:
        return 0.0
    v, u = float(m.group(1)), m.group(2)
    return {"B": v / 1048576, "K": v / 1024, "M": v, "G": v * 1024, "": v / 1048576}[u]


def fmt(mb):
    return f"{mb / 1024:5.1f} GB" if mb >= 1024 else f"{mb:5.0f} MB"


def load_procs():
    procs = {}
    for line in run(["ps", "-axo", "pid=,ppid=,etime=,command="]).splitlines():
        parts = line.split(None, 3)
        if len(parts) < 4:
            continue
        pid, ppid, etime, cmd = int(parts[0]), int(parts[1]), parts[2], parts[3]
        procs[pid] = {"pid": pid, "ppid": ppid, "etime": etime, "cmd": cmd, "mem": 0.0}
    # top MEM = physical footprint; `-n 0` would suppress rows, so list all.
    for line in run(["top", "-l", "1", "-stats", "pid,mem"]).splitlines():
        parts = line.split()
        if len(parts) == 2 and parts[0].isdigit() and int(parts[0]) in procs:
            procs[int(parts[0])]["mem"] = to_mb(parts[1])
    return procs


def app_name(cmd):
    """Outermost .app bundle name, else executable basename."""
    m = re.search(r"/([^/]+?)\.app/", cmd)
    if m:
        return m.group(1)
    exe = cmd.split()[0]
    return os.path.basename(exe)


def label(cmd):
    """'App > Helper --flag' instead of a 200-char bundle path."""
    m = re.search(r"/Contents/MacOS/(.+?)(?= --|$)", cmd)
    if not m:
        return cmd
    flags = cmd[m.end():].strip()
    app, exe = app_name(cmd), m.group(1)
    return f"{app if app == exe else f'{app} > {exe}'} {flags}".strip()


def children_map(procs):
    kids = defaultdict(list)
    for p in procs.values():
        kids[p["ppid"]].append(p["pid"])
    return kids


def descendants(pid, kids):
    out, stack = [], [pid]
    while stack:
        cur = stack.pop()
        out.append(cur)
        stack.extend(kids.get(cur, []))
    return out


def ancestors(pid, procs):
    chain = []
    while pid in procs and pid > 1:
        pid = procs[pid]["ppid"]
        if pid in procs:
            chain.append(procs[pid])
    return chain


def is_claude(p):
    exe = os.path.basename(p["cmd"].split()[0])
    return exe == "claude"


def cwd_of(pid):
    out = run(["lsof", "-a", "-p", str(pid), "-d", "cwd", "-Fn"])
    for line in out.splitlines():
        if line.startswith("n"):
            return line[1:]
    return None


def section(title):
    print(f"\n== {title} ==")


def system_summary():
    section("System")
    head = run(["top", "-l", "1", "-n", "0"]).splitlines()
    for line in head:
        if line.startswith(("PhysMem", "VM:")):
            print(line.strip())
    total = int(run(["sysctl", "-n", "hw.memsize"]).strip() or 0)
    print(f"RAM total: {total / 1073741824:.0f} GB")
    swap = run(["sysctl", "-n", "vm.swapusage"]).strip()
    if swap:
        print(f"Swap: {swap}")
    mp = run(["memory_pressure"]).strip().splitlines()
    if mp:
        print(mp[-1].strip())


def per_app(procs, n):
    section(f"Per-app totals (top {n})")
    totals, counts = defaultdict(float), defaultdict(int)
    for p in procs.values():
        a = app_name(p["cmd"])
        totals[a] += p["mem"]
        counts[a] += 1
    for a, mb in sorted(totals.items(), key=lambda kv: -kv[1])[:n]:
        print(f"{fmt(mb)}  {counts[a]:4d} procs  {a}")


def top_procs(procs, n):
    section(f"Top {n} processes")
    for p in sorted(procs.values(), key=lambda p: -p["mem"])[:n]:
        cmd = p["cmd"]
        note = ""
        exe = os.path.basename(cmd.split()[0])
        if exe in ("node", "python", "python3", "ruby", "java", "bun", "deno") or cmd.startswith(("next-server", "vite")):
            cwd = cwd_of(p["pid"])
            if cwd:
                note = f"  [cwd {cwd}]"
            parent = procs.get(p["ppid"])
            if parent and cmd.startswith("next-server"):
                note += f"  [parent: {parent['cmd'][:80]}]"
        if "com.apple.Virtualization.VirtualMachine" in cmd:
            note = "  [macOS VM - usually Docker Desktop, OrbStack, UTM or Lima]"
        print(f"{fmt(p['mem'])}  pid {p['pid']:<6} up {p['etime']:>12}  {label(cmd)[:90]}{note}")


def browsers(procs):
    section("Browser instances")
    kids = children_map(procs)
    mains = [p for p in procs.values() if BROWSER_MAIN.search(p["cmd"]) and "--type=" not in p["cmd"]]
    if not mains:
        print("none running")
        return
    for m in sorted(mains, key=lambda p: p["pid"]):
        tree = [procs[x] for x in descendants(m["pid"], kids)]
        mem = sum(p["mem"] for p in tree)
        renderers = [p for p in tree if "--type=renderer" in p["cmd"]]
        ext = sum("--extension-process" in p["cmd"] for p in renderers)
        automated = any(h in m["cmd"] for h in AUTOMATION_HINTS)
        ver = re.search(r"/Versions/([\d.]+)/", " ".join(p["cmd"] for p in tree))
        name = BROWSER_MAIN.search(m["cmd"]).group(1)
        owner = "YOU (normal browser)"
        if automated:
            chain = ancestors(m["pid"], procs)
            tool = next((a for a in chain if "playwright" in a["cmd"] or "puppeteer" in a["cmd"]), None)
            claude = next((a for a in chain if is_claude(a)), None)
            owner = "AUTOMATION"
            if tool:
                owner += f" via {os.path.basename(tool['cmd'].split()[-1]) if 'npx' in tool['cmd'] else tool['cmd'][:40]}"
            if claude:
                here = " THIS SESSION" if claude["pid"] in {a["pid"] for a in ancestors(os.getpid(), procs)} else ""
                owner += (f" <- Claude session pid {claude['pid']}{here} (up {claude['etime']}, "
                          f"cwd {cwd_of(claude['pid']) or '?'}: {claude['cmd'][:50]})")
            else:
                owner += " <- no Claude ancestor (orphan or other tool)"
        udd = re.search(r"--user-data-dir=(\S+)", m["cmd"])
        print(f"{fmt(mem)}  {name} pid {m['pid']} up {m['etime']}  procs={len(tree)} renderers={len(renderers)} "
              f"(ext {ext})  v{ver.group(1) if ver else '?'}")
        print(f"          owner: {owner}")
        if udd:
            print(f"          profile dir: {udd.group(1)}")
        heavy = sorted(renderers, key=lambda p: -p["mem"])[:3]
        if heavy:
            print("          heaviest renderers: " + ", ".join(f"pid {p['pid']} {fmt(p['mem']).strip()} up {p['etime']}" for p in heavy))


def chrome_prefs(procs):
    section("Chrome settings")
    if not os.path.isdir(CHROME_DIR):
        print("Chrome profile dir not found")
        return
    info = "/Applications/Google Chrome.app/Contents/Info"
    installed = run(["defaults", "read", info, "CFBundleShortVersionString"]).strip()
    running = set()
    for p in procs.values():
        if "Google Chrome.app" in p["cmd"] and "ms-playwright" not in p["cmd"]:
            m = re.search(r"Google Chrome Framework\.framework/Versions/([\d.]+)/", p["cmd"])
            if m and p["ppid"] in procs and BROWSER_MAIN.search(procs[p["ppid"]]["cmd"]) \
                    and not any(h in procs[p["ppid"]]["cmd"] for h in AUTOMATION_HINTS):
                running.add(m.group(1))
    print(f"installed v{installed or '?'}; your running Chrome v{', '.join(sorted(running)) or '?'}"
          + ("  -> UPDATE PENDING, relaunch via chrome://restart" if running and installed and installed not in running else ""))
    try:
        ls = json.load(open(os.path.join(CHROME_DIR, "Local State")))
    except (OSError, ValueError) as e:
        print(f"cannot read Local State: {e}")
        return
    state = ls.get("performance_tuning", {}).get("high_efficiency_mode", {}).get("state")
    print(f"Memory Saver raw state: {state}  (0 = off, nonzero = on; confirm at chrome://settings/performance)")
    prof = ls.get("profile", {})
    names = {k: v.get("name", k) for k, v in prof.get("info_cache", {}).items()}
    active = prof.get("last_active_profiles", [])
    print("open profiles: " + (", ".join(f"{d} ({names.get(d, '?')})" for d in active) or "?"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--top", type=int, default=15)
    ap.add_argument("--no-chrome-prefs", action="store_true")
    args = ap.parse_args()
    procs = load_procs()
    system_summary()
    per_app(procs, args.top)
    top_procs(procs, args.top)
    browsers(procs)
    if not args.no_chrome_prefs:
        chrome_prefs(procs)


if __name__ == "__main__":
    main()
