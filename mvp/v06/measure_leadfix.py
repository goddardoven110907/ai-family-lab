# -*- coding: utf-8 -*-
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT = Path(r"C:/Users/黎昊/.pi/telegram/workspace/ai-family-lab/mvp")
URL = (ROOT / "dist" / "index.html").as_uri()
STUB = """
window.__spoken=[];
(function(){
 var fake={speak:function(u){window.__spoken.push({text:String(u&&u.text||''),rate:u&&u.rate,lang:u&&u.lang}); if(u&&typeof u.onend==='function'){try{u.onend();}catch(e){} }},cancel:function(){},getVoices:function(){return [{lang:'zh-CN',name:'Stub'}];}};
 try{Object.defineProperty(window,'speechSynthesis',{value:fake,configurable:true});}catch(e){window.speechSynthesis=fake;}
 if(typeof window.SpeechSynthesisUtterance!=='function'){window.SpeechSynthesisUtterance=function(t){this.text=t;};}
})();
"""
with sync_playwright() as p:
    b=p.chromium.launch(headless=True)
    ctx=b.new_context(viewport={'width':1440,'height':900}, device_scale_factor=1)
    ctx.add_init_script(STUB)
    pg=ctx.new_page()
    errs=[]
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.on('console', lambda m: errs.append(m.text) if m.type=='error' else None)
    pg.goto(URL); pg.wait_for_timeout(250)
    h=pg.evaluate("document.documentElement.scrollHeight")
    print("home height", h)
    pg.evaluate("window.__lab.view='step'; window.__lab.curStep=2; window.__lab.render();")
    pg.wait_for_timeout(120)
    lv=pg.eval_on_selector_all(".layercard .layerno", "els => els.map(e => e.innerText)")
    print("deep layer labels", lv, "step2 height", pg.evaluate("document.documentElement.scrollHeight"))
    pg.evaluate("window.__lab.curStep=4; window.__lab.render();")
    pg.wait_for_timeout(120)
    print("genai height", pg.evaluate("document.documentElement.scrollHeight"), "pickcards", pg.locator('.magicpick').count(), "expanded scard", pg.locator('.magicpass').count())
    print("genai texts", pg.inner_text('.magicpickgrid')[:120].replace(chr(10),' | '))
    pg.screenshot(path=str(ROOT/'v06'/'preview'/'step4-fix-1440.png'), full_page=True)
    pg.evaluate("window.__lab.curStep=2; window.__lab.render();")
    pg.wait_for_timeout(100)
    pg.screenshot(path=str(ROOT/'v06'/'preview'/'step2-fix-1440.png'), full_page=True)
    pg.evaluate("window.__lab.reset(); window.__lab.view='result'; window.__lab.render();")
    pg.wait_for_timeout(150)
    rh=pg.evaluate("document.documentElement.scrollHeight")
    folds=pg.evaluate("[...document.querySelectorAll('#printSheet details.rfold')].map(d=>({id:d.id||d.className,open:d.open}))")
    print("result empty height", rh, "folds", folds)
    pg.screenshot(path=str(ROOT/'v06'/'preview'/'result-empty-fix-1440.png'), full_page=True)
    print("errors", errs)
    b.close()
