"""Pull rendered frames from the Colab VMs until every frame 1..LAST is on the Mac. Runs forever-ish; prints one line per cycle.
pull_loop.py LAST session [session ...]"""
import glob, os, re, subprocess, sys, time
CB = os.path.expanduser("~/.claude/skills/colab-blender/scripts/cb.py")
ROOT = "/Users/hemendra/ufo-short"
LAST = int(sys.argv[1])
SESS = sys.argv[2:]


def sh(s, cmd, to=90):
    env = dict(os.environ, CB_SESSION=s)
    try:
        r = subprocess.run(["python3", CB, "sh", cmd, "--timeout", str(to)], env=env, capture_output=True, text=True, timeout=to + 30)
        return r.stdout
    except subprocess.TimeoutExpired:
        return ""


def local():
    return {int(os.path.basename(f)[:4]) for f in glob.glob(ROOT + "/frames/*.jpg") if os.path.getsize(f) > 20000}


while True:
    have = local()
    if all(i in have for i in range(1, LAST + 1)):
        print("ALL FRAMES HERE", len(have), flush=True)
        break
    for s in SESS:
        out = sh(s, "cd %s/frames 2>/dev/null && find . -name '*.jpg' -size +20k -mmin +0.2 | sort" % ROOT)
        remote = {int(m) for m in re.findall(r"\./(\d{4})\.jpg", out)}
        need = sorted(remote - have)
        if not need:
            continue
        groups = sorted({"%02d" % (i // 100) for i in need})
        for g in groups:
            env = dict(os.environ, CB_SESSION=s)
            try:
                subprocess.run(["python3", CB, "pull", ROOT, "--only", "frames/%s*.jpg" % g], env=env, capture_output=True, text=True, timeout=240)
            except subprocess.TimeoutExpired:
                subprocess.run(["pkill", "-f", "colab exec -s %s" % s])
        have = local()
        print(time.strftime("%H:%M:%S"), s, "pulled groups", len(groups), "local now", len(have), flush=True)
    time.sleep(60)
