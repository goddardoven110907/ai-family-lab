# -*- coding: utf-8 -*-
"""Build single-file offline app: data + 6 embedded animations + app js + style -> dist/index.html"""
import base64, datetime, json, os, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(ROOT, 'src')
DOCS = os.path.join(os.path.dirname(ROOT), 'docs')
ANIM = os.path.join(ROOT, 'animation', 'out')
OUT = os.path.join(ROOT, 'dist', 'index.html')

def rd(p):
    with open(p, 'r', encoding='utf-8') as f:
        return f.read()

def data_uri(path, mime):
    with open(path, 'rb') as f:
        raw = f.read()
    return 'data:' + mime + ';base64,' + base64.b64encode(raw).decode('ascii'), len(raw)

def main():
    data_path = os.path.join(DOCS, '02-预置数据.json')
    data = json.loads(rd(data_path))
    need = ['meta','modes','roles','route60','chapters','timelineCards','classifier','nextWord',
            'hallucination','sentenceCards','advancedSentenceCards','familyProject','agreement',
            'realAI','aiElsewhere','sparks','dailyQuiz','badges','stamps','magicLab','taskLab','theater']
    for k in need:
        assert k in data, 'missing data key: ' + k
    assert len(data['route60']) == 8, 'route60 must have 8 steps'
    assert len(data['chapters']) == 5, 'need 5 chapters'
    covered = sorted(i for ch in data['chapters'] for i in ch['stations'])
    assert covered == [1, 2, 3, 4, 5, 6, 7], 'chapters must cover stations 2..8 exactly once'
    assert len(data['sparks']) >= 24, 'spark pool too small'
    assert len(data['dailyQuiz']) >= 20, 'daily quiz pool too small'
    assert len(data['badges']) >= 10, 'badge collection too small'
    for q in data['dailyQuiz']:
        assert 0 <= q['answer'] < len(q['options']), 'bad quiz answer: ' + q['id']
    # v0.5 rewards / mini-game pools
    stamps = data['stamps']
    assert len(stamps) == 8, 'need 8 stamps'
    assert [x['station'] for x in stamps] == list(range(8)), 'stamps must cover stations 0..7 in order'
    assert all(x.get('name') and x.get('how') and x.get('icon') for x in stamps), 'stamp fields incomplete'
    magic = data['magicLab']['items']
    assert len(magic) == 4, 'need 4 magic prompts'
    assert sorted(x['n'] for x in magic) == [1, 2, 3, 4], 'magic n must be 1..4'
    for it in magic:
        for f in ['icon','title','scene','plainPrompt','plainReply','magicReply','win']:
            assert it.get(f), 'magic missing ' + f
    cards = data['taskLab']['cards']
    assert len(cards) >= 3, 'need at least 3 task cards'
    for c in cards:
        assert len(c.get('checks', [])) == 3, 'task card needs 3 checks: ' + c.get('id', '?')
        assert all(c.get('verdicts', {}).get(k) for k in ['use','verify','reject']), 'task verdicts incomplete: ' + c.get('id', '?')
    eps = data['theater']['episodes']
    assert len(eps) == 5, 'need 5 theater episodes'
    for ep in eps:
        assert len(ep.get('options', [])) == 3, 'theater needs 3 options (2 wrong + 1 right): ' + ep.get('id', '?')
        assert sum(1 for o in ep['options'] if o.get('ok')) == 1, 'theater needs exactly one right option: ' + ep.get('id', '?')
        assert ep.get('why') and ep.get('scene'), 'theater text incomplete: ' + ep.get('id', '?')
    assert len(data['badges']) == 13 and any(b['id'] == 'theater' for b in data['badges']), 'need 13 badges incl. theater'
    assert all(c.get('plain') and c.get('text') and c.get('label') for c in data['timelineCards']), 'timeline cards need plain front text + detail text'
    assert len(data['familyProject'].get('problemPool', [])) >= 8, 'family problem inspiration pool too small'

    # embedded animations (offline, single file, no autoplay)
    manifest = json.loads(rd(os.path.join(ANIM, 'manifest.json')))
    want_ids = ['overview','origin','learn','nextword','hallucination','boundaries']
    got_ids = [e['id'] for e in manifest['episodes']]
    assert got_ids == want_ids, 'animation episodes mismatch: %r' % (got_ids,)
    videos = {}
    total_bytes = 0
    for e in manifest['episodes']:
        mp4_path = os.path.join(ANIM, e['mp4'])
        poster_path = os.path.join(ANIM, e['poster'])
        vtt_path = os.path.join(ANIM, e['vtt'])
        for p in (mp4_path, poster_path, vtt_path):
            assert os.path.isfile(p), 'missing animation asset: ' + p
        mp4_uri, mp4_n = data_uri(mp4_path, 'video/mp4')
        poster_uri, poster_n = data_uri(poster_path, 'image/jpeg')
        vtt_uri, vtt_n = data_uri(vtt_path, 'text/vtt;charset=utf-8')
        total_bytes += mp4_n
        assert e['width'] == 1280 and e['height'] == 720, 'animation must be 720p: ' + e['id']
        assert 20 <= float(e['duration']) <= 60, 'animation duration out of range: ' + e['id']
        assert len(e.get('transcript', [])) >= 5, 'animation transcript missing: ' + e['id']
        videos[e['id']] = {
            'id': e['id'], 'title': e['title'], 'subtitle': e.get('subtitle', ''),
            'place': e.get('place', ''), 'stations': e.get('stations', []),
            'duration': e['duration'], 'width': e['width'], 'height': e['height'], 'fps': e.get('fps', 24),
            'mp4': mp4_uri, 'poster': poster_uri, 'vtt': vtt_uri,
            'transcript': e.get('transcript', []), 'bytes': mp4_n, 'poster_bytes': poster_n,
            'vtt_bytes': vtt_n, 'voice': e.get('voice', ''), 'audio': e.get('audio', ''),
            'captions': e.get('captions', '')
        }
    assert total_bytes < 20 * 1024 * 1024, 'embedded videos exceed 20MB: %d' % total_bytes

    data_js = json.dumps(data, ensure_ascii=False, indent=1).replace('</', '<\\/')
    videos_js = json.dumps(videos, ensure_ascii=False).replace('</', '<\\/')
    style = rd(os.path.join(SRC, 'style.css'))
    app = '\n'.join(rd(os.path.join(SRC, n)) for n in ['app-core.js', 'app-steps.js', 'app-bind.js'])
    body = rd(os.path.join(SRC, 'body.html'))
    html = (body.replace('/*__STYLE__*/', style)
                .replace('/*__VIDEOS__*/null', videos_js)
                .replace('/*__DATA__*/null', data_js)
                .replace('/*__APP__*/', app))
    for ph in ['/*__STYLE__*/', '/*__VIDEOS__*/null', '/*__DATA__*/null', '/*__APP__*/']:
        assert ph not in html, 'unreplaced placeholder: ' + ph
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, 'w', encoding='utf-8') as f:
        f.write(html)
    print('BUILD OK', OUT, len(html), 'chars', '| videos', len(videos), '%.2fMB' % (total_bytes/1024.0/1024.0), '|', datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S'))

if __name__ == '__main__':
    main()
