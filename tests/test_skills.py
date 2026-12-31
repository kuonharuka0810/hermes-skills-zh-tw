"""檢查技能格式、簡體字表和 X 長文轉換。python tests/test_skills.py"""
import json, re, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / 'skills'

for d in sorted(ROOT.iterdir()):
    head = (d / 'SKILL.md').read_text(encoding='utf8').split('---\n')[1]
    assert re.search(rf'^name: {re.escape(d.name)}$', head, re.M), d.name
    assert re.search(r'^description: ".{10,}"$', head, re.M) and 'license: MIT' in head, d.name

sets = re.findall(r'```\n([^\x00-\x7f]+)\n```', (ROOT / 'traditional-chinese-hygiene/references/simplified-char-set.md').read_text(encoding='utf8'))
assert len(sets) == 2
for ch in ''.join(sets):
    try:
        ch.encode('big5')
    except UnicodeEncodeError:
        continue
    raise AssertionError(f'{ch} 也是正體字，不能放進掃描字表')

style = [{'style': 'Bold', 'offset': 0, 'length': 2}]
block = lambda type, text, styles=(): {'type': type, 'text': text, 'inlineStyleRanges': list(styles), 'entityRanges': []}
post = {'code': 200, 'tweet': {'author': {'name': 'A', 'screen_name': 'a'}, 'created_timestamp': 0, 'url': 'u', 'article': {
    'title': 'T', 'content': {'entityMap': [], 'blocks': [block('header-two', '小標'), block('unstyled', '粗體字', style)]}}}}
with tempfile.TemporaryDirectory() as tmp:
    src, out = Path(tmp) / 'in.json', Path(tmp) / 'out.md'
    src.write_text(json.dumps(post), encoding='utf8')
    subprocess.run([sys.executable, str(ROOT / 'x-twitter-reader/scripts/fx_article_md.py'), str(src), str(out)], check=True)
    text = out.read_text(encoding='utf8')
assert '## 小標' in text and '**粗體**字' in text, text
print('ok')
