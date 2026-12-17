# -*- coding: utf-8 -*-
import os, sys, json, re
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent
URL = (ROOT / 'dist' / 'index.html').as_uri()
SHOT = ROOT / 'screenshots'
SHOT.mkdir(exist_ok=True)
PDF = ROOT / 'dist' / 'family-print-pack-A4.pdf'

SPEECH_STUB = """
window.__spoken = [];
(function(){
  var fake = {
    speak: function(u){
      window.__spoken.push({ text: String((u && u.text) || ''), rate: u && u.rate, lang: u && u.lang });
      if (u && typeof u.onend === 'function') { try { u.onend(); } catch(e){} }
    },
    cancel: function(){},
    getVoices: function(){ return []; }
  };
  try { Object.defineProperty(window, 'speechSynthesis', { value: fake, configurable: true }); }
  catch(e) { window.speechSynthesis = fake; }
  if (typeof window.SpeechSynthesisUtterance !== 'function') {
    window.SpeechSynthesisUtterance = function(t){ this.text = t; };
  }
})();
"""


def no_overflow(pg, label):
    sw = pg.evaluate("document.documentElement.scrollWidth")
    cw = pg.evaluate("document.documentElement.clientWidth")
    assert sw <= cw + 1, "%s horizontal overflow: %s > %s" % (label, sw, cw)


def assert_fab_clear(pg, label):
    pos = pg.evaluate("getComputedStyle(document.getElementById('readDock')).position")
    assert pos == 'static', "%s: read dock must stay in normal flow, got %s" % (label, pos)
    pg.evaluate("window.scrollTo(0, document.documentElement.scrollHeight)")
    pg.wait_for_timeout(80)
    hits = pg.evaluate("""(() => {
      var fab = document.querySelector('#readFab').getBoundingClientRect();
      var hits = [];
      document.querySelectorAll('.page button, .page a, .page input, .page textarea, .page .foot').forEach(function(el){
        if(!el.offsetParent) return;
        if(el.closest && el.closest('#readDock')) return;
        var r = el.getBoundingClientRect();
        if(r.width <= 0 || r.height <= 0) return;
        var ix = Math.max(0, Math.min(r.right, fab.right) - Math.max(r.left, fab.left));
        var iy = Math.max(0, Math.min(r.bottom, fab.bottom) - Math.max(r.top, fab.top));
        if(ix > 2 && iy > 2) hits.push({tag: el.tagName, cls: String(el.className).slice(0,30), txt: (el.innerText||el.value||'').trim().slice(0,20), area: Math.round(ix*iy)});
      });
      return hits;
    })()""")
    assert not hits, "%s: read-aloud FAB overlaps controls/footer: %s" % (label, hits)
    pg.evaluate("window.scrollTo(0, 0)")


def clear_toast(pg):
    pg.evaluate("""(() => { var t = document.getElementById('toast'); if(t && t.parentNode) t.parentNode.removeChild(t); })()""")
    pg.wait_for_timeout(30)
    assert pg.evaluate("document.getElementById('toast') === null"), 'toast still present before screenshot'


def shot(pg, name, **kwargs):
    clear_toast(pg)
    kwargs.setdefault('full_page', True)
    pg.screenshot(path=str(SHOT / name), **kwargs)


def main():
    errs = []
    ext_reqs = []
    favicon_reqs = []
    anim_dir = ROOT / 'animation'
    ma_src = (anim_dir / 'make_anims.py').read_text(encoding='utf-8')
    ae_src = (anim_dir / 'anim_engine.py').read_text(encoding='utf-8')
    assert 'p.text(xx, 390, yy, size=20' in ma_src and 'p.line([(336, 356), (944, 356)]' in ma_src, 'origin timeline year font not enlarged'
    assert 'wrap_cn(text, 32)' in ae_src and 'band_h = 64 if len(lines) == 1 else 98' in ae_src, 'subtitle spacing not relaxed'
    manifest = json.loads((anim_dir / 'out' / 'manifest.json').read_text(encoding='utf-8'))
    assert manifest.get('version') == '0.5.2' and len(manifest.get('episodes', [])) == 6, manifest.get('version')
    exp_dur = [45.0, 34.81, 29.4, 28.64, 35.41, 34.45]
    assert all(abs(e['duration'] - d) < 0.02 for e, d in zip(manifest['episodes'], exp_dur)), 'animation durations must stay unchanged'
    assert all(e['bytes'] == (anim_dir / 'out' / (e['id'] + '.mp4')).stat().st_size for e in manifest['episodes']), 'manifest bytes out of sync'
    assert manifest['total_bytes'] == sum(e['bytes'] for e in manifest['episodes']) < 20 * 1024 * 1024
    with sync_playwright() as p:
        b = p.chromium.launch(headless=True)

        # ============ 1. main desktop flow ============
        ctx = b.new_context(viewport={'width': 1440, 'height': 900}, device_scale_factor=1)
        ctx.add_init_script(SPEECH_STUB)
        page = ctx.new_page()
        page.on('console', lambda m: errs.append('console:' + m.text) if m.type == 'error' else None)
        page.on('pageerror', lambda e: errs.append('pageerror:' + str(e)))
        page.on('request', lambda r: ext_reqs.append(r.url) if not r.url.startswith(('file://', 'data:', 'blob:')) else None)
        page.on('request', lambda r: favicon_reqs.append(r.url) if 'favicon.ico' in r.url else None)
        page.goto(URL)
        page.wait_for_timeout(300)
        fav_info = page.evaluate("""(() => { var l = document.querySelector('link[rel="icon"]'); return l ? { href: (l.getAttribute('href') || '').slice(0, 40), hrefLen: (l.getAttribute('href') || '').length } : null; })()""")
        assert fav_info and fav_info['href'].startswith('data:image/svg+xml') and fav_info['hrefLen'] > 200, 'inline data URI favicon missing: %s' % fav_info

        # ---- data pools (clearly bigger than one 8-station run) ----
        meta = page.evaluate("""(() => {
          var D = window.LAB_DATA;
          return {
            sparks: D.sparks.length, quiz: D.dailyQuiz.length, badges: D.badges.length,
            chapters: D.chapters.length, stations: D.route60.length,
            presets: D.classifier.presets.length,
            child: D.nextWord.items.child.length, adult: D.nextWord.items.adult.length, elder: D.nextWord.items.elder.length,
            hall: D.hallucination.tasks.length, adv: D.advancedSentenceCards.length,
            ideas: D.familyProject.ideas.length, baseCards: D.sentenceCards.length,
            stamps: D.stamps.length, magic: D.magicLab.items.length, task: D.taskLab.cards.length, theater: D.theater.episodes.length,
            pool: (D.familyProject.problemPool || []).length, theaterOpts3: D.theater.episodes.every(function(e){ return e.options.length === 3; }),
            theaterOneOk: D.theater.episodes.every(function(e){ return e.options.filter(function(o){ return o.ok; }).length === 1; }),
            plain: D.timelineCards.filter(function(c){ return !!c.plain; }).length, version: D.meta.version
          };
        })()""")
        assert meta['sparks'] >= 24 and meta['quiz'] >= 20 and meta['badges'] == 13, meta
        assert meta['chapters'] == 5 and meta['stations'] == 8, meta
        assert meta['presets'] >= 5 and meta['child'] >= 4 and meta['adult'] >= 4 and meta['elder'] >= 4, meta
        assert meta['hall'] >= 6 and meta['adv'] >= 4 and meta['ideas'] >= 9 and meta['baseCards'] == 4, meta
        assert meta['stamps'] == 8 and meta['magic'] == 4 and meta['task'] >= 3 and meta['theater'] == 5, meta
        assert meta['pool'] >= 8 and meta['theaterOpts3'] and meta['theaterOneOk'], meta
        assert meta['plain'] == 6 and meta['version'] == '0.5.2', meta
        assert any(b['id'] == 'theater' for b in page.evaluate("window.LAB_DATA.badges")), '13th theater badge missing'
        route_ch = page.evaluate("window.LAB_DATA.route60.map(r => r.chapter)")
        assert all(route_ch), 'every station needs a chapter label'
        q4_text = page.evaluate("window.LAB_DATA.dailyQuiz.filter(q => q.id === 'q4')[0].q")
        assert '只喂红苹果' in q4_text and '番茄认成苹果' in q4_text, 'q4 wording not calibrated: %s' % q4_text

        # ---- embedded animation data: six clips, offline, within size budget ----
        videos_info = page.evaluate("""(() => {
          var V = window.LAB_VIDEOS || {}; var out = {};
          Object.keys(V).forEach(function(k){ var v = V[k];
            out[k] = { bytes: v.bytes, mp4: v.mp4.slice(0, 32), poster: v.poster.slice(0, 32), vtt: v.vtt.slice(0, 32),
              dur: v.duration, w: v.width, h: v.height, lines: v.transcript.length,
              text: v.transcript.map(function(x){ return x.text; }).join(' '),
              stations: v.stations };
          });
          return out; })()""")
        assert sorted(videos_info.keys()) == sorted(['overview','origin','learn','nextword','hallucination','boundaries']), videos_info.keys()
        total_video_bytes = sum(v['bytes'] for v in videos_info.values())
        assert 10 * 1024 * 1024 < total_video_bytes < 20 * 1024 * 1024, total_video_bytes
        for vk, vv in videos_info.items():
            assert vv['mp4'].startswith('data:video/mp4;base64,') and vv['poster'].startswith('data:image/jpeg;base64,') and vv['vtt'].startswith('data:text/vtt'), vk
            assert vv['w'] == 1280 and vv['h'] == 720 and 20 <= vv['dur'] <= 60 and vv['lines'] >= 5, (vk, vv['dur'], vv['lines'])
        assert '图灵' in videos_info['overview']['text'] and '番茄' in videos_info['learn']['text'], 'overview/learn captions missing key story'
        origin_text = videos_info['origin']['text']
        assert '图灵' in origin_text and '1955' in origin_text and '寒冬' in origin_text and '2022' in origin_text, 'origin captions missing timeline story'
        assert '伞' in videos_info['nextword']['text'] and '说得肯定' in videos_info['hallucination']['text'] and '约定' in videos_info['boundaries']['text']
        assert videos_info['overview']['stations'] == [] and videos_info['origin']['stations'] == [1] and videos_info['learn']['stations'] == [2] and videos_info['nextword']['stations'] == [3] and videos_info['hallucination']['stations'] == [4] and videos_info['boundaries']['stations'] == [7], {k: v['stations'] for k, v in videos_info.items()}

        # ---- no regression: pink/lilac/sky palette ----
        cols = page.evaluate("""(() => { var s = getComputedStyle(document.documentElement);
          return [s.getPropertyValue('--pink').trim(), s.getPropertyValue('--lilac').trim(), s.getPropertyValue('--sky').trim()]; })()""")
        assert cols == ['#FF8FBF', '#B99CFF', '#7FD3FF'], cols

        # ---- home baseline ----
        shot(page, 'home-1440.png')
        assert_fab_clear(page, 'desktop home')
        assert '家庭 AI' in page.inner_text('h1'), 'home h1 missing'
        home = page.inner_text('#view-home')
        assert '60' not in home and '分钟' not in home, 'fixed-time copy still on home'
        assert '已完成 0 / 8 站' in home, 'home progress missing'
        assert '灵感签' in home and '不赶时间' in home
        assert '每日小侦探' in home and '我的发现册' in home
        assert '/ %d 签' % meta['sparks'] in home, 'expanded spark pool not shown'
        assert page.locator('#view-home .step').count() == 8, 'must keep 8 stations'
        assert page.locator('.mode-btn').count() == 4, 'must keep 4 entries'
        assert page.locator('#view-home .step .ch').count() == 8
        assert page.locator('#view-home .step .ch').all_inner_texts() == route_ch, 'home map chapters mismatch'
        assert page.locator('[data-act="open-print"]').count() >= 1
        assert page.locator('#readFab').count() == 1
        dock_state = page.evaluate("(() => { var d = document.getElementById('readDock'); var t = document.getElementById('readFabToggle'); return { pos: getComputedStyle(d).position, inPage: !!d.closest('.page'), toggle: getComputedStyle(t).display !== 'none' }; })()")
        assert dock_state == {'pos': 'static', 'inPage': True, 'toggle': True}, dock_state
        assert page.locator('#timerDisplay, #timerState, [data-act="timer"]').count() == 0
        assert page.locator('#view-home .videofeature[data-vid="overview"]').count() == 1, 'overview animation entry missing'
        ovv = page.evaluate("""(() => { var v = document.querySelector('#view-home .videofeature video.vfvideo');
          return v ? { src: v.getAttribute('src'), autoplay: v.hasAttribute('autoplay'), poster: (v.getAttribute('poster') || '').slice(0, 32), controls: v.hasAttribute('controls') } : null; })()""")
        assert ovv and ovv['src'] is None and not ovv['autoplay'] and ovv['poster'].startswith('data:image/jpeg;base64,') and ovv['controls'], ovv
        assert page.locator('#view-home .videofeature .vfplay').count() == 1
        assert '已集 0 / 8 枚印章' in home, 'home stamp progress missing'
        assert page.locator('#view-home .stampcell').count() == 8 and page.locator('#view-home .stampcell.on').count() == 0
        assert page.locator('#view-home .step .stampmark').count() == 8
        assert '毕业卡' in home and '已集' in home, 'graduation card hint missing on home'

        # ---- rotating pools actually rotate by day ----
        rot = page.evaluate("(() => { var L = window.__lab; return [L.sparkIndex(0), L.sparkIndex(1), L.quizIndex(0), L.quizIndex(1)]; })()")
        assert rot[0] != rot[1], 'spark rotation across days broken'
        assert rot[2] != rot[3], 'quiz rotation across days broken'

        # ---- daily quiz: answer correctly, wrong + correct ----
        q = page.evaluate("""(() => { var qs = window.LAB_DATA.dailyQuiz; var t = document.getElementById('quizQuestion').textContent;
          for (var i = 0; i < qs.length; i++) if (qs[i].q === t) return qs[i]; return null; })()""")
        assert q, 'daily quiz question not found'
        page.click('[data-act="quiz-answer"][data-q="%s"][data-i="%d"]' % (q['id'], q['answer']))
        page.wait_for_timeout(100)
        fb = page.inner_text('#quizFeedback')
        assert '答对啦' in fb and q['why'] in fb, fb
        assert page.inner_text('#badgeCount') == '1', 'quiz badge not awarded'
        assert page.locator('[data-badge="quiz"].on').count() == 1
        # switch to next question, answer wrong then right
        page.click('[data-act="quiz-next"]')
        page.wait_for_timeout(80)
        q2 = page.evaluate("""(() => { var qs = window.LAB_DATA.dailyQuiz; var t = document.getElementById('quizQuestion').textContent;
          for (var i = 0; i < qs.length; i++) if (qs[i].q === t) return qs[i]; return null; })()""")
        assert q2 and q2['id'] != q['id'], 'quiz-next did not change question'
        wrong = (q2['answer'] + 1) % len(q2['options'])
        page.click('[data-act="quiz-answer"][data-q="%s"][data-i="%d"]' % (q2['id'], wrong))
        page.wait_for_timeout(80)
        assert '再想想' in page.inner_text('#quizFeedback'), 'wrong-answer feedback missing'
        page.click('[data-act="quiz-answer"][data-q="%s"][data-i="%d"]' % (q2['id'], q2['answer']))
        page.wait_for_timeout(80)
        assert '答对啦' in page.inner_text('#quizFeedback')
        assert '已答对 2 题' in page.inner_text('#view-home'), 'quiz progress not shown'

        # ---- mode switch ----
        page.click('.mode-btn[data-mode="elder"]')
        assert page.get_attribute('body', 'data-mode') == 'elder'
        page.click('.mode-btn[data-mode="family"]')

        # ---- start, step 0: opening family problem ----
        page.click('[data-act="start"]')
        page.wait_for_timeout(150)
        assert '看时间' not in page.inner_text('#view-step'), 'stale "看时间" copy remains'
        assert not page.evaluate("window.__lab.stepHasEvidence(0)")
        assert '还没写家庭问题' in page.evaluate("window.__lab.friendlyTip(0)")
        page.click('[data-act="fam-random"]')
        page.wait_for_timeout(90)
        rnd_problem = page.input_value('#famProb')
        assert rnd_problem and rnd_problem in page.evaluate("window.LAB_DATA.familyProject.problemPool"), 'fam-random did not fill from problem pool: %s' % rnd_problem
        assert page.evaluate("window.__lab.S.familyProblem") == rnd_problem, 'fam-random state mismatch'
        assert page.evaluate("window.__lab.S.stamps[0] === true"), 'fam-random did not stamp station 1 immediately'
        assert '已盖章' in page.inner_text('#stepStampState'), 'stamp bar did not refresh after fam-random'
        assert page.evaluate("window.__lab.stepHasEvidence(0)")
        page.fill('#famProb', '帮我把明天的书包清单整理好')
        page.wait_for_timeout(60)
        assert '已盖章' in page.inner_text('#stepStampState'), 'stamp bar did not update immediately after family problem input'
        assert 'on' in (page.get_attribute('#view-step .stampbar', 'class') or ''), 'stamp bar not marked on'
        assert page.evaluate("window.__lab.stepHasEvidence(0)")
        shot(page, 'step-open-1440.png')
        page.click('[data-act="step-next"]')
        assert page.locator('#view-step .videofeature[data-vid="origin"]').count() == 1, 'origin animation missing on station 2'
        assert page.locator('#view-step .videofeature[data-vid="learn"]').count() == 0, 'station 2 should offer origin animation, not learn'

        # ---- step 1 origin: 6 timeline cards ----
        tl_pool = page.evaluate("""(() => {
          var items = Array.prototype.slice.call(document.querySelectorAll('#view-step .tlpoolitem'));
          var cards = window.LAB_DATA.timelineCards;
          return {
            n: items.length,
            details: items.filter(function(it){ return it.querySelector('details.tldetail p') && it.querySelectorAll('details.tldetail').length === 1; }).length,
            plain: items.every(function(it){ var b = it.querySelector('button.tlcard'); var s = b ? b.querySelector('strong') : null; var idx = b ? Number(b.getAttribute('data-i')) : -1; return !!(s && cards[idx] && s.textContent.trim() === cards[idx].plain); }),
            open: document.querySelectorAll('#view-step details.tldetail[open]').length
          };
        })()""")
        assert tl_pool == {'n': 6, 'details': 6, 'plain': True, 'open': 0}, 'timeline front should be short plain text with collapsed details: %s' % tl_pool
        for i in range(6):
            page.click('[data-act="tl-pick"][data-i="%d"]' % i)
            page.wait_for_timeout(40)
        assert '排对了' in page.inner_text('#view-step'), 'timeline not solved'
        assert page.evaluate("window.__lab.stepHasEvidence(1)")
        assert page.evaluate("window.__lab.friendlyTip(1)") == '', 'solved timeline still shows unfinished tip'
        tl_placed = page.evaluate("""(() => {
          var cards = Array.prototype.slice.call(document.querySelectorAll('#view-step .tlcard.placed'));
          return {
            n: cards.length,
            details: cards.filter(function(c){ return !!c.querySelector('details.tldetail p'); }).length,
            plainOnly: cards.map(function(c){ return (c.querySelector('strong') || {textContent:''}).textContent.trim(); }),
            open: document.querySelectorAll('#view-step .tlcard.placed details.tldetail[open]').length
          };
        })()""")
        assert tl_placed['n'] == 6 and tl_placed['details'] == 6 and tl_placed['open'] == 0, tl_placed
        plains = page.evaluate("window.LAB_DATA.timelineCards.map(function(c){ return c.plain; })")
        assert all(p in tl_placed['plainOnly'] for p in plains), 'timeline front missing plain text: %s' % tl_placed['plainOnly']
        page.click('#view-step .tlcard.placed .tldetail summary')
        page.wait_for_timeout(60)
        assert page.evaluate("document.querySelectorAll('#view-step .tlcard.placed details.tldetail[open]').length") == 1, 'timeline details did not expand'
        page.click('#view-step .tlcard.placed .tldetail summary')
        page.wait_for_timeout(50)
        assert page.evaluate("document.querySelectorAll('#view-step .tlcard.placed details.tldetail[open]').length") == 0, 'timeline details did not collapse'
        shot(page, 'step-origin-1440.png')
        page.click('[data-act="step-next"]')

        # ---- step 2 classifier ----
        t0 = page.inner_text('#view-step')
        assert '喂它例子' in t0
        assert page.locator('#view-step .videofeature[data-vid="learn"]').count() == 1, 'learn animation missing on station 3'
        assert page.locator('[data-act="cls-preset"]').count() == meta['presets']
        shot(page, 'step-classifier-1440.png')
        page.click('[data-act="cls-preset"][data-id="apple-tomato"]')
        page.click('[data-act="cls-preset"][data-id="all-four"]')
        page.wait_for_timeout(80)
        t2 = page.inner_text('#view-step')
        assert '88%' in t2 or '被认成苹果' in t2, 'classifier preset render issue'
        assert page.get_attribute('[data-act="cls-preset"][data-id="all-four"]', 'aria-pressed') == 'true', 'selected preset state missing'
        assert page.evaluate("window.__lab.stepHasEvidence(2)")
        assert page.evaluate("window.__lab.S.stamps[2] === true"), 'station 3 stamp not awarded after classifier preset'
        page.click('[data-act="step-next"]')

        # ---- step 3 next word ----
        assert page.locator('#view-step .videofeature[data-vid="nextword"]').count() == 1, 'nextword animation missing on station 4'
        assert page.locator('[data-act="nw-item"]').count() >= 4, 'next-word bank not expanded'
        page.click('[data-act="nw-choice"][data-w="伞"]')
        assert page.evaluate("window.__lab.stepHasEvidence(3)")
        page.click('[data-act="nw-sub"][data-sub="1"]')
        assert '可能性' in page.inner_text('#view-step')
        shot(page, 'step-nextword-1440.png')
        page.click('[data-act="nw-sub"][data-sub="2"]')
        assert '换一个开头' in page.inner_text('#view-step')
        page.click('[data-act="nw-sub"][data-sub="3"]')
        page.eval_on_selector('#tempRange', "el => { el.value = 160; el.dispatchEvent(new Event('input', {bubbles:true})); }")
        page.wait_for_timeout(80)
        assert '偏发散' in page.inner_text('#tempState'), page.inner_text('#tempState')
        page.click('[data-act="step-next"]')

        # ---- step 4 hallucination: 6 tasks ----
        assert page.locator('#view-step .videofeature[data-vid="hallucination"]').count() == 1, 'hallucination animation missing on station 5'
        assert page.locator('[data-act="hall-tab"]').count() == meta['hall']
        for tab in range(3):
            page.click('[data-act="hall-tab"][data-i="%d"]' % tab)
            page.wait_for_timeout(40)
            assert ('第 %d 关' % (tab + 1)) in page.inner_text('.hallnow'), 'hall tab switch notice missing'
            page.click('[data-act="hall-open"]')
        assert '事实卡' in page.inner_text('#view-step')
        for i in range(3):
            page.check('[data-change="hall-verify"][data-i="%d"]' % i)
        assert page.evaluate("window.__lab.stepHasEvidence(4)")
        shot(page, 'step-hallucination-1440.png')
        page.click('[data-act="step-next"]')

        # ---- step 5 sentence cards: magic prompts + 4 advanced ----
        assert page.locator('.scard').count() == 8, 'advanced sentence cards missing'
        assert page.locator('.scard.magicpass').count() == 4 and page.locator('.scard.adv').count() == 4
        step5 = page.inner_text('#view-step')
        assert '魔法口令大挑战' in step5 and '预置演示' in step5, 'magic prompt panel missing'
        assert page.inner_text('#magicLit') == '0', 'magic lit counter should start at 0'
        for mn in range(1, 5):
            page.click('[data-act="magic-say"][data-n="%d"]' % mn)
            page.wait_for_timeout(70)
        assert page.inner_text('#magicLit') == '4', 'four magic prompts did not light up'
        assert page.locator('.scard.magicpass.on').count() == 4 and page.locator('.magicafter').count() == 4, 'magic before/after demo missing'
        assert page.locator('.magicdone').count() == 1 and '魔法生效' in page.inner_text('#view-step'), 'magic completion feedback missing'
        assert page.evaluate("window.__lab.S.stamps[5] === true"), 'station 6 stamp not awarded after magic prompts'
        page.click('[data-act="copy"][data-n="1"]')
        page.wait_for_timeout(120)
        page.fill('textarea[data-input="sentencePractice"]', '请解释一下什么叫预测下一个词。')
        assert page.evaluate("window.__lab.stepHasEvidence(5)")
        assert '真 AI 演示（可选）' in page.inner_text('#view-step')
        assert '进阶句型卡' in page.inner_text('#view-step')
        shot(page, 'step-sentence-1440.png')
        page.click('[data-act="step-next"]')

        # ---- step 6 project: task cards + own mini project ----
        assert page.locator('[data-act="task-tab"]').count() == 3, 'need 3 task cards'
        assert page.locator('.taskcard').count() == 1
        assert '预置演示' in page.inner_text('.taskpanel'), 'task demo must be labelled 预置演示'
        assert page.get_attribute('.taskcard', 'data-id') == 'weekend'
        assert page.locator('.taskanswer').count() == 0, 'preset AI answer should be collapsed before asking'
        page.click('[data-act="task-ask"]')
        page.wait_for_timeout(80)
        assert page.locator('.taskanswer').count() == 1 and '预置演示' in page.inner_text('.taskanswer')
        assert page.evaluate("window.__lab.S.task.viewed === true")
        assert '收起预置 AI 回答' in page.inner_text('[data-act="task-ask"]'), 'task-ask should offer collapse label when open'
        page.click('[data-act="task-ask"]')
        page.wait_for_timeout(70)
        assert page.locator('.taskanswer').count() == 0 and page.evaluate("window.__lab.S.task.viewed === false"), 'task-ask did not collapse preset answer'
        page.click('[data-act="task-ask"]')
        page.wait_for_timeout(70)
        assert page.locator('.taskanswer').count() == 1 and page.evaluate("window.__lab.S.task.viewed === true")
        assert page.locator('.taskchips .taskchip').count() == 3, 'verify questions should render as compact chips'
        for ti in range(3):
            assert page.get_attribute('[data-act="task-check"][data-i="%d"]' % ti, 'aria-pressed') in (None, 'false'), 'verify chip should start unpressed'
            page.click('[data-act="task-check"][data-i="%d"]' % ti)
            page.wait_for_timeout(60)
        assert page.locator('.taskchips .taskchip.on').count() == 3 and page.locator('.taskdetail').count() == 3, 'three verify checks missing'
        page.click('[data-act="task-decide"][data-dec="verify"]')
        page.wait_for_timeout(80)
        assert page.locator('.taskfeedback').count() == 1 and '先核实' in page.inner_text('.taskfeedback') and '好选择' in page.inner_text('.taskfeedback'), 'task decision feedback missing'
        assert page.evaluate("window.__lab.S.stamps[6] === true"), 'station 7 stamp not awarded after task card'
        page.click('[data-act="task-tab"][data-id="scam"]')
        page.wait_for_timeout(80)
        assert page.get_attribute('.taskcard', 'data-id') == 'scam' and '奶奶' in page.inner_text('.taskcard'), 'task card switch failed'
        page.click('[data-act="task-tab"][data-id="weekend"]')
        page.wait_for_timeout(60)
        page.click('[data-act="task-ask"]')
        page.wait_for_timeout(60)
        page.click('[data-act="task-decide"][data-dec="verify"]')
        page.wait_for_timeout(60)
        assert page.locator('[data-act="chip"][data-target="proj-idea"]').count() >= 9
        page.click('[data-act="chip"][data-target="proj-idea"]')
        page.fill('input[data-input="proj-asked"]', '请帮我排周六上午的行程')
        page.fill('input[data-input="proj-verified"]', '查了公交官网和天气')
        page.fill('input[data-input="proj-reason"]', '官网时间对得上，就采用了')
        assert '官网时间对得上' in page.inner_text('#projPreview')
        assert page.evaluate("window.__lab.stepHasEvidence(6)")
        shot(page, 'step-project-1440.png')
        page.click('[data-act="step-next"]')

        # ---- step 7 agreement: mini-theater (3 options, 3-episode stamp) + 5 agreements ----
        step7 = page.inner_text('#view-step')
        assert '判断小剧场' in step7 and '预置演示' in step7
        assert page.locator('[data-act="theater-tab"]').count() == 5
        assert page.locator('.theateropt').count() == 3, 'each theater episode should offer 3 options'
        opts_ok = page.evaluate("window.LAB_DATA.theater.episodes.map(function(e){ return e.options.map(function(o){ return !!o.ok; }); })")
        assert all(sum(x) == 1 and len(x) == 3 for x in opts_ok), opts_ok
        wrong_i0 = opts_ok[0].index(False)
        correct_i0 = opts_ok[0].index(True)
        page.click('[data-act="theater-answer"][data-i="%d"]' % wrong_i0)
        page.wait_for_timeout(80)
        assert page.locator('.theaterfb.wrong').count() == 1 and '再想想' in page.inner_text('.theaterfb')
        assert page.evaluate("window.__lab.S.stamps[7] === false"), 'one wrong theater answer must not stamp station 8'
        assert page.evaluate("window.__lab.theaterAnsweredCount() === 1 && window.__lab.theaterCorrectCount() === 0")
        page.click('[data-act="theater-answer"][data-i="%d"]' % correct_i0)
        page.wait_for_timeout(80)
        assert page.locator('.theaterfb.right').count() == 1 and '判断正确' in page.inner_text('.theaterfb')
        assert page.evaluate("window.__lab.S.stamps[7] === false"), 'one episode answered should not stamp station 8 yet'
        assert '再答 2 集' in page.evaluate("window.__lab.friendlyTip(7)"), 'one-episode tip should mention two more episodes'
        # second distinct episode
        page.click('[data-act="theater-tab"][data-i="1"]')
        page.wait_for_timeout(70)
        page.click('[data-act="theater-answer"][data-i="%d"]' % opts_ok[1].index(True))
        page.wait_for_timeout(80)
        assert page.evaluate("window.__lab.theaterAnsweredCount() === 2 && window.__lab.theaterCorrectCount() === 2")
        assert page.evaluate("window.__lab.S.stamps[7] === false"), 'two episodes answered should not stamp station 8 yet'
        assert '再答 1 集' in page.evaluate("window.__lab.friendlyTip(7)"), 'two-episode tip should mention one more episode'
        # third distinct episode -> stamp
        page.click('[data-act="theater-tab"][data-i="2"]')
        page.wait_for_timeout(70)
        page.click('[data-act="theater-answer"][data-i="%d"]' % opts_ok[2].index(True))
        page.wait_for_timeout(100)
        assert page.evaluate("window.__lab.theaterAnsweredCount() === 3 && window.__lab.S.stamps[7] === true"), 'three distinct episodes should stamp station 8'
        assert '已盖章' in page.inner_text('#stepStampState'), 'stamp bar not refreshed after theater stamp'
        assert page.evaluate("window.__lab.stepHasEvidence(7)")
        # finish all five correctly -> 13th badge
        for i in (3, 4):
            page.click('[data-act="theater-tab"][data-i="%d"]' % i)
            page.wait_for_timeout(70)
            page.click('[data-act="theater-answer"][data-i="%d"]' % opts_ok[i].index(True))
            page.wait_for_timeout(80)
        assert page.evaluate("window.__lab.theaterCorrectCount() === 5 && window.__lab.theaterAnsweredCount() === 5"), 'all five episodes should be correct'
        assert page.evaluate("window.__lab.earnedBadges().some(function(b){ return b.id === 'theater'; })"), 'theater badge not awarded after 5 correct episodes'
        assert '已盖约定守护章' in page.inner_text('.theatergoal')
        page.click('[data-act="agree-all"]')
        page.wait_for_timeout(80)
        assert page.evaluate("window.__lab.stepHasEvidence(7)")
        assert page.locator('.agreeitem input:checked').count() == 5
        assert page.locator('#view-step .videofeature[data-vid="boundaries"]').count() == 1, 'boundaries animation missing on station 8'
        shot(page, 'step-agreement-1440.png')
        page.click('[data-act="step-next"]')
        page.wait_for_timeout(200)

        # ---- result sheet ----
        sheet = page.inner_text('#printSheet')
        assert '家庭 AI 实验室 · 成果卡' in sheet
        assert '官网时间对得上' in sheet
        assert '帮我把明天的书包清单整理好' in sheet, 'family problem not shown on result card'
        assert '我们开场写下的家庭问题' in sheet
        assert '现在回头看' in sheet and '哪些能让 AI 帮忙，哪一步一定要核实' in sheet, 'reflection prompt missing on result'
        assert page.evaluate("window.__lab.S.done.every(Boolean)"), 'all eight completed steps should be recorded'
        # five chapters / map / result card consistency
        ch_labels = page.evaluate("window.LAB_DATA.chapters.map(c => c.label)")
        assert len(ch_labels) == 5
        for lab in ch_labels:
            assert lab in sheet, 'chapter missing on result card: ' + lab
        routes = page.evaluate("window.LAB_DATA.route60.map(r => r.title)")
        for idx, rt in enumerate(routes):
            assert '第 %d 站 %s' % (idx + 1, rt) in sheet, 'station missing on result card: ' + rt
        assert page.locator('#sheetMap .sheetmap li').count() == 5
        assert page.locator('#sheetMap .mstation.on').count() == 7
        assert '已走完 8 / 8 站' in sheet
        assert '已收集 12 / 13 枚徽章' in sheet, page.inner_text('#sheetBadges')
        assert page.evaluate("window.__lab.stampCount() === 8 && window.__lab.S.stamps.every(Boolean)"), 'all eight stations should be stamped'
        assert page.locator('#gradCard.on').count() == 1 and page.locator('#gradCard').count() == 1
        grad_txt = page.inner_text('#gradCard')
        assert '小小 AI 探索者' in grad_txt and '已集 8 / 8 枚探索印章' in grad_txt, grad_txt[:200]
        assert '帮我把明天的书包清单整理好' in grad_txt, 'graduation card missing family problem'
        assert page.locator('#gradCard .gradstamp.on').count() == 8 and page.locator('#gradCard .gradsign').count() == 1
        # v0.5.2 playful result card: inline SVG art, colour sections, big number, sticker stamps/badges
        assert page.locator('#printSheet.resultv2').count() == 1, 'resultv2 wrapper missing'
        assert page.locator('#printSheet .rheroart').count() == 1
        assert page.evaluate("document.querySelector('#printSheet .rheroart').tagName.toLowerCase() === 'svg' && document.querySelector('#printSheet .rheroart').getAttribute('viewBox') === '0 0 280 160'"), 'hero illustration must be inline SVG'
        assert page.inner_text('.rbigscore .rnum') == '8', 'big score number missing'
        assert page.locator('#printSheet .rsec').count() >= 7, 'colour result sections missing'
        assert page.locator('#printSheet .rch').count() == 5 and page.locator('#printSheet .rch .chico').count() == 5, 'chapter cards missing'
        assert page.locator('#printSheet .rgains .gains li').count() == 4 and page.locator('#printSheet .rcards .sheetcards li').count() == 4, 'result grids missing'
        assert page.locator('#printSheet .sheetbadge').count() == 12, 'badge stickers missing'
        assert page.locator('#printSheet svg').count() >= 2, 'inline SVG illustrations missing'
        assert page.evaluate("document.querySelectorAll('#printSheet svg image, #printSheet img').length") == 0, 'result card must not use raster/external images'
        assert page.evaluate("Array.prototype.every.call(document.querySelectorAll('#printSheet [href], #printSheet [src]'), function(el){ var v = el.getAttribute('href') || el.getAttribute('src') || ''; return !/^https?:/i.test(v); })"), 'result card must not use external URLs'
        shot(page, 'result-1440.png')
        assert_fab_clear(page, 'desktop result')

        # ---- persistence ----
        page.reload()
        page.wait_for_timeout(250)
        home2 = page.inner_text('#view-home')
        assert '已完成 8 / 8 站' in home2, 'persistence failed'
        assert '已答对 2 题' in home2, 'quiz answers not persisted'
        assert '60' not in home2 and '分钟' not in home2
        assert int(page.inner_text('#badgeCount')) == 12
        assert page.locator('.badge.on').count() == 12
        assert page.locator('#view-home .stampcell.on').count() == 8, 'stamps not persisted'
        assert page.inner_text('#stampCount') == '8'
        assert page.evaluate("window.__lab.S.magicTried && Object.keys(window.__lab.S.magicTried).length === 4"), 'magic progress not persisted'
        assert page.evaluate("!!window.__lab.S.task && window.__lab.S.task.viewed === true && window.__lab.S.task.decision === 'verify'"), 'task state not persisted'
        assert page.evaluate("Object.keys(window.__lab.S.theater || {}).length === 5 && window.__lab.theaterCorrectCount() === 5"), 'theater answers not persisted'

        # ---- inspiration sign rotation + persistence + use ----
        s1 = page.inner_text('#sparkText')
        page.click('[data-act="spark-next"]')
        page.wait_for_timeout(60)
        s2 = page.inner_text('#sparkText')
        assert s1 != s2, 'spark sign did not rotate'
        page.reload()
        page.wait_for_timeout(150)
        assert page.inner_text('#sparkText') == s2, 'spark sign choice not persisted'
        page.click('[data-act="spark-use"]')
        page.wait_for_timeout(120)
        assert page.locator('[data-input="proj-idea"]').input_value() == s2, 'spark not placed in project'
        assert page.evaluate("window.__lab.earnedBadges().length") == 13, 'spark badge not awarded / collection not complete'
        page.click('[data-act="go-home"]')
        page.wait_for_timeout(100)
        assert page.inner_text('#badgeCount') == '13', 'collection not complete after spark use'
        assert page.locator('[data-act="continue"]').count() == 1, 'continue button missing'

        # ---- printable A4 pack: same data, 4 pages, PDF ----
        page.click('[data-act="open-print"]')
        page.wait_for_timeout(150)
        pp = page.inner_text('#view-print')
        assert page.locator('#view-print .a4sheet').count() == 4
        for tc in page.evaluate("window.LAB_DATA.timelineCards"):
            assert tc['label'] in pp and tc['text'] in pp, 'print pack missing timeline card ' + tc['label']
        for sc in page.evaluate("window.LAB_DATA.sentenceCards.concat(window.LAB_DATA.advancedSentenceCards)"):
            assert sc['template'] in pp, 'print pack missing sentence card ' + sc['action']
        for v in page.evaluate("window.LAB_DATA.hallucination.verifyQuestions"):
            assert v['q'] in pp, 'print pack missing verify question'
        for a in page.evaluate("window.LAB_DATA.agreement"):
            assert a in pp, 'print pack missing agreement'
        for idx, rt in enumerate(routes):
            assert ('第 %d 站 · %s' % (idx + 1, rt)) in pp, 'leader script missing station ' + rt
        shot(page, 'print-pack-1440.png')
        page.emulate_media(media='print')
        page.pdf(path=str(PDF), print_background=True, prefer_css_page_size=True)
        page.emulate_media(media='screen')
        pdf_bytes = PDF.read_bytes()
        pages = len(re.findall(rb'/Type\s*/Page\b', pdf_bytes))
        assert pages == 4, 'print pack should be exactly 4 A4 pages, got %d' % pages
        page.click('#view-print [data-act="go-home"]')
        page.wait_for_timeout(100)

        # ---- no timers / no fixed duration anywhere in steps ----
        for i in range(8):
            page.evaluate("window.__lab.curStep = %d; window.__lab.view = 'step'; window.__lab.render();" % i)
            page.wait_for_timeout(30)
            txt = page.inner_text('#view-step')
            assert '60' not in txt and '分钟' not in txt and '计时' not in txt, 'time-limited copy in step %d' % (i + 1)
            assert page.locator('#timerDisplay, #timerState').count() == 0
        assert not favicon_reqs, 'browser still requested /favicon.ico despite inline data URI: %s' % favicon_reqs

        ctx.close()

        # ============ 1b. embedded animations: click-to-play, skip persistence, transcript ============
        vctx = b.new_context(viewport={'width': 1280, 'height': 900}, device_scale_factor=1)
        vp = vctx.new_page()
        vp.on('console', lambda m: errs.append('video console:' + m.text) if m.type == 'error' else None)
        vp.on('pageerror', lambda e: errs.append('video pageerror:' + str(e)))
        vp.on('request', lambda r: ext_reqs.append(r.url) if not r.url.startswith(('file://', 'data:', 'blob:')) else None)
        vp.goto(URL)
        vp.wait_for_timeout(250)
        load_state = vp.evaluate("""(() => {
          var f = document.querySelector('.videofeature[data-vid="overview"]');
          var ld = f ? f.querySelector('.vfloading') : null;
          return ld ? { text: ld.textContent, hidden: ld.classList.contains('hidden') } : null;
        })()""")
        assert load_state and '动画加载中' in load_state['text'] and load_state['hidden'], 'video loading indicator missing before play: %s' % load_state
        assert vp.evaluate("""(() => {
          var v = document.getElementById('video-overview');
          v.dispatchEvent(new Event('waiting', { bubbles: true }));
          var ld = document.querySelector('.videofeature[data-vid=overview] .vfloading');
          return ld && !ld.classList.contains('hidden');
        })()"""), 'loading indicator did not show on video waiting event'
        vp.evaluate("""document.getElementById('video-overview').dispatchEvent(new Event('loadeddata', { bubbles: true }));""")
        assert vp.evaluate("document.querySelector('.videofeature[data-vid=overview] .vfloading').classList.contains('hidden')"), 'loading indicator did not hide after loadeddata'
        vp.click('[data-act="play-video"][data-vid="overview"]')
        vp.wait_for_function("document.querySelector('.videofeature[data-vid=overview] .vfloading').classList.contains('hidden')", timeout=5000)
        vp.wait_for_timeout(150)
        vstate = vp.evaluate("""(() => { var v = document.getElementById('video-overview'); return { src: (v.getAttribute('src') || '').slice(0, 22), playHidden: document.querySelector('.videofeature[data-vid=overview] .vfplay').classList.contains('hidden') }; })()""")
        assert vstate['src'].startswith('data:video/mp4;base64,') and vstate['playHidden'], vstate
        vp.click('[data-act="skip-video"][data-vid="overview"]')
        vp.wait_for_timeout(100)
        assert vp.locator('.videoskipped[data-vid="overview"]').count() == 1
        assert vp.locator('.videofeature[data-vid="overview"]').count() == 0
        assert vp.locator('#view-home .step').count() == 8, 'skipping animation must not block exploration'
        dtoast = vp.evaluate("(() => { var t = document.getElementById('toast'); return t ? { txt: t.innerText, top: t.style.top, bottom: t.style.bottom } : null; })()")
        assert dtoast and '跳过' in dtoast['txt'] and dtoast['top'] == '' and dtoast['bottom'] == '', 'desktop toast positioning regressed: %s' % dtoast
        vp.reload()
        vp.wait_for_timeout(220)
        assert vp.locator('.videoskipped[data-vid="overview"]').count() == 1, 'video skip not persisted'
        vp.click('[data-act="show-video"][data-vid="overview"]')
        vp.wait_for_timeout(100)
        assert vp.locator('.videofeature[data-vid="overview"]').count() == 1, 'show-video did not restore'
        assert vp.evaluate("document.querySelector('.videofeature[data-vid=overview] video').getAttribute('src') === null"), 'video src set before click'
        assert vp.locator('.videofeature[data-vid="overview"] details.vftrans').count() == 1, 'transcript block missing'
        assert '图灵' in (vp.text_content('.videofeature[data-vid="overview"] details.vftrans') or ''), 'transcript missing story text'
        vctx.close()

        # ============ 1c. theater rules: agreement alone does not stamp; 3 distinct episodes (even wrong) stamp; 5 correct -> 13th badge ============
        thctx = b.new_context(viewport={'width': 1440, 'height': 900}, device_scale_factor=1)
        thp = thctx.new_page()
        thp.on('console', lambda m: errs.append('theater console:' + m.text) if m.type == 'error' else None)
        thp.on('pageerror', lambda e: errs.append('theater pageerror:' + str(e)))
        thp.goto(URL)
        thp.wait_for_timeout(220)
        thp.evaluate("window.__lab.view = 'step'; window.__lab.curStep = 7; window.__lab.render();")
        thp.wait_for_timeout(80)
        opts_ok2 = thp.evaluate("window.LAB_DATA.theater.episodes.map(function(e){ return e.options.map(function(o){ return !!o.ok; }); })")
        thp.check('[data-change="agreement"][data-i="0"]')
        thp.wait_for_timeout(80)
        assert thp.evaluate("window.__lab.S.stamps[7] === false && window.__lab.theaterAnsweredCount() === 0"), 'agreement checkbox alone must not stamp station 8'
        assert thp.evaluate("window.__lab.stepHasEvidence(7) === false")
        assert '还没做判断小剧场' in thp.evaluate("window.__lab.friendlyTip(7)")
        for i in range(3):
            thp.click('[data-act="theater-tab"][data-i="%d"]' % i)
            thp.wait_for_timeout(60)
            thp.click('[data-act="theater-answer"][data-i="%d"]' % opts_ok2[i].index(False))
            thp.wait_for_timeout(70)
        assert thp.evaluate("window.__lab.theaterAnsweredCount() === 3 && window.__lab.theaterCorrectCount() === 0"), 'wrong answers should count toward 3-episode stamp'
        assert thp.evaluate("window.__lab.S.stamps[7] === true && window.__lab.stepHasEvidence(7)"), '3 distinct episodes should stamp even if wrong'
        assert not thp.evaluate("window.__lab.earnedBadges().some(function(b){ return b.id === 'theater'; })"), 'theater badge must require all 5 correct'
        for i in range(3):
            thp.click('[data-act="theater-tab"][data-i="%d"]' % i)
            thp.wait_for_timeout(50)
            thp.click('[data-act="theater-answer"][data-i="%d"]' % opts_ok2[i].index(True))
            thp.wait_for_timeout(60)
        for i in (3, 4):
            thp.click('[data-act="theater-tab"][data-i="%d"]' % i)
            thp.wait_for_timeout(50)
            thp.click('[data-act="theater-answer"][data-i="%d"]' % opts_ok2[i].index(True))
            thp.wait_for_timeout(60)
        assert thp.evaluate("window.__lab.theaterCorrectCount() === 5 && window.__lab.theaterAnsweredCount() === 5")
        assert thp.evaluate("window.__lab.earnedBadges().some(function(b){ return b.id === 'theater'; })"), 'theater badge missing after all 5 correct'
        thctx.close()

        # ============ 2. elder mode one-click read-aloud on home / every step / result ============
        ectx = b.new_context(viewport={'width': 1440, 'height': 900}, device_scale_factor=1)
        ectx.add_init_script(SPEECH_STUB)
        ep = ectx.new_page()
        ep.on('pageerror', lambda e: errs.append('elder pageerror:' + str(e)))
        ep.goto(URL)
        ep.wait_for_timeout(250)
        ep.click('.mode-btn[data-mode="elder"]')
        ep.wait_for_timeout(80)
        assert ep.get_attribute('body', 'data-mode') == 'elder'
        assert ep.locator('#readFallback').is_visible(), 'no-Chinese-voice fallback should be visible when getVoices() is empty'
        assert '没有检测到中文朗读语音' in ep.inner_text('#readFallback'), ep.inner_text('#readFallback')
        ep.click('#readFab')
        ep.wait_for_timeout(80)
        sp = ep.evaluate("window.__spoken")
        assert sp, 'read-aloud did not call speechSynthesis'
        assert '探索地图' in sp[-1]['text'] and '灵感签' in sp[-1]['text'] and '小侦探' in sp[-1]['text'] and '发现册' in sp[-1]['text'], sp[-1]['text']
        assert abs(sp[-1]['rate'] - 0.8) < 0.01 and sp[-1]['lang'] == 'zh-CN', sp[-1]
        assert '已集 0 / 8 枚印章' in sp[-1]['text'] and '开场有一段预置演示动画' in sp[-1]['text'], sp[-1]['text'][:320]
        assert '第 8 站' not in sp[-1]['text'], 'home read-aloud should not list all eight stations'
        ecol = ep.evaluate("""(() => { var b = document.querySelector('.bhow'); var v = document.querySelector('.vfnote'); var sc = document.querySelector('.stampcell'); return { bhow: b ? getComputedStyle(b).color : null, vfnote: v ? getComputedStyle(v).color : null, stampBorder: sc ? getComputedStyle(sc).borderStyle : null }; })()""")
        assert ecol['bhow'] == 'rgb(43, 33, 69)' and ecol['vfnote'] == 'rgb(43, 33, 69)' and ecol['stampBorder'] == 'solid', ecol
        shot(ep, 'home-elder-1440.png')
        routes_el = ep.evaluate("window.LAB_DATA.route60.map(r => r.title)")
        for i in range(8):
            ep.click('#view-home [data-act="jump-step"][data-i="%d"]' % i) if i == 0 else None
            ep.evaluate("window.__lab.curStep = %d; window.__lab.view = 'step'; window.__lab.render();" % i)
            ep.wait_for_timeout(40)
            ep.click('#readFab')
            ep.wait_for_timeout(60)
            txt = ep.evaluate("window.__spoken[window.__spoken.length - 1].text")
            assert ('第 %d 站' % (i + 1)) in txt and routes_el[i] in txt, 'step %d read-aloud missing title: %s' % (i + 1, txt[:80])
            assert len(txt) >= 30, 'step %d read-aloud too thin' % (i + 1)
            if i == 5:
                assert '魔法口令' in txt and '已点亮' in txt, 'elder step 6 read-aloud missing magic progress'
            if i == 6:
                assert '家庭任务卡' in txt and '核实三问' in txt, 'elder step 7 read-aloud missing task card'
            if i == 7:
                assert '判断小剧场' in txt and '第 8 站印章' in txt, 'elder step 8 read-aloud missing theater/stamp'
                assert '已答 0 / 5 集' in txt and '自动盖约定守护章' in txt and '小剧场通关' in txt, 'elder step 8 read-aloud missing theater rules'
        ep.evaluate("window.__lab.view = 'result'; window.__lab.render();")
        ep.wait_for_timeout(60)
        ep.click('#readFab')
        ep.wait_for_timeout(60)
        txt = ep.evaluate("window.__spoken[window.__spoken.length - 1].text")
        assert '成果卡' in txt and '家庭问题' in txt and '已收集' in txt and '现在回头看' in txt and '毕业卡' in txt, txt[:180]
        ep.evaluate("window.__lab.view = 'print'; window.__lab.render();")
        ep.wait_for_timeout(60)
        ep.click('#readFab')
        ep.wait_for_timeout(60)
        txt = ep.evaluate("window.__spoken[window.__spoken.length - 1].text")
        assert '可打印' in txt and '带领者' in txt, txt
        ectx.close()

        # ============ 2b. unsupported speechSynthesis fallback ============
        nctx = b.new_context(viewport={'width': 1440, 'height': 900})
        nctx.add_init_script("""
          try { Object.defineProperty(window, 'speechSynthesis', { value: undefined, configurable: true }); } catch(e) {}
          try { Object.defineProperty(window, 'SpeechSynthesisUtterance', { value: undefined, configurable: true }); } catch(e) {}
        """)
        npg = nctx.new_page()
        npg.on('pageerror', lambda e: errs.append('novoice pageerror:' + str(e)))
        npg.goto(URL)
        npg.wait_for_timeout(220)
        assert npg.locator('#readFallback').is_visible(), 'unsupported speech fallback should be visible'
        assert '不支持朗读' in npg.inner_text('#readFallback'), npg.inner_text('#readFallback')
        npg.click('#readFab')
        npg.wait_for_timeout(80)
        assert '不能朗读' in npg.inner_text('#toast'), 'unsupported read click should toast a friendly fallback'
        nctx.close()

        # ============ 3. empty step / empty input: friendly non-blocking tips ============
        tctx = b.new_context(viewport={'width': 1440, 'height': 900})
        tp = tctx.new_page()
        tp.on('pageerror', lambda e: errs.append('tip pageerror:' + str(e)))
        tp.goto(URL)
        tp.wait_for_timeout(200)
        tp.click('[data-act="start"]')
        tp.wait_for_timeout(80)
        expect_tips = {
            0: '还没写家庭问题',
            1: '时间线还没排完',
            2: '还没喂它例子',
            3: '还没先猜',
            4: '还没翻事实卡',
            5: '还没试魔法口令',
            6: '还没开始任务卡',
            7: '还没做判断小剧场',
        }
        for step_i in range(8):
            tp.click('[data-act="step-next"]')
            tp.wait_for_timeout(90)
            assert tp.evaluate("window.__lab.S.done[%d] === false" % step_i), 'empty step %d wrongly marked done' % (step_i + 1)
            if step_i in expect_tips:
                toast_txt = tp.inner_text('#toast')
                assert expect_tips[step_i] in toast_txt, 'step %d friendly tip missing, got: %s' % (step_i + 1, toast_txt)
        tp.wait_for_timeout(120)
        assert tp.locator('#view-result').is_visible(), 'empty steps should still reach result (non-blocking)'
        assert tp.evaluate("window.__lab.S.done.every(d => d === false)"), 'empty clicks should not mark any step done'
        assert '八站探险家' not in tp.evaluate("window.__lab.earnedBadges().map(b => b.name)"), 'explorer badge unlocked without evidence'
        assert '小剧场通关' not in tp.evaluate("window.__lab.earnedBadges().map(b => b.name)"), 'theater badge unlocked without answers'
        assert tp.evaluate("window.__lab.stampCount() === 0 && window.__lab.S.stamps.every(function(x){ return x === false; })"), 'empty clicks should not award stamps'
        assert tp.locator('#gradCard.locked').count() == 1 and '还差 8 枚印章' in tp.inner_text('#gradCard'), 'graduation card should stay locked without stamps'
        sheet_empty = tp.inner_text('#printSheet')
        assert '还没写家庭问题' in sheet_empty, 'empty family problem fallback missing'
        assert '完成 0 / 8 站' in sheet_empty and '已走完 0 / 8 站' in sheet_empty, 'empty run progress should stay 0/8'
        sheet_html = tp.inner_html('#printSheet')
        assert '探索地图（五章 · 8 站）' in sheet_html
        tips8 = tp.evaluate("[0,1,2,3,4,5,6,7].map(function(n){ return window.__lab.friendlyTip(n); })")
        assert all(tips8) and '还没喂它例子' in tips8[2], 'each empty station needs its own tip: %s' % tips8
        assert '魔法口令' in tips8[5] and '任务卡' in tips8[6] and '判断小剧场' in tips8[7], tips8
        assert tp.evaluate("window.__lab.S.timelineSolved = true; window.__lab.friendlyTip(1)") == '', 'timelineSolved state still shows unfinished tip'
        tctx.close()

        # ============ 4. mobile 390 + 360: no horizontal overflow on every view ============
        for width in (390, 360):
            mctx = b.new_context(viewport={'width': width, 'height': 844}, device_scale_factor=2)
            mp = mctx.new_page()
            mp.on('console', lambda m: errs.append('mobile-%d console:' % width + m.text) if m.type == 'error' else None)
            mp.on('pageerror', lambda e: errs.append('mobile-%d pageerror:' % width + str(e)))
            mp.goto(URL)
            mp.wait_for_timeout(200)
            no_overflow(mp, 'mobile-%d home' % width)
            if width == 390:
                shot(mp, 'home-390.png')
            if width == 360:
                shot(mp, 'home-360.png')
            assert_fab_clear(mp, 'mobile-%d home' % width)
            assert mp.locator('#readFabToggle').is_visible(), 'mobile read toggle should be visible'
            mp.click('#readFabToggle')
            mp.wait_for_timeout(80)
            assert 'min' in (mp.get_attribute('#readDock', 'class') or ''), 'read dock did not collapse'
            assert not mp.locator('#readFab').is_visible(), 'read button should hide when collapsed'
            assert mp.locator('#readFabToggle').is_visible(), 'collapsed toggle should stay visible'
            mp.click('#readFabToggle')
            mp.wait_for_timeout(80)
            assert mp.locator('#readFab').is_visible(), 'read button should return after expanding'
            assert 'min' not in (mp.get_attribute('#readDock', 'class') or '')
            # v0.5.2: a mobile toast triggered while the animation player/controls are on screen must avoid them
            mp.evaluate("window.__lab.view = 'step'; window.__lab.curStep = 1; window.__lab.render(); window.scrollTo(0, 0);")
            mp.wait_for_timeout(120)
            for pi in range(6):
                mp.evaluate("""(i) => { var b = document.querySelector('[data-act="tl-pick"][data-i="' + i + '"]'); if(b) b.click(); }""", pi)
                mp.wait_for_timeout(70)
            tinfo = mp.evaluate("""(() => {
              var t = document.getElementById('toast');
              if(!t) return null;
              var tr = t.getBoundingClientRect();
              var vids = Array.prototype.map.call(document.querySelectorAll('video, .vfplayer'), function(v){ var r = v.getBoundingClientRect(); return { left:r.left, top:r.top, right:r.right, bottom:r.bottom, w:r.width, h:r.height }; }).filter(function(r){ return r.w > 0 && r.h > 0 && r.bottom > 0 && r.top < window.innerHeight; });
              function overlap(a, b){ return !(a.right < b.left || a.left > b.right || a.bottom < b.top || a.top > b.bottom); }
              return { txt: t.innerText, top: tr.top, bottom: tr.bottom, left: tr.left, right: tr.right, pe: getComputedStyle(t).pointerEvents, hits: vids.filter(function(r){ return overlap(tr, r); }), cls: t.className, vh: window.innerHeight, vids: vids.length };
            })()""")
            assert tinfo and '集章成功' in tinfo['txt'], 'mobile stamp toast missing: %s' % tinfo
            assert tinfo['vids'] >= 1, 'mobile video should be on screen for toast avoidance test: %s' % tinfo
            assert tinfo['hits'] == [], 'mobile toast overlaps video controls: %s' % tinfo
            assert tinfo['pe'] == 'none' and 0 <= tinfo['top'] and tinfo['bottom'] <= tinfo['vh'], 'mobile toast not visible/click-through: %s' % tinfo
            for i in range(8):
                mp.evaluate("window.__lab.curStep = %d; window.__lab.view = 'step'; window.__lab.render();" % i)
                mp.wait_for_timeout(40)
                no_overflow(mp, 'mobile-%d step %d' % (width, i + 1))
                if i >= 5:
                    assert mp.locator('#view-step .stepbody .m-hide').count() >= 1, 'phone long helper copy not shortened in station %d' % (i + 1)
                    assert mp.evaluate("getComputedStyle(document.querySelector('#view-step .stepbody .m-hide')).display") == 'none', 'long helper copy still visible on phone'
                if width == 390 and i == 3:
                    shot(mp, 'step-nextword-390.png')
                if width == 390 and i == 5:
                    shot(mp, 'step-magic-390.png')
                if width == 390 and i == 6:
                    shot(mp, 'step-task-390.png')
                if width == 390 and i == 7:
                    shot(mp, 'step-theater-390.png')
                if width == 360 and i == 2:
                    shot(mp, 'step-classifier-360.png')
            mp.evaluate("""(() => { var L = window.__lab; var S = L.S;
              S.done = [true,true,true,true,true,true,true,true];
              S.stamps = [true,true,true,true,true,true,true,true];
              S.magicTried = { 1: true, 2: true, 3: true, 4: true };
              S.task = { cardId: 'weekend', viewed: true, checks: [true,true,true], decision: 'verify' };
              S.theater = { privacy: 0 };
              S.familyProblem = '帮我把明天的书包清单整理好';
              S.project = { idea: '给周末安排一条半日行程', asked: '请帮我排周六上午的行程', verified: '查了公交官网和天气', reason: '官网时间对得上，就采用了' };
              S.agreement = [true,true,true,true,true];
              L.save(); L.view = 'result'; L.render(); })()""")
            mp.wait_for_timeout(100)
            assert mp.locator('#gradCard.on').count() == 1, 'mobile result missing unlocked graduation card'
            no_overflow(mp, 'mobile-%d result' % width)
            shot(mp, 'result-%d.png' % width)
            assert_fab_clear(mp, 'mobile-%d result' % width)
            mp.click('#view-result [data-act="open-print"]')
            mp.wait_for_timeout(100)
            no_overflow(mp, 'mobile-%d print' % width)
            shot(mp, 'print-pack-%d.png' % width)
            assert_fab_clear(mp, 'mobile-%d print' % width)
            longurl = 'https://example.com/' + ('a' * 240)
            mp.evaluate("""(u) => { var L = window.__lab, S = L.S;
              S.familyProblem = u;
              S.project = { idea: u, asked: '问：' + u, verified: '查了官网和第二个来源，' + u, reason: '因为来源可靠，' + u };
              S.sentencePractice = u;
              S.done = [true,true,true,true,true,true,true,true];
              L.save(); L.view = 'result'; L.render(); }""", longurl)
            mp.wait_for_timeout(100)
            no_overflow(mp, 'mobile-%d long-URL result' % width)
            mp.evaluate("""(u) => { var L = window.__lab, S = L.S;
              S.project = { idea: u, asked: u, verified: u, reason: u };
              L.view = 'step'; L.curStep = 6; L.render(); }""", longurl)
            mp.wait_for_timeout(100)
            no_overflow(mp, 'mobile-%d long-URL step6' % width)
            mctx.close()

        # ============ 5. local-day rotation + per-day manual pick ============
        dctx = b.new_context(viewport={'width': 1440, 'height': 900})
        dctx.add_init_script("""
          (function(){
            var orig = Date.now;
            Date.now = function(){
              try { var v = localStorage.getItem('__testNow'); if(v) return Number(v); } catch(e){}
              return orig.call(Date);
            };
          })();
        """)
        dp = dctx.new_page()
        dp.on('pageerror', lambda e: errs.append('rotation pageerror:' + str(e)))
        dp.goto(URL)
        day1 = dp.evaluate("new Date(2026, 11, 16, 12, 0, 0).getTime()")
        day2 = dp.evaluate("new Date(2026, 11, 17, 12, 0, 0).getTime()")
        dp.evaluate("(t) => { localStorage.clear(); localStorage.setItem('__testNow', String(t)); }", day1)
        dp.reload()
        dp.wait_for_timeout(220)
        d_s1 = dp.inner_text('#sparkText')
        d_q1 = dp.inner_text('#quizQuestion')
        dp.click('[data-act="spark-next"]')
        dp.wait_for_timeout(80)
        d_s_pick = dp.inner_text('#sparkText')
        dp.click('[data-act="quiz-next"]')
        dp.wait_for_timeout(80)
        d_q_pick = dp.inner_text('#quizQuestion')
        assert d_s_pick != d_s1, 'manual spark switch did not change card'
        assert d_q_pick != d_q1, 'manual quiz switch did not change question'
        dp.reload()
        dp.wait_for_timeout(220)
        assert dp.inner_text('#sparkText') == d_s_pick, 'same-day manual spark pick not retained after reload'
        assert dp.inner_text('#quizQuestion') == d_q_pick, 'same-day manual quiz pick not retained after reload'
        pick_state = dp.evaluate("({s: window.__lab.S.sparkPick, q: window.__lab.S.quizPick, day: window.__lab.localDayKey()})")
        assert pick_state['s'] and pick_state['s']['day'] == pick_state['day'], pick_state
        assert pick_state['q'] and pick_state['q']['day'] == pick_state['day'], pick_state
        dp.evaluate("(t) => localStorage.setItem('__testNow', String(t))", day2)
        dp.reload()
        dp.wait_for_timeout(220)
        d_s_next = dp.inner_text('#sparkText')
        d_q_next = dp.inner_text('#quizQuestion')
        assert d_s_next != d_s_pick, 'next day should rotate away from yesterday manual spark pick'
        assert d_q_next != d_q_pick, 'next day should rotate away from yesterday manual quiz pick'
        stale = dp.evaluate("({s: window.__lab.S.sparkPick, q: window.__lab.S.quizPick, today: window.__lab.localDayKey()})")
        assert stale['s'] and stale['s']['day'] != stale['today'] and stale['q'] and stale['q']['day'] != stale['today'], stale
        dp.evaluate("(t) => { localStorage.clear(); localStorage.setItem('__testNow', String(t)); }", day1)
        dp.reload()
        dp.wait_for_timeout(220)
        bound = dp.evaluate("""(() => {
          var tA = new Date(2026, 11, 16, 0, 30, 0).getTime();
          var tB = new Date(2026, 11, 16, 8, 30, 0).getTime();
          function idx(t, fn){ localStorage.setItem('__testNow', String(t)); return window.__lab[fn](); }
          return { sA: idx(tA, 'sparkIndex'), sB: idx(tB, 'sparkIndex'), qA: idx(tA, 'quizIndex'), qB: idx(tB, 'quizIndex') };
        })()""")
        assert bound['sA'] == bound['sB'] and bound['qA'] == bound['qB'], 'local midnight boundary should keep same local-date index: %s' % bound
        dctx.close()

        # ============ 6. legacy sparkIdx/quizIdx migrate to today's pick ============
        lctx = b.new_context(viewport={'width': 1440, 'height': 900})
        lp = lctx.new_page()
        lp.on('pageerror', lambda e: errs.append('legacy pageerror:' + str(e)))
        lp.goto(URL)
        lp.evaluate("""() => { localStorage.clear(); localStorage.setItem('ai_family_lab_v1', JSON.stringify({
          mode: 'elder', leader: true, started: true,
          sparkIdx: 3, quizIdx: 2,
          theater: { privacy: 1 },
          done: [true,true,true,true,true,true,true,true],
          familyProblem: '', agreement: [false,false,false,false,false],
          project: {}, nextWord: {}, hallucination: {}, sentencePractice: '', stats: {}
        })); }""")
        lp.reload()
        lp.wait_for_timeout(220)
        mig = lp.evaluate("({sparkPick: window.__lab.S.sparkPick, quizPick: window.__lab.S.quizPick, sparkIdx: window.__lab.S.sparkIdx, quizIdx: window.__lab.S.quizIdx, day: window.__lab.localDayKey(), s: window.__lab.sparkIndex(), q: window.__lab.quizIndex()})")
        assert mig['sparkIdx'] is None and mig['quizIdx'] is None, mig
        assert mig['sparkPick'] and mig['sparkPick']['day'] == mig['day'] and mig['sparkPick']['i'] == 3 and mig['s'] == 3, mig
        assert mig['quizPick'] and mig['quizPick']['day'] == mig['day'] and mig['quizPick']['i'] == 2 and mig['q'] == 2, mig
        assert lp.evaluate("window.__lab.S.stamps.every(Boolean) && window.__lab.stampCount() === 8"), 'legacy done should migrate to stamps'
        assert lp.evaluate("window.__lab.S.theater && window.__lab.S.theater.privacy === 1"), 'legacy theater answer should be kept'
        assert lp.evaluate("window.__lab.theaterAnsweredCount() === 1 && window.__lab.theaterCorrectCount() === 1"), 'legacy theater answer should still count'
        lctx.close()

        b.close()

    print('ERRORS:', errs)
    if errs:
        sys.exit(1)
    if ext_reqs:
        print('EXTERNAL REQUESTS:', ext_reqs)
        sys.exit(1)
    print('PDF pages:', pages, '->', PDF)
    print('SMOKE OK')


if __name__ == '__main__':
    main()
