#!/usr/bin/env python3
"""Send one command to the open Blender over the MCP addon socket (127.0.0.1:9876).
bl.py code.py          run a Python file inside Blender (main thread), print its stdout
bl.py -c "print(1)"    run inline code
bl.py --type get_scene_info [--params '{}']"""
import json, socket, sys

def send(cmd, timeout=900):
    s = socket.create_connection(("127.0.0.1", 9876), timeout=timeout)
    s.sendall(json.dumps(cmd).encode())
    buf = b""
    while True:
        chunk = s.recv(65536)
        if not chunk:
            break
        buf += chunk
        try:
            res = json.loads(buf.decode())
            break
        except (json.JSONDecodeError, UnicodeDecodeError):
            continue
    s.close()
    return res

if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "--type":
        params = json.loads(a[a.index("--params") + 1]) if "--params" in a else {}
        print(json.dumps(send({"type": a[1], "params": params}), indent=1)[:20000])
        sys.exit()
    if a[0] == "--step":
        import pathlib
        f = pathlib.Path(a[1]).resolve()
        tools = str(pathlib.Path(__file__).resolve().parent)
        code = (f"import bpy, sys\nsys.path.insert(0, {tools!r})\nimport importlib, live\nimportlib.reload(live)\n"
                f"from live import *\n_win, _area, _region = view3d()\n"
                f"with bpy.context.temp_override(window=_win, area=_area, region=_region):\n"
                f"    exec(compile({f.read_text()!r}, {f.name!r}, 'exec'), globals())\n"
                f"bpy.ops.ed.undo_push(message={('Claude: ' + f.stem)!r})\nredraw()\n")
    else:
        code = a[1] if a[0] == "-c" else open(a[0]).read()
    r = send({"type": "execute_code", "params": {"code": code}})
    if r.get("status") == "success":
        print(r["result"].get("result", ""), end="")
    else:
        print("ERROR:", r.get("message", r)[:6000], file=sys.stderr)
        sys.exit(1)
