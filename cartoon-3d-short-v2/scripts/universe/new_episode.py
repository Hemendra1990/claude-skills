#!/usr/bin/env python3
"""Start a universe-3d episode (Sonnet Ice video style).

usage: new_episode.py SLUG [--title "..."] [--date YYYY-MM-DD] [--root DIR] [--videos DIR]

Creates episodes/<slug_with_underscores>/ in the Whyalaya project from the skill's templates, the date-wise output
folders under Videos/Shorts/<date>/<slug>/, and restores any missing shared files (lib, audio, sheets) from the
skill's kit. Never overwrites: an existing episode folder is an error, existing shared files are left as they are."""
import argparse, datetime, json, os, re, shutil, sys

SKILL = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TPL = f'{SKILL}/templates/universe-3d'
ap = argparse.ArgumentParser()
ap.add_argument('slug'); ap.add_argument('--title', default='')
ap.add_argument('--date', default=datetime.date.today().isoformat())
ap.add_argument('--root', default='/Volumes/Learning/KevitChannel2DAnimation/whyalaya-universe')
ap.add_argument('--videos', default='/Volumes/Learning/KevitChannel2DAnimation/Videos/Shorts')
A = ap.parse_args()
if not re.fullmatch(r'[a-z][a-z0-9]*([-_][a-z0-9]+)*', A.slug):
    sys.exit('slug: lower-case words joined by - or _, starting with a letter (e.g. salt-march)')
code, slug = A.slug.replace('-', '_'), A.slug.replace('_', '-')
root = os.path.abspath(A.root)
ep = f'{root}/episodes/{code}'
out = f'{os.path.abspath(A.videos)}/{A.date}/{slug}'
if os.path.exists(ep):
    sys.exit(f'{ep} already exists: pick another slug')

restored = []
for sub in ('lib', 'audio', 'sheets'):
    os.makedirs(f'{root}/{sub}', exist_ok=True)
    for f in sorted(os.listdir(f'{TPL}/kit/{sub}')):
        if f.endswith('.py') and not os.path.exists(f'{root}/{sub}/{f}'):
            shutil.copy(f'{TPL}/kit/{sub}/{f}', f'{root}/{sub}/{f}')
            restored.append(f'{sub}/{f}')

fill = {'__VIDEOS__': out, '__ROOT__': root, '__EP__': code, '__SKILL__': SKILL, '__TITLE__': A.title or slug}
for dp, dirs, files in os.walk(f'{TPL}/episode'):
    dirs[:] = [d for d in dirs if d != '__pycache__']
    rel = os.path.relpath(dp, f'{TPL}/episode')
    os.makedirs(os.path.normpath(f'{ep}/{rel}'), exist_ok=True)
    for f in files:
        if not f.endswith(('.py', '.md')):
            continue
        s = open(f'{dp}/{f}', encoding='utf-8').read()
        for k, v in fill.items():
            s = s.replace(k, v)
        open(os.path.normpath(f'{ep}/{rel}/{f}'), 'w', encoding='utf-8').write(s)
json.dump(dict(slug=slug, title=A.title or slug, date=A.date, videos=out), open(f'{ep}/episode.json', 'w'), indent=1)

for d in ('final', 'thumb', 'docs', 'drafts', 'frames'):
    os.makedirs(f'{out}/{d}', exist_ok=True)
print('episode ', ep)
print('output  ', out)
if restored:
    print('restored from kit:', len(restored), 'files')
