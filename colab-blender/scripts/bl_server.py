# Runs INSIDE headless Blender on the Colab VM:  blender -b [file.blend] --python bl_server.py
# Speaks the same JSON-over-TCP protocol as the ahujasid "MCP for Blender" addon on 127.0.0.1:9876, so every local
# script that uses bl.py / send({"type": "execute_code", ...}) works unchanged when it runs on the VM.
import bpy, socket, json, io, contextlib, traceback, os, sys, time

HOST, PORT = "127.0.0.1", int(os.environ.get("BL_PORT", "9876"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cb_gpu import enable_gpu  # noqa: E402


def scene_info():
    sc = bpy.context.scene
    return {"name": sc.name, "file": bpy.data.filepath, "objects": len(bpy.data.objects),
            "collections": [c.name for c in bpy.data.collections][:200], "engine": sc.render.engine}


def handle(cmd):
    kind = cmd.get("type")
    if kind == "execute_code":
        buf = io.StringIO()
        ns = {"bpy": bpy, "__name__": "__main__"}
        with contextlib.redirect_stdout(buf):
            exec(cmd["params"]["code"], ns)
        return {"status": "success", "result": {"executed": True, "result": buf.getvalue()}}
    if kind == "get_scene_info":
        return {"status": "success", "result": scene_info()}
    if kind == "ping":
        return {"status": "success", "result": {"pong": True, "blender": bpy.app.version_string, "gpu": GPU}}
    return {"status": "error", "message": f"unknown command type {kind!r}"}


GPU = enable_gpu()
srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
srv.bind((HOST, PORT))
srv.listen(4)
print(f"[bl_server] Blender {bpy.app.version_string} listening on {HOST}:{PORT} gpu={GPU} file={bpy.data.filepath or '-'}",
      flush=True)
while True:
    conn, _ = srv.accept()
    buf = b""
    cmd = None
    try:
        while True:
            chunk = conn.recv(1 << 20)
            if not chunk:
                break
            buf += chunk
            try:
                cmd = json.loads(buf.decode())
                break
            except (json.JSONDecodeError, UnicodeDecodeError):
                continue
        t0 = time.time()
        try:
            res = handle(cmd or {})
        except Exception:
            res = {"status": "error", "message": traceback.format_exc()}
        print(f"[bl_server] {(cmd or {}).get('type')} {res['status']} {time.time() - t0:.1f}s", flush=True)
        conn.sendall(json.dumps(res).encode())
    except Exception:
        traceback.print_exc()
    finally:
        conn.close()
