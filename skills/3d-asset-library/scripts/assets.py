"""3D asset library: search, preview, get (deduplicated by hash), list, credits. Run with -h."""
import argparse, hashlib, json, os, re, sys, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

REPO = 'nvidia/simready-assets'
HUB = 'https://huggingface.co'
THUMB = re.compile(r'\.thumbs/256x256/[^/]*\.usd[ac]?\.png$')     # the only thumbnail every package has
LIB = Path(os.environ.get('ASSET3D_LIB', Path.home() / '3D-assets')) / 'simready'
REGISTRY, CATALOG = LIB / 'registry.json', LIB / 'catalog.json'


def fetch(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'asset3d'}), timeout=120)


def read_json(path, default):
    return json.loads(path.read_text('utf-8')) if path.exists() else default


def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix('.tmp')
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=1), 'utf-8')
    os.replace(tmp, path)


def tree(rev, path='', recursive=False):
    # The dataset's "siblings" list stops at 100,000 files, so page through the tree API instead.
    url = f'{HUB}/api/datasets/{REPO}/tree/{rev}/{urllib.parse.quote(path)}?recursive={str(recursive).lower()}&limit=1000'
    items = []
    while url:
        with fetch(url) as r:
            items += json.load(r)
            nxt = re.search(r'<([^>]+)>; rel="next"', r.headers.get('Link') or '')
        url = nxt and nxt[1]
    return items


def catalog(refresh=False):
    if refresh or not CATALOG.exists():
        with fetch(f'{HUB}/api/datasets/{REPO}') as r:
            info = json.load(r)
        names = [x['path'] for x in tree(info['sha']) if x['type'] == 'directory']
        write_json(CATALOG, {'repo': REPO, 'revision': info['sha'], 'license': info['cardData']['license'], 'assets': names})
    return read_json(CATALOG, None)


def package(rev, asset):
    """Every file of an asset except surplus thumbnails, as {relative path: (size, digest)}."""
    files = {}
    for x in tree(rev, asset, True):
        if x['type'] == 'file' and ('.thumbs/' not in x['path'] or THUMB.search(x['path'])):
            files[x['path'][len(asset) + 1:]] = (x['size'], x['lfs']['oid'] if x.get('lfs') else x['oid'])
    return files


def digest(path, expected):
    """SHA-256 for LFS files, git blob SHA-1 for the small ones: the two digests the Hub publishes."""
    h = hashlib.sha256() if len(expected) == 64 else hashlib.sha1(b'blob %d\0' % path.stat().st_size)
    with open(path, 'rb') as f:
        while chunk := f.read(1 << 20):
            h.update(chunk)
    return h.hexdigest()


def download(rev, asset, rel, size, oid, target):
    target.parent.mkdir(parents=True, exist_ok=True)
    part = target.with_name(target.name + '.part')
    with fetch(f'{HUB}/datasets/{REPO}/resolve/{rev}/{urllib.parse.quote(asset + "/" + rel)}') as r, open(part, 'wb') as f:
        while chunk := r.read(1 << 20):
            f.write(chunk)
    if part.stat().st_size != size or digest(part, oid) != oid:
        part.unlink()
        raise SystemExit(f'checksum mismatch, nothing kept: {asset}/{rel}')
    os.replace(part, target)


def root_file(asset):
    folder = LIB / asset
    return folder / json.loads((folder / '.metadata/com.nvidia.simready.root_usds.json').read_text('utf-8'))['entries'][0]


def intact(asset, entry):
    return all((p := LIB / asset / rel).exists() and p.stat().st_size == size for rel, (size, _) in entry['files'].items())


def get(assets):
    """Return bytes downloaded. A complete local copy costs no network request."""
    registry, total = read_json(REGISTRY, {}), 0
    for asset in assets:
        if asset in registry and intact(asset, registry[asset]):
            print(f'REUSED   {asset}  0 MB  {root_file(asset)}')
            continue
        cat = catalog()
        if asset not in cat['assets']:
            raise SystemExit(f'not in catalog: {asset}')
        rev = registry.get(asset, cat)['revision']      # repair a damaged copy from the revision it came from
        files = package(rev, asset)
        known = {oid: LIB / a / rel for a, e in registry.items() for rel, (_, oid) in e['files'].items()}
        todo, links = {}, []
        for rel, (size, oid) in files.items():
            target = LIB / asset / rel
            if target.exists() and target.stat().st_size == size and digest(target, oid) == oid:
                known[oid] = target
            elif oid in todo or (oid in known and known[oid] != target and known[oid].exists() and digest(known[oid], oid) == oid):
                links.append((rel, oid))
            else:
                todo[oid] = (rel, size)
        with ThreadPoolExecutor(6) as pool:
            list(pool.map(lambda kv: download(rev, asset, kv[1][0], kv[1][1], kv[0], LIB / asset / kv[1][0]), todo.items()))
        for rel, oid in links:
            target = LIB / asset / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            target.unlink(missing_ok=True)
            os.link(LIB / asset / todo[oid][0] if oid in todo else known[oid], target)
        registry[asset] = {'revision': rev, 'files': files}
        write_json(REGISTRY, registry)
        new, full = sum(s for _, s in todo.values()), sum(s for s, _ in files.values())
        total += new
        print(f'FETCHED  {asset}  {new/1e6:.1f} MB of {full/1e6:.1f} MB ({len(links)} files linked)  {root_file(asset)}')
    return total


def search(words, refresh):
    local = read_json(REGISTRY, {})
    names = [a for a in catalog(refresh)['assets'] if any(re.search(w, a, re.I) for w in words)]
    for a in sorted(names, key=lambda a: (a not in local, a)):
        print('LOCAL ' if a in local else '      ', a)
    print(f'{len(names)} matches')


def preview(assets, out):
    from PIL import Image, ImageDraw
    rev, thumbs = catalog()['revision'], LIB / '_thumbs'
    thumbs.mkdir(parents=True, exist_ok=True)

    def one(asset):
        files = package(rev, asset)
        size = sum({oid: s for s, oid in files.values()}.values()) / 1e6
        rel = next((f for f in files if THUMB.search(f)), None)
        img = thumbs / f'{asset}.png'
        if rel and not img.exists():
            with fetch(f'{HUB}/datasets/{REPO}/resolve/{rev}/{asset}/{urllib.parse.quote(rel)}') as r:
                img.write_bytes(r.read())
        doc = ''
        if 'simready_usd/payloads/base.usda' in files:
            with fetch(f'{HUB}/datasets/{REPO}/resolve/{rev}/{asset}/simready_usd/payloads/base.usda') as r:
                m = re.search(r'simready:documentation = "([^"]*)"', r.read().decode('utf-8'))
                doc = m[1] if m else ''
        return asset, size, doc, img if img.exists() else None

    with ThreadPoolExecutor(6) as pool:
        rows = list(pool.map(one, assets))
    cols, cell = min(6, len(rows)), 260
    sheet = Image.new('RGB', (cols * cell, -(-len(rows) // cols) * (cell + 30)), 'white')
    draw = ImageDraw.Draw(sheet)
    for i, (asset, size, doc, img) in enumerate(rows):
        x, y = i % cols * cell, i // cols * (cell + 30)
        if img:
            t = Image.open(img).convert('RGBA')
            t.thumbnail((cell, cell))
            sheet.paste(t, (x, y), t)
        draw.text((x + 4, y + cell), f'{asset}\n{size:.0f} MB', 'black')
        print(f'{size:7.1f} MB  {asset}  {doc}')
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out)
    print(out)


def show_list():
    registry = read_json(REGISTRY, {})
    for a, e in sorted(registry.items()):
        print('ok     ' if intact(a, e) else 'DAMAGED', f"{sum(s for s, _ in e['files'].values())/1e6:7.1f} MB  {root_file(a) if intact(a, e) else a}")
    unique = {oid: s for e in registry.values() for s, oid in e['files'].values()}
    print(f"{len(registry)} assets, {sum(s for e in registry.values() for s, _ in e['files'].values())/1e6:.1f} MB nominal, {sum(unique.values())/1e6:.1f} MB unique")


def credits(assets, out):
    registry = read_json(REGISTRY, {})
    lines = ['# 3D asset credits', '', f'Source: NVIDIA SimReady Assets, {HUB}/datasets/{REPO}',
             'License: CC BY 4.0, https://creativecommons.org/licenses/by/4.0/',
             'Changes: placed, scaled and lit in a new scene; list any mesh or material edits here.', '']
    lines += [f"- {a} (revision {registry[a]['revision'][:12]})" for a in assets]
    Path(out).write_text('\n'.join(lines) + '\n', 'utf-8')
    print(out)


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    p = argparse.ArgumentParser(description=__doc__)
    s = p.add_subparsers(dest='cmd', required=True)
    c = s.add_parser('search', help='regex words matched against asset names; LOCAL ones first')
    c.add_argument('words', nargs='+'); c.add_argument('--refresh', action='store_true', help='re-read the online catalog')
    c = s.add_parser('preview', help='size, description and a thumbnail sheet, without downloading the assets')
    c.add_argument('assets', nargs='+'); c.add_argument('--out', required=True)
    c = s.add_parser('get', help='download what is missing, print the file to import'); c.add_argument('assets', nargs='+')
    s.add_parser('list', help='local assets and their state')
    c = s.add_parser('credits', help='write the CC BY attribution file'); c.add_argument('assets', nargs='+'); c.add_argument('--out', required=True)
    a = p.parse_args()
    if a.cmd == 'search': search(a.words, a.refresh)
    elif a.cmd == 'preview': preview(a.assets, a.out)
    elif a.cmd == 'get': print(f'{get(a.assets)/1e6:.1f} MB downloaded')
    elif a.cmd == 'list': show_list()
    else: credits(a.assets, a.out)
