#!/usr/bin/env python3
"""cb.py - run Blender work on a Google Colab GPU VM from this Mac (a thin wrapper over Google's `colab` CLI).

  cb.py up [--gpu L4|T4|A100|G4|H100|cpu] [--high-mem]   start (or reuse) the session (default L4), install Blender, start bl_server
  cb.py status                       session hardware + Blender server ping
  cb.py push LOCAL_DIR [--to DIR] [--exclude PAT ...]    copy a folder to the VM (default: SAME absolute path)
  cb.py pull REMOTE_DIR [--to DIR] [--only GLOB ...] [--all]  copy back files created/changed on the VM since the push
  cb.py sh "CMD" [--cwd DIR] [--timeout S]               run a shell command on the VM, stream output, exit with its code
  cb.py py SCRIPT.py [ARGS ...]      run a pushed Python script on the VM in its own folder (bl.py calls hit the VM Blender)
  cb.py bl FILE.py | -c "CODE"       execute code in the VM's Blender server (same as bl.py locally)
  cb.py serve [BLEND]                (re)start the VM Blender server with BLEND open (path on the VM)
  cb.py job NAME "CMD" [--cwd DIR]   run detached on the VM and follow it to the end (use for anything over ~1 min:
                                     a silent `sh` loses its websocket); exits with the job's code
  cb.py bg NAME "CMD" [--cwd DIR]    start a long job detached; cb.py log NAME [-f] follows it; cb.py kill NAME stops it
  cb.py url | usage | down           browser URL for the runtime, compute units, stop the VM (stop it when done!)

Paths are mirrored: a folder pushed from /Users/hemendra/x lands at /Users/hemendra/x on the VM, so scripts with
absolute paths (blender_build.py, export.py ...) run unchanged. The session name defaults to kevit-blender
(env CB_SESSION). Needs `colab` signed in once (run `colab sessions` in a Terminal and paste the code).
"""
import argparse, base64, fnmatch, hashlib, json, os, re, shutil, subprocess, sys, tempfile, time

HERE = os.path.dirname(os.path.abspath(__file__))
SESSION = os.environ.get("CB_SESSION", "kevit-blender")
COLAB = shutil.which("colab") or os.path.expanduser("~/.local/bin/colab")
LOCAL_BLENDER = "/Applications/Blender.app/Contents/MacOS/Blender"
CB_DIR = "/content/_cb"          # our scripts on the VM
XFER = "/content/_xfer"          # transfer parts + push stamps
LOGS = "/content/_logs"
CHUNK = 40 * 2**20               # `colab upload` sends one base64 PUT per file: keep parts modest
DEFAULT_EXCLUDES = ["*.blend1", "__pycache__", ".git", "node_modules", ".DS_Store", "*.mp4", "*.mov", "out_*/frames"]


# ---------------------------------------------------------------- colab CLI plumbing
def colab(*args, capture=True, check=True, timeout=None):
    p = subprocess.run([COLAB, *args], stdin=subprocess.DEVNULL, capture_output=capture, text=True, timeout=timeout)
    if check and p.returncode:
        msg = (p.stderr or "") + (p.stdout or "")
        if "authorization code" in msg or "EOF" in msg:
            sys.exit("colab is not signed in: run `colab sessions` in a Terminal, open the URL, paste the code back.")
        sys.exit(f"colab {' '.join(args)} failed ({p.returncode}):\n{msg[-3000:]}")
    return p


def remote_py(code, timeout=0, capture=False, env=None, watchdog=0):
    """Run Python in the session kernel, streaming output. A line __CB_RC__=N sets the return code."""
    args = [COLAB, "exec", "-s", SESSION, "--timeout", str(timeout)]
    for k, v in (env or {}).items():
        args += ["--env", f"{k}={v}"]
    # every snippet ends with the marker, also after an exception or sys.exit, so we never depend on the CLI's own end
    wrapped = (
        "import traceback as _cb_tb\n"
        "try:\n"
        f"    exec(compile({code!r}, '<cb>', 'exec'), globals())\n"
        "    _cb_rc = 0\n"
        "except SystemExit as _cb_e:\n"
        "    _cb_rc = _cb_e.code if isinstance(_cb_e.code, int) else (0 if _cb_e.code is None else 1)\n"
        "    if _cb_e.code is not None and not isinstance(_cb_e.code, int): print(_cb_e.code)\n"
        "except BaseException:\n"
        "    _cb_tb.print_exc(); _cb_rc = 1\n"
        "print('__CB_RC__=%d' % _cb_rc, flush=True)\n"
    )
    p = subprocess.Popen(args, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    p.stdin.write(wrapped)
    p.stdin.close()
    out, rc = [], None
    # watchdog: `colab exec` sometimes never connects or never prints (2026-11-14: several calls hung for 10+ min with no
    # output). With a deadline, a silent client is killed and the caller gets TimeoutError instead of waiting forever.
    timer = None
    if watchdog:
        import threading
        timer = threading.Timer(watchdog, p.kill)
        timer.daemon = True
        timer.start()
    for line in p.stdout:
        m = re.search(r"__CB_RC__=(-?\d+)", line)
        if m:
            # the marker is the last thing our code prints; the CLI sometimes misses the kernel's idle message and
            # then waits forever (seen 2026-11-13 on an L4), so stop reading here and close the client ourselves
            rc = int(m.group(1))
            break
        out.append(line)
        if not capture:
            sys.stdout.write(line)
            sys.stdout.flush()
    if rc is not None:
        try:
            prc = p.wait(timeout=10)
        except subprocess.TimeoutExpired:
            p.kill()
            prc = 0
    else:
        prc = p.wait()
    if timer:
        timer.cancel()
        if rc is None and prc and prc < 0:
            raise TimeoutError("colab exec gave no result within %ss" % watchdog)
    text = "".join(out)
    if "authorization code" in text:
        sys.exit("colab is not signed in: run `colab sessions` in a Terminal, open the URL, paste the code back.")
    return (rc if rc is not None else prc), text


def retried(fn, what, tries=4):
    """Run fn() with up to `tries` attempts; a TimeoutError from the exec watchdog triggers a retry, and after the
    second miss the session kernel is restarted (a kernel left BUSY by a hung exec queues every later call)."""
    for attempt in range(tries):
        try:
            return fn()
        except TimeoutError:
            print(f"[cb] {what} timed out, retrying ({attempt + 1})", flush=True)
            if attempt >= 1:
                print("[cb] restarting the session kernel", flush=True)
                colab("restart-kernel", "-s", SESSION, check=False, timeout=120)
    sys.exit(f"[cb] {what} failed after {tries} attempts")



def remote_sh(cmd, cwd="/content", timeout=0, capture=False, watchdog=0):
    code = (
        "import subprocess, os\n"
        f"os.makedirs({cwd!r}, exist_ok=True)\n"
        f"_p = subprocess.Popen({cmd!r}, shell=True, executable='/bin/bash', cwd={cwd!r}, stdout=subprocess.PIPE, "
        "stderr=subprocess.STDOUT, text=True, bufsize=1)\n"
        "for _l in _p.stdout: print(_l, end='', flush=True)\n"
        "print('__CB_RC__=%d' % _p.wait(), flush=True)\n"
    )
    return remote_py(code, timeout=timeout, capture=capture, watchdog=watchdog)


def must(rc_out, what):
    rc, out = rc_out
    if rc:
        sys.exit(f"{what} failed (exit {rc})\n{out[-3000:]}")
    return out


def rel(path):                    # contents-API path for colab upload/download
    return path.lstrip("/")


def upload_file(local, remote):
    colab("upload", "-s", SESSION, local, rel(remote), timeout=900)


def download_file(remote, local):
    colab("download", "-s", SESSION, rel(remote), local)


def stamp_path(remote_dir):
    return f"{XFER}/stamp_{hashlib.md5(remote_dir.encode()).hexdigest()[:12]}"


# ---------------------------------------------------------------- commands
def local_blender_version():
    try:
        line = subprocess.run([LOCAL_BLENDER, "--version"], capture_output=True, text=True).stdout.splitlines()[0]
        return re.search(r"(\d+\.\d+\.\d+)", line).group(1)
    except Exception:
        return "5.2.2"


def session_alive():
    p = colab("status", "-s", SESSION, check=False, timeout=120)
    txt = (p.stdout or "") + (p.stderr or "")
    return p.returncode == 0 and "not found" not in txt.lower() and "no session" not in txt.lower(), txt


def cmd_up(a):
    alive, txt = session_alive()
    if alive:
        print(f"[cb] session {SESSION} already running")
    else:
        args = ["new", "-s", SESSION]
        if a.gpu.lower() != "cpu":
            args += ["--gpu", a.gpu.upper()]
        if a.high_mem:
            args.append("--high-mem")
        print(f"[cb] creating session {SESSION} ({a.gpu}{' high-mem' if a.high_mem else ''}) ...")
        colab(*args, capture=False, timeout=900)
    must(remote_sh(f"mkdir -p {CB_DIR} {XFER} {LOGS}", capture=True), "mkdir")
    for f in ("vm_setup.py", "bl_server.py", "cb_gpu.py", "gl_probe.py", "smoke.py", "still_glb.py"):
        upload_file(os.path.join(HERE, f), f"{CB_DIR}/{f}")
    bv = local_blender_version()
    print(f"[cb] installing Blender {bv} (same as this Mac) + kit packages ...")
    rc, out = remote_py(open(os.path.join(HERE, "vm_setup.py")).read(), env={"BLENDER_VERSION": bv})
    if rc or "[vm_setup]" not in out:
        sys.exit("vm_setup failed")
    cmd_serve(argparse.Namespace(blend=None))
    print(colab("usage", check=False).stdout.strip())


def ping(timeout=5):
    code = (
        "import socket, json\n"
        "try:\n"
        f"    s = socket.create_connection(('127.0.0.1', 9876), timeout={timeout}); s.sendall(b'{{\"type\": \"ping\"}}')\n"
        "    print(s.recv(65536).decode()); s.close(); print('__CB_RC__=0')\n"
        "except Exception as e:\n"
        "    print('DOWN', e); print('__CB_RC__=1')\n"
    )
    return remote_py(code, timeout=60, capture=True)


def cmd_serve(a):
    # never `pkill -f bl_server.py` here: the pattern matches this very shell's command line and kills it
    blend = f" {sh_quote(a.blend)}" if a.blend else ""
    pid, log = f"{LOGS}/bl_server.pid", f"{LOGS}/bl_server.log"
    remote_sh(f"if [ -f {pid} ]; then kill $(cat {pid}) 2>/dev/null; sleep 2; fi; "
              f"setsid nohup blender -b{blend} --python {CB_DIR}/bl_server.py > {log} 2>&1 < /dev/null & echo $! > {pid}; "
              f"for i in $(seq 120); do grep -q listening {log} && break; kill -0 $(cat {pid}) 2>/dev/null || break; sleep 1; done",
              capture=True)
    rc, out = ping()
    if rc == 0:
        print("[cb] Blender server up: " + out.strip())
        return
    print(remote_sh(f"tail -40 {log}", capture=True)[1])
    sys.exit("Blender server did not start")


def cmd_status(a):
    alive, txt = session_alive()
    print(txt.strip())
    if alive:
        rc, out = ping()
        print("[cb] blender server: " + out.strip())


def cmd_push(a):
    src = os.path.abspath(a.local)
    dst = a.to or src
    excludes = DEFAULT_EXCLUDES + (a.exclude or [])
    tmp = tempfile.mkdtemp(prefix="cb_push_")
    tgz = os.path.join(tmp, "push.tgz")
    targs = ["tar", "-czf", tgz] + [f"--exclude={e}" for e in excludes] + ["-C", src, "."]
    subprocess.run(targs, check=True, env=dict(os.environ, COPYFILE_DISABLE="1"))
    size = os.path.getsize(tgz)
    parts = split(tgz, tmp)
    print(f"[cb] push {src} -> {dst}: {size / 2**20:.1f} MB in {len(parts)} part(s)")
    t0 = time.time()
    tag = f"push_{int(time.time())}"
    # parts go up in parallel: one `colab upload` runs at ~1.5 MB/s, several at once add up
    from concurrent.futures import ThreadPoolExecutor
    def up(ip):
        i, part = ip
        for attempt in range(3):
            try:
                return upload_file(part, f"{XFER}/{tag}.{i:03d}")
            except BaseException:           # colab() exits on failure; a stuck upload times out
                if attempt == 2:
                    raise
                time.sleep(5)
    with ThreadPoolExecutor(int(os.environ.get("CB_PUSH_JOBS", "6"))) as ex:
        list(ex.map(up, enumerate(parts)))
    must(remote_sh(f"mkdir -p {dst!r} && cat {XFER}/{tag}.* | tar -xzf - -C {dst!r} && rm -f {XFER}/{tag}.* "
                   f"&& touch {stamp_path(dst)} && du -sh {dst!r}", capture=True), "unpack")
    shutil.rmtree(tmp, ignore_errors=True)
    print(f"[cb] pushed in {time.time() - t0:.0f}s ({size / 2**20 / max(time.time() - t0, 0.1):.1f} MB/s)")


def split(path, outdir):
    parts = []
    with open(path, "rb") as fh:
        i = 0
        while True:
            buf = fh.read(CHUNK)
            if not buf:
                break
            pp = os.path.join(outdir, f"part.{i:03d}")
            with open(pp, "wb") as o:
                o.write(buf)
            parts.append(pp)
            i += 1
    return parts


def cmd_pull(a):
    src = a.remote
    dst = os.path.abspath(a.to or src)
    only = a.only or []
    tag = f"pull_{int(time.time())}"
    code = (
        "import os, fnmatch, subprocess, json\n"
        f"src, stamp, only, all_ = {src!r}, {stamp_path(src)!r}, {only!r}, {a.all!r}\n"
        "t = os.path.getmtime(stamp) if (os.path.exists(stamp) and not all_) else 0\n"
        "files = []\n"
        "for root, dirs, fs in os.walk(src):\n"
        "    dirs[:] = [d for d in dirs if d not in ('__pycache__', '.git')]\n"
        "    for f in fs:\n"
        "        p = os.path.join(root, f); r = os.path.relpath(p, src)\n"
        "        if os.path.getmtime(p) <= t: continue\n"
        "        if only and not any(fnmatch.fnmatch(r, g) for g in only): continue\n"
        "        files.append(r)\n"
        f"lst = '{XFER}/{tag}.lst'\n"
        "open(lst, 'w').write('\\n'.join(files) + '\\n')\n"
        "if files:\n"
        f"    subprocess.run(f'tar -czf {XFER}/{tag}.tgz -C \"{{src}}\" -T {{lst}} && split -b {CHUNK} -d -a 3 {XFER}/{tag}.tgz {XFER}/{tag}.p. && rm {XFER}/{tag}.tgz', shell=True, check=True)\n"
        f"parts = sorted(p for p in os.listdir('{XFER}') if p.startswith('{tag}.p.'))\n"
        "print('CBJSON' + json.dumps({'files': files, 'parts': parts}))\n"
        "print('__CB_RC__=0')\n"
    )
    out = retried(lambda: must(remote_py(code, timeout=0, capture=True, watchdog=150), "pack"), "pack")
    info = json.loads(out.split("CBJSON", 1)[1].splitlines()[0])
    if not info["files"]:
        print("[cb] nothing new on the VM (use --all to pull everything)")
        return
    tmp = tempfile.mkdtemp(prefix="cb_pull_")
    t0 = time.time()
    for p in info["parts"]:
        download_file(f"{XFER}/{p}", os.path.join(tmp, p))
    os.makedirs(dst, exist_ok=True)
    cat = subprocess.Popen(f"cat {tmp}/{tag}.p.*", shell=True, stdout=subprocess.PIPE)
    subprocess.run(["tar", "-xzf", "-", "-C", dst], stdin=cat.stdout, check=True)
    cat.wait()
    remote_sh(f"rm -f {XFER}/{tag}.*", capture=True)
    size = sum(os.path.getsize(os.path.join(tmp, p)) for p in info["parts"])
    shutil.rmtree(tmp, ignore_errors=True)
    print(f"[cb] pulled {len(info['files'])} file(s), {size / 2**20:.1f} MB in {time.time() - t0:.0f}s -> {dst}")
    for f in info["files"][:40]:
        print("   " + f)
    if len(info["files"]) > 40:
        print(f"   ... {len(info['files']) - 40} more")


def cmd_sh(a):
    rc, _ = remote_sh(a.cmd, cwd=a.cwd, timeout=a.timeout)
    sys.exit(rc)


def cmd_py(a):
    script = os.path.abspath(a.script)
    rc, _ = remote_sh("python3 -u " + " ".join(map(sh_quote, [script] + a.args)), cwd=os.path.dirname(script))
    sys.exit(rc)


def sh_quote(s):
    import shlex
    return shlex.quote(s)


def cmd_bl(a):
    code = a.c if a.c is not None else open(a.file).read()
    b64 = base64.b64encode(json.dumps({"type": "execute_code", "params": {"code": code}}).encode()).decode()
    rcode = (
        "import socket, json, base64\n"
        "s = socket.create_connection(('127.0.0.1', 9876), timeout=3600)\n"
        f"s.sendall(base64.b64decode({b64!r}))\n"
        "buf = b''\n"
        "while True:\n"
        "    c = s.recv(1 << 20)\n"
        "    if not c: break\n"
        "    buf += c\n"
        "    try: r = json.loads(buf.decode()); break\n"
        "    except Exception: continue\n"
        "s.close()\n"
        "if r.get('status') == 'success':\n"
        "    print(r['result'].get('result', ''), end=''); print('__CB_RC__=0')\n"
        "else:\n"
        "    print('ERROR:', str(r.get('message', r))[:6000]); print('__CB_RC__=1')\n"
    )
    rc, _ = remote_py(rcode, timeout=0)
    sys.exit(rc)


def cmd_bg(a):
    # the exit code lands in NAME.rc when the job ends, so `log`/`job` can report it after any connection drop
    inner = f"{a.cmd}; echo $? > {LOGS}/{a.name}.rc"
    start = (f"if [ -f {LOGS}/{a.name}.pid ] && [ ! -f {LOGS}/{a.name}.rc ] && kill -0 $(cat {LOGS}/{a.name}.pid) 2>/dev/null; then "
             f"echo already running pid $(cat {LOGS}/{a.name}.pid); else "
             f"rm -f {LOGS}/{a.name}.rc; cd {sh_quote(a.cwd)} && setsid nohup bash -c {sh_quote(inner)} > {LOGS}/{a.name}.log 2>&1 < /dev/null & "
             f"echo $! > {LOGS}/{a.name}.pid; echo started pid $(cat {LOGS}/{a.name}.pid); fi")
    for attempt in range(4):        # a hung client is killed after 90 s; the check above makes a retry safe
        try:
            must(remote_sh(start, capture=True, watchdog=90), "bg")
            break
        except TimeoutError:
            print(f"[cb] start of {a.name} timed out, retrying ({attempt + 1})", flush=True)
            if attempt >= 1:
                # a kernel left BUSY by an earlier hung exec queues every new call (2026-11-14); restarting the kernel
                # does not touch setsid jobs, the Blender server or files
                print("[cb] restarting the session kernel", flush=True)
                colab("restart-kernel", "-s", SESSION, check=False, timeout=120)
    else:
        sys.exit(f"[cb] could not start {a.name}")


def poll(name, n=30):
    for attempt in range(5):                      # a dropped websocket only costs one poll
        try:
            rc, out = remote_sh(f"tail -n {n} {LOGS}/{name}.log; if [ -f {LOGS}/{name}.rc ]; then echo __RC__$(cat {LOGS}/{name}.rc); "
                                f"elif kill -0 $(cat {LOGS}/{name}.pid) 2>/dev/null; then echo __RUNNING__; else echo __RC__lost; fi",
                                capture=True, timeout=120, watchdog=150)
            if "__RC__" in out or "__RUNNING__" in out:
                return out
        except Exception:
            pass
        time.sleep(5)
    return "__RUNNING__"


def cmd_log(a):
    seen = ""
    while True:
        out = poll(a.name, a.n)
        body = "\n".join(l for l in out.splitlines() if not l.startswith("__RC__") and l != "__RUNNING__")
        new = body[len(seen):] if body.startswith(seen) else body
        if new.strip():
            print(new.rstrip(), flush=True)
        seen = body
        m = re.search(r"__RC__(\S+)", out)
        if not a.f or m:
            rc = m.group(1) if m else "running"
            print(f"[cb] {a.name}: {'exit ' + rc if m else 'running'}")
            return 0 if (m and rc == "0") or not m else 1
        time.sleep(a.every)


def cmd_job(a):
    """bg + follow: survives websocket drops, exits with the job's exit code."""
    cmd_bg(a)
    a.f, a.n = True, a.n
    sys.exit(cmd_log(a))


def cmd_kill(a):
    remote_sh(f"kill $(cat {LOGS}/{a.name}.pid) 2>/dev/null; pkill -P $(cat {LOGS}/{a.name}.pid) 2>/dev/null; echo killed")


def cmd_down(a):
    colab("stop", "-s", SESSION, capture=False, check=False)
    print(colab("usage", check=False).stdout.strip())


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    p = sp.add_parser("up"); p.add_argument("--gpu", default="L4"); p.add_argument("--high-mem", action="store_true")
    p.set_defaults(fn=cmd_up)
    sp.add_parser("status").set_defaults(fn=cmd_status)
    p = sp.add_parser("push"); p.add_argument("local"); p.add_argument("--to"); p.add_argument("--exclude", nargs="*")
    p.set_defaults(fn=cmd_push)
    p = sp.add_parser("pull"); p.add_argument("remote"); p.add_argument("--to"); p.add_argument("--only", nargs="*")
    p.add_argument("--all", action="store_true"); p.set_defaults(fn=cmd_pull)
    p = sp.add_parser("sh"); p.add_argument("cmd"); p.add_argument("--cwd", default="/content")
    p.add_argument("--timeout", type=float, default=0); p.set_defaults(fn=cmd_sh)
    p = sp.add_parser("py"); p.add_argument("script"); p.add_argument("args", nargs=argparse.REMAINDER)
    p.set_defaults(fn=cmd_py)
    p = sp.add_parser("bl"); p.add_argument("file", nargs="?"); p.add_argument("-c"); p.set_defaults(fn=cmd_bl)
    p = sp.add_parser("serve"); p.add_argument("blend", nargs="?"); p.set_defaults(fn=cmd_serve)
    p = sp.add_parser("bg"); p.add_argument("name"); p.add_argument("cmd"); p.add_argument("--cwd", default="/content")
    p.set_defaults(fn=cmd_bg)
    p = sp.add_parser("log"); p.add_argument("name"); p.add_argument("-f", action="store_true")
    p.add_argument("-n", type=int, default=30); p.add_argument("--every", type=float, default=15); p.set_defaults(fn=cmd_log)
    p = sp.add_parser("kill"); p.add_argument("name"); p.set_defaults(fn=cmd_kill)
    p = sp.add_parser("job"); p.add_argument("name"); p.add_argument("cmd"); p.add_argument("--cwd", default="/content")
    p.add_argument("-n", type=int, default=40); p.add_argument("--every", type=float, default=10); p.set_defaults(fn=cmd_job)
    sp.add_parser("url").set_defaults(fn=lambda a: print(colab("url", "-s", SESSION).stdout.strip()))
    sp.add_parser("usage").set_defaults(fn=lambda a: print(colab("usage").stdout.strip()))
    sp.add_parser("down").set_defaults(fn=cmd_down)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
