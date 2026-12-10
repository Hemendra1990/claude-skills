#!/usr/bin/env python3
# balance.py - keep every machine busy until the last frame of a farm render (built for the Aakhri anime render, 2026-11-21:
# the finish moved from ~14:20 to 13:32). Reads farm.env (FARM_ENV, default ./farm.env). Run in the background next to
# farm_watch.sh; its exit (0 = every frame local, nothing running) is the wake-up for assemble.sh.
#   * Free VM slot (fewer than SLOTS jobs on a VM) or idle Mac: take the tail of the job with the longest time left.
#     A tail taken from ANOTHER machine is reserved on the owner VM with empty placeholder files (Blender's
#     no-overwrite skips them); a second job on the SAME VM needs no reservation (the first job skips frames the
#     second has already written when it gets there).
#   * 100-frame groups split between machines (the watcher only pulls groups one VM holds whole) are pulled into a
#     temp folder once every frame exists somewhere, and only real frames (> 20 KB) are copied across.
#   * Exits 0 when every frame is local and nothing is running; leftovers no machine holds are rendered on the Mac.
import os, re, subprocess, sys, time, shutil
CB = os.path.expanduser("~/.claude/skills/colab-blender/scripts/cb.py")
def _env():
    keys = "FILM PUSH BLEND MAC_BLEND MAC_OUT SAMPLES TOTAL SESSIONS".split()
    out = subprocess.run(["zsh", "-c", "source %s; " % os.path.abspath(os.environ.get("FARM_ENV", "farm.env")) +
                          "; ".join('echo "%s=$%s"' % (k, k) for k in keys)], capture_output=True, text=True, check=True).stdout
    return dict(l.split("=", 1) for l in out.splitlines() if "=" in l)
E = _env()
P = E["FILM"]; FR = E["PUSH"] + "/frames"; MAC = E["MAC_OUT"]; PUSH = E["PUSH"]; BLEND = E["BLEND"]
MAC_BLEND = E["MAC_BLEND"]; SAMPLES = int(E["SAMPLES"]); HERE = os.path.dirname(os.path.abspath(__file__))
RR = os.path.join(os.path.dirname(HERE), "render_range.py")
TMP = P + "/sweep_tmp_bal"; BL = "/Applications/Blender.app/Contents/MacOS/Blender"
TOTAL = int(E["TOTAL"]); VMS = E["SESSIONS"].split(); SLOTS = int(os.environ.get("SLOTS", 3))
MAC_RATE = float(os.environ.get("MAC_RATE", 8.0)); JOB_RATE = float(os.environ.get("JOB_RATE", 9.5)); TICK = 150
os.makedirs(FR, exist_ok=True); os.makedirs(MAC, exist_ok=True)
LOG = open(P + "/balance.log", "a", buffering=1)
def log(*a): LOG.write(time.strftime("%H:%M:%S ") + " ".join(str(x) for x in a) + "\n")

def ranges(nums):
    out, nums = [], sorted(nums)
    for n in nums:
        if out and n == out[-1][1] + 1: out[-1][1] = n
        else: out.append([n, n])
    return out
def unranges(txt):
    s = set()
    for part in filter(None, txt.split(",")):
        a, b = (part.split("-") + [part])[:2]; s.update(range(int(a), int(b) + 1))
    return s

REMOTE = r"""python3 - <<'EOF'
import os, re, subprocess
F = "%(FR)s"
ps = subprocess.run(["pgrep", "-fa", "[b]lender -b %(BLEND)s"], capture_output=True, text=True).stdout
jobs = sorted(set((int(a), int(b)) for a, b in re.findall(r"-s (\d+) -e (\d+)", ps)))
names = set(os.listdir(F)) if os.path.isdir(F) else set()
def rg(nums):
    out = []
    for n in sorted(nums):
        if out and n == out[-1][1] + 1: out[-1][1] = n
        else: out.append([n, n])
    return ",".join("%%d-%%d" %% (a, b) for a, b in out)
real = [int(n[:5]) for n in names if n.endswith(".jpg") and os.path.getsize(os.path.join(F, n)) > 20000]
print("REAL " + rg(real))
for a, b in jobs:
    print("JOB %%d %%d %%s" %% (a, b, rg(f for f in range(a, b + 1) if "%%05d.jpg" %% f not in names)))
print("QEND")
EOF""" % {"FR": FR, "BLEND": BLEND}

def cb(vm, cmd, t=120):
    try:
        r = subprocess.run(["python3", CB, "sh", cmd], env=dict(os.environ, CB_SESSION=vm), capture_output=True, text=True, timeout=t)
        return r.stdout
    except subprocess.TimeoutExpired:
        return ""

def query(vm):
    out = cb(vm, REMOTE)
    if "QEND" not in out: return None
    real, jobs = set(), []
    for line in out.splitlines():
        if line.startswith("REAL "): real = unranges(line[5:].strip())
        elif line.startswith("JOB "):
            p = line.split(" "); jobs.append((int(p[1]), int(p[2]), unranges(p[3] if len(p) > 3 else "")))
    return {"real": real, "jobs": jobs}

def local_real():
    have = set()
    for d in (FR, MAC):
        for n in os.listdir(d):
            if n.endswith(".jpg") and os.path.getsize(os.path.join(d, n)) > 20000: have.add(int(n[:5]))
    return have

def mac_busy():
    return subprocess.run(["pgrep", "-f", "[r]ender_range.py"], capture_output=True).returncode == 0

def mac_render(spans):          # spans: [(a, b), ...] rendered one after another, detached from this script
    chain = "; ".join("%s -b %s --python %s -- %s 100 %d %d %d" % (BL, MAC_BLEND, RR, MAC, SAMPLES, a, b) for a, b in spans)
    subprocess.Popen(["caffeinate", "-i", "zsh", "-c", chain], cwd=os.path.dirname(MAC_BLEND), stdout=open(P + "/mac_steal.log", "a"),
                     stderr=subprocess.STDOUT, start_new_session=True)

def reserve(vm, a, b):          # empty placeholders on the owner VM so its job skips [a, b]
    out = cb(vm, "cd %s && n=0; for f in $(seq %d %d); do x=$(printf %%05d.jpg $f); [ -e $x ] || { touch $x; n=$((n+1)); }; done; echo RESERVED $n" % (FR, a, b))
    m = re.search(r"RESERVED (\d+)", out); return int(m.group(1)) if m else -1

def pull_group(vm, g, have):
    d = os.path.join(TMP, vm); shutil.rmtree(d, ignore_errors=True); os.makedirs(d, exist_ok=True)
    try:
        subprocess.run(["python3", CB, "pull", PUSH, "--to", d, "--only", "frames/%03d??.jpg" % g],
                       env=dict(os.environ, CB_SESSION=vm), capture_output=True, timeout=600)
    except subprocess.TimeoutExpired:
        return 0
    n = 0
    for root, _, files in os.walk(d):
        for f in files:
            src = os.path.join(root, f)
            if f.endswith(".jpg") and os.path.getsize(src) > 20000 and int(f[:5]) not in have:
                shutil.copy2(src, os.path.join(FR, f)); n += 1
    shutil.rmtree(d, ignore_errors=True); return n

def reap():                     # timed-out cb.py calls leave their `colab exec` child running and the kernel busy
    out = subprocess.run(["ps", "-eo", "pid,etime,command"], capture_output=True, text=True).stdout
    for line in out.splitlines():
        if not any("colab exec -s %s" % v in line for v in VMS): continue
        pid, et = line.split()[:2]; d, _, hms = et.rpartition("-"); parts = [int(x) for x in hms.split(":")]
        sec = (int(d) * 86400 if d else 0) + sum(v * 60 ** i for i, v in enumerate(reversed(parts)))
        if sec > 900:
            try: os.kill(int(pid), 15); log("reaped stale colab exec", pid, et)
            except OSError: pass

rate, prev, nsteal, mac_spans, last_q = {}, {}, 0, [], {}
log("START")
if "--dry" in sys.argv:
    for vm in VMS:
        r = query(vm); print(vm, None if r is None else ("real %d" % len(r["real"]), [(a, b, len(m), ranges(m)[:3]) for a, b, m in r["jobs"]]))
    print("local", len(local_real()), "mac busy", mac_busy()); sys.exit(0)
while True:
    reap(); now = time.time(); q = {}
    for vm in VMS:
        r = query(vm)
        if r is None: log(vm, "query failed")
        else: q[vm] = r; last_q[vm] = r
    have = local_real()
    # effective work per running job: a second job on the same VM owns everything from its start upward
    work = []
    for vm, r in q.items():
        starts = sorted(a for a, b, _ in r["jobs"])
        for a, b, miss in r["jobs"]:
            hi = min([s - 1 for s in starts if s > a] + [b])
            m = sorted(f for f in miss if a <= f <= hi)
            key = (vm, a, b)
            if key in prev:
                dt = (now - prev[key][0]) / 60; done = prev[key][1] - len(m)
                if dt > 0.5 and 0 < done / dt < 60: rate[key] = 0.6 * rate.get(key, JOB_RATE) + 0.4 * done / dt
            prev[key] = (now, len(m)); rr = rate.get(key, JOB_RATE)
            work.append({"vm": vm, "a": a, "b": b, "miss": m, "rate": rr, "eta": len(m) / rr})
    log("jobs", " ".join("%s:%d-%d left %d eta %.0fm" % (w["vm"][-1], w["a"], w["b"], len(w["miss"]), w["eta"]) for w in work),
        "| local", len(have), "| mac", "busy" if mac_busy() else "idle")
    # free VM slots steal from the longest job anywhere
    for vm, r in q.items():
        free = SLOTS - len(r["jobs"])
        for _ in range(max(0, free)):
            cand = [w for w in work if len(w["miss"]) >= 120 and w["eta"] > 10]
            if not cand: break
            w = max(cand, key=lambda w: w["eta"]); k = len(w["miss"]) // 2
            s, e = w["miss"][-k], w["miss"][-1]
            if w["vm"] != vm:
                n = reserve(w["vm"], s, e)
                if n < 0: log("reserve failed", w["vm"], s, e); break
            nsteal += 1; name = "bal%d" % nsteal
            subprocess.run([os.path.join(HERE, "farm_job.sh"), vm, name, str(s), str(e)], cwd=P, capture_output=True, timeout=150,
                           env=dict(os.environ, FARM_ENV=os.path.abspath(os.environ.get("FARM_ENV", "farm.env"))))
            log("VM", vm, "takes", s, e, "from", w["vm"], "%d-%d" % (w["a"], w["b"]))
            w["miss"] = w["miss"][:-k]; w["eta"] = len(w["miss"]) / w["rate"]; prev[(w["vm"], w["a"], w["b"])] = (now, len(w["miss"]))
    # idle Mac steals a share sized so both finish together
    if not mac_busy():
        cand = [w for w in work if len(w["miss"]) >= 80 and w["eta"] > 10]
        if cand:
            w = max(cand, key=lambda w: w["eta"]); k = int(len(w["miss"]) * MAC_RATE / (w["rate"] + MAC_RATE))
            s, e = w["miss"][-k], w["miss"][-1]
            n = reserve(w["vm"], s, e)
            if n >= 0:
                mac_render([(s, e)]); log("MAC takes", s, e, "from", w["vm"], "%d-%d" % (w["a"], w["b"]), "reserved", n)
                w["miss"] = w["miss"][:-k]; prev[(w["vm"], w["a"], w["b"])] = (now, len(w["miss"]))
            else: log("reserve failed", w["vm"], s, e)
    # split groups: complete across machines but not local -> pull the VM parts
    watcher = subprocess.run(["pgrep", "-f", "[f]arm_watch.sh"], capture_output=True).returncode == 0
    avail = {vm: r["real"] - have for vm, r in last_q.items()}
    union = set(have).union(*avail.values()) if avail else set(have)
    for g in range((TOTAL + 99) // 100):
        fr = set(range(g * 100, min(TOTAL, g * 100 + 100)))
        if fr <= have or not fr <= union: continue
        if watcher and any(fr <= last_q[vm]["real"] for vm in last_q): continue   # one VM holds it whole: the watcher pulls it
        for vm in last_q:
            if avail[vm] & fr: log("split group %03d from %s: %d frames" % (g, vm, pull_group(vm, g, have)))
        have = local_real()
    # finish: nothing running anywhere
    if len(q) == len(VMS) and not any(r["jobs"] for r in q.values()) and not mac_busy():
        have = local_real(); miss = [f for f in range(TOTAL) if f not in have]
        held = set().union(*(r["real"] for r in q.values()))
        if not miss: log("DONE all", TOTAL, "frames local"); sys.exit(0)
        nowhere = [f for f in miss if f not in held]
        if nowhere:
            spans = [tuple(x) for x in ranges(nowhere)]; log("LEFTOVER on Mac", len(nowhere), spans[:20]); mac_render(spans)
        for g in sorted({f // 100 for f in miss if f in held}):
            for vm in q:
                if q[vm]["real"] & set(range(g * 100, g * 100 + 100)) - have: log("final pull %03d from %s: %d" % (g, vm, pull_group(vm, g, have)))
            have = local_real()
    time.sleep(TICK)
