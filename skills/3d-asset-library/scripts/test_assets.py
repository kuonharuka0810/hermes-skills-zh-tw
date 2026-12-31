"""Offline self-test for assets.py: a fake Hub served from memory. python -E test_assets.py"""
import hashlib, io, os, sys, tempfile
from pathlib import Path

tmp = tempfile.TemporaryDirectory()
os.environ['ASSET3D_LIB'] = tmp.name
sys.path.insert(0, str(Path(__file__).parent))
import assets as A

TEX, ROOT = b'texture' * 1000, b'{"entries": ["simready_usd/a.usd"]}'
HUB = {a: {'.metadata/com.nvidia.simready.root_usds.json': ROOT, 'simready_usd/a.usd': a.encode(),
           'simready_usd/Textures/t.png': TEX, 'simready_usd/source_assets/t.png': TEX} for a in ('one', 'two')}
log = []


def fake_tree(rev, path='', recursive=False):
    log.append('tree')
    return [{'type': 'file', 'path': f'{path}/{f}', 'size': len(b), 'oid': hashlib.sha1(b'blob %d\0' % len(b) + b).hexdigest(),
             **({'lfs': {'oid': hashlib.sha256(b).hexdigest()}} if b is TEX else {})} for f, b in HUB[path].items()]


def fake_fetch(url):
    asset, rel = url.split('/resolve/r1/')[1].split('/', 1)
    log.append(rel)
    return io.BytesIO(corrupt or HUB[asset][rel])


corrupt = None
A.tree, A.fetch = fake_tree, fake_fetch
A.write_json(A.CATALOG, {'revision': 'r1', 'assets': ['one', 'two']})

full = len(TEX) + len(ROOT) + 3
assert A.get(['one']) == full                       # duplicate texture inside one asset: fetched once
assert A.get(['two']) == 3                          # shared texture and metadata: linked from "one"
tex = A.LIB / 'two/simready_usd/Textures/t.png'
assert tex.read_bytes() == TEX and os.path.samefile(tex, A.LIB / 'one/simready_usd/source_assets/t.png')
log.clear(); assert A.get(['one', 'two']) == 0 and not log          # complete copies: no request at all
(A.LIB / 'two/simready_usd/a.usd').unlink()
assert A.get(['two']) == 3                          # repair fetches only the missing file
corrupt = b'bad'; (A.LIB / 'one/simready_usd/a.usd').unlink()
try:
    A.get(['one']); raise AssertionError('corrupt download accepted')
except SystemExit as e:
    assert 'checksum mismatch' in str(e)
assert not list(A.LIB.rglob('*.part')) and not (A.LIB / 'one/simready_usd/a.usd').exists()
print('ok')
