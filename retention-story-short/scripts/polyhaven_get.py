# Download CC0 Poly Haven assets (textures at 1k jpg, models as gltf with 1k textures, one hdri) into a target folder.
import json, os, sys, subprocess
OUT = sys.argv[1]
UA = {'User-Agent': 'shorts-research/1.0'}
def get(url):
    r = subprocess.run(['curl', '-sS', '-L', '--fail', '-m', '300', '-A', 'shorts-research/1.0', url], capture_output=True)
    if r.returncode: raise SystemExit(f'download failed {url}: {r.stderr.decode()[:200]}')
    return r.stdout
def save(url, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if os.path.exists(path) and os.path.getsize(path) > 0: return os.path.getsize(path)
    b = get(url); open(path, 'wb').write(b); return len(b)
TEX = ['red_sandstone_wall', 'white_sandstone_blocks_02', 'clean_asphalt', 'red_sandstone_pavement', 'brown_planks_03', 'oak_wood_planks', 'bark_brown_02', 'marble_tiles', 'plastered_wall', 'concrete_pavers', 'leafy_grass']
MOD = ['painted_wooden_bench', 'bananas', 'planter_box_01', 'potted_plant_02', 'metal_office_desk', 'wooden_crate_01', 'wooden_picnic_table', 'street_lamp_02']
HDR = ['kloofendal_48d_partly_cloudy_puresky']
total = 0; man = {'textures': {}, 'models': {}, 'hdris': {}}
for t in TEX:
    f = json.loads(get(f'https://api.polyhaven.com/files/{t}')); got = {}
    for key, name in [('Diffuse', 'diff'), ('nor_gl', 'nor'), ('Rough', 'rough')]:
        if key in f and '1k' in f[key] and 'jpg' in f[key]['1k']:
            total += save(f[key]['1k']['jpg']['url'], f'{OUT}/tex/{t}_{name}.jpg'); got[name] = f'tex/{t}_{name}.jpg'
    man['textures'][t] = got; print('tex', t, sorted(got))
for m in MOD:
    f = json.loads(get(f'https://api.polyhaven.com/files/{m}')); g = f['gltf']['1k']['gltf']; n = save(g['url'], f'{OUT}/models/{m}/{m}.gltf')
    for rel, inc in g.get('include', {}).items(): n += save(inc['url'], f'{OUT}/models/{m}/{rel}')
    total += n; man['models'][m] = f'models/{m}/{m}.gltf'; print('model', m, round(n / 1e6, 1), 'MB')
for h in HDR:
    f = json.loads(get(f'https://api.polyhaven.com/files/{h}')); total += save(f['hdri']['1k']['hdr']['url'], f'{OUT}/hdri/{h}_1k.hdr'); man['hdris'][h] = f'hdri/{h}_1k.hdr'; print('hdri', h)
json.dump(man, open(f'{OUT}/manifest.json', 'w'), indent=1); print('total MB', round(total / 1e6, 1))
