# -*- coding: utf-8 -*-
import sys, os, json
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT = Path(__file__).resolve().parent.parent
URL = (ROOT / 'dist' / 'index.html').as_uri()
OUT = ROOT / 'v06' / 'preview'
OUT.mkdir(parents=True, exist_ok=True)
STUB = """
window.__spoken=[];(function(){var fake={speak:function(u){window.__spoken.push({text:String(u&&u.text||''),rate:u&&u.rate,lang:u&&u.lang});if(u&&u.onend)try{u.onend()}catch(e){}},cancel:function(){},getVoices:function(){return [{lang:'zh-CN',name:'Fake zh'}]}};try{Object.defineProperty(window,'speechSynthesis',{value:fake,configurable:true})}catch(e){window.speechSynthesis=fake}if(typeof window.SpeechSynthesisUtterance!=='function'){window.SpeechSynthesisUtterance=function(t){this.text=t}}}());"""
with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(viewport={'width':1440,'height':900})
    ctx.add_init_script(STUB)
    pg = ctx.new_page()
    errs=[]; reqs=[]
    pg.on('pageerror', lambda e: errs.append('pageerror:'+str(e)))
    pg.on('console', lambda m: errs.append('console:'+m.text) if m.type=='error' else None)
    pg.on('request', lambda r: reqs.append(r.url) if not r.url.startswith(('file:','data:','blob:')) else None)
    pg.goto(URL); pg.wait_for_timeout(350)
    print('home overflow', pg.evaluate('[document.documentElement.scrollWidth,document.documentElement.clientWidth]'))
    print('home h1', pg.inner_text('.hero6 h1'))
    print('hero img', pg.evaluate("!!document.querySelector('.hero6art img')"))
    print('readFallback hidden', pg.evaluate("document.getElementById('readFallback').classList.contains('hidden')"))
    pg.screenshot(path=str(OUT/'home-1440.png'), full_page=True)
    # stages
    for i in range(8):
        pg.click('.stagecard[data-i="%d"]' % i); pg.wait_for_timeout(200)
        print('step',i,'overflow', pg.evaluate('[document.documentElement.scrollWidth,document.documentElement.clientWidth]'), 'h2', pg.inner_text('.stagehead6 h2'), 'lead', pg.inner_text('.stagelead')[:30])
        pg.screenshot(path=str(OUT/('step-%d-1440.png'%i)), full_page=True)
        pg.click('[data-act="go-home"]'); pg.wait_for_timeout(120)
    # result
    pg.evaluate("window.__lab.view='result'; window.__lab.render()"); pg.wait_for_timeout(200)
    print('result overflow', pg.evaluate('[document.documentElement.scrollWidth,document.documentElement.clientWidth]'))
    print('result h2', pg.inner_text('#view-result .rhero h2'))
    pg.screenshot(path=str(OUT/'result-1440.png'), full_page=True)
    # print
    pg.evaluate("window.__lab.view='print'; window.__lab.render()"); pg.wait_for_timeout(200)
    print('print sheets', pg.evaluate("document.querySelectorAll('#view-print .a4sheet').length"))
    pg.screenshot(path=str(OUT/'print-1440.png'), full_page=True)
    # mobile
    for w in (390, 360):
        c2 = b.new_context(viewport={'width':w,'height':820}); c2.add_init_script(STUB); p2=c2.new_page(); p2.goto(URL); p2.wait_for_timeout(300)
        p2.screenshot(path=str(OUT/('home-%d.png'%w)), full_page=True)
        print('mobile', w, 'overflow', p2.evaluate('[document.documentElement.scrollWidth,document.documentElement.clientWidth]'))
        p2.click('.stagecard[data-i="6"]'); p2.wait_for_timeout(180)
        print('mobile step6 overflow', w, p2.evaluate('[document.documentElement.scrollWidth,document.documentElement.clientWidth]'))
        p2.screenshot(path=str(OUT/('step6-%d.png'%w)), full_page=True)
        c2.close()
    print('ERRS', json.dumps(errs, ensure_ascii=False)[:1200])
    print('EXTREQS', reqs[:5])
    b.close()
