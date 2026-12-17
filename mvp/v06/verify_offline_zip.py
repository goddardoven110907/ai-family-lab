# -*- coding: utf-8 -*-
"""二次验收：离线 zip 解压后 file:// 打开，点击 llm 视频按需加载本地 mp4，无外部请求/报错。"""
import shutil, sys, zipfile
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
MVP = ROOT / 'mvp'
ZIP = MVP / 'dist' / 'ai-family-lab-v06-offline.zip'
TMP = MVP / 'v06' / 'tmp_offline_verify'

STUB = '''
if(!window.speechSynthesis){
  window.speechSynthesis = {getVoices:function(){return [{lang:'zh-CN',name:'Local Zh Stub'}];}, speak:function(u){window.__spoke=(window.__spoke||0)+1; try{u.onend&&u.onend();}catch(e){}}, cancel:function(){}, pause:function(){}, resume:function(){}};
}
if(typeof window.SpeechSynthesisUtterance !== 'function'){
  window.SpeechSynthesisUtterance = function(t){ this.text=t; };
}
'''

def main():
    if not ZIP.exists():
        sys.exit('missing zip')
    if TMP.exists():
        shutil.rmtree(TMP)
    TMP.mkdir(parents=True)
    with zipfile.ZipFile(ZIP) as z:
        names = z.namelist()
        z.extractall(TMP)
    exp = ['index.html', 'family-print-pack-A4.pdf'] + [f'v06/web/{i}.{e}' for i in ['rules','learn','deep','llm','genai','multimodal','agent','future'] for e in ('mp4','jpg','vtt')]
    missing = [n for n in exp if n not in names]
    extra = [n for n in names if n not in exp]
    if missing or extra:
        sys.exit(f'ZIP LIST mismatch missing={missing} extra={extra}')
    reqs = []; errs = []; cons = []
    with sync_playwright() as p:
        b = p.chromium.launch()
        ctx = b.new_context(viewport={'width': 1440, 'height': 1000})
        ctx.add_init_script(STUB)
        pg = ctx.new_page()
        pg.on('request', lambda r: reqs.append(r.url))
        pg.on('console', lambda m: (cons.append(m.text) if m.type == 'error' else None))
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto((TMP / 'index.html').as_uri())
        pg.wait_for_timeout(500)
        h1 = pg.locator('h1').first.inner_text().strip()
        assert h1 == '小AI学问家', h1
        pg.evaluate("()=>{window.__lab.view='step'; window.__lab.curStep=3; window.__lab.render();}")
        pg.wait_for_timeout(300)
        assert pg.locator('.videofeature').get_attribute('data-vid') == 'llm'
        before_video = [u for u in reqs if u.lower().split('?')[0].endswith('.mp4')]
        assert not before_video, f'preloaded mp4 before click: {before_video}'
        pg.locator('.videofeature [data-act="play-video"]').click()
        pg.wait_for_function("()=>{const v=document.querySelector('video.vfvideo'); return v && v.readyState>=2;}", timeout=30000)
        pg.wait_for_timeout(300)
        info = pg.evaluate("()=>{const v=document.querySelector('video.vfvideo'); return {src:v.currentSrc||v.src, rs:v.readyState, dur:v.duration};}")
        pg.evaluate("()=>{const v=document.querySelector('video.vfvideo'); v.muted=true; v.play();}")
        pg.wait_for_timeout(900)
        ct = pg.evaluate("()=>document.querySelector('video.vfvideo').currentTime")
        assert '/v06/web/llm.mp4' in info['src'] and info['src'].startswith('file://'), info
        assert ct > 0.2, ct
        ext = [u for u in reqs if not (u.startswith('file://') or u.startswith('data:'))]
        assert not ext, ext
        mp4s = [u for u in reqs if u.lower().split('?')[0].endswith('.mp4')]
        assert len(mp4s) == 1, mp4s
        assert not errs and not cons, (errs, cons)
        print('OFFLINE OK', len(names), 'files | h1', h1, '| video', info['src'][-40:], 'ready', info['rs'], 'dur', round(info['dur'], 2), 'currentTime', round(ct, 2), '| external', len(ext), '| errors', len(errs) + len(cons))
        b.close()
    shutil.rmtree(TMP)

if __name__ == '__main__':
    main()
