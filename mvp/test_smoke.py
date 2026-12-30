# -*- coding: utf-8 -*-
"""小AI学问家 v0.6 冒烟：八阶段互动、8条动画（Web外置/单文件双轨）、打印卡包、迁移与兜底。

SMOKE_TARGET=single → 整套冒烟跑单文件版（dist-single/index.html）；默认 external → dist/index.html。
v0.7 旧账（2026-12-30）：单文件版此前从未跑过完整冒烟，本开关补上。
"""
import base64, json, os, re, sys
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent
_TARGET = os.environ.get("SMOKE_TARGET", "external").strip().lower()
DIST = (ROOT / "dist-single" / "index.html") if _TARGET == "single" else (ROOT / "dist" / "index.html")
DATA = ROOT.parent / "docs" / "02-预置数据.json"
PDF = DIST.parent / "family-print-pack-A4.pdf"
SHOT = ROOT / "screenshots"
SHOT.mkdir(exist_ok=True)
URL = DIST.as_uri()
ALLOW_PARTIAL = os.environ.get("SMOKE_ALLOW_PARTIAL", "") == "1"

ERR = []
CHECKS = []
def ok(cond, msg):
    CHECKS.append(msg)
    if not cond:
        ERR.append(msg)

# ---------------- speech stub ----------------
ZH_VOICE_STUB = r"""
window.__spoken=[];
(function(){
 var fake={speak:function(u){window.__spoken.push({text:String(u&&u.text||''),rate:u&&u.rate,lang:u&&u.lang}); if(u&&typeof u.onend==='function'){try{u.onend();}catch(e){}}},cancel:function(){},getVoices:function(){return [{lang:'zh-CN',name:'Stub'}];}};
 try{Object.defineProperty(window,'speechSynthesis',{value:fake,configurable:true});}catch(e){window.speechSynthesis=fake;}
 if(typeof window.SpeechSynthesisUtterance!=='function'){window.SpeechSynthesisUtterance=function(t){this.text=t;};}
})();
"""
EMPTY_VOICES_STUB = r"""
window.__spoken=[];
(function(){
 var fake={speak:function(u){window.__spoken.push({text:String(u&&u.text||''),rate:u&&u.rate,lang:u&&u.lang}); if(u&&typeof u.onend==='function'){try{u.onend();}catch(e){}}},cancel:function(){},getVoices:function(){return [];}};
 try{Object.defineProperty(window,'speechSynthesis',{value:fake,configurable:true});}catch(e){window.speechSynthesis=fake;}
 if(typeof window.SpeechSynthesisUtterance!=='function'){window.SpeechSynthesisUtterance=function(t){this.text=t;};}
})();
"""

def attach(pg, label):
    pg.on("pageerror", lambda e: ERR.append(f"{label} pageerror: {e}"))
    pg.on("console", lambda m: ERR.append(f"{label} console: {m.text}") if m.type == "error" else None)
    bad = []
    pg.on("request", lambda r: bad.append(r.url) if not re.match(r"^(file:|data:|blob:)", r.url) else None)
    return bad

def clear_toast(pg):
    pg.evaluate("var t=document.getElementById('toast'); if(t) t.remove();")
    pg.wait_for_timeout(30)
    if pg.locator("#toast").count():
        ERR.append("toast did not clear")

def shot(pg, name, full=True):
    clear_toast(pg)
    pg.wait_for_timeout(50)
    pg.screenshot(path=str(SHOT / name), full_page=full)

def no_overflow(pg, label):
    m = pg.evaluate("({sw:document.documentElement.scrollWidth, bw:document.body.scrollWidth, iw:window.innerWidth})")
    bad = m["sw"] > m["iw"] + 1 or m["bw"] > m["iw"] + 1
    ok(not bad, f"no horizontal overflow {label} ({m})")
    return m

def set_step(pg, i):
    pg.evaluate("(i)=>{window.__lab.view='step'; window.__lab.curStep=i; window.__lab.render();}", i)
    pg.wait_for_timeout(80)

def main():
    # ---------------- 1. 数据 ----------------
    d = json.loads(DATA.read_text(encoding="utf-8"))
    ok(d["meta"]["version"] == "0.8", "data meta.version == 0.8")
    ok(d.get("camp", {}).get("version") == "0.8" and len(d["camp"]["days"]) == 14, "camp v0.8 14 days present")
    ids = [r["id"] for r in d["route60"]]
    ok(ids == ["rules","learn","deep","llm","genai","multimodal","agent","future"], "8 stage ids/order")
    ok(d["route60"][7].get("era") == "2025 至今" and all(x.get("era") and x["era"] != "Next" for x in d["route60"]), "no placeholder era; future 2025 至今")
    ok(len(d["stamps"]) == 8 and [s["station"] for s in d["stamps"]] == list(range(8)), "8 stamps 0..7")
    ok(len(d["badges"]) == 13 and any(b["id"] == "theater" for b in d["badges"]), "13 badges incl theater")
    ok(len(d["timelineCards"]) == 6 and all(t.get("plain") and t.get("text") for t in d["timelineCards"]), "6 timeline cards plain+text")
    ok(len(d["chapters"]) == 5, "5 chapters")
    covered = sorted(x for ch in d["chapters"] for x in ch.get("stations", ch.get("idx", [])))
    ok(covered == list(range(8)), f"chapters cover 8 stations {covered}")
    ok(len(d["classifier"]["presets"]) >= 5, "classifier presets >=5")
    ok(all(len(d["nextWord"]["items"][k]) >= 4 for k in ("child","adult","elder")), "nextWord >=4 per audience")
    ok(len(d["hallucination"]["tasks"]) >= 6, "hallucination >=6 tasks")
    ok(len(d["magicLab"]["items"]) == 4, "magic 4")
    ok(len(d["advancedSentenceCards"]) == 4 and len(d["sentenceCards"]) == 4, "sentence cards 4+4")
    ok(len(d["taskLab"]["cards"]) >= 3, "task cards >=3")
    ok(len(d["theater"]["episodes"]) == 5 and all(len(e["options"]) == 3 and sum(1 for o in e["options"] if o.get("ok")) == 1 for e in d["theater"]["episodes"]), "theater 5 x 3 options exactly 1 ok")
    dl = d["deepLearn"]["rounds"]; mm = d["multimodal"]["rounds"]
    ok(len(dl) == 3 and all(len(r["layers"]) >= 3 and len(r["options"]) == 3 and 0 <= r["answer"] < 3 and r.get("why") and r.get("limit") for r in dl), "deepLearn 3 rounds valid")
    ok(len(mm) == 3 and all(len(r["clues"]) >= 3 and len(r["options"]) == 3 and 0 <= r["answer"] < 3 and r.get("why") and r.get("limit") for r in mm), "multimodal 3 rounds valid")
    ok(len(d["familyProject"]["ideas"]) >= 9 and len(d["familyProject"]["problemPool"]) >= 8, "project ideas>=9, problemPool>=8")
    ok(len(d["agreement"]) == 5, "5 agreements")

    html = DIST.read_text(encoding="utf-8")
    ok("/*__DATA__*/" not in html and "/*__VIDEOS__*/" not in html and "/*__ART__*/" not in html and "/*__APP__*/" not in html, "no placeholders left in dist")
    ok("window.LAB_ART" in html and "data:image/jpeg;base64," in html, "hero art embedded data URI")
    ok("60 分钟" not in html.replace(">", ">") or "60分钟" not in html, "no fixed 60-minute timer text in dist")

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)

        # ---------------- 1b. 内嵌视频数据 ----------------
        ctx = browser.new_context(viewport={"width":1440,"height":900})
        ctx.add_init_script(ZH_VOICE_STUB)
        pg = ctx.new_page(); reqs = attach(pg, "meta")
        pg.goto(URL); pg.wait_for_timeout(250)
        vids = pg.evaluate("Object.keys(window.LAB_VIDEOS||{})")
        want = ["rules","learn","deep","llm","genai","multimodal","agent","future"]
        if not ALLOW_PARTIAL:
            ok(vids == want or sorted(vids) == sorted(want), f"embedded videos keys 8 ({vids})")
        else:
            print("PARTIAL mode videos:", vids)
        meta = pg.evaluate("Object.fromEntries(Object.entries(window.LAB_VIDEOS||{}).map(([k,v])=>[k,{dur:v.duration,bytes:v.bytes,w:v.width,h:v.height,tr:(v.transcript||[]).length,title:v.title,stations:v.stations,hasMp4:!!v.mp4,hasPoster:!!v.poster,hasVtt:!!v.vtt,isData:String(v.mp4||'').indexOf('data:video/mp4')===0,mp4:String(v.mp4||'').slice(0,80)}]))")
        total_bytes = sum(int(v["bytes"] or 0) for v in meta.values())
        is_single = bool(meta) and all(v["isData"] for v in meta.values())
        if is_single:
            ok(total_bytes <= 60*1024*1024, f"single-file embedded videos <=60MB ({total_bytes})")
        else:
            ok(total_bytes <= 45*1024*1024, f"external web videos <=45MB ({total_bytes})")
        for k, v in meta.items():
            ok(v["hasMp4"] and v["hasPoster"] and v["hasVtt"], f"video {k} has mp4+poster+vtt")
            if is_single:
                ok(v["isData"], f"video {k} embedded data URI in single mode")
            else:
                ok((not v["isData"]) and v["mp4"] == f"v06/web/{k}.mp4", f"video {k} external relative src ({v['mp4']})")
                wf = DIST.parent / "v06" / "web" / f"{k}.mp4"
                ok(wf.is_file() and wf.stat().st_size == int(v["bytes"] or 0), f"video {k} external file copied+size ({wf})")
            ok(20 <= float(v["dur"] or 0) <= 40, f"video {k} duration 20-40s ({v['dur']})")
            ok(v["tr"] >= 5, f"video {k} transcript >=5 lines ({v['tr']})")
            ok(bool(v["title"]) and isinstance(v["stations"], list) and len(v["stations"]) >= 1, f"video {k} title/stations metadata")
        if not ALLOW_PARTIAL:
            ok(meta.get("llm",{}).get("stations") == [3], "llm video belongs stage index 3")
            ok(meta.get("rules",{}).get("stations") == [0], "rules video belongs stage index 0")
            ok(meta.get("future",{}).get("stations") == [7], "future video belongs stage index 7")
        ctx.close()

        # ---------------- 2. 主流程 1440 ----------------
        ctx = browser.new_context(viewport={"width":1440,"height":900})
        ctx.add_init_script(ZH_VOICE_STUB)
        pg = ctx.new_page(); reqs = attach(pg, "main"); pg.goto(URL); pg.wait_for_timeout(300)

        ok("小AI" in pg.inner_text("h1") and "学问家" in pg.inner_text("h1"), "home h1 brand 小AI学问家")
        ok(pg.locator(".stagecard").count() == 8, "home 8 stage cards")
        ok(pg.locator(".hero6art img").count() >= 1, "hero art img")
        ok(pg.locator("#pocket").count() == 1 and pg.locator("#badgeGrid .badge").count() == 13, "pocket + 13 badges in DOM")
        ok(pg.locator("#stampTrack .stampcell").count() == 8, "8 stamp cells")
        home_text = pg.inner_text("body")
        for bad in ("60 分钟", "60分钟", "倒计时", "计时器", "限时"):
            ok(bad not in home_text, f"home has no '{bad}'")
        ok(pg.locator("#readDock").evaluate("e=>getComputedStyle(e).position") == "static", "readDock is static in flow")
        ok(pg.locator('.stagecard[data-i="0"]').inner_text().find("规则") >= 0, "stage 1 card 规则时代")
        shot(pg, "home-1440.png")

        # 口袋：灵感签 / 每日小侦探 / 发现册
        pg.locator("#pocket > summary").click(); pg.wait_for_timeout(120)
        ok(pg.evaluate("document.getElementById('pocket').open"), "pocket opens")
        sp0 = pg.inner_text("#sparkText").strip()
        pg.locator('[data-act="spark-next"]').click(); pg.wait_for_timeout(120)
        ok(pg.evaluate("document.getElementById('pocket').open"), "pocket stays open after spark-next")
        sp1 = pg.inner_text("#sparkText").strip()
        ok(bool(sp0) and sp0 != sp1, "spark-next changes spark text")
        qi = pg.evaluate("window.__lab.quizIndex()")
        q = pg.evaluate("window.__lab.quizItems()[%d]" % qi)
        pg.locator('.quizopt[data-q="%s"][data-i="%d"]' % (q["id"], q["answer"])).click(); pg.wait_for_timeout(120)
        ok(pg.evaluate("window.__lab.quizCorrectCount()") >= 1, "quiz correct answer counted")
        ok(pg.locator(".quizopt.right").count() >= 1 and pg.locator("#quizFeedback").count() == 1, "quiz immediate feedback")
        # 用灵感签 -> 放进家庭小项目（进入第7阶段）
        pg.locator('[data-act="spark-use"]').click(); pg.wait_for_timeout(140)
        ok(pg.evaluate("window.__lab.view") == "step" and pg.evaluate("window.__lab.curStep") == 6, "spark-use jumps stage 7")
        proj = pg.evaluate("window.__lab.S.project.idea")
        ok(bool(proj) and pg.evaluate("window.__lab.S.stats.sparkUsed") == 1, "spark-use fills project.idea + sparkUsed")
        ok("spark" in pg.evaluate("window.__lab.earnedBadges().map(b=>b.id)"), "spark badge unlocked")
        pg.locator('[data-act="go-home"]').click(); pg.wait_for_timeout(120)
        ok(pg.locator('[data-act="continue"]').count() == 1, "continue primary after started")
        pg.locator('[data-act="continue"]').click(); pg.wait_for_timeout(120)
        ok(pg.evaluate("window.__lab.curStep") == 0, "continue goes first stage 0")

        # ---- 第1站 rules ----
        set_step(pg, 0)
        ok(pg.locator(".stagehead6").inner_text().find("规则时代") >= 0, "stage0 heading 规则时代")
        if "rules" in vids:
            ok(pg.locator(".videofeature").get_attribute("data-vid") == "rules", "stage0 video rules")
        pg.locator("#famRandom").click(); pg.wait_for_timeout(140)
        rv = pg.input_value("#famProb").strip()
        ok(bool(rv) and rv == pg.evaluate("window.__lab.S.familyProblem") and rv in d["familyProject"]["problemPool"], "fam-random fills familyProblem from pool")
        pg.fill("#famProb", "帮我把明天的书包清单整理好"); pg.wait_for_timeout(120)
        ok(pg.evaluate("window.__lab.S.familyProblem") == "帮我把明天的书包清单整理好", "familyProblem saved")
        # 时间线 6 张（点击 data-i 顺序 0..5）
        for t in range(6):
            pg.locator('.tlpoolitem [data-act="tl-pick"][data-i="%d"]' % t).click(); pg.wait_for_timeout(80)
        ok(pg.evaluate("window.__lab.S.timelineSolved") is True, "timeline solved after 6")
        ok(pg.locator(".tlcard.placed").count() == 6, "6 timeline cards placed")
        ok(pg.locator(".tlcard.placed .tldetail").count() == 6 and pg.locator(".tlcard.placed .tldetail[open]").count() == 0, "placed cards details folded")
        ok(pg.evaluate("window.__lab.S.stamps[0]") is True, "stage0 stamp after evidence")
        ok("已盖章" in pg.inner_text("#stepStampState"), "stage0 stamp state visible")
        shot(pg, "step-rules-1440.png")
        pg.locator('[data-act="step-next"]').click(); pg.wait_for_timeout(120)
        ok(pg.evaluate("window.__lab.curStep") == 1, "rules -> learn")

        # ---- 第2站 learn ----
        set_step(pg, 1)
        ok(pg.locator(".presets .preset, .presets button").count() >= 5, "classifier presets >=5 rendered")
        pg.locator('[data-act="cls-preset"]').nth(1).click(); pg.wait_for_timeout(120)
        pg.locator('[data-act="cls-preset"]').nth(2).click(); pg.wait_for_timeout(120)
        ok(len(pg.evaluate("window.__lab.S.stats.classifierTried")) >= 2, "2 classifier presets tried")
        ok(pg.evaluate("window.__lab.S.stamps[1]") is True and "feeder" in pg.evaluate("window.__lab.earnedBadges().map(b=>b.id)"), "stage1 stamp + feeder badge")
        shot(pg, "step-learn-1440.png")
        pg.locator('[data-act="step-next"]').click(); pg.wait_for_timeout(120)

        # ---- 第3站 deep ----
        set_step(pg, 2)
        ok(pg.locator(".deeproundtab").count() == 3, "deep 3 round tabs")
        ok(pg.locator(".layercard").count() == 3, "deep 3 layer cards")
        ln = pg.eval_on_selector_all(".layercard .layerno", "els=>els.map(e=>e.innerText)")
        ok(len(ln) == 3 and not any(x.count("层 · ") > 1 for x in ln) and ln[0].startswith("第 1 层"), f"deep layer labels no dup ({ln})")
        pg.locator('[data-act="deep-answer"][data-i="%d"]' % dl[0]["answer"]).click(); pg.wait_for_timeout(140)
        ok(pg.evaluate("window.__lab.S.deepAnswers[%r]" % dl[0]["id"]) == dl[0]["answer"], "deep correct answer stored")
        ok(pg.locator(".callout.ok").count() >= 1, "deep correct feedback")
        ok(pg.evaluate("window.__lab.S.stamps[2]") is True, "stage2 stamp after deep answer")
        shot(pg, "step-deep-1440.png")
        pg.locator('[data-act="step-next"]').click(); pg.wait_for_timeout(120)

        # ---- 第4站 llm (猜词 + 捉幻觉) ----
        set_step(pg, 3)
        ok(pg.evaluate("window.__lab.S.llmTab") == "guess", "llm default guess tab")
        ok(pg.locator('[data-act="llm-tab"]').count() == 2, "llm 2 tabs")
        if "llm" in vids:
            feats = pg.locator(".videofeature")
            ok(feats.count() == 1 and feats.get_attribute("data-vid") == "llm", "stage3 video llm")
            ok(pg.locator(".vfloading").count() == 1 and "动画加载中" in pg.locator(".vfloading").inner_text(), "video loading text exists")
            pg.evaluate("var v=document.getElementById('video-llm'); v.dispatchEvent(new Event('waiting'));")
            pg.wait_for_timeout(40)
            ok(pg.locator(".vfloading").is_visible(), "video loading visible on waiting")
            pg.evaluate("var v=document.getElementById('video-llm'); v.dispatchEvent(new Event('loadeddata'));")
            pg.wait_for_timeout(40)
            ok(not pg.locator(".vfloading").is_visible(), "video loading hidden on loadeddata")
            playbtn = pg.locator('[data-act="play-video"]')
            ok(playbtn.count() == 1, "video play button requires click")
            playbtn.click(); pg.wait_for_timeout(200)
            vsrc = pg.evaluate("document.getElementById('video-llm').src||''")
            ok(vsrc.startswith("data:video/mp4") or vsrc.endswith("v06/web/llm.mp4"), "video src set after click (single or external)")
            pg.locator('[data-act="skip-video"]').click(); pg.wait_for_timeout(120)
            ok(pg.evaluate("window.__lab.S.videoSkipped['llm']") is True and pg.locator(".videoskipped").count() == 1, "skip video works")
            pg.locator('[data-act="show-video"]').click(); pg.wait_for_timeout(120)
            ok(pg.locator(".videofeature").count() == 1 and pg.locator(".vftrans").count() == 1, "show video + transcript folded")
            tr = pg.locator(".vftrans").text_content() or ""
            ok("预置演示" in pg.inner_text(".vfhead") and len(tr) > 20, "video tagged 预置演示 + transcript text")
        # 猜词
        ok(pg.locator('[data-act="nw-choice"]').count() >= 1, "nextWord choices exist")
        pg.locator('[data-act="nw-choice"]').first.click(); pg.wait_for_timeout(140)
        ok(bool(pg.evaluate("Object.keys(window.__lab.S.nextWord).length")), "nextWord choice saved")
        ok(pg.evaluate("window.__lab.S.stamps[3]") is True, "stage3 stamp after guess")
        # 捉幻觉
        pg.locator('[data-act="llm-tab"][data-tab="hall"]').click(); pg.wait_for_timeout(140)
        ok(pg.evaluate("window.__lab.S.llmTab") == "hall", "llm hall tab switched")
        ok(pg.locator('[data-act="hall-open"]').count() >= 1, "hall tasks exist")
        pg.locator('[data-act="hall-open"]').first.click(); pg.wait_for_timeout(140)
        ok(len(pg.evaluate("Object.keys(window.__lab.S.hallucination).filter(k=>window.__lab.S.hallucination[k].opened)")) >= 1, "hall opened saved")
        boxes = pg.locator('input[data-change="hall-verify"]')
        ok(boxes.count() == 3, "3 verify checkboxes")
        for i in range(3):
            pg.locator('input[data-change="hall-verify"]').nth(i).click(); pg.wait_for_timeout(80)
        ok(pg.evaluate("window.__lab.S.verifyChecked.every(Boolean)") is True, "verifyChecked all true")
        ok("factfinder" in pg.evaluate("window.__lab.earnedBadges().map(b=>b.id)") and "verifier" in pg.evaluate("window.__lab.earnedBadges().map(b=>b.id)"), "factfinder + verifier badges")
        shot(pg, "step-llm-1440.png")
        pg.locator('[data-act="step-next"]').click(); pg.wait_for_timeout(120)

        # ---- 第5站 genai ----
        set_step(pg, 4)
        ok(pg.locator(".magicpick").count() == 4 and pg.locator(".magicpass").count() == 1, "magic 4 picks but only 1 expanded card")
        pg.locator('[data-act="magic-pick"][data-n="2"]').click(); pg.wait_for_timeout(120)
        ok(pg.locator(".magicpass").count() == 1 and pg.locator('[data-act="magic-say"][data-n="2"]').count() == 1, "magic pick switches single card")
        pg.locator('[data-act="magic-say"][data-n="2"]').click(); pg.wait_for_timeout(140)
        ok(pg.evaluate("window.__lab.S.magicTried['2']") is True, "magic prompt tried saved")
        ok(pg.locator(".magicbubble").count() == 2 and pg.locator(".magicwin").count() == 1, "magic before/after bubbles shown")
        ok(pg.evaluate("window.__lab.S.stamps[4]") is True, "stage4 stamp after magic try")
        pg.locator('[data-act="copy"][data-n="2"]').first.click(); pg.wait_for_timeout(140)
        ok(pg.evaluate("window.__lab.S.stats.copied") >= 1, "copy sentence template increments stats")
        ok(pg.locator(".practicefold").count() == 1 and pg.locator('textarea[data-input="sentencePractice"]').count() == 1, "advanced cards + practice textarea folded")
        shot(pg, "step-genai-1440.png")
        pg.locator('[data-act="step-next"]').click(); pg.wait_for_timeout(120)

        # ---- 第6站 multimodal ----
        set_step(pg, 5)
        ok(pg.locator(".multitab").count() == 3, "multimodal 3 rounds tabs")
        ok(pg.locator(".cluecard").count() >= 3, "multimodal 3 clues")
        pg.locator('[data-act="multi-answer"][data-i="%d"]' % mm[0]["answer"]).click(); pg.wait_for_timeout(140)
        ok(pg.evaluate("window.__lab.S.multiAnswers[%r]" % mm[0]["id"]) == mm[0]["answer"], "multimodal answer stored")
        ok(pg.locator(".callout.ok").count() >= 1 and pg.evaluate("window.__lab.S.stamps[5]") is True, "multimodal feedback + stage5 stamp")
        shot(pg, "step-multimodal-1440.png")
        pg.locator('[data-act="step-next"]').click(); pg.wait_for_timeout(120)

        # ---- 第7站 agent ----
        set_step(pg, 6)
        ok(pg.locator(".tasktab").count() >= 3, "task cards >=3")
        pg.locator('[data-act="task-tab"]').first.click(); pg.wait_for_timeout(140)
        ok(bool(pg.evaluate("window.__lab.S.task.cardId")), "task card selected")
        ok(pg.locator(".taskanswer").count() == 0, "task AI answer collapsed by default")
        pg.locator('[data-act="task-ask"]').first.click(); pg.wait_for_timeout(140)
        ok(pg.locator(".taskanswer").count() == 1, "task AI answer opens")
        pg.locator('[data-act="task-ask"]').first.click(); pg.wait_for_timeout(140)
        ok(pg.locator(".taskanswer").count() == 0, "task AI answer closes again")
        pg.locator('[data-act="task-ask"]').first.click(); pg.wait_for_timeout(140)
        chips = pg.locator(".taskchip")
        ok(chips.count() == 3, "3 verify chips")
        for i in range(3):
            pg.locator('[data-act="task-check"]').nth(i).click(); pg.wait_for_timeout(100)
        ok(pg.evaluate("window.__lab.S.task.checks.every(Boolean)") is True and pg.locator(".taskdetails .taskdetail").count() == 3, "verify chips all checked + details")
        pg.locator('[data-act="task-decide"][data-dec="verify"]').click(); pg.wait_for_timeout(140)
        ok(pg.evaluate("window.__lab.S.task.decision") == "verify", "task decision stored")
        pg.fill('[data-input="proj-idea"]', "全家周末用 AI 查一次公园开放时间"); pg.wait_for_timeout(140)
        ok(pg.evaluate("window.__lab.S.project.idea") == "全家周末用 AI 查一次公园开放时间", "project idea field saved")
        ok(pg.evaluate("window.__lab.S.stamps[6]") is True, "stage6 stamp after task/project")
        ok(pg.locator("#projFold").count() == 1 and pg.locator("#projPreview").count() == 1, "project fold + preview")
        shot(pg, "step-agent-1440.png")
        pg.locator('[data-act="step-next"]').click(); pg.wait_for_timeout(120)

        # ---- 第8站 future ----
        set_step(pg, 7)
        body7 = pg.locator("body").inner_text()
        ok("2025 至今" in body7 and "Next" not in body7, "stage7 era 2025 至今, no Next placeholder")
        ok(pg.locator(".theatertab").count() == 5 and pg.locator(".theateropt").count() == 3, "theater 5 episode tabs + 3 options")
        for ei in range(5):
            pg.locator('.theatertab[data-i="%d"]' % ei).click(); pg.wait_for_timeout(100)
            okidx = pg.evaluate("window.LAB_DATA.theater.episodes[%d].options.findIndex(o=>o.ok)" % ei)
            pg.locator('.theateropt[data-i="%d"]' % okidx).click(); pg.wait_for_timeout(120)
            ok("done" in (pg.locator('.theatertab[data-i="%d"]' % ei).get_attribute('class') or ''), "theater ep %d marked done" % (ei + 1))
            if ei < 4:
                ok(pg.locator('.theaternext[data-i="%d"]' % (ei + 1)).count() == 1, "theater next button after ep %d" % (ei + 1))
                pg.locator('.theaternext').click(); pg.wait_for_timeout(450)
                ok(pg.locator('.theatertab.active[data-i="%d"]' % (ei + 1)).count() == 1 and pg.evaluate("window.__lab.temp.theaterIdx") == ei + 1, "theater next opens ep %d" % (ei + 2))
            else:
                ok(pg.locator('.theaternext').count() == 0, "no theater next button after last ep")
                ok("最后一集" in pg.locator(".theaterhint").inner_text(), "last theater ep hint")
        ok(pg.evaluate("window.__lab.theaterCorrectCount()") == 5 and pg.evaluate("window.__lab.theaterAnsweredCount()") == 5, "theater 5/5 correct answered")
        ok(pg.evaluate("window.__lab.S.stamps[7]") is True and "已盖" in pg.locator(".theatergoal").inner_text() and "约定章" in pg.locator(".theatergoal").inner_text(), "stage7 stamp after 3+ answers")
        ok("theater" in pg.evaluate("window.__lab.earnedBadges().map(b=>b.id)"), "theater badge unlocked on 5 correct")
        pg.locator('[data-act="agree-all"]').click(); pg.wait_for_timeout(140)
        ok(pg.evaluate("window.__lab.S.agreement.every(Boolean)") is True, "agree-all checks 5 agreements")
        ok("agreement" in pg.evaluate("window.__lab.earnedBadges().map(b=>b.id)"), "agreement badge unlocked")
        if "future" in vids:
            ok(pg.locator(".videofeature").get_attribute("data-vid") == "future", "stage7 video future")
        shot(pg, "step-future-1440.png")
        pg.locator('[data-act="step-next"]').click(); pg.wait_for_timeout(180)
        ok(pg.evaluate("window.__lab.view") == "result", "stage7 next -> result")
        ok(pg.evaluate("window.__lab.S.done.every(Boolean)") is True and pg.evaluate("window.__lab.S.stamps.every(Boolean)") is True, "all 8 done + stamped")
        ok("explorer" in pg.evaluate("window.__lab.earnedBadges().map(b=>b.id)"), "explorer badge on all 8 done")

        # ---------------- 3. 成果卡 / 毕业卡 ----------------
        earned = pg.evaluate("window.__lab.earnedBadges().map(b=>b.id)")
        ok(len(earned) == 13, f"13 badges earned ({len(earned)}: {sorted(earned)})")
        rs = pg.inner_text("#printSheet")
        for keyword in ("成果卡", "毕业卡", "八阶段探索地图", "家庭小项目", "家庭 AI 约定", "发现册", "小剧场通关", "帮我把明天的书包清单整理好", "已走完 8 / 8 个阶段", "已收集 13 / 13 枚徽章"):
            ok(keyword in rs, f"result contains {keyword}")
        for r in d["route60"]:
            ok((r.get("short") or r["title"]) in rs, f"result map includes {r.get('short') or r['title']}")
        folds = pg.evaluate("[...document.querySelectorAll('#printSheet details.rfold')].map(d=>d.open)")
        ok(len(folds) == 5 and all(folds), f"5 result folds open when complete ({folds})")
        ok(pg.locator("#gradCard").count() == 1 and "on" in (pg.locator("#gradCard").get_attribute("class") or ""), "graduation card unlocked")
        shot(pg, "result-1440.png")

        # print view + PDF
        pg.locator('#view-result [data-act="open-print"]').click(); pg.wait_for_timeout(150)
        ok(pg.evaluate("window.__lab.view") == "print", "open-print view")
        ok(pg.locator(".a4sheet").count() == 4, "print 4 A4 sheets")
        pr = pg.inner_text("#view-print")
        for keyword in ("时间线", "句型", "核实", "约定", "带领者", "小剧场"):
            ok(keyword in pr, f"print pack contains {keyword}")
        for r in d["route60"]:
            ok((r.get("short") or r["title"]) in pr, f"print pack includes station {r['id']}")
        shot(pg, "print-pack-1440.png", full=True)
        pg.emulate_media(media="print")
        pg.pdf(path=str(PDF), prefer_css_page_size=True, print_background=True)
        pg.emulate_media(media="screen")
        pdfb = PDF.read_bytes()
        pages = len(re.findall(rb"/Type\s*/Page\b", pdfb))
        ok(pages == 4, f"PDF pages == 4 ({pages})")
        ok(len(pdfb) > 100000, f"PDF size reasonable ({len(pdfb)})")

        # back home, reload persistence
        pg.evaluate("window.__lab.view='home'; window.__lab.render();"); pg.wait_for_timeout(120)
        pg.reload(); pg.wait_for_timeout(300)
        ok(pg.evaluate("window.__lab.view") == "home", "reload lands home")
        ok(pg.locator(".stagecard.done").count() == 8, "reload keeps 8 done stage cards")
        ok(pg.inner_text("#homeStampN") == "8", "reload keeps 8 stamps")
        ok(pg.inner_text("#badgeCount") == "13", "reload keeps 13 badges")
        ok(pg.evaluate("window.__lab.earnedBadges().length") == 13, "reload earnedBadges 13")
        ok(pg.locator(".stagecard.stamped").count() == 8, "reload stamped stage cards")
        shot(pg, "home-complete-1440.png")

        # elder voice
        pg.locator('[data-act="mode"][data-mode="elder"]').click(); pg.wait_for_timeout(160)
        ok(pg.evaluate("window.__lab.S.mode") == "elder", "elder mode switch")
        pg.locator("#readFab").click(); pg.wait_for_timeout(160)
        spoke = pg.evaluate("window.__spoken[window.__spoken.length-1]")
        ok(bool(spoke) and abs(float(spoke["rate"] or 0) - 0.8) < 0.01 and spoke["lang"] == "zh-CN", f"elder read rate 0.8 zh-CN ({spoke and spoke.get('rate')})")
        ok("小AI学问家" in (spoke or {}).get("text", "") and "8" in (spoke or {}).get("text", ""), "elder home read text summary")
        clear_toast(pg)
        shot(pg, "home-elder-1440.png")
        set_step(pg, 3)
        pg.locator("#readFab").click(); pg.wait_for_timeout(150)
        spoke2 = pg.evaluate("window.__spoken[window.__spoken.length-1]")
        ok("第 4 站" in (spoke2 or {}).get("text","") and abs(float((spoke2 or {}).get("rate") or 0) - 0.8) < 0.01, "elder reads stage 4 essentials")
        ok(not pg.locator("#readFallback").is_visible(), "zh voice hides read fallback")
        ok(len(reqs) == 0, f"no external requests main ({reqs[:3]})")
        saved_state = pg.evaluate("localStorage.getItem('ai_family_lab_v1')")
        ctx.close()

        # ---------------- 4. 无中文语音兜底 ----------------
        ctx = browser.new_context(viewport={"width":1440,"height":900})
        ctx.add_init_script(EMPTY_VOICES_STUB)
        pg = ctx.new_page(); reqs = attach(pg, "novoice"); pg.goto(URL); pg.wait_for_timeout(280)
        fb = pg.locator("#readFallback")
        ok(fb.is_visible() and ("没有检测到中文朗读语音" in fb.inner_text()), "empty voices shows visible fallback")
        pg.locator("#readFab").click(); pg.wait_for_timeout(150)
        ok(len(pg.evaluate("window.__spoken")) >= 1, "empty voices still attempts speech")
        ok("正在朗读" in pg.inner_text("#toast"), "read toast shown on speak")
        ok(len(reqs) == 0, "no external requests novoice")
        ctx.close()

        # ---------------- 5. 空步骤不记完成 + 各自不同提示 ----------------
        ctx = browser.new_context(viewport={"width":1440,"height":900})
        ctx.add_init_script(ZH_VOICE_STUB)
        pg = ctx.new_page(); reqs = attach(pg, "empty"); pg.goto(URL); pg.wait_for_timeout(260)
        pg.locator('[data-act="start"]').click(); pg.wait_for_timeout(120)
        tips = pg.evaluate("Array.from({length:8},(_,i)=>window.__lab.friendlyTip(i))")
        ok(len(tips) == 8 and all(tips) and len(set(tips)) == 8, f"8 distinct empty-step tips ({tips})")
        for i in range(8):
            set_step(pg, i)
            clear_toast(pg)
            pg.locator('[data-act="step-next"]').click(); pg.wait_for_timeout(120)
            ok(pg.evaluate("window.__lab.S.done[%d]" % i) is False and pg.evaluate("window.__lab.S.stamps[%d]" % i) is False, f"empty stage {i} not done/stamped")
            tt = pg.locator("#toast").inner_text() if pg.locator("#toast").count() else ""
            ok(tips[i] in tt, f"empty stage {i} tip shown")
        ok(pg.evaluate("window.__lab.S.done.every(x=>!x)") is True and pg.evaluate("window.__lab.S.stamps.every(x=>!x)") is True, "empty walk keeps 0/8 done & stamps")
        ok("explorer" not in pg.evaluate("window.__lab.earnedBadges().map(b=>b.id)"), "empty walk earns no explorer")
        ok("theater" not in pg.evaluate("window.__lab.earnedBadges().map(b=>b.id)"), "empty walk no theater badge")
        pg.evaluate("window.__lab.view='result'; window.__lab.render();"); pg.wait_for_timeout(150)
        no_overflow(pg, "empty result 1440")
        rf = pg.evaluate("[...document.querySelectorAll('#printSheet details.rfold')].map(d=>d.open)")
        ok(len(rf) == 5 and not any(rf), f"empty result folds collapsed ({rf})")
        shot(pg, "result-empty-1440.png")
        ctx.close()

        # ---------------- 6. 旧 localStorage 迁移 ----------------
        old = {
          "mode": "child", "started": True,
          "done": [True, True, True, True, False, False, True, False],
          "stamps": [True, True, True, True, False, False, True, False],
          "familyProblem": "旧版家庭问题", "theater": {"privacy": 1},
          "agreement": [True, False, True, False, False],
          "project": {"idea": "旧项目", "asked": "旧问句"},
          "sparkIdx": 2, "quizIdx": 1,
          "stats": {"classifierTried": ["only-apple", "only-tomato"], "copied": 0, "sparkUsed": 0},
          "seenBadges": []
        }
        ctx = browser.new_context(viewport={"width":1440,"height":900})
        ctx.add_init_script(ZH_VOICE_STUB + "\ntry{localStorage.setItem('ai_family_lab_v1', JSON.stringify(" + json.dumps(old, ensure_ascii=False) + "));}catch(e){}")
        pg = ctx.new_page(); reqs = attach(pg, "migrate"); pg.goto(URL); pg.wait_for_timeout(300)
        m = pg.evaluate("({ver:window.__lab.S.ver, done:window.__lab.S.done, stamps:window.__lab.S.stamps, theater:window.__lab.S.theater, proj:window.__lab.S.project, ans:window.__lab.theaterAnsweredCount(), cor:window.__lab.theaterCorrectCount()})")
        ok(m["ver"] == 2, "migration ver 2")
        ok(m["done"] == [True, True, False, True, False, False, True, False], f"old done mapped to new 8 stages ({m['done']})")
        ok(m["stamps"] == [True, True, False, True, False, False, True, False], f"old stamps mapped ({m['stamps']})")
        ok(m["theater"].get("privacy") == 1 and m["ans"] == 1 and m["cor"] == 1, "old 2-option theater answer compatible")
        ok(m["proj"].get("idea") == "旧项目" and m["proj"].get("reason") == "", "old project normalized fields")
        ok(len(pg.evaluate("window.__lab.S.agreement")) == 5, "old agreement kept")
        ok("feeder" in pg.evaluate("window.__lab.earnedBadges().map(b=>b.id)"), "old classifierTried keeps feeder badge")
        ok(len(reqs) == 0, "no external requests migration")
        ctx.close()

        # legacy "evaluations" alias -> new done/stamps
        legacy = {"mode":"family","started":True,"evaluations":[True,True,True,True,True,True,True,True],"agreement":[True,True,True,False,False],"seenBadges":[]}
        ctx = browser.new_context(viewport={"width":1440,"height":900})
        ctx.add_init_script(ZH_VOICE_STUB + "\ntry{localStorage.setItem('ai_family_lab_v1', JSON.stringify(" + json.dumps(legacy, ensure_ascii=False) + "));}catch(e){}")
        pg = ctx.new_page(); reqs = attach(pg, "migrate-eval"); pg.goto(URL); pg.wait_for_timeout(300)
        ev = pg.evaluate("({ver:window.__lab.S.ver, done:window.__lab.S.done, stamps:window.__lab.S.stamps, agree:window.__lab.S.agreement.filter(Boolean).length})")
        ok(ev["ver"] == 2 and ev["done"] == [True, True, False, True, True, False, True, True], f"evaluations legacy mapped to new stages ({ev['done']})")
        ok(ev["stamps"] == ev["done"] and ev["agree"] == 3, "evaluations legacy stamps + agreement kept")
        ok(len(reqs) == 0, "no external requests migration evaluations")
        ctx.close()

        # ---------------- 7. 390 / 360 响应式与截图 ----------------
        for W, H, tag in ((768, 1024, "768"), (390, 844, "390"), (360, 800, "360")):
            ctx = browser.new_context(viewport={"width": W, "height": H}, device_scale_factor=2)
            ctx.add_init_script(ZH_VOICE_STUB)
            pg = ctx.new_page(); reqs = attach(pg, "m" + tag)
            pg.goto(URL); pg.wait_for_timeout(200)
            pg.evaluate("s=>localStorage.setItem('ai_family_lab_v1', s)", saved_state)
            pg.reload(); pg.wait_for_timeout(300)
            no_overflow(pg, tag + " home")
            pg.locator("#pocket > summary").click(); pg.wait_for_timeout(100)
            no_overflow(pg, tag + " home pocket")
            shot(pg, f"home-{tag}.png")
            for i in range(8):
                set_step(pg, i)
                no_overflow(pg, f"{tag} stage {i}")
                if i in (0, 2, 4, 5, 6, 7):
                    shot(pg, f"step-{['rules','learn','deep','llm','genai','multimodal','agent','future'][i]}-{tag}.png")
            pg.evaluate("window.__lab.view='result'; window.__lab.render();"); pg.wait_for_timeout(150)
            no_overflow(pg, tag + " result")
            shot(pg, f"result-{tag}.png")
            pg.evaluate("window.__lab.view='print'; window.__lab.render();"); pg.wait_for_timeout(150)
            no_overflow(pg, tag + " print")
            shot(pg, f"print-pack-{tag}.png")
            ok(len(reqs) == 0, f"no external requests mobile {tag}")
            ctx.close()

        # ---------------- 7b. 390 真点 8 站旧路线（v0.7 旧账 2026-12-30：390 真点复审） ----------------
        # 1440 真点全流程在第 2 节；本节在 390 用真实点击复审旧 8 站路线：
        # 首页卡片真点进站 → 每站一个真实交互（验证可点、无错）→ 无横向溢出 → step-next 真点前进。
        # console 0 错由 attach 收集、无外部请求由 reqs 收集，末尾统一断言。
        ctx = browser.new_context(viewport={"width": 390, "height": 844})
        ctx.add_init_script(ZH_VOICE_STUB)
        pg = ctx.new_page(); reqs = attach(pg, "walk390")
        pg.goto(URL); pg.wait_for_timeout(300)
        ok(pg.locator(".stagecard").count() == 8, "390walk home 8 stage cards")
        pg.locator('.stagecard[data-i="0"]').click(); pg.wait_for_timeout(160)
        ok(pg.evaluate("window.__lab.view") == "step" and pg.evaluate("window.__lab.curStep") == 0, "390walk card click enters stage0")
        walk_inter = {
            0: lambda: pg.locator('.tlpoolitem [data-act="tl-pick"][data-i="0"]').click(),
            1: lambda: pg.locator('[data-act="cls-preset"]').nth(0).click(),
            2: lambda: pg.locator('[data-act="deep-answer"][data-i="0"]').click(),
            3: lambda: pg.locator('[data-act="nw-choice"]').first.click(),
            4: lambda: pg.locator('[data-act="magic-pick"][data-n="2"]').click(),
            5: lambda: pg.locator('[data-act="multi-answer"][data-i="0"]').click(),
            6: lambda: pg.locator('[data-act="task-ask"]').first.click(),
            7: lambda: pg.locator('.theateropt[data-i="%d"]' % pg.evaluate("window.LAB_DATA.theater.episodes[0].options.findIndex(o=>o.ok)")).click(),
        }
        for i in range(8):
            ok(pg.evaluate("window.__lab.view") == "step" and pg.evaluate("window.__lab.curStep") == i, f"390walk at stage{i}")
            no_overflow(pg, f"390walk stage{i}")
            walk_inter[i]()
            pg.wait_for_timeout(140)
            pg.locator('[data-act="step-next"]').click(); pg.wait_for_timeout(150)
        ok(pg.evaluate("window.__lab.view") == "result", "390walk stage7 next -> result")
        ok(len(reqs) == 0, "390walk no external requests")
        shot(pg, "walk390-result.png")
        ctx.close()

        # ---------------- 8. 独立：与宝藏徽章/约定不单独盖章 ----------------
        ctx = browser.new_context(viewport={"width":1440,"height":900})
        ctx.add_init_script(ZH_VOICE_STUB)
        pg = ctx.new_page(); reqs = attach(pg, "stage7rule"); pg.goto(URL); pg.wait_for_timeout(260)
        set_step(pg, 7)
        pg.locator('input[data-change="agreement"]').first.click(); pg.wait_for_timeout(120)
        ok(pg.evaluate("window.__lab.S.stamps[7]") is False and pg.evaluate("window.__lab.S.done[7]") is False, "checking agreement alone does not stamp stage7")
        ok(pg.evaluate("window.__lab.stepHasEvidence(7)") is False, "agreement alone is not stage7 evidence")
        # 答错 3 集：给章但没有小剧场通关徽章
        for ei in range(3):
            pg.locator('.theatertab[data-i="%d"]' % ei).click(); pg.wait_for_timeout(90)
            opts = pg.evaluate("window.LAB_DATA.theater.episodes[%d].options.map(o=>!!o.ok)" % ei)
            wrong = next(i for i, okv in enumerate(opts) if not okv)
            pg.locator('.theateropt[data-i="%d"]' % wrong).click(); pg.wait_for_timeout(110)
        ok(pg.evaluate("window.__lab.S.stamps[7]") is True and pg.evaluate("window.__lab.theaterCorrectCount()") == 0, "3 wrong answers still stamp stage7")
        ok("theater" not in pg.evaluate("window.__lab.earnedBadges().map(b=>b.id)"), "wrong answers do not earn theater badge")
        ok(len(reqs) == 0, "no external requests stage7 rule")
        ctx.close()

        # ---------------- 9. 选答案不跳回页面顶部（2026-12-19 修） ----------------
        ctx = browser.new_context(viewport={"width":390,"height":700})
        ctx.add_init_script(ZH_VOICE_STUB)
        pg = ctx.new_page(); pg.goto(URL); pg.wait_for_timeout(260)
        for step_i, sel, label in [(2, '[data-act="deep-answer"][data-i="0"]', "deep-answer"),
                                   (5, '[data-act="multi-answer"][data-i="0"]', "multi-answer")]:
            set_step(pg, step_i)
            pg.evaluate("window.scrollTo(0, document.documentElement.scrollHeight)")
            pg.wait_for_timeout(90)
            loc = pg.locator(sel).first
            loc.scroll_into_view_if_needed(); pg.wait_for_timeout(60)
            before = pg.evaluate("window.scrollY")
            loc.click(); pg.wait_for_timeout(160)
            after = pg.evaluate("window.scrollY")
            ok(before > 0 and abs(after - before) <= 30, f"{label} keeps scroll ({before}->{after})")
        ctx.close()

        # ---------------- 10. v0.7 14 天成长营：Day1-Day2 独立完成 / 续玩 / 受众 / 朗读 ----------------
        def camp_qid(pg):
            return pg.evaluate("(function(){var s=window.__lab.camp.state.session;if(!s)return '';if(s.screen==='review')return s.reviewIds[s.qIdx.review||0]||'';var ids=s.screen==='lab'?s.labIds:s.judgeIds;return ids[s.qIdx[s.screen]||0]||'';})()")
        def camp_walk(pg, max_steps=60, no_overflow_check=False, label=""):
            for _ in range(max_steps):
                sc = pg.evaluate("window.__lab.camp.screen()")
                if(sc == 'done'): return True
                if(no_overflow_check): no_overflow(pg, f"{label} camp {sc}")
                if(sc == 'story'):
                    pg.locator('[data-cact="next"]').click(); pg.wait_for_timeout(110)
                elif(sc == 'use'):
                    ok(pg.locator('[data-cact="next"]').first.is_disabled(), f"{label} use-next disabled before check")
                    pg.locator('[data-cact="usecheck"]').click(); pg.wait_for_timeout(120)
                    pg.locator('[data-cact="next"]').click(); pg.wait_for_timeout(110)
                else:
                    qid = camp_qid(pg)
                    ans = pg.evaluate("(q)=>window.__lab.camp.question(q).answer", qid)
                    pg.locator('[data-cact="answer"][data-qid="%s"][data-i="%d"]' % (qid, ans)).click()
                    pg.wait_for_timeout(120)
                    ok(pg.locator(".campwhy").count() >= 1, f"{label} immediate why after answer {qid}")
                    pg.locator('[data-cact="next"]').click(); pg.wait_for_timeout(110)
            return False

        ctx = browser.new_context(viewport={"width":1440,"height":900})
        ctx.add_init_script(ZH_VOICE_STUB)
        pg = ctx.new_page(); reqs = attach(pg, "camp"); pg.goto(URL); pg.wait_for_timeout(300)
        ok(pg.locator(".campentry").count() == 1, "home has 14-day camp entry")
        ok("今天第 1 天" in pg.locator(".campentry").inner_text(), "camp entry shows day 1")
        pg.locator('[data-cact="camp-open"]').click(); pg.wait_for_timeout(220)
        ok(pg.evaluate("window.__lab.view") == "camp", "camp-open enters camp view")
        ok(pg.evaluate("window.__lab.camp.screen()") == "story", "camp starts at story screen")
        ok("aud-child" in pg.locator("#view-camp").get_attribute("class"), "camp default audience child")
        ok(len(pg.evaluate("window.__spoken")) >= 1, "camp auto reads story aloud")
        pg.locator('[data-cact="aud"][data-aud="elder"]').click(); pg.wait_for_timeout(150)
        ok("aud-elder" in pg.locator("#view-camp").get_attribute("class"), "elder audience class applied")
        fs = pg.evaluate("parseFloat(getComputedStyle(document.querySelector('#view-camp .campstoryline')).fontSize)")
        ok(fs >= 22, f"elder story font large ({fs})")
        pg.locator('[data-cact="speak"]').first.click(); pg.wait_for_timeout(120)
        sp = pg.evaluate("window.__spoken[window.__spoken.length-1]")
        ok(sp and abs(float(sp.get("rate") or 0) - 0.72) < 0.01, f"elder camp speech rate 0.72 ({sp and sp.get('rate')})")
        pg.locator('[data-cact="aud"][data-aud="adult"]').click(); pg.wait_for_timeout(150)
        ok("aud-adult" in pg.locator("#view-camp").get_attribute("class"), "adult audience class applied")
        pg.locator('[data-cact="aud"][data-aud="child"]').click(); pg.wait_for_timeout(150)
        ok("aud-child" in pg.locator("#view-camp").get_attribute("class"), "child audience class applied")
        pg.locator('[data-cact="mute"]').click(); pg.wait_for_timeout(120)
        ok(pg.evaluate("window.__lab.camp.state.muted") is True, "camp mute on")
        pg.locator('[data-cact="mute"]').click(); pg.wait_for_timeout(120)
        ok(pg.evaluate("window.__lab.camp.state.muted") is False, "camp mute off")
        ok(camp_walk(pg, label="day1"), "day1 completes without parent area")
        ok(pg.evaluate("window.__lab.camp.state.done['1']") is True and pg.evaluate("window.__lab.camp.state.day") == 2, "day1 stamped, day2 unlocked")
        ok(pg.locator("#campOverlay").evaluate("e=>e.classList.contains('hidden')"), "parent overlay hidden by default")
        ok(d["camp"]["days"][0]["parentCard"] not in pg.inner_text("body"), "day1 parent card text hidden from child flow")
        pg.locator('[data-cact="nextday"]').click(); pg.wait_for_timeout(180)
        ok(pg.evaluate("window.__lab.camp.state.session.day") == 2, "nextday opens day2")
        pg.locator('[data-cact="next"]').click(); pg.wait_for_timeout(120)
        ok(pg.evaluate("window.__lab.camp.screen()") == "review", "day2 starts with review question")
        rq = camp_qid(pg); ra = pg.evaluate("(q)=>window.__lab.camp.question(q).answer", rq)
        roptn = pg.evaluate("(q)=>window.__lab.camp.question(q).options.length", rq)
        pg.locator('[data-cact="answer"][data-qid="%s"][data-i="%d"]' % (rq, (ra + 1) % roptn)).click()
        pg.wait_for_timeout(140)
        ok(pg.evaluate("(q)=>window.__lab.camp.state.wrong.indexOf(q)>=0", rq) is True, "wrong answer enters wrong pool")
        ok(pg.locator(".campwhy.bad").count() == 1, "wrong answer shows immediate why")
        pg.locator('[data-cact="next"]').click(); pg.wait_for_timeout(120)
        ok(camp_walk(pg, label="day2"), "day2 completes without parent area")
        ok(pg.evaluate("window.__lab.camp.state.done['2']") is True and pg.evaluate("window.__lab.camp.state.day") == 3, "day2 stamped, day3 unlocked")
        pg.locator('[data-cact="home"]').first.click(); pg.wait_for_timeout(140)
        ok("今天第 3 天" in pg.locator(".campentry").inner_text(), "home camp entry advances to day 3")
        pg.reload(); pg.wait_for_timeout(320)
        ok("今天第 3 天" in pg.locator(".campentry").inner_text(), "reload keeps camp progress (day 3)")
        pg.locator('[data-cact="camp-map"]').click(); pg.wait_for_timeout(180)
        ok(pg.locator(".campdaycell").count() == 14, "camp map has 14 days")
        ok(pg.locator(".campdaycell.done").count() == 2, "camp map marks 2 done days")
        ok(pg.locator('.campdaycell[data-day="5"]').is_disabled(), "future day locked in map")
        pg.locator('[data-cact="home"]').first.click(); pg.wait_for_timeout(120)
        pg.locator('[data-cact="camp-open"]').click(); pg.wait_for_timeout(160)
        pg.locator('[data-cact="parent"]').first.click(); pg.wait_for_timeout(120)
        ok(pg.locator("#campOverlay").evaluate("e=>!e.classList.contains('hidden')"), "parent card opens in overlay")
        ok(len(pg.inner_text("#campOverlay")) > 10, "parent card shows content")
        pg.locator('[data-cact="closeoverlay"]').click(); pg.wait_for_timeout(100)
        ok(len(reqs) == 0, "no external requests camp")
        ctx.close()

        ctx = browser.new_context(viewport={"width":390,"height":844})
        ctx.add_init_script(ZH_VOICE_STUB)
        pg = ctx.new_page(); reqs = attach(pg, "camp390"); pg.goto(URL); pg.wait_for_timeout(280)
        no_overflow(pg, "390 camp entry")
        pg.locator('[data-cact="camp-open"]').click(); pg.wait_for_timeout(180)
        ok(camp_walk(pg, label="390", no_overflow_check=True), "390 day1 walk completes")
        no_overflow(pg, "390 camp done")
        shot(pg, "camp-done-390.png")
        ok(len(reqs) == 0, "no external requests camp390")
        ctx.close()

        # v0.8 R2 P2-low：360 下成长营地图（含双线说明）无横向溢出＋截图
        ctx = browser.new_context(viewport={"width":360,"height":800})
        ctx.add_init_script(ZH_VOICE_STUB)
        pg = ctx.new_page(); reqs = attach(pg, "camp360map"); pg.goto(URL); pg.wait_for_timeout(280)
        pg.locator('[data-cact="camp-map"]').click(); pg.wait_for_timeout(200)
        no_overflow(pg, "360 camp map")
        shot(pg, "camp-map-360.png")
        ok(len(reqs) == 0, "no external requests camp360map")
        ctx.close()

        ctx = browser.new_context(viewport={"width":1440,"height":900})
        ctx.add_init_script(EMPTY_VOICES_STUB)
        pg = ctx.new_page(); reqs = attach(pg, "camp-novoice"); pg.goto(URL); pg.wait_for_timeout(280)
        pg.locator('[data-cact="camp-open"]').click(); pg.wait_for_timeout(200)
        fb = pg.locator("#campVoiceFb")
        ok(fb.is_visible() and "没有检测到中文朗读语音" in fb.inner_text(), "camp shows visible no-voice fallback")
        pg.locator('[data-cact="next"]').click(); pg.wait_for_timeout(140)
        ok(pg.evaluate("window.__lab.camp.screen()") == "lab", "no-voice device still progresses to lab")
        ctx.close()

        # full 14-day walk + day13 wrong pool + day14 certificate
        ctx = browser.new_context(viewport={"width":1440,"height":900})
        ctx.add_init_script(ZH_VOICE_STUB)
        pg = ctx.new_page(); reqs = attach(pg, "camp14"); pg.goto(URL); pg.wait_for_timeout(280)
        pg.locator('[data-cact="camp-open"]').click(); pg.wait_for_timeout(180)
        wrong_done = False
        for dnum in range(1, 15):
            if dnum > 1:
                pg.locator('[data-cact="nextday"]').click(); pg.wait_for_timeout(160)
            ok(pg.evaluate("window.__lab.camp.state.session.day") == dnum, f"camp reaches day {dnum}")
            for _ in range(80):
                sc = pg.evaluate("window.__lab.camp.screen()")
                if sc == 'done': break
                if sc == 'story':
                    pg.locator('[data-cact="next"]').click(); pg.wait_for_timeout(90)
                elif sc == 'use':
                    pg.locator('[data-cact="usecheck"]').click(); pg.wait_for_timeout(90)
                    pg.locator('[data-cact="next"]').click(); pg.wait_for_timeout(90)
                else:
                    qid = camp_qid(pg)
                    nopt = pg.evaluate("(q)=>window.__lab.camp.question(q).options.length", qid)
                    ans = pg.evaluate("(q)=>window.__lab.camp.question(q).answer", qid)
                    pick = ans
                    if not wrong_done and sc == 'lab' and qid.startswith('d1'):
                        pick = (ans + 1) % nopt; wrong_done = True
                    pg.locator('[data-cact="answer"][data-qid="%s"][data-i="%d"]' % (qid, pick)).click()
                    pg.wait_for_timeout(90)
                    pg.locator('[data-cact="next"]').click(); pg.wait_for_timeout(90)
            ok(pg.evaluate("window.__lab.camp.state.done[String(%d)]" % dnum) is True, f"camp day {dnum} done stamped")
            if dnum == 13:
                ok(any(q.startswith('d1') for q in pg.evaluate("window.__lab.camp.state.session.labIds")), "day13 lab includes earlier wrong question")
            if dnum == 14:
                ok(pg.locator(".campcert").count() == 1, "day14 certificate shown")
                ok(pg.locator(".campselfeval .campse").count() == 4, "day14 self-eval 4 questions")
                pg.locator('[data-cact="selfeval"]').first.click(); pg.wait_for_timeout(100)
                ok(pg.evaluate("window.__lab.camp.state.selfEval[0]") == 0, "self-eval answer saved")
        ok(pg.evaluate("window.__lab.camp.doneDays()") == 14, "all 14 days done")
        ok(pg.evaluate("window.__lab.camp.state.wrong.length") >= 1, "wrong pool retains unmastered wrong q")
        pg.locator('[data-cact="home"]').first.click(); pg.wait_for_timeout(150)
        ok("14 天全部完成" in pg.locator(".campentry").inner_text(), "home entry shows all 14 done")
        pg.reload(); pg.wait_for_timeout(300)
        ok("14 天全部完成" in pg.locator(".campentry").inner_text(), "reload keeps 14-day completion")
        ok(len(reqs) == 0, "no external requests camp14")
        ctx.close()

        # elder 390 overflow check
        ctx = browser.new_context(viewport={"width":390,"height":844})
        ctx.add_init_script(ZH_VOICE_STUB)
        pg = ctx.new_page(); reqs = attach(pg, "camp390elder"); pg.goto(URL); pg.wait_for_timeout(280)
        pg.locator('[data-cact="camp-open"]').click(); pg.wait_for_timeout(160)
        pg.locator('[data-cact="aud"][data-aud="elder"]').click(); pg.wait_for_timeout(160)
        no_overflow(pg, "390 elder story")
        pg.locator('[data-cact="next"]').click(); pg.wait_for_timeout(140)
        no_overflow(pg, "390 elder lab")
        ctx.close()
        browser.close()

    # PDF pages report
    pages = len(re.findall(rb"/Type\s*/Page\b", PDF.read_bytes())) if PDF.exists() else 0
    print("TARGET:", _TARGET, DIST)
    print("ERRORS:", ERR)
    print("PDF pages:", pages, "->", PDF)
    if ERR:
        sys.exit(1)
    print("SMOKE OK", len(CHECKS), "checks")

if __name__ == "__main__":
    main()
