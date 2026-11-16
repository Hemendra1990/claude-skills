"""vm.py SESSION 'cmd' [timeout] : cb.py sh with a hard timeout (the colab client hangs sometimes)."""
import os, subprocess, sys
CB = os.path.expanduser("~/.claude/skills/colab-blender/scripts/cb.py")
s, cmd = sys.argv[1], sys.argv[2]
to = int(sys.argv[3]) if len(sys.argv) > 3 else 90
env = dict(os.environ, CB_SESSION=s)
try:
    r = subprocess.run(["python3", CB, "sh", cmd, "--timeout", str(to)], env=env, capture_output=True, text=True, timeout=to + 30)
    print(r.stdout[-3000:], r.stderr[-800:])
except subprocess.TimeoutExpired:
    print("TIMEOUT", s)
