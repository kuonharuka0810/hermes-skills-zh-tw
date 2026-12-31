"""Convert an api.fxtwitter.com JSON (tweet with X Article, Draft.js content) to Markdown.
usage: python fx_article_md.py in.json out.md"""
import json, sys
from datetime import datetime, timezone

def inline(b, em):
    t = b['text']
    marks = []  # (offset, length, prefix, suffix)
    for s in b['inlineStyleRanges']:
        if s['style'] == 'Bold':
            marks.append((s['offset'], s['length'], '**', '**'))
    for r in b['entityRanges']:
        e = em.get(str(r['key']))
        if e and e['type'] == 'LINK':
            marks.append((r['offset'], r['length'], '[', '](%s)' % e['data']['url']))
    # insert from the end so earlier offsets stay valid
    ins = []
    for o, l, p, s in marks:
        ins += [(o + l, 0, s), (o, 1, p)]
    for pos, _, txt in sorted(ins, key=lambda x: (x[0], x[1]), reverse=True):
        t = t[:pos] + txt + t[pos:]
    return t

def convert(d):
    tw = d['tweet']; a = tw['article']; c = a['content']
    em = {e['key']: e['value'] for e in c['entityMap']}
    img = {m['media_id']: m['media_info'].get('original_img_url') for m in a.get('media_entities', [])}
    out = ['# ' + a['title'], '',
           '- 作者：%s (@%s)' % (tw['author']['name'], tw['author']['screen_name']),
           '- 發布：%s' % datetime.fromtimestamp(tw['created_timestamp'], timezone.utc).strftime('%Y-%m-%d %H:%M UTC'),
           '- 原文：%s' % tw['url'],
           '- 來源：api.fxtwitter.com（FxEmbed 公開 API）', '']
    cover = (a.get('cover_media') or {}).get('media_info', {}).get('original_img_url')
    if cover:
        out += ['![cover](%s)' % cover, '']
    n = 0
    for b in c['blocks']:
        typ = b['type']
        n = n + 1 if typ == 'ordered-list-item' else 0
        if typ == 'atomic':
            for r in b['entityRanges']:
                e = em.get(str(r['key']), {})
                if e.get('type') == 'MEDIA':
                    for mi in e['data']['mediaItems']:
                        out += ['![image](%s)' % img.get(mi['mediaId'], 'missing:' + mi['mediaId']), '']
                elif e.get('type') == 'TWEET':
                    out += ['> 嵌入推文：https://x.com/i/status/%s' % e['data']['tweetId'], '']
                elif e.get('type') == 'MARKDOWN':
                    out += [e['data'].get('markdown', ''), '']
            continue
        t = inline(b, em)
        prefix = {'header-one': '# ', 'header-two': '## ', 'header-three': '### ',
                  'blockquote': '> ', 'unordered-list-item': '- '}.get(typ, '')
        if typ == 'ordered-list-item':
            prefix = '%d. ' % n
        if 'list-item' not in typ and out and out[-1] != '':
            out.append('')  # end list, else the paragraph joins the last item
        out.append(prefix + t)
        if 'list-item' not in typ:
            out.append('')
    return '\n'.join(out).rstrip() + '\n'

if __name__ == '__main__':
    d = json.load(open(sys.argv[1], encoding='utf-8'))
    assert d['code'] == 200 and d['tweet'].get('article'), 'no article in response'
    # self-check: bold + link insertion keeps text intact
    t = inline({'text': 'ab cd', 'inlineStyleRanges': [{'style': 'Bold', 'offset': 0, 'length': 2}],
                'entityRanges': [{'key': 0, 'offset': 3, 'length': 2}]}, {'0': {'type': 'LINK', 'data': {'url': 'u'}}})
    assert t == '**ab** [cd](u)', t
    open(sys.argv[2], 'w', encoding='utf-8', newline='\n').write(convert(d))
