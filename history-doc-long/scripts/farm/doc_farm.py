#!/usr/bin/env python3
"""doc_farm.py - shot-queue render farm for history-doc-long: several Colab VMs + the Mac.

Each machine takes whole shots from one queue (VMs the biggest, the Mac the smallest), renders JPEG q95 frames with
zackd's colab_render.py (resumable, placeholders), and a VM's frames are pulled the moment its shot ends.
A keepalive pings every VM every 3 min (Colab reclaims kernels that look idle ~25 min, even with detached renders).
A VM that fails 3 pings in a row is declared lost: its shot goes back in the queue and the worker starts a fresh VM
(up to --revives times). Stale `colab exec` clients older than 20 min are reaped (they pile up and block new calls).

QUEUE.json:
  {"push_dir": "/Users/hemendra/harrison-long/blender",          # pushed once per VM, mirrored paths
   "exclude": ["renders", "farm_out", "previz/out", "*.blend1"],
   "out_dir": "/Users/hemendra/harrison-long/blender/renders",    # final frames: out_dir/<shot>/####.jpg
   "shots": [{"id": "c05_h4_explode", "blend": "/Users/hemendra/harrison-long/blender/shots/c05.blend",
              "start": 1, "end": 288, "s_per_frame": 2.0, "mac_ok": true}]}
Usage:
  doc_farm.py QUEUE.json --vms hl1:L4,hl2:L4 [--mac] [--revives 2]      # runs until every shot is done
  doc_farm.py QUEUE.json --status                                       # state table only
State: out_dir/FARM_STATE.json, log out_dir/farm.log. Re-running resumes: shots with every frame on the Mac are done.
Stop VMs afterwards: CB_SESSION=hl1 cb.py down (the farm does it itself when the queue is empty).
"""
import argparse, json, os, re, subprocess, sys, threading, time

CB = os.path.expanduser("~/.claude/skills/colab-blender/scripts/cb.py")
RENDER_PY = os.path.expanduser("~/.claude/skills/zackd-3d-shorts/scripts/tools/colab_render.py")
BLENDER = "/Applications/Blender.app/Contents/MacOS/Blender"
LOCK = threading.Lock()


def now():
    return time.strftime("%H:%M:%S")


class Farm:
    def __init__(self, qpath):
        self.qpath = qpath
        self.q = json.load(open(qpath))
        self.out = self.q["out_dir"]
        os.makedirs(self.out, exist_ok=True)
        self.state_path = os.path.join(self.out, "FARM_STATE.json")
        self.state = json.load(open(self.state_path)) if os.path.exists(self.state_path) else {}
        self.logf = open(os.path.join(self.out, "farm.log"), "a")
        for s in self.q["shots"]:
            st = self.state.get(s["id"], {})
            if self.frames_done(s) >= s["end"] - s["start"] + 1:
                st = {"status": "done", "machine": st.get("machine", "?")}
            else:  # frames missing (a re-render, or a lost pull): always pending
                st = {"status": "pending"}
            self.state[s["id"]] = st
        self.save()

    def log(self, msg):
        line = f"{now()} {msg}"
        print(line, flush=True)
        self.logf.write(line + "\n"); self.logf.flush()

    def save(self):
        json.dump(self.state, open(self.state_path, "w"), indent=1)

    def frames_done(self, s):
        d = os.path.join(self.out, s["id"])
        if not os.path.isdir(d):
            return 0
        return sum(1 for f in os.listdir(d) if f.endswith(".jpg") and os.path.getsize(os.path.join(d, f)) > 20000)

    def claim(self, machine, mac=False):
        with LOCK:
            todo = [s for s in self.q["shots"] if self.state[s["id"]]["status"] == "pending" and (not mac or s.get("mac_ok", True))]
            if not todo:
                return None
            cost = lambda s: (s["end"] - s["start"] + 1) * s.get("s_per_frame", 2.0)
            s = min(todo, key=cost) if mac else max(todo, key=cost)
            self.state[s["id"]] = {"status": "running", "machine": machine, "since": now()}
            self.save()
            return s

    def finish(self, s, machine, ok, note=""):
        with LOCK:
            self.state[s["id"]] = {"status": "done", "machine": machine} if ok else {"status": "pending", "last_fail": f"{machine} {note}"}
            self.save()
        self.log(f"{machine}: {s['id']} {'DONE' if ok else 'RETRY'} {note}")

    def remaining(self):
        return [k for k, v in self.state.items() if v["status"] != "done"]


def run(cmd, env=None, timeout=None):
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, env=env)
        return p.returncode, (p.stdout or "") + (p.stderr or "")
    except subprocess.TimeoutExpired:
        return 124, "timeout"


def cb(session, *args, timeout=120):
    env = dict(os.environ, CB_SESSION=session)
    return run(["python3", CB, *args], env=env, timeout=timeout)


class VM(threading.Thread):
    def __init__(self, farm, name, gpu, revives):
        super().__init__(daemon=True)
        self.f, self.name, self.gpu, self.revives = farm, name, gpu, revives
        self.alive = False
        self.fails = 0

    def boot(self):
        gpus = [self.gpu] + (["L4"] if self.gpu != "L4" else [])
        rc0, st0 = cb(self.name, "status", timeout=120)   # reuse a live VM whose Blender already answers
        if rc0 == 0 and "pong" in st0:
            self.f.log(f"{self.name}: VM already up, Blender answers; skipping setup")
            gpus = []
        for g in gpus:
            self.f.log(f"{self.name}: up --gpu {g}")
            rc, out = cb(self.name, "up", "--gpu", g, timeout=900)
            if rc != 0:  # `colab exec` can hang after the VM is ready: trust a Blender ping
                rc2, st = cb(self.name, "status", timeout=120)
                if rc2 == 0 and "pong" in st:
                    self.f.log(f"{self.name}: up hung but Blender answers; continuing")
                    rc = 0
            if rc == 0:
                self.gpu = g
                break
            self.f.log(f"{self.name}: up failed ({g}) {out[-300:]}")
        else:
            if gpus:
                return False
        q = self.f.q
        os.makedirs(os.path.join(q["push_dir"], "_farm"), exist_ok=True)
        subprocess.run(["cp", RENDER_PY, os.path.join(q["push_dir"], "_farm", "colab_render.py")])
        ex = []
        for e in q.get("exclude", []):
            ex += [e]
        rc, out = cb(self.name, "push", q["push_dir"], "--exclude", *ex, timeout=3600) if ex else cb(self.name, "push", q["push_dir"], timeout=3600)
        if rc:
            self.f.log(f"{self.name}: push failed {out[-300:]}")
            return False
        self.alive, self.fails = True, 0
        self.f.log(f"{self.name}: ready ({self.gpu})")
        return True

    def ping(self):
        rc, _ = cb(self.name, "sh", "echo ka", timeout=60)
        self.fails = 0 if rc == 0 else self.fails + 1
        if self.fails >= 3 and self.alive:
            self.alive = False
            self.f.log(f"{self.name}: LOST (3 failed pings)")

    def render(self, s):
        q = self.f.q
        vout = os.path.join(q["push_dir"], "farm_out", s["id"])
        job = "farm_" + re.sub(r"[^A-Za-z0-9_]", "_", s["id"])
        cmd = (f"mkdir -p {vout} && blender -b {s['blend']} --python /content/_cb/cb_gpu.py "
               f"--python {q['push_dir']}/_farm/colab_render.py -s {s['start']} -e {s['end']} -a -- {vout}")
        rc, out = cb(self.name, "bg", job, cmd, "--cwd", q["push_dir"], timeout=300)
        if rc:
            return False, "bg start failed"
        n_total = s["end"] - s["start"] + 1
        budget = n_total * s.get("s_per_frame", 2.0) * 4 + 900
        t0, last_n, last_t = time.time(), -1, time.time()
        while time.time() - t0 < budget:
            time.sleep(60)
            if not self.alive:
                return False, "vm lost"
            rc, out = cb(self.name, "sh", f"cat /content/_logs/{job}.rc 2>/dev/null || echo NA; "
                                         f"find {vout} -name '*.jpg' -size +20k | wc -l", timeout=90)
            if rc:
                continue
            lines = [l.strip() for l in out.splitlines() if l.strip() and not l.startswith("[cb]") and "__CB_RC__" not in l]
            try:
                rcv, n = lines[-2], int(lines[-1])
            except (IndexError, ValueError):
                continue
            if n != last_n:
                last_n, last_t = n, time.time()
            if rcv != "NA":
                break
            if time.time() - last_t > max(900, 20 * s.get("s_per_frame", 2.0)):
                return False, f"stalled at {n}/{n_total}"
        rc, out = cb(self.name, "pull", vout, "--to", os.path.join(self.f.out, s["id"]), "--all", "--only", "*.jpg", timeout=3600)
        got = self.f.frames_done(s)
        return got >= n_total, f"{got}/{n_total} frames pulled"

    def run(self):
        boots = 0
        while self.f.remaining():
            if not self.alive:
                if boots > self.revives:
                    self.f.log(f"{self.name}: giving up after {boots} boots")
                    return
                boots += 1
                if not self.boot():
                    time.sleep(120)
                    continue
            s = self.f.claim(self.name)
            if s is None:
                if all(v["status"] == "done" for v in self.f.state.values()):
                    break
                time.sleep(60)
                continue
            self.f.log(f"{self.name}: start {s['id']} ({s['end'] - s['start'] + 1} frames)")
            ok, note = self.render(s)
            self.f.finish(s, self.name, ok, note)
        cb(self.name, "down", timeout=300)
        self.f.log(f"{self.name}: stopped (queue empty)")


class Mac(threading.Thread):
    def __init__(self, farm):
        super().__init__(daemon=True)
        self.f = farm

    def run(self):
        while self.f.remaining():
            s = self.f.claim("mac", mac=True)
            if s is None:
                if all(v["status"] == "done" for v in self.f.state.values()):
                    return
                time.sleep(60)
                continue
            out = os.path.join(self.f.out, s["id"])
            self.f.log(f"mac: start {s['id']}")
            rc, txt = run([BLENDER, "-b", s["blend"], "--python", RENDER_PY, "-s", str(s["start"]), "-e", str(s["end"]), "-a", "--", out],
                          timeout=int((s["end"] - s["start"] + 1) * s.get("s_per_frame", 2.0) * 8 + 900))
            got = self.f.frames_done(s)
            self.f.finish(s, "mac", got >= s["end"] - s["start"] + 1, f"{got} frames, rc {rc}")


def keepalive(farm, vms):
    while farm.remaining():
        for v in vms:
            if v.alive:
                v.ping()
        reap()
        farm.log("status " + " ".join(f"{k}:{v['status'][0]}" for k, v in sorted(farm.state.items())))
        time.sleep(180)


def etime_s(t):
    """macOS ps etime: [[dd-]hh:]mm:ss -> seconds (macOS has no etimes)."""
    d, _, t = t.rpartition("-")
    parts = [int(x) for x in t.split(":")]
    while len(parts) < 3:
        parts.insert(0, 0)
    return (int(d) if d else 0) * 86400 + parts[0] * 3600 + parts[1] * 60 + parts[2]


def reap(max_age_s=540):
    rc, out = run(["ps", "-axo", "pid=,etime=,command="], timeout=30)
    for line in out.splitlines():
        parts = line.split(None, 2)
        if len(parts) == 3 and "colab" in parts[2] and " exec" in parts[2]:
            try:
                age = etime_s(parts[1])
            except ValueError:
                continue
            if age > max_age_s:
                run(["kill", parts[0]])


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("queue"); ap.add_argument("--vms", default=""); ap.add_argument("--mac", action="store_true")
    ap.add_argument("--revives", type=int, default=2); ap.add_argument("--status", action="store_true")
    a = ap.parse_args()
    farm = Farm(a.queue)
    if a.status:
        for k, v in sorted(farm.state.items()):
            print(f"{k:28s} {v}")
        sys.exit(0)
    vms = [VM(farm, n, g, a.revives) for n, g in (x.split(":") for x in a.vms.split(",") if x)]
    workers = vms + ([Mac(farm)] if a.mac else [])
    for w in workers:
        w.start()
        time.sleep(5)
    threading.Thread(target=keepalive, args=(farm, vms), daemon=True).start()
    while any(w.is_alive() for w in workers) and farm.remaining():
        time.sleep(30)
    farm.log("FARM DONE" if not farm.remaining() else f"FARM STOPPED, left: {farm.remaining()}")
    for v in vms:
        cb(v.name, "down", timeout=300)
