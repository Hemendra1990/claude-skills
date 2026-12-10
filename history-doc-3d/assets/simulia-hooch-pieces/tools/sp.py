"""story patch helper: several agents edit docs/story.json at once, so every edit is a locked read-modify-write.
usage:  import sys; sys.path.insert(0, "/Volumes/Learning/KevitChannel2DAnimation/Projects/simulia-hooch/tools"); from sp import edit, scene
        def f(s): scene(s, "S213")["shots"].append({...})
        edit(f)
"""
import fcntl, json, os
P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATH = os.path.join(P, "docs", "story.json")
def edit(fn):
    with open(os.path.join(P, "docs", ".story.lock"), "w") as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)
        s = json.load(open(PATH))
        fn(s)
        tmp = PATH + ".tmp"
        json.dump(s, open(tmp, "w"), ensure_ascii=False, indent=1)
        os.replace(tmp, PATH)
def scene(s, sid):
    return next(x for x in s["scenes"] if x["id"] == sid)
