"""cleanup_leftovers.py - find (and, with --apply, delete) regenerable render leftovers in project folders.
Targets: frame-sequence folders (>= 40 numbered images), videos in chunk folders, draft/preview/test/segment videos,
.blend1 backups, __pycache__. Keeps: anything named Why_* (final masters), *_2K / *1080p / *_phone / *_share / final_video,
'stills' folders (may be paid Flow stills), sources, voices, .blend, models, textures.
Usage:  python cleanup_leftovers.py --since 2026-11-17 [--skip proj1,proj2] [--only projdir] [--apply]
Dry run by default: prints GB per project. --apply deletes and writes ~/claude-cleanup-logs/<date>_leftovers.log.
Ask the owner before --apply (deletion cannot be undone)."""
import argparse, os, re, shutil, time
H = os.path.expanduser('~')
NUM = re.compile(r'\d{3,}\.(png|jpe?g|exr|webp|tiff?)$', re.I)
KEEPV = re.compile(r'(_2K|1080p|_phone|_share|final_video)', re.I)
JUNKV = re.compile(r'(chunk|draft|preview|test|chk|check|proof|_v\d|v\d_|_r\d|spliced|tmp|seg|part)', re.I)
SYS = {'Library', 'Downloads', 'Desktop', 'Documents', 'Movies', 'Music', 'Pictures', 'Applications', 'Public',
       'claude-skills-backups', 'blenderkit_data', 'claude-cleanup-logs'}
ap = argparse.ArgumentParser(); ap.add_argument('--since', required=True); ap.add_argument('--skip', default='')
ap.add_argument('--only', default=''); ap.add_argument('--apply', action='store_true'); a = ap.parse_args()
def sz(p):
    try: return os.path.getsize(p)
    except OSError: return 0  # broken symlinks
since = time.mktime(time.strptime(a.since, '%Y-%m-%d')); skip = set(filter(None, a.skip.split(',')))
plan = []
for d in sorted(os.listdir(H)):
    p = os.path.join(H, d)
    if d.startswith('.') or d in SYS or d in skip or (a.only and d != a.only): continue
    if not os.path.isdir(p) or os.path.getmtime(p) < since: continue
    for r, ds, fs in os.walk(p):
        if '/.git' in r: continue
        if os.path.basename(r) == '__pycache__':
            plan.append(('dir', r, sum(sz(os.path.join(r, f)) for f in fs))); continue
        if os.path.basename(r) == 'stills': continue
        seq = [f for f in fs if NUM.search(f)]
        if len(seq) >= 40:
            plan.append(('frames', r, sum(sz(os.path.join(r, f)) for f in seq)))
        for f in fs:
            fp = os.path.join(r, f); low = f.lower()
            if f.startswith('Why_'): continue
            if low.endswith('.blend1'): plan.append(('file', fp, sz(fp)))
            elif low.endswith(('.mp4', '.mov', '.mkv', '.webm')) and ('chunk' in r.lower() or (JUNKV.search(f) and not KEEPV.search(f))):
                plan.append(('file', fp, sz(fp)))
per = {}
for k, path, s in plan:
    top = path[len(H) + 1:].split('/')[0]; per[top] = per.get(top, 0) + s
for k, v in sorted(per.items(), key=lambda x: -x[1]): print(f'{k:28s} {v/1e9:6.1f} GB')
print(f'TOTAL {sum(per.values())/1e9:.1f} GB in {len(plan)} items', '(dry run)' if not a.apply else '')
if a.apply:
    os.makedirs(os.path.join(H, 'claude-cleanup-logs'), exist_ok=True)
    log = open(os.path.join(H, 'claude-cleanup-logs', time.strftime('%Y-%m-%d_%H%M') + '_leftovers.log'), 'w'); freed = 0
    for k, path, s in plan:
        if k == 'frames':
            for f in os.listdir(path):
                fp = os.path.join(path, f)
                if NUM.search(f) and (os.path.isfile(fp) or os.path.islink(fp)): freed += sz(fp); os.remove(fp)
            try: os.rmdir(path)
            except OSError: pass
        elif k == 'dir' and os.path.isdir(path): shutil.rmtree(path); freed += s
        elif k == 'file' and os.path.isfile(path): freed += os.path.getsize(path); os.remove(path)
        log.write(f'{k} {path}\n')
    print(f'freed {freed/1e9:.1f} GB; log {log.name}')
