(function(){
  'use strict';
  var L = window.__lab, D = L.D;
  var S = L.S;
  function st(){ return L.S; }
  var esc = L.esc;
  var READ_FALLBACK_TEXT = '没有检测到中文朗读语音：点朗读后如果没有声音，请家人读这一页，或换一台有中文语音的设备。';
  var READ_UNSUPPORTED_TEXT = '这台设备不支持朗读：请家人读这一页。';

  /* ---------------- toast ---------------- */
  function toastOverlap(a, b){
    return !(a.right <= b.left || a.left >= b.right || a.bottom <= b.top || a.top >= b.bottom);
  }
  function visibleVideoRects(){
    var out = [];
    var els = document.querySelectorAll('video, .vfplayer');
    for(var i=0;i<els.length;i++){
      var el = els[i];
      var cs = window.getComputedStyle(el);
      if(cs.display === 'none' || cs.visibility === 'hidden') continue;
      var r = el.getBoundingClientRect();
      if(r.width > 10 && r.height > 10 && r.bottom > 0 && r.top < window.innerHeight) out.push(r);
    }
    return out;
  }
  function placeToast(t){
    t.style.left = '50%';
    t.style.transform = 'translateX(-50%)';
    t.style.bottom = '22px';
    if(window.innerWidth > 640) return;
    var tr = t.getBoundingClientRect();
    var vids = visibleVideoRects();
    var guard = 0, moved = false;
    while(guard < 4){
      var hit = null;
      for(var i=0;i<vids.length;i++) if(toastOverlap(tr, vids[i])) { if(!hit || vids[i].top < hit.top) hit = vids[i]; }
      if(!hit) break;
      t.style.bottom = Math.max(12, Math.round(window.innerHeight - hit.top + 12)) + 'px';
      tr = t.getBoundingClientRect();
      moved = true; guard++;
    }
    if(!moved){
      // even without overlap, keep clear of the bottom video area on narrow screens
      var minTop = null;
      for(var j=0;j<vids.length;j++) if(vids[j].bottom > window.innerHeight - 90 && (minTop === null || vids[j].top < minTop)) minTop = vids[j].top;
      if(minTop !== null) t.style.bottom = Math.max(12, Math.round(window.innerHeight - minTop + 12)) + 'px';
    }
  }
  function toast(msg){
    if(!msg) return;
    var t = document.getElementById('toast');
    if(!t){
      t = document.createElement('div');
      t.id = 'toast';
      t.setAttribute('role','status');
      t.setAttribute('aria-live','polite');
      document.body.appendChild(t);
    }
    t.textContent = msg;
    t.classList.add('show');
    placeToast(t);
    clearTimeout(toast._t);
    toast._t = setTimeout(function(){ var x = document.getElementById('toast'); if(x) x.classList.remove('show'); }, 3600);
    var fn = window.__notifyOnce; if(typeof fn === 'function') fn(msg, t);
  }
  function repositionToast(){
    var t = document.getElementById('toast');
    if(t && t.classList.contains('show')) placeToast(t);
  }

  /* ---------------- copy ---------------- */
  function fallbackCopy(txt){
    try{
      var ta = document.createElement('textarea');
      ta.value = txt; ta.setAttribute('readonly','');
      ta.style.position = 'fixed'; ta.style.top = '-1000px'; ta.style.left = '-1000px';
      document.body.appendChild(ta); ta.select(); ta.setSelectionRange(0, ta.value.length);
      var ok = false;
      try{ ok = document.execCommand('copy'); }catch(e){ ok = false; }
      document.body.removeChild(ta);
      return ok;
    }catch(e){ return false; }
  }
  function copyText(txt){
    if(navigator.clipboard && navigator.clipboard.writeText){
      try{
        var p = navigator.clipboard.writeText(txt);
        if(p && p.catch) p.catch(function(){ fallbackCopy(txt); });
        return true;
      }catch(e){ return fallbackCopy(txt); }
    }
    return fallbackCopy(txt);
  }

  /* ---------------- read aloud ---------------- */
  function speechReady(){
    return !!(window.speechSynthesis && typeof window.SpeechSynthesisUtterance === 'function');
  }
  function readHasChineseVoice(){
    try{
      var vs = window.speechSynthesis.getVoices ? window.speechSynthesis.getVoices() : [];
      for(var i=0;i<vs.length;i++){
        var lg = String(vs[i].lang || '').toLowerCase();
        if(lg.indexOf('zh') === 0) return true;
      }
    }catch(e){}
    return false;
  }
  function showReadFallback(msg){
    var el = document.getElementById('readFallback');
    if(!el) return;
    el.textContent = msg || '';
    el.classList.toggle('hidden', !msg);
  }
  function updateReadFallback(){
    if(!speechReady()){ showReadFallback(READ_UNSUPPORTED_TEXT); return; }
    if(readHasChineseVoice()){ showReadFallback(''); return; }
    showReadFallback(READ_FALLBACK_TEXT);
  }
  function speak(txt, rateOverride){
    txt = String(txt == null ? '' : txt).replace(/\s+/g, ' ').trim();
    if(!txt){ toast('这一页还没有可朗读的内容'); return false; }
    if(!speechReady()){ showReadFallback(READ_UNSUPPORTED_TEXT); toast('这台设备不能朗读，请家人读出来'); return false; }
    try{
      window.speechSynthesis.cancel();
      var u = new window.SpeechSynthesisUtterance(txt);
      u.lang = 'zh-CN';
      u.rate = rateOverride ? rateOverride : (L.S.mode === 'elder' ? 0.8 : 0.95);
      window.speechSynthesis.speak(u);
      if(!readHasChineseVoice()) showReadFallback(READ_FALLBACK_TEXT);
      return true;
    }catch(e){
      showReadFallback(READ_FALLBACK_TEXT);
      toast('这台设备不能朗读，请家人读出来');
      return false;
    }
  }

  function clean(s){
    return String(s == null ? '' : s).replace(/\s+/g, ' ').trim();
  }
  L.speak = speak;
  L.toast = toast;
  L.speechReady = speechReady;
  L.readHasChineseVoice = readHasChineseVoice;
  L.showReadFallback = showReadFallback;
  function collectTexts(sel){
    var out = [];
    var els = document.querySelectorAll(sel);
    for(var i=0;i<els.length;i++){ var t = clean(els[i].textContent); if(t) out.push(t); }
    return out;
  }
  function stageStep(n){
    var r = D.route60[n] || {};
    var s = L.S;
    var bits = [];
    bits.push('第 ' + (n+1) + ' 站，' + r.title + '。');
    if(r.era) bits.push(r.era + '。');
    if(r.sub) bits.push(r.sub + '。');
    if(r.can) bits.push('能做到：' + r.can + '。');
    if(r.cant) bits.push('还做不到：' + r.cant + '。');
    var v = L.videoData ? L.videoData(({0:'rules',1:'learn',2:'deep',3:'llm',4:'genai',5:'multimodal',6:'agent',7:'future'})[n]) : null;
    if(v && !(s.videoSkipped && s.videoSkipped[v.id])) bits.push('本页有动画《' + v.title + '》，' + Math.round(v.duration) + ' 秒，想看点播放，不想看可以跳过。');
    switch(n){
      case 0:
        bits.push((s.familyProblem || '').trim() ? '开场问题写的是：' + s.familyProblem + '。' : '还没写下开场问题。');
        bits.push(s.timelineSolved ? '时间线卡已经排对六张。' : '时间线卡还没排完；点卡片，从最早的一张开始排。');
        break;
      case 1: {
        var presets = D.classifier.presets || [];
        var pr = null; for(var i=0;i<presets.length;i++) if(presets[i].id === s.classifierPreset) pr = presets[i];
        bits.push(pr ? ('实验是把例子喂给它，当前选的是「' + pr.name + '」，' + pr.hint + '。') : '当前用的是自己挑的喂法。');
        bits.push('喂给它的例子有 ' + ((s.classifierFeed || []).length) + ' 张。');
        break;
      }
      case 2: {
        var dr = L.deepRounds ? L.deepRounds() : [];
        var got = L.deepAnsweredCount ? L.deepAnsweredCount(s) : 0;
        bits.push('层层看特征，共 ' + dr.length + ' 轮，答了 ' + got + ' 轮。每轮看三层：边线、部件、整体。');
        break;
      }
      case 3: {
        var guessed = Object.keys(s.nextWord || {}).some(function(k){ return s.nextWord[k] && s.nextWord[k].choice; });
        var opened = Object.keys(s.hallucination || {}).some(function(k){ return s.hallucination[k] && s.hallucination[k].opened; });
        bits.push('大语言模型有两个小实验：猜下一个词，和它会一本正经地编。当前看的是「' + (s.llmTab === 'hall' ? '它也会一本正经地编' : '猜下一个词') + '」。');
        bits.push((guessed || opened) ? '已经动过手了。' : '还没试：先猜一个词，或者翻一张事实卡。');
        break;
      }
      case 4: {
        var lit = 0, items = (D.magicLab && D.magicLab.items) || [];
        for(var m=0;m<items.length;m++) if(s.magicTried && s.magicTried[items[m].n]) lit++;
        bits.push('魔法口令大挑战：已点亮 ' + lit + ' / ' + items.length + ' 句。');
        if((s.sentencePractice || '').trim()) bits.push('你写下的句子是：' + s.sentencePractice + '。');
        break;
      }
      case 5: {
        var mr = L.multiRounds ? L.multiRounds() : [];
        var mg = L.multiAnsweredCount ? L.multiAnsweredCount(s) : 0;
        bits.push('看图、听声、读字合起来判断，共 ' + mr.length + ' 轮，答了 ' + mg + ' 轮。');
        break;
      }
      case 6: {
        var t = s.task || {}, p = s.project || {};
        bits.push('家庭任务卡可以分四步走：选题、问 AI、核实、决定。');
        if(t.viewed) bits.push('已经看过一张预置演示回答。');
        if(p.idea) bits.push('家庭小项目写的是：' + p.idea + '。');
        bits.push('没有网也能写；还没填完也可以先往前走。');
        break;
      }
      case 7: {
        var ansN = L.theaterAnsweredCount ? L.theaterAnsweredCount(s) : 0;
        var okN = L.theaterCorrectCount ? L.theaterCorrectCount(s) : 0;
        bits.push('判断小剧场已答 ' + ansN + ' / 5 集，答对 ' + okN + ' 集；答完 3 集就自动盖未来约定章。');
        var ag = (s.agreement || []).filter(Boolean).length;
        bits.push('5 条家庭 AI 约定已勾 ' + ag + ' 条。');
        if((s.familyProblem || '').trim()) bits.push('回看开场问题：' + s.familyProblem + '。');
        break;
      }
    }
    if(r.line) bits.push('带领者一句话：' + r.line);
    return bits.join('');
  }
  function pageReadText(){
    var s = L.S, view = L.view;
    if(view === 'camp') return (L.campScreenText ? L.campScreenText() : '') || '14 天 AI 成长营。';
    if(view === 'home'){
      var dc = L.doneCount(), sc = L.stampCount();
      var out = ['小AI学问家，团团和蓝蓝的 AI 成长故事。'];
      out.push('用八个 AI 阶段，一家人边玩边弄懂：从规则时代到未来与边界，任意顺序，不用赶时间。');
      out.push('现在已完成 ' + dc + ' / 8 个阶段，已集 ' + sc + ' / 8 枚印章。');
      out.push('在下面的八阶段地图里选一个阶段开始；每个阶段都有预置演示动画和一个小互动。');
      return out.join('');
    }
    if(view === 'step') return stageStep(L.curStep);
    if(view === 'result'){
      var out2 = ['这是小AI学问家的成果卡和毕业卡。'];
      var fp = (s.familyProblem || '').trim();
      out2.push(fp ? ('我们开场写下的家庭问题：' + fp + '。') : '还没写家庭问题，可以随时回第 1 站补一句。');
      out2.push('已完成 ' + L.doneCount() + ' / 8 个阶段，已集 ' + L.stampCount() + ' / 8 枚印章。');
      out2.push('四句话：' + collectTexts('#printSheet .gains li').join(' '));
      out2.push('家庭小项目：' + L.projSentence());
      out2.push('家庭 AI 约定勾了 ' + ((s.agreement || []).filter(Boolean).length) + ' / 5 条。');
      out2.push('发现册已收集 ' + L.earnedBadges().length + ' / ' + (D.badges || []).length + ' 枚徽章。');
      out2.push(L.stampCount() >= 8 ? '八枚印章集满，毕业卡已经解锁，可以打印贴在家里。' : '还差 ' + (8 - L.stampCount()) + ' 枚印章解锁毕业卡。');
      return out2.join('');
    }
    if(view === 'print'){
      return '这是可打印的 A4 卡包，共四页：第一页时间线卡，剪开打乱排序；第二页八张句型卡，四张基础加四张进阶；第三页核实三问和家庭约定；第四页带领者一页脚本，附时间线答案。点打印或保存为 PDF 就行。';
    }
    return '';
  }

  function updatePreview(){
    var el = document.getElementById('projPreview');
    if(el) el.textContent = L.projSentence();
  }
  function renderKeepScroll(){
    var y = 0;
    try{ y = window.scrollY || window.pageYOffset || 0; }catch(e){}
    L.render();
    try{ window.scrollTo(0, y); }catch(e){}
    repositionToast();
  }
  function afterFieldEdit(){
    L.save();
    L.syncProgress();
    L.updateStepStampUI();
    var ns = L.takeNewStamps();
    if(ns.length) toast('🎖 集章成功：' + ns.join('、'));
  }
  function stageIndexForVideo(id){
    var map = {rules:0, learn:1, deep:2, llm:3, genai:4, multimodal:5, agent:6, future:7};
    return Object.prototype.hasOwnProperty.call(map, id) ? map[id] : -1;
  }

  /* ---------------- video loading ---------------- */
  function setVideoLoading(videoEl, show){
    if(!videoEl) return;
    var sec = videoEl.closest ? videoEl.closest('.videofeature') : null;
    if(!sec) return;
    var el = sec.querySelector('.vfloading');
    if(el) el.classList.toggle('hidden', !show);
  }
  function clearLoading(videoEl){ setVideoLoading(videoEl, false); }
  document.addEventListener('loadstart', function(e){ if(e.target && e.target.tagName === 'VIDEO' && e.target.classList && e.target.classList.contains('vfvideo')) setVideoLoading(e.target, true); }, true);
  document.addEventListener('waiting', function(e){ if(e.target && e.target.tagName === 'VIDEO' && e.target.classList && e.target.classList.contains('vfvideo')) setVideoLoading(e.target, true); }, true);
  ['loadeddata','canplay','playing','error','emptied','pause'].forEach(function(ev){
    document.addEventListener(ev, function(e){
      if(e.target && e.target.tagName === 'VIDEO' && e.target.classList && e.target.classList.contains('vfvideo')) clearLoading(e.target);
    }, true);
  });

  /* ---------------- copy card -------------------------------- */
  function findCard(n){
    n = String(n);
    var list = (D.sentenceCards || []).concat(D.advancedSentenceCards || []);
    for(var i=0;i<list.length;i++) if(String(list[i].n) === n) return list[i];
    return null;
  }
  function copyCard(n, isExample){
    var card = findCard(n);
    if(!card){ toast('没找到这张句型卡'); return ''; }
    var txt = isExample ? card.example : card.template;
    copyText(txt);
    S.stats.copied = (S.stats.copied || 0) + 1;
    L.save();
    L.syncProgress();
    L.updateStepStampUI();
    renderKeepScroll();
    return isExample ? '已复制例句：' + txt : '已复制句型：' + txt;
  }

  /* ---------------- click ---------------- */
  document.addEventListener('click', function(e){
    var el = e.target && e.target.closest ? e.target.closest('[data-act]') : null;
    if(!el) return;
    if(el.disabled) return;
    var act = el.getAttribute('data-act');
    var actionTip = '', alreadyMsg = false;
    try{
      switch(act){
        case 'mode': {
          var m = el.getAttribute('data-mode');
          if(['family','child','adult','elder'].indexOf(m) >= 0){ S.mode = m; L.save(); renderKeepScroll(); }
          break;
        }
        case 'start': {
          S.started = true; L.view = 'step'; L.curStep = 0; L.save(); L.render();
          break;
        }
        case 'continue': {
          S.started = true; L.view = 'step'; L.curStep = L.continueStep(); L.save(); L.render();
          break;
        }
        case 'spark-next': {
          var si = parseInt(el.getAttribute('data-i'), 10) || 0;
          S.sparkPick = { day: L.localDayKey(), i: si + 1 };
          S.sparkIdx = null;
          L.save(); renderKeepScroll();
          break;
        }
        case 'spark-use': {
          var sp = el.getAttribute('data-spark') || '';
          S.project = S.project || { idea:'', asked:'', verified:'', reason:'' };
          S.project.idea = sp;
          S.stats.sparkUsed = (S.stats.sparkUsed || 0) + 1;
          S.started = true;
          L.view = 'step'; L.curStep = 6;
          L.save(); L.render();
          actionTip = '灵感签已放进家庭小任务：' + sp;
          break;
        }
        case 'quiz-answer': {
          var qid = el.getAttribute('data-q');
          var qi = parseInt(el.getAttribute('data-i'), 10) || 0;
          if(qid){ S.quizAnswers[qid] = qi; L.save(); renderKeepScroll(); }
          break;
        }
        case 'quiz-next': {
          var qn = parseInt(el.getAttribute('data-i'), 10) || 0;
          S.quizPick = { day: L.localDayKey(), i: qn + 1 };
          S.quizIdx = null;
          L.save(); renderKeepScroll();
          break;
        }
        case 'deep-round': {
          L.temp.deepIdx = parseInt(el.getAttribute('data-i'), 10) || 0;
          R(); renderKeepScroll(); break;
        }
        case 'deep-answer': {
          var dr = L.deepRounds ? L.deepRounds() : [];
          var di = L.temp.deepIdx || 0; if(di < 0 || di >= dr.length) di = 0;
          if(dr[di]){
            S.deepAnswers[dr[di].id] = parseInt(el.getAttribute('data-i'), 10) || 0;
            L.save(); R(); renderKeepScroll();
          }
          break;
        }
        case 'multi-round': {
          L.temp.multiIdx = parseInt(el.getAttribute('data-i'), 10) || 0;
          R(); renderKeepScroll(); break;
        }
        case 'multi-answer': {
          var mr = L.multiRounds ? L.multiRounds() : [];
          var mi = L.temp.multiIdx || 0; if(mi < 0 || mi >= mr.length) mi = 0;
          if(mr[mi]){
            S.multiAnswers[mr[mi].id] = parseInt(el.getAttribute('data-i'), 10) || 0;
            L.save(); R(); renderKeepScroll();
          }
          break;
        }
        case 'llm-tab': {
          var tab = el.getAttribute('data-tab') === 'hall' ? 'hall' : 'guess';
          S.llmTab = tab; L.save(); R(); renderKeepScroll();
          break;
        }
        case 'tl-pick': {
          var pi = parseInt(el.getAttribute('data-i'), 10);
          if(pi === L.temp.tlSeq.length){
            L.temp.tlSeq.push(pi);
            L.temp.tlWrong = 0;
            if(L.temp.tlSeq.length >= D.timelineCards.length){
              S.timelineSolved = true;
            }
          } else {
            L.temp.tlWrong = 1;
            actionTip = '这张还不是剩下卡片里最早的，再看看年份。';
          }
          L.save(); renderKeepScroll();
          break;
        }
        case 'tl-reset': {
          L.temp.tlSeq = []; L.temp.tlWrong = 0; S.timelineSolved = false;
          L.save(); renderKeepScroll();
          break;
        }
        case 'cls-preset': {
          var pid = el.getAttribute('data-id');
          for(var ci=0; ci<D.classifier.presets.length; ci++){
            if(D.classifier.presets[ci].id === pid){
              S.classifierPreset = pid;
              S.classifierFeed = D.classifier.presets[ci].feed.slice();
              if(S.stats.classifierTried.indexOf(pid) < 0) S.stats.classifierTried.push(pid);
              break;
            }
          }
          L.save(); R(); renderKeepScroll();
          break;
        }
        case 'nw-aud': {
          var aud = el.getAttribute('data-aud');
          if(D.nextWord.items[aud]){
            L.temp.nw = { aud: aud, itemIdx: 0, sub: 0 };
            R(); renderKeepScroll();
          }
          break;
        }
        case 'nw-item': {
          var ni = parseInt(el.getAttribute('data-i'), 10) || 0;
          if(!L.temp.nw) L.temp.nw = { aud: S.mode === 'elder' ? 'elder' : (S.mode === 'adult' ? 'adult' : 'child'), itemIdx: 0, sub: 0 };
          var arr = D.nextWord.items[L.temp.nw.aud] || D.nextWord.items.child;
          if(ni >= 0 && ni < arr.length){ L.temp.nw.itemIdx = ni; L.temp.nw.sub = 0; R(); renderKeepScroll(); }
          break;
        }
        case 'nw-sub': {
          var nsb = parseInt(el.getAttribute('data-sub'), 10) || 0;
          if(!L.temp.nw) L.temp.nw = { aud: 'child', itemIdx: 0, sub: 0 };
          L.temp.nw.sub = nsb;
          R(); renderKeepScroll();
          break;
        }
        case 'nw-choice': {
          if(!L.temp.nw) L.temp.nw = { aud: S.mode === 'elder' ? 'elder' : (S.mode === 'adult' ? 'adult' : 'child'), itemIdx: 0, sub: 0 };
          var items = D.nextWord.items[L.temp.nw.aud] || D.nextWord.items.child;
          var it = items[L.temp.nw.itemIdx] || items[0];
          if(it){
            if(!S.nextWord[it.id]) S.nextWord[it.id] = { choice:'', tval:50 };
            S.nextWord[it.id].choice = el.getAttribute('data-w') || '';
            L.save(); R(); renderKeepScroll();
          }
          break;
        }
        case 'hall-tab': {
          L.temp.hallTab = parseInt(el.getAttribute('data-i'), 10) || 0;
          renderKeepScroll(); break;
        }
        case 'hall-open': {
          var hid = el.getAttribute('data-id');
          if(hid){ S.hallucination[hid] = { opened: true }; L.save(); R(); renderKeepScroll(); }
          break;
        }
        case 'magic-pick': {
          var mn = String(el.getAttribute('data-n') || '');
          var mitems = (D.magicLab && D.magicLab.items) || [];
          for(var mm=0; mm<mitems.length; mm++) if(String(mitems[mm].n) === mn){ L.temp.magicIdx = mm; break; }
          renderKeepScroll();
          break;
        }
        case 'magic-say': {
          var mn = el.getAttribute('data-n');
          if(mn){ S.magicTried[mn] = true; L.save(); R(); renderKeepScroll(); }
          break;
        }
        case 'task-tab': {
          var tid = el.getAttribute('data-id');
          S.task = { cardId: tid || '', viewed:false, checks:[false,false,false], decision:'' };
          L.save(); R(); renderKeepScroll();
          break;
        }
        case 'task-ask': {
          S.task.viewed = !S.task.viewed;
          L.save(); R(); renderKeepScroll();
          break;
        }
        case 'task-check': {
          var ti = parseInt(el.getAttribute('data-i'), 10);
          if(ti >= 0 && ti < 3){ S.task.checks[ti] = true; L.save(); R(); renderKeepScroll(); }
          break;
        }
        case 'task-decide': {
          var dec = el.getAttribute('data-dec');
          if(['use','verify','reject'].indexOf(dec) >= 0){
            S.task.decision = (S.task.decision === dec) ? '' : dec;
            L.save(); R(); renderKeepScroll();
          }
          break;
        }
        case 'theater-tab': {
          L.temp.theaterIdx = parseInt(el.getAttribute('data-i'), 10) || 0;
          renderKeepScroll(); break;
        }
        case 'theater-answer': {
          var eps = L.theaterEpisodes ? L.theaterEpisodes() : [];
          var ti2 = L.temp.theaterIdx || 0; if(ti2 < 0 || ti2 >= eps.length) ti2 = 0;
          if(eps[ti2]){
            S.theater[eps[ti2].id] = parseInt(el.getAttribute('data-i'), 10) || 0;
            L.save(); R(); renderKeepScroll();
          }
          break;
        }
        case 'theater-next': {
          var epsNext = L.theaterEpisodes ? L.theaterEpisodes() : [];
          var nt = parseInt(el.getAttribute('data-i'), 10);
          if(isNaN(nt) || nt < 0 || nt >= epsNext.length) break;
          L.temp.theaterIdx = nt;
          L.render();
          var tpanel = document.querySelector('.theaterpanel');
          if(tpanel){
            var ty = tpanel.getBoundingClientRect().top + (window.pageYOffset || document.documentElement.scrollTop || 0) - 92;
            try{ window.scrollTo(0, Math.max(0, ty)); }catch(_e){}
            var tab = tpanel.querySelector('.theatertab.active');
            if(tab && tab.focus){ try{ tab.focus({ preventScroll: true }); }catch(_e2){} }
          }
          break;
        }
        case 'chip': {
          var target = el.getAttribute('data-target');
          var text = el.getAttribute('data-text') || '';
          if(!target) break;
          if(target === 'familyProblem'){
            S.familyProblem = text;
            var f = document.getElementById('famProb'); if(f) f.value = text;
          } else if(['idea','asked','verified','reason'].indexOf(target) >= 0){
            S.project = S.project || { idea:'', asked:'', verified:'', reason:'' };
            S.project[target] = text;
            var inp = document.querySelector('[data-input="proj-' + target + '"]'); if(inp) inp.value = text;
            updatePreview();
          } else {
            var inp2 = document.querySelector('[data-input="' + target + '"]');
            if(inp2){ inp2.value = text; S[target] = text; }
          }
          L.save(); L.syncProgress(); L.updateStepStampUI();
          var nsChip = L.takeNewStamps();
          if(nsChip.length) actionTip = '已填入。🎖 集章成功：' + nsChip.join('、');
          break;
        }
        case 'fam-random': {
          var pool = (D.familyProject && D.familyProject.problemPool) || [];
          if(!pool.length){
            var chips = document.querySelectorAll('.chip[data-target="familyProblem"]');
            for(var k=0;k<chips.length;k++) pool.push(chips[k].getAttribute('data-text'));
          }
          var cur = (S.familyProblem || '').trim();
          var opts = pool.filter(function(x){ return x && x !== cur; });
          if(!opts.length) opts = pool.slice();
          if(opts.length){
            var pick = opts[Math.floor(Math.random() * opts.length)];
            S.familyProblem = pick;
            var fpInp = document.getElementById('famProb'); if(fpInp) fpInp.value = pick;
            L.save(); L.syncProgress(); L.updateStepStampUI();
            var nsr = L.takeNewStamps();
            actionTip = '🎲 给你一个：「' + pick + '」' + (nsr.length ? '　🎖 集章成功：' + nsr.join('、') : '');
          }
          break;
        }
        case 'agree-all': {
          S.agreement = S.agreement.map(function(){ return true; });
          L.save(); R(); renderKeepScroll();
          break;
        }
        case 'copy': {
          actionTip = copyCard(el.getAttribute('data-n'), false);
          break;
        }
        case 'copy-ex': {
          actionTip = copyCard(el.getAttribute('data-n'), true);
          break;
        }
        case 'speak': {
          alreadyMsg = true;
          speak(el.getAttribute('data-text') || '');
          break;
        }
        case 'speak-page': {
          if(speak(pageReadText())){
            alreadyMsg = true;
            toast('正在朗读这一页要点…');
          } else alreadyMsg = true;
          break;
        }
        case 'toggle-fab': {
          S.fabMin = !S.fabMin; L.save(); L.updateReadDock();
          break;
        }
        case 'open-print': {
          L.view = 'print'; L.render(); break;
        }
        case 'play-video': {
          var vid = el.getAttribute('data-vid');
          var section = el.closest('.videofeature');
          var video = section ? section.querySelector('video') : document.getElementById('video-' + vid);
          var vd = vid ? L.videoData(vid) : null;
          if(video && vd){
            if(!video.getAttribute('src')){
              video.setAttribute('src', vd.mp4);
              try{ video.load(); }catch(_e){}
            }
            setVideoLoading(video, true);
            var pp = video.play();
            var okPlay = function(){
              setVideoLoading(video, false);
              if(el && el.classList) el.classList.add('hidden');
            };
            var failPlay = function(){
              setVideoLoading(video, false);
              if(el && el.classList) el.classList.remove('hidden');
              toast('点一下画面里的播放键也可以');
            };
            if(pp && pp.then) pp.then(okPlay).catch(failPlay); else okPlay();
          }
          break;
        }
        case 'skip-video': {
          var vid2 = el.getAttribute('data-vid');
          if(vid2){ S.videoSkipped[vid2] = true; L.save(); R(); renderKeepScroll(); toast('已跳过动画，直接开始。'); alreadyMsg = true; }
          break;
        }
        case 'show-video': {
          var vid3 = el.getAttribute('data-vid');
          if(vid3 && S.videoSkipped){ delete S.videoSkipped[vid3]; L.save(); R(); renderKeepScroll(); }
          break;
        }
        case 'go-home': { L.view = 'home'; L.render(); break; }
        case 'jump-step': {
          var js = parseInt(el.getAttribute('data-i'), 10) || 0;
          if(js < 0 || js > 7) js = 0;
          L.view = 'step'; L.curStep = js; L.render();
          break;
        }
        case 'goto-step': {
          var gs = parseInt(el.getAttribute('data-i'), 10);
          if(isNaN(gs)) gs = 7;
          if(gs < 0 || gs > 7) gs = 0;
          L.view = 'step'; L.curStep = gs; L.render();
          break;
        }
        case 'goto-result': { L.view = 'result'; L.render(); break; }
        case 'toggle-leader': { S.leader = !S.leader; L.save(); R(); renderKeepScroll(); break; }
        case 'step-prev': {
          if(L.curStep > 0){ L.curStep--; L.render(); }
          break;
        }
        case 'step-next': {
          var from = L.curStep;
          actionTip = L.friendlyTip(from);
          if(L.stepHasEvidence(from, S)){ S.done[from] = true; L.save(); }
          if(from >= 7){ L.view = 'result'; }
          else { L.curStep = from + 1; L.view = 'step'; }
          L.render();
          break;
        }
        case 'print': {
          alreadyMsg = true;
          try{ window.print(); }catch(_e){ toast('请按 Ctrl+P 打印或保存为 PDF'); }
          break;
        }
        case 'reset': {
          alreadyMsg = true;
          if(window.confirm('清空这台设备上的探索进度，重新开始？')){
            L.reset();
            L.temp.tlSeq = []; L.temp.tlWrong = 0; L.temp.nw = null; L.temp.deepIdx = 0; L.temp.multiIdx = 0; L.temp.theaterIdx = 0; L.temp.hallTab = 0;
            L.curStep = 0; L.view = 'home'; L.render();
            toast('已清空，重新开始。');
          }
          break;
        }
        default: break;
      }
    }catch(err){
      try{ console.error(err); }catch(_e){}
      toast('这一步出了点小问题：' + (err && err.message ? err.message : err));
    }
    var nb = L.takeNewBadges();
    var ns = L.takeNewStamps();
    if(!alreadyMsg){
      if(ns.length){
        var m1 = '';
        if(actionTip) m1 += actionTip + '　';
        m1 += '🎖 集章成功：' + ns.join('、');
        if(nb.length) m1 += '　🎉 解锁发现徽章：' + nb.map(function(b){ return b.name; }).join('、');
        toast(m1);
      } else if(nb.length){
        toast((actionTip ? actionTip + '　' : '') + '🎉 解锁发现徽章：' + nb.map(function(b){ return b.name; }).join('、'));
      } else if(actionTip){
        toast(actionTip);
      }
    }
  });

  function R(){
    // no-op hook to make render calls intentional (kept for clarity)
  }

  /* ---------------- change ---------------- */
  document.addEventListener('change', function(e){
    var el = e.target;
    if(!el || !el.getAttribute) return;
    var ch = el.getAttribute('data-change');
    if(!ch) return;
    if(ch === 'cls-toggle'){
      var id = el.value;
      S.classifierFeed = S.classifierFeed || [];
      var idx = S.classifierFeed.indexOf(id);
      if(el.checked){ if(idx < 0) S.classifierFeed.push(id); }
      else {
        if(idx >= 0) S.classifierFeed.splice(idx, 1);
        if(S.classifierFeed.length === 0){
          el.checked = true;
          S.classifierFeed.push(id);
          toast('至少要留一个例子给它看。');
          return;
        }
      }
      S.classifierPreset = 'custom';
      if(S.stats.classifierTried.indexOf('custom') < 0) S.stats.classifierTried.push('custom');
      L.save(); L.syncProgress(); L.updateStepStampUI();
      renderKeepScroll();
      var nb = L.takeNewBadges(), ns = L.takeNewStamps();
      if(ns.length) toast('🎖 集章成功：' + ns.join('、') + (nb.length ? '　🎉 解锁发现徽章：' + nb.map(function(b){ return b.name; }).join('、') : ''));
      else if(nb.length) toast('🎉 解锁发现徽章：' + nb.map(function(b){ return b.name; }).join('、'));
    } else if(ch === 'hall-verify'){
      var hi = parseInt(el.getAttribute('data-i'), 10);
      if(hi >= 0 && hi < 3){
        S.verifyChecked[hi] = !!el.checked;
        L.save(); L.syncProgress(); L.updateStepStampUI();
        var nb2 = L.takeNewBadges(), ns2 = L.takeNewStamps();
        var msg2 = ns2.length ? '🎖 集章成功：' + ns2.join('、') : '';
        if(nb2.length) msg2 += (msg2 ? '　' : '') + '🎉 解锁发现徽章：' + nb2.map(function(b){ return b.name; }).join('、');
        if(msg2) toast(msg2);
      }
    } else if(ch === 'agreement'){
      var gi = parseInt(el.getAttribute('data-i'), 10);
      if(gi >= 0 && gi < 5){
        S.agreement[gi] = !!el.checked;
        var lab = el.closest ? el.closest('.agreeitem') : null;
        if(lab) lab.classList.toggle('on', !!el.checked);
        L.save(); L.syncProgress(); L.updateStepStampUI();
        var nb3 = L.takeNewBadges(), ns3 = L.takeNewStamps();
        var msg3 = ns3.length ? '🎖 集章成功：' + ns3.join('、') : '';
        if(nb3.length) msg3 += (msg3 ? '　' : '') + '🎉 解锁发现徽章：' + nb3.map(function(b){ return b.name; }).join('、');
        if(msg3) toast(msg3);
      }
    }
  });

  /* ---------------- input ---------------- */
  document.addEventListener('input', function(e){
    var el = e.target;
    if(!el || !el.getAttribute) return;
    var name = el.getAttribute('data-input');
    if(!name) return;
    if(name === 'nw-temp'){
      var id = el.getAttribute('data-id');
      var tv = parseInt(el.value, 10);
      if(isNaN(tv)) tv = 50;
      S.nextWord[id] = S.nextWord[id] || { choice:'', tval:50 };
      S.nextWord[id].tval = tv;
      L.save();
      var helpers = L.helpers || {};
      var item = helpers.findNWItem ? helpers.findNWItem(id) : null;
      var stateEl = document.getElementById('tempState');
      if(stateEl && helpers.tempStateText) stateEl.textContent = helpers.tempStateText(tv);
      var barsEl = document.getElementById('tempBars');
      if(barsEl && item && helpers.tempCandidates && helpers.candBars){
        barsEl.innerHTML = helpers.candBars(helpers.tempCandidates(item.candidates, tv), null);
      }
    } else if(name === 'familyProblem'){
      S.familyProblem = el.value;
      afterFieldEdit();
    } else if(name === 'sentencePractice'){
      S.sentencePractice = el.value;
      afterFieldEdit();
    } else if(name === 'proj-idea' || name === 'proj-asked' || name === 'proj-verified' || name === 'proj-reason'){
      var key = name.slice(5);
      S.project = S.project || { idea:'', asked:'', verified:'', reason:'' };
      S.project[key] = el.value;
      updatePreview();
      afterFieldEdit();
    }
  });

  /* ---------------- pocket details persistence ---------------- */
  document.addEventListener('toggle', function(e){
    if(e.target && e.target.id === 'pocket'){
      S.pocketOpen = !!e.target.open;
      L.save();
    }
  }, true);

  document.addEventListener('keydown', function(e){
    if(e.key === 'Escape'){
      var t = document.getElementById('toast'); if(t) t.classList.remove('show');
    }
  });

  try{
    if(window.speechSynthesis && window.speechSynthesis.addEventListener){
      window.speechSynthesis.addEventListener('voiceschanged', updateReadFallback);
    }
  }catch(e){}

  window.addEventListener('scroll', repositionToast, { passive: true });
  window.addEventListener('resize', repositionToast);

  /* ---------------- bootstrap ---------------- */
  try{
    L.render();
    updateReadFallback();
    L.takeNewBadges();
    L.takeNewStamps();
  }catch(err){
    try{ console.error(err); }catch(_e){}
    var fallback = document.getElementById('view-home');
    if(fallback) fallback.innerHTML = '<div class="panel"><h2>页面启动遇到问题</h2><p>请刷新一次；如果仍然不行，换一台浏览器打开本文件。</p></div>';
  }
})();
