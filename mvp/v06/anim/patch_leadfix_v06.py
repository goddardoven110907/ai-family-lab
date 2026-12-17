# -*- coding: utf-8 -*-
import io, re
base = r"C:/Users/黎昊/.pi/telegram/workspace/ai-family-lab/mvp/src/"
# ---- app-steps.js ----
p = base + "app-steps.js"
s = open(p, encoding="utf-8", newline="").read()
old = """        h += '<div class="layercard"><span class="layerno">第 '+(li+1)+' 层 · '+esc(ly.level||'')+'</span><span class="layericon">'+esc(ly.icon||'🔎')+'</span><p>'+esc(ly.detail||'')+'</p></div>';"""
new = """        h += '<div class="layercard"><span class="layerno">'+esc(ly.level || ('第 '+(li+1)+' 层'))+'</span><span class="layericon">'+esc(ly.icon||'🔎')+'</span><p>'+esc(ly.detail||'')+'</p></div>';"""
assert s.count(old)==1, ('deep old', s.count(old))
s = s.replace(old, new)
start = s.index("  function renderGenAI(){")
end = s.index("  /* ---------- stage 5: multimodal ---------- */")
new_fn = '''  function renderGenAI(){
    var s = st();
    var h = '';
    var M = D.magicLab || { items: [] };
    var items = M.items || [];
    var mi = L.temp.magicIdx || 0;
    if(mi < 0 || mi >= items.length) mi = 0;
    var lit = 0;
    items.forEach(function(it){ if(s.magicTried && s.magicTried[it.n]) lit++; });
    h += '<p class="lead">AI 不光会认，还会写故事、画图。点一句「魔法口令」，看同一个问题得到的回答有什么不一样。</p>';
    h += '<div class="panel magicpanel"><div class="rowhead"><h3>✨ 魔法口令大挑战</h3><span class="tag">预置演示 · 不是真 AI</span></div>';
    h += '<p class="magicprog">已点亮 <strong id="magicLit">'+lit+'</strong> / '+items.length+' 句魔法口令 <span class="magicdots">';
    items.forEach(function(it){ h += '<span class="mdot'+(s.magicTried && s.magicTried[it.n] ? ' on':'')+'">'+(s.magicTried && s.magicTried[it.n] ? '✨':'○')+'</span>'; });
    h += '</span></p>';
    h += '<div class="magicpickgrid" role="tablist" aria-label="四句魔法口令（一次看一句）">';
    items.forEach(function(it, ii){
      var got = !!(s.magicTried && s.magicTried[it.n]);
      h += '<button class="magicpick'+(ii===mi?' active':'')+(got?' on':'')+'" role="tab" aria-selected="'+(ii===mi?'true':'false')+'" data-act="magic-pick" data-n="'+it.n+'"><span class="mpnum">'+esc(it.icon||'✨')+'</span><strong>'+esc(it.title)+'</strong><span class="mpstate">'+(got?'✨ 已点亮':'待点亮')+'</span></button>';
    });
    h += '</div>';
    if(items.length){
      var it = items[mi];
      var tried = !!(s.magicTried && s.magicTried[it.n]);
      var base = null;
      for(var b=0;b<D.sentenceCards.length;b++) if(D.sentenceCards[b].n === it.n) base = D.sentenceCards[b];
      h += '<div class="magicgrid single" role="tabpanel">';
      h += '<div class="scard magicpass'+(tried?' on':'')+'" data-magic="'+it.n+'"><div class="scardhead"><span class="snum">'+it.n+'</span><strong>'+esc(it.icon)+' '+esc(it.title)+'</strong><span class="magicbadge">'+(tried?'✨ 已点亮':'待点亮')+'</span></div>';
      h += '<p class="magicscene">'+esc(it.scene)+'</p>';
      h += '<p class="miniPlain"><span class="minitag">普通问法</span>'+esc(it.plainPrompt)+'</p>';
      h += '<div class="magicpassbox"><span class="magicpasslabel">魔法口令'+(base?' · '+esc(base.action):'')+'</span><p class="stemplate">'+esc(base ? base.template : it.plainPrompt)+'</p>';
      h += '<div class="scardbtns"><button class="btn small primary" data-act="magic-say" data-n="'+it.n+'">✨ '+(tried?'再念一遍':'念这句魔法口令')+'</button>';
      if(base){
        h += '<button class="btn small ghost" data-act="copy" data-n="'+base.n+'">复制句型</button><button class="btn small ghost" data-act="copy-ex" data-n="'+base.n+'">复制例句</button><button class="btn small ghost" data-act="speak" data-text="'+esc(base.example)+'">🔊 朗读</button>';
      }
      h += '</div></div>';
      if(base) h += '<p class="sexample">例：'+esc(base.example)+'</p>';
      if(tried){
        h += '<div class="magicafter">';
        h += '<div class="magicbubble plain"><span class="magictag">普通问法 · 预置演示 AI</span><p>'+esc(it.plainReply)+'</p></div>';
        h += '<div class="magicbubble magic"><span class="magictag">魔法口令 · 预置演示 AI</span><p>'+esc(it.magicReply)+'</p></div>';
        h += '<p class="magicwin">✨ 魔法生效！'+esc(it.win)+'</p></div>';
      }
      h += '</div></div>';
    }
    if(items.length && lit >= items.length){
      h += '<div class="magicdone">🎉 四句魔法口令全点亮！记住四把钥匙：<strong>解释、举例/分步、要依据、再检查</strong>。</div>';
    }
    h += '</div>';
    var adv = D.advancedSentenceCards || [];
    var practiceOpen = !!(s.sentencePractice && String(s.sentencePractice).trim());
    h += '<details class="morefold optpanel practicefold"'+(practiceOpen?' open':'')+'><summary>✏️ 还想多练：进阶句型卡 + 写下你想问的（可选）</summary><div class="morebody">';
    if(adv.length){
      h += '<div class="sentencegrid">';
      adv.forEach(function(c){
        h += '<div class="scard adv"><div class="scardhead"><span class="snum">'+esc(String(c.n).replace('a','A'))+'</span><strong>'+esc(c.action)+'</strong></div>';
        h += '<p class="stemplate">'+esc(c.template)+'</p><p class="sexample">例：'+esc(c.example)+'</p>';
        h += '<div class="scardbtns"><button class="btn small primary" data-act="copy" data-n="'+esc(c.n)+'">复制句型</button><button class="btn small ghost" data-act="copy-ex" data-n="'+esc(c.n)+'">复制例句</button><button class="btn small ghost" data-act="speak" data-text="'+esc(c.example)+'">🔊 朗读</button></div></div>';
      });
      h += '</div>';
    }
    h += '<div class="panel"><div class="rowhead"><h3>把它变成你想问的</h3><span class="tag">可写可不写</span></div><textarea data-input="sentencePractice" rows="2" aria-label="写下你想问的句子" placeholder="例如：请解释一下什么叫『预测下一个词』，像第一次听的人那样说。">'+esc(s.sentencePractice)+'</textarea></div>';
    h += '</div></details>';
    h += '<details class="morefold"><summary>展开看说明 · 会创作，也要你来做主</summary><div class="morebody"><p>生成式 AI 按你说的话，把学过的模式重新组合成文字、图片、音乐。可组合出来的细节不一定真；训练材料偏了，它也可能带着偏见。</p><p><strong>真 AI 演示（可选，L1）：</strong>'+D.realAI.L1Steps.map(function(x){ return esc(x); }).join(' ')+'</p><p><strong>没网 / 出错 / 它答偏了，就说：</strong>'+esc(D.realAI.fallback)+'</p></div></details>';
    h += '<p class="takeaway">它每次画出来的、写出来的都不太一样：像样不等于真实，重要的事要人来把关。</p>';
    return h;
  }

'''
s = s[:start] + new_fn + s[end:]
open(p, "w", encoding="utf-8", newline="").write(s)
print("app-steps patched")

# ---- app-bind.js: add magic-pick case ----
p2 = base + "app-bind.js"
b = open(p2, encoding="utf-8", newline="").read()
old = """        case 'magic-say': {"""
new = """        case 'magic-pick': {
          var mn = String(el.getAttribute('data-n') || '');
          var mitems = (D.magicLab && D.magicLab.items) || [];
          for(var mm=0; mm<mitems.length; mm++) if(String(mitems[mm].n) === mn){ L.temp.magicIdx = mm; break; }
          renderKeepScroll();
          break;
        }
        case 'magic-say': {"""
assert b.count(old)==1, b.count(old)
b = b.replace(old, new)
open(p2, "w", encoding="utf-8", newline="").write(b)
print("app-bind patched")

# ---- app-core.js: fold result sections ----
p3 = base + "app-core.js"
c = open(p3, encoding="utf-8", newline="").read()
old = """    h += '<section id="sheetMap" class="rsec rmap"><h3><span class="rsecico" aria-hidden="true">🗺️</span>我们的八阶段探索地图</h3><p class="sheetbadgecount">已走完 '+n+' / 8 个阶段 · 已集 '+sc+' / 8 枚印章</p><div class="rmapgroups">';"""
new = """    h += '<details id="sheetMap" class="rsec rmap rfold"'+(n>0?' open':'')+'><summary><span class="rsecico" aria-hidden="true">🗺️</span><span class="rsumtitle">我们的八阶段探索地图</span><span class="rsummeta">'+(n>0?'已走完 '+n+' / 8 个阶段 · 已集 '+sc+' / 8 枚印章':'点开看 8 站地图 · 任意顺序')+'</span></summary><div class="rfoldbody"><p class="sheetbadgecount">已走完 '+n+' / 8 个阶段 · 已集 '+sc+' / 8 枚印章</p><div class="rmapgroups">';"""
assert c.count(old)==1, ('map1', c.count(old))
c = c.replace(old, new)
old = """    h += '</div><p class="sheetnote">出发站（第 1 站 '+esc(D.route60[0].title)+'）：'+(S.done[0]?'✓ 已完成':'○ 还没完成')+' · 任意顺序都能逛，没走完的站随时可以回来。</p></section>';"""
new = """    h += '</div><p class="sheetnote">出发站（第 1 站 '+esc(D.route60[0].title)+'）：'+(S.done[0]?'✓ 已完成':'○ 还没完成')+' · 任意顺序都能逛，没走完的站随时可以回来。</p></div></details>';"""
assert c.count(old)==1, ('map2', c.count(old))
c = c.replace(old, new)
old = """    h += '<section class="rsec rproject"><h3><span class="rsecico" aria-hidden="true">🛠️</span>我们的家庭小项目</h3>';
    if(S.project && S.project.idea) h += '<p class="rprojtask"><strong>任务：</strong>'+esc(S.project.idea)+'</p>';
    h += '<p class="rprojline">'+esc(projSentence())+'</p></section>';

    h += '<section class="rsec rcards"><h3><span class="rsecico" aria-hidden="true">🪄</span>和 AI 说话的 4 张基础句型卡</h3><ol class="sheetcards">';
    for(var c=0; c<D.sentenceCards.length; c++){
      var sc = D.sentenceCards[c];
      h += '<li><strong>'+esc(sc.action)+'：</strong>'+esc(sc.template)+'</li>';
    }
    h += '</ol></section>';

    h += '<section class="rsec ragree"><h3><span class="rsecico" aria-hidden="true">🤝</span>家庭 AI 约定</h3><ul class="sheetagree">';
    for(var a=0; a<D.agreement.length; a++){
      h += '<li><span class="boxmark" aria-hidden="true">'+(S.agreement[a]?'✓':'')+'</span><span>'+esc(D.agreement[a])+'</span></li>';
    }
    h += '</ul></section>';

    var earned = earnedBadgeList(S);
    h += '<section id="sheetBadges" class="rsec rbadges"><h3><span class="rsecico" aria-hidden="true">🏅</span>我的发现册</h3>';
    h += '<p class="sheetbadgecount">已收集 '+earned.length+' / '+(D.badges||[]).length+' 枚徽章</p>';
    if(earned.length){
      h += '<p class="sheetbadgelist">';
      earned.forEach(function(b){ h += '<span class="sheetbadge"><span class="sbico" aria-hidden="true">'+esc(b.icon)+'</span><span class="sbname">'+esc(b.name)+'</span></span>'; });
      h += '</p>';
    } else {
      h += '<p class="miss">还没收集到徽章——回去随便逛一站就有。</p>';
    }
    h += '</section>';"""
new = """    var projFilled = ['idea','asked','verified','reason'].some(function(k){ return !!(S.project && String(S.project[k] || '').trim()); });
    h += '<details class="rsec rproject rfold" id="sheetProject"'+(projFilled?' open':'')+'><summary><span class="rsecico" aria-hidden="true">🛠️</span><span class="rsumtitle">我们的家庭小项目</span><span class="rsummeta">'+(projFilled?'点开看我们的小项目':'还没填，随时回第 7 站补')+'</span></summary><div class="rfoldbody">';
    if(S.project && S.project.idea) h += '<p class="rprojtask"><strong>任务：</strong>'+esc(S.project.idea)+'</p>';
    h += '<p class="rprojline">'+esc(projSentence())+'</p></div></details>';

    var usedCards = !!(S.stats && S.stats.copied) || !!(S.magicTried && Object.keys(S.magicTried).length) || !!(S.sentencePractice && String(S.sentencePractice).trim());
    h += '<details class="rsec rcards rfold" id="sheetCards"'+(usedCards?' open':'')+'><summary><span class="rsecico" aria-hidden="true">🪄</span><span class="rsumtitle">和 AI 说话的 4 张基础句型卡</span><span class="rsummeta">'+(usedCards?'点开看 4 张句型卡':'练过句型卡后展开看')+'</span></summary><div class="rfoldbody"><ol class="sheetcards">';
    for(var ci=0; ci<D.sentenceCards.length; ci++){
      var cardItem = D.sentenceCards[ci];
      h += '<li><strong>'+esc(cardItem.action)+'：</strong>'+esc(cardItem.template)+'</li>';
    }
    h += '</ol></div></details>';

    var agreeN = (S.agreement || []).filter(Boolean).length;
    h += '<details class="rsec ragree rfold" id="sheetAgree"'+(agreeN>0?' open':'')+'><summary><span class="rsecico" aria-hidden="true">🤝</span><span class="rsumtitle">家庭 AI 约定</span><span class="rsummeta">已勾 '+agreeN+' / '+D.agreement.length+' 条</span></summary><div class="rfoldbody"><ul class="sheetagree">';
    for(var a=0; a<D.agreement.length; a++){
      h += '<li><span class="boxmark" aria-hidden="true">'+(S.agreement[a]?'✓':'')+'</span><span>'+esc(D.agreement[a])+'</span></li>';
    }
    h += '</ul></div></details>';

    var earned = earnedBadgeList(S);
    h += '<details id="sheetBadges" class="rsec rbadges rfold"'+(earned.length>0?' open':'')+'><summary><span class="rsecico" aria-hidden="true">🏅</span><span class="rsumtitle">我的发现册</span><span class="rsummeta">已收集 '+earned.length+' / '+(D.badges||[]).length+' 枚徽章</span></summary><div class="rfoldbody">';
    h += '<p class="sheetbadgecount">已收集 '+earned.length+' / '+(D.badges||[]).length+' 枚徽章</p>';
    if(earned.length){
      h += '<p class="sheetbadgelist">';
      earned.forEach(function(b){ h += '<span class="sheetbadge"><span class="sbico" aria-hidden="true">'+esc(b.icon)+'</span><span class="sbname">'+esc(b.name)+'</span></span>'; });
      h += '</p>';
    } else {
      h += '<p class="miss">还没收集到徽章——回去随便逛一站就有。</p>';
    }
    h += '</div></details>';"""
assert c.count(old)==1, ('result blocks', c.count(old))
c = c.replace(old, new)
open(p3, "w", encoding="utf-8", newline="").write(c)
print("app-core patched")

# ---- style_v06.css: append review fix styles ----
p4 = base + "style_v06.css"
css = open(p4, encoding="utf-8", newline="").read()
extra = """

/* v0.6 review fixes: one expanded magic card + folded result sections */
.magicpickgrid{display:grid; grid-template-columns:repeat(4,minmax(0,1fr)); gap:8px; margin:8px 0 10px;}
.magicpick{display:flex; flex-direction:column; align-items:center; justify-content:center; gap:3px; border:1px solid rgba(43,33,69,.10); background:rgba(255,255,255,.72); border-radius:14px; padding:7px 5px; min-height:64px; cursor:pointer; font:inherit; color:#2B1E48; text-align:center; min-width:0; transition:transform .15s ease, border-color .15s ease, background .15s ease;}
.magicpick .mpnum{font-size:17px; line-height:1;}
.magicpick strong{font-size:12.5px; line-height:1.2; font-weight:900; overflow-wrap:anywhere;}
.magicpick .mpstate{font-size:10px; font-weight:800; color:#7A6A98; line-height:1.2;}
.magicpick:hover{transform:translateY(-1px); border-color:rgba(124,92,252,.45);}
.magicpick.active{border-color:#7C5CFC; background:linear-gradient(165deg,#fff,#F1EBFF); box-shadow:0 8px 18px -14px rgba(90,60,180,.55);}
.magicpick.on .mpstate{color:#A86B00;}
.magicgrid.single{grid-template-columns:minmax(0,1fr);}
.magicpick:focus-visible{outline:2px solid #7C5CFC; outline-offset:2px;}
.resultv6 details.rfold{padding:0;}
.resultv6 details.rfold > summary{display:flex; align-items:center; gap:8px; flex-wrap:wrap; padding:11px 14px; cursor:pointer; list-style:none; color:#2B1E48; border-radius:20px;}
.resultv6 details.rfold > summary::-webkit-details-marker{display:none;}
.resultv6 details.rfold > summary::after{content:'▾'; margin-left:auto; font-size:12px; color:#7C6C9C;}
.resultv6 details.rfold[open] > summary::after{content:'▴';}
.resultv6 details.rfold > summary .rsumtitle{font-size:16px; font-weight:900;}
.resultv6 details.rfold > summary .rsummeta{font-size:11.5px; font-weight:800; color:#6C5A8F; background:rgba(255,255,255,.72); border-radius:999px; padding:2px 8px;}
.resultv6 details.rfold .rfoldbody{padding:0 14px 13px;}
.resultv6 details.rfold > summary:focus-visible{outline:2px solid #7C5CFC; outline-offset:2px;}
.resultv6 .gradlocked .gradstamps{grid-template-columns:repeat(4,minmax(0,1fr));}
.resultv6 .gradlocked{padding:4px 2px 0;}
@media (max-width:560px){
  .magicpickgrid{grid-template-columns:repeat(2,minmax(0,1fr));}
  .magicpick{flex-direction:row; justify-content:flex-start; gap:6px; padding:8px 9px; min-height:46px; text-align:left;}
  .magicpick .mpstate{margin-left:auto;}
  .resultv6 details.rfold > summary{padding:10px 11px;}
  .resultv6 details.rfold .rfoldbody{padding:0 11px 11px;}
}
@media print{
  .magicpickgrid{display:none !important;}
  .resultv6 details.rfold{border:1px solid rgba(43,33,69,.08) !important; padding:0 !important;}
  .resultv6 details.rfold > summary{display:none !important;}
  .resultv6 details.rfold > .rfoldbody{display:block !important; padding:0 12px 10px !important;}
}
"""
if "v0.6 review fixes" not in css:
    css = css + extra
    open(p4, "w", encoding="utf-8", newline="").write(css)
    print("style_v06 appended")
else:
    print("style_v06 already appended")

# ---- body template doesn't need change ----
print("LEAD FIXES DONE")
