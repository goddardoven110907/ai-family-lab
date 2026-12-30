# -*- coding: utf-8 -*-
"""Build 小AI学问家 v0.6: default external (dist/index.html + dist/v06/web/*.mp4, <=45MB) or --video-mode single (base64 embedded, <=60MB).
Set LAB_ALLOW_PARTIAL_VIDEOS=1 only during interim development before all web videos exist.
"""
import argparse, base64, datetime, json, os, re, shutil, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(ROOT, 'src')
DOCS = os.path.join(os.path.dirname(ROOT), 'docs')
V06 = os.path.join(ROOT, 'v06')
ANIM = os.path.join(V06, 'anim')
WEB = os.path.join(V06, 'web')
OUT = os.path.join(ROOT, 'dist', 'index.html')
SINGLE_OUT = os.path.join(ROOT, 'dist-single', 'index.html')
ALLOW_PARTIAL = os.environ.get('LAB_ALLOW_PARTIAL_VIDEOS') == '1'
MAX_EXTERNAL_BYTES = 45 * 1024 * 1024
MAX_SINGLE_BYTES = 60 * 1024 * 1024
MAX_HTML_BYTES = 90 * 1024 * 1024
DIST = os.path.join(ROOT, 'dist')
DIST_WEB = os.path.join(DIST, 'v06', 'web')
WANT_IDS = ['rules', 'learn', 'deep', 'llm', 'genai', 'multimodal', 'agent', 'future']


def rd(p):
    with open(p, 'r', encoding='utf-8') as f:
        return f.read()


def data_uri(path, mime):
    with open(path, 'rb') as f:
        raw = f.read()
    return 'data:' + mime + ';base64,' + base64.b64encode(raw).decode('ascii'), len(raw)


def parse_vtt(text):
    cues = []
    line_re = re.compile(r'^(\d\d):(\d\d):(\d\d)\.(\d\d\d)\s+-->\s+(\d\d):(\d\d):(\d\d)\.(\d\d\d)')
    lines = text.replace('\r\n', '\n').split('\n')
    i = 0
    while i < len(lines):
        m = line_re.match(lines[i].strip())
        if not m:
            i += 1
            continue
        s = int(m.group(1)) * 3600 + int(m.group(2)) * 60 + int(m.group(3)) + int(m.group(4)) / 1000.0
        e = int(m.group(5)) * 3600 + int(m.group(6)) * 60 + int(m.group(7)) + int(m.group(8)) / 1000.0
        i += 1
        buf = []
        while i < len(lines) and lines[i].strip() != '':
            buf.append(lines[i].strip())
            i += 1
        txt = ' '.join(buf)
        txt = re.sub(r'<[^>]+>', '', txt).strip()
        if txt:
            cues.append({'start': round(s, 2), 'end': round(e, 2), 'speaker': '旁白', 'text': txt})
    return cues


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--video-mode', choices=['external', 'single'], default='external',
                    help='external = default web build (dist/index.html + dist/v06/web/*.mp4, <=45MB total); single = embed mp4 base64 (<=60MB)')
    args = ap.parse_args()
    mode = args.video_mode
    data_path = os.path.join(DOCS, '02-预置数据.json')
    data = json.loads(rd(data_path))
    need = ['meta', 'modes', 'roles', 'route60', 'chapters', 'timelineCards', 'classifier', 'nextWord',
            'hallucination', 'sentenceCards', 'advancedSentenceCards', 'familyProject', 'agreement',
            'realAI', 'aiElsewhere', 'sparks', 'dailyQuiz', 'badges', 'stamps', 'magicLab', 'taskLab',
            'theater', 'deepLearn', 'multimodal', 'camp']
    for k in need:
        assert k in data, 'missing data key: ' + k
    assert data['meta'].get('version') == '0.8', 'data meta.version must be 0.8'
    if ROOT not in sys.path: sys.path.insert(0, ROOT)
    import validate_camp
    camp_errs = validate_camp.validate(data['camp'])
    assert not camp_errs, 'camp data invalid: %r' % (camp_errs[:5],)
    assert len(data['route60']) == 8, 'route60 must have 8 stages'
    assert [r['id'] for r in data['route60']] == WANT_IDS, 'route60 stage ids/order mismatch'
    for r in data['route60']:
        for f in ['id', 'title', 'short', 'era', 'tagline', 'chapter', 'action', 'line', 'sub', 'can', 'cant']:
            assert r.get(f), 'route60 missing %s: %r' % (f, r.get('id'))
    assert len(data['chapters']) == 5, 'need 5 chapters'
    covered = sorted(i for ch in data['chapters'] for i in ch['stations'])
    assert covered == list(range(8)), 'chapters must cover stages 0..7 exactly once'
    assert len(data['sparks']) >= 24, 'spark pool too small'
    assert len(data['dailyQuiz']) >= 20, 'daily quiz pool too small'
    for q in data['dailyQuiz']:
        assert 0 <= q['answer'] < len(q['options']), 'bad quiz answer: ' + q['id']
    stamps = data['stamps']
    assert len(stamps) == 8, 'need 8 stamps'
    assert [x['station'] for x in stamps] == list(range(8)), 'stamps must cover stations 0..7 in order'
    assert all(x.get('name') and x.get('how') and x.get('icon') for x in stamps), 'stamp fields incomplete'
    badges = data['badges']
    assert len(badges) == 13 and any(b['id'] == 'theater' for b in badges), 'need 13 badges incl. theater'
    assert len({b['id'] for b in badges}) == 13, 'badge ids must be unique'
    magic = data['magicLab']['items']
    assert len(magic) == 4, 'need 4 magic prompts'
    assert sorted(x['n'] for x in magic) == [1, 2, 3, 4], 'magic n must be 1..4'
    for it in magic:
        for f in ['icon', 'title', 'scene', 'plainPrompt', 'plainReply', 'magicReply', 'win']:
            assert it.get(f), 'magic missing ' + f
    cards = data['taskLab']['cards']
    assert len(cards) >= 3, 'need at least 3 task cards'
    for c in cards:
        assert len(c.get('checks', [])) == 3, 'task card needs 3 checks: ' + c.get('id', '?')
        assert all(c.get('verdicts', {}).get(k) for k in ['use', 'verify', 'reject']), 'task verdicts incomplete: ' + c.get('id', '?')
    eps = data['theater']['episodes']
    assert len(eps) == 5, 'need 5 theater episodes'
    for ep in eps:
        assert len(ep.get('options', [])) == 3, 'theater needs 3 options: ' + ep.get('id', '?')
        assert sum(1 for o in ep['options'] if o.get('ok')) == 1, 'theater needs exactly one right option: ' + ep.get('id', '?')
        assert ep.get('why') and ep.get('scene'), 'theater text incomplete: ' + ep.get('id', '?')
    assert all(c.get('plain') and c.get('text') and c.get('label') for c in data['timelineCards']), 'timeline cards need plain + detail'
    assert len(data['familyProject'].get('problemPool', [])) >= 8, 'problem pool too small'
    for key, item in (('deepLearn', 'layers'), ('multimodal', 'clues')):
        rounds = data[key].get('rounds', [])
        assert len(rounds) == 3, key + ' needs 3 rounds'
        for r in rounds:
            assert len(r.get(item, [])) >= 3, key + ' round needs 3 ' + item
            assert len(r.get('options', [])) >= 3 and 0 <= r.get('answer', -1) < len(r['options']), key + ' bad options: ' + r.get('id', '?')
            assert r.get('why') and r.get('limit') and r.get('question'), key + ' text incomplete: ' + r.get('id', '?')

    # episodes metadata (single source for stage titles/transcript) + web videos
    episodes = json.loads(rd(os.path.join(ANIM, 'episodes.json')))['episodes']
    assert [e['id'] for e in episodes] == WANT_IDS, 'episodes.json ids/order mismatch'
    web_meta = json.loads(rd(os.path.join(WEB, 'meta.json')))['episodes'] if os.path.isfile(os.path.join(WEB, 'meta.json')) else {}
    videos = {}
    total_bytes = 0
    missing = []
    if mode == 'external':
        os.makedirs(DIST_WEB, exist_ok=True)
    for e in episodes:
        eid = e['id']
        mp4_path = os.path.join(WEB, eid + '.mp4')
        poster_path = os.path.join(WEB, eid + '.jpg')
        vtt_path = os.path.join(WEB, eid + '.vtt')
        if not all(os.path.isfile(p) for p in (mp4_path, poster_path, vtt_path)):
            missing.append(eid)
            if ALLOW_PARTIAL:
                continue
            raise AssertionError('missing web animation assets for %s (run v06/anim/build_web.py): %s' % (eid, [p for p in (mp4_path, poster_path, vtt_path) if not os.path.isfile(p)]))
        mp4_n = os.path.getsize(mp4_path)
        total_bytes += mp4_n
        if mode == 'external':
            shutil.copy2(mp4_path, os.path.join(DIST_WEB, eid + '.mp4'))
            shutil.copy2(poster_path, os.path.join(DIST_WEB, eid + '.jpg'))
            shutil.copy2(vtt_path, os.path.join(DIST_WEB, eid + '.vtt'))
            mp4_ref = 'v06/web/' + eid + '.mp4'
        else:
            mp4_ref, _ = data_uri(mp4_path, 'video/mp4')
        poster_uri, poster_n = data_uri(poster_path, 'image/jpeg')
        vtt_text = rd(vtt_path)
        vtt_uri, vtt_n = data_uri(vtt_path, 'text/vtt;charset=utf-8')
        transcript = parse_vtt(vtt_text)
        assert len(transcript) >= 5, 'vtt transcript too short: ' + eid
        meta = web_meta.get(eid, {})
        duration = float(meta.get('duration') or transcript[-1]['end'] + 0.5)
        assert 20 <= duration <= 40, 'animation duration out of range (20-40s): ' + eid
        videos[eid] = {
            'id': eid, 'title': e['title'], 'subtitle': e.get('name', ''),
            'stage': int(e.get('no', 1)) - 1, 'stations': [int(e.get('station', 1)) - 1],
            'duration': duration, 'width': int(meta.get('width', 1280)), 'height': int(meta.get('height', 720)),
            'fps': meta.get('fps', 30),
            'mp4': mp4_ref, 'poster': poster_uri, 'vtt': vtt_uri,
            'transcript': transcript, 'bytes': mp4_n, 'poster_bytes': poster_n, 'vtt_bytes': vtt_n,
            'voice': meta.get('voice', ''), 'audio': meta.get('audio', ''), 'captions': '内嵌字幕已烧录，另附 VTT'
        }
    if not ALLOW_PARTIAL:
        assert not missing, 'missing web animations: %r' % (missing,)
        assert len(videos) == 8, 'need 8 videos, got %d' % len(videos)
    if mode == 'external':
        assert total_bytes <= MAX_EXTERNAL_BYTES, 'external videos exceed 45MB: %d' % total_bytes
    else:
        assert total_bytes <= MAX_SINGLE_BYTES, 'embedded videos exceed 60MB: %d' % total_bytes

    # hero art
    art_path = os.path.join(SRC, 'art', 'hero.jpg')
    assert os.path.isfile(art_path), 'missing hero art: ' + art_path
    hero_uri, hero_n = data_uri(art_path, 'image/jpeg')
    art_js = json.dumps({'hero': hero_uri}, ensure_ascii=False).replace('</', '<\\/')

    data_js = json.dumps(data, ensure_ascii=False, indent=1).replace('</', '<\\/')
    videos_js = json.dumps(videos, ensure_ascii=False).replace('</', '<\\/')
    style = rd(os.path.join(SRC, 'style.css')) + '\n' + rd(os.path.join(SRC, 'style_v06.css')) + '\n' + rd(os.path.join(SRC, 'style_v07.css'))
    app = '\n'.join(rd(os.path.join(SRC, n)) for n in ['app-core.js', 'app-steps.js', 'app-camp.js', 'app-bind.js'])
    body = rd(os.path.join(SRC, 'body.html'))
    html = (body.replace('/*__STYLE__*/', style)
                .replace('/*__ART__*/null', art_js)
                .replace('/*__VIDEOS__*/null', videos_js)
                .replace('/*__DATA__*/null', data_js)
                .replace('/*__APP__*/', app))
    for ph in ['/*__STYLE__*/', '/*__ART__*/null', '/*__VIDEOS__*/null', '/*__DATA__*/null', '/*__APP__*/']:
        assert ph not in html, 'unreplaced placeholder: ' + ph
    html_bytes = len(html.encode('utf-8'))
    assert html_bytes <= MAX_HTML_BYTES, 'html too large: %d' % html_bytes
    out_path = SINGLE_OUT if mode == 'single' else OUT
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, 'w', encoding='utf-8') as f:
        f.write(html)
    print('BUILD OK', mode, out_path, len(html), 'chars', '| videos', len(videos), '%.2fMB' % (total_bytes / 1048576.0),
          '| html %.2fMB' % (html_bytes / 1048576.0), '| hero %dKB' % (hero_n // 1024),
          '| partial=' + str(ALLOW_PARTIAL) + (' missing=' + ','.join(missing) if missing else ''),
          '|', datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S'))

if __name__ == '__main__':
    main()
