(function(){
  'use strict';
  var D = window.LAB_DATA;
  var KEY = 'ai_family_lab_v1';

  function fresh(){
    return {
      mode: 'family',
      leader: false,
      sparkIdx: null,
      quizIdx: null,
      sparkPick: null,
      quizPick: null,
      started: false,
      done: [false,false,false,false,false,false,false,false],
      stamps: [false,false,false,false,false,false,false,false],
      familyProblem: '',
      classifierFeed: D.classifier.presets[0].feed.slice(),
      classifierPreset: D.classifier.presets[0].id,
      nextWord: {},
      hallucination: {},
      verifyChecked: [false,false,false],
      sentencePractice: '',
      magicTried: {},
      project: { idea:'', asked:'', verified:'', reason:'' },
      task: { cardId:'', viewed:false, checks:[false,false,false], decision:'' },
      agreement: [false,false,false,false,false],
      theater: {},
      timelineSolved: false,
      quizAnswers: {},
      stats: { classifierTried: [], copied: 0, sparkUsed: 0 },
      seenBadges: [],
      videoSkipped: {},
      fabMin: false
    };
  }

  function load(){
    var s = fresh();
    try{
      var raw = localStorage.getItem(KEY);
      if(!raw) return s;
      var o = JSON.parse(raw);
      if(!o || typeof o !== 'object') return s;
      for(var k in s){
        if(Object.prototype.hasOwnProperty.call(s,k) && Object.prototype.hasOwnProperty.call(o,k)) s[k] = o[k];
      }
      if(!Array.isArray(s.done) || s.done.length!==8) s.done = fresh().done;
      if(!Array.isArray(s.agreement) || s.agreement.length!==5) s.agreement = fresh().agreement;
      if(!Array.isArray(s.classifierFeed) || !s.classifierFeed.length) { s.classifierFeed = fresh().classifierFeed; s.classifierPreset = fresh().classifierPreset; }
      if(!s.project || typeof s.project!=='object') s.project = fresh().project;
      var p0 = fresh().project;
      for(var pk in p0) if(s.project[pk] == null) s.project[pk] = '';
      if(!s.task || typeof s.task!=='object' || Array.isArray(s.task)) s.task = fresh().task;
      if(typeof s.task.cardId !== 'string') s.task.cardId = '';
      if(typeof s.task.viewed !== 'boolean') s.task.viewed = false;
      if(!Array.isArray(s.task.checks) || s.task.checks.length!==3) s.task.checks = [false,false,false];
      if(['','use','verify','reject'].indexOf(s.task.decision) < 0) s.task.decision = '';
      if(!s.magicTried || typeof s.magicTried!=='object' || Array.isArray(s.magicTried)) s.magicTried = {};
      if(!s.theater || typeof s.theater!=='object' || Array.isArray(s.theater)) s.theater = {};
      if(!s.videoSkipped || typeof s.videoSkipped!=='object' || Array.isArray(s.videoSkipped)) s.videoSkipped = {};
      if(typeof s.fabMin !== 'boolean') s.fabMin = false;
      if(!(s.sparkIdx===null || typeof s.sparkIdx==='number')) s.sparkIdx = null;
      if(!(s.quizIdx===null || typeof s.quizIdx==='number')) s.quizIdx = null;
      var validPick = function(p){ return !!(p && typeof p==='object' && typeof p.day==='string' && typeof p.i==='number' && isFinite(p.i)); };
      if(!validPick(s.sparkPick)) s.sparkPick = null;
      if(!validPick(s.quizPick)) s.quizPick = null;
      var dayKey0 = localDayKey();
      var oldSparkRaw = (typeof o.sparkIdx==='number' && isFinite(o.sparkIdx) && o.sparkIdx >= 0) ? Math.floor(o.sparkIdx) : null;
      var oldQuizRaw = (typeof o.quizIdx==='number' && isFinite(o.quizIdx) && o.quizIdx >= 0) ? Math.floor(o.quizIdx) : null;
      if(!validPick(o.sparkPick) && oldSparkRaw !== null && sparkItems().length) s.sparkPick = { day: dayKey0, i: oldSparkRaw % sparkItems().length };
      if(!validPick(o.quizPick) && oldQuizRaw !== null && quizItems().length) s.quizPick = { day: dayKey0, i: oldQuizRaw % quizItems().length };
      s.sparkIdx = null;
      s.quizIdx = null;
      if(!s.nextWord || typeof s.nextWord!=='object') s.nextWord = {};
      if(!s.hallucination || typeof s.hallucination!=='object') s.hallucination = {};
      if(!Array.isArray(s.verifyChecked) || s.verifyChecked.length!==3) s.verifyChecked = [false,false,false];
      if(typeof s.familyProblem !== 'string') s.familyProblem = '';
      if(typeof s.sentencePractice !== 'string') s.sentencePractice = '';
      if(typeof s.timelineSolved !== 'boolean') s.timelineSolved = false;
      if(!s.quizAnswers || typeof s.quizAnswers!=='object' || Array.isArray(s.quizAnswers)) s.quizAnswers = {};
      if(!s.stats || typeof s.stats!=='object' || Array.isArray(s.stats)) s.stats = { classifierTried: [], copied: 0, sparkUsed: 0 };
      if(!Array.isArray(s.stats.classifierTried)) s.stats.classifierTried = [];
      if(typeof s.stats.copied !== 'number') s.stats.copied = 0;
      if(typeof s.stats.sparkUsed !== 'number') s.stats.sparkUsed = 0;
      if(!Array.isArray(s.seenBadges)) s.seenBadges = [];
      if(Array.isArray(o.stamps) && o.stamps.length===8 && o.stamps.every(function(x){ return typeof x==='boolean'; })) s.stamps = o.stamps.slice();
      else s.stamps = s.done.map(Boolean);
      if(['family','child','adult','elder'].indexOf(s.mode)<0) s.mode = 'family';
    }catch(e){ return fresh(); }
    return s;
  }

  var S = load();
  function save(){ try{ localStorage.setItem(KEY, JSON.stringify(S)); }catch(e){} }

  function esc(v){
    return String(v==null?'':v).replace(/[&<>"']/g, function(c){
      return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c];
    });
  }
  function $(sel, root){ return (root||document).querySelector(sel); }
  function $all(sel, root){ return Array.prototype.slice.call((root||document).querySelectorAll(sel)); }
  function doneCount(){ var n=0; for(var i=0;i<S.done.length;i++) if(S.done[i]) n++; return n; }
  function pad2(n){ return (n<10?'0':'')+n; }
  function localDayKey(ms){
    var d = new Date(typeof ms === 'number' ? ms : Date.now());
    return d.getFullYear()+'-'+pad2(d.getMonth()+1)+'-'+pad2(d.getDate());
  }
  function localDayNumber(ms){
    var d = new Date(typeof ms === 'number' ? ms : Date.now());
    return Math.floor(Date.UTC(d.getFullYear(), d.getMonth(), d.getDate()) / 86400000);
  }
  function todayStr(){ return localDayKey(); }
  var MODE_NAME = { family:'全家一起', child:'孩子', adult:'成人', elder:'长辈' };

  var view = 'home';
  var curStep = 0;
  var temp = { tlSeq:[], tlWrong:0, tlInit:false, hallTab:0, nw:null, theaterIdx:0 };
  var newBadges = [];
  var newStamps = [];

  function initTempForStep(n){
    if(n===1 && !temp.tlInit){ temp.tlSeq = []; temp.tlWrong = 0; temp.tlInit = true; }
    if(n===3 && !temp.nw){
      var aud = S.mode === 'family' ? 'child' : S.mode;
      if(!D.nextWord.items[aud]) aud = 'child';
      temp.nw = { aud: aud, itemIdx: 0, sub: 0 };
    }
    if(temp.theaterIdx >= ((D.theater && D.theater.episodes) || []).length) temp.theaterIdx = 0;
  }
  function stepContent(n){
    return window.__lab && window.__lab.stepContent ? window.__lab.stepContent(n) : '';
  }

  /* ---------- rotating pools ---------- */
  function sparkItems(){
    return (D.sparks && D.sparks.length) ? D.sparks : ['请 AI 用 10 岁能懂的话解释一个今天听到的新词，再举两个生活例子。'];
  }
  function modIndex(v, len){ return ((Math.floor(v) % len) + len) % len; }
  function pickIndex(pick, n, list, dayStep){
    var len = list.length;
    if(!len) return 0;
    if(typeof n === 'number' && n >= 0) return modIndex(n, len);
    if(pick && pick.day === localDayKey() && typeof pick.i === 'number') return modIndex(pick.i, len);
    return modIndex(localDayNumber() * dayStep, len);
  }
  function sparkIndex(n){ return pickIndex(S.sparkPick, n, sparkItems(), 7); }
  function quizItems(){ return D.dailyQuiz || []; }
  function quizIndex(n){ return pickIndex(S.quizPick, n, quizItems(), 5); }
  function quizCorrectCount(){
    var n = 0;
    quizItems().forEach(function(q){ if(S.quizAnswers && S.quizAnswers[q.id] === q.answer) n++; });
    return n;
  }
  function magicItems(){ return (D.magicLab && D.magicLab.items) || []; }
  function taskCards(){ return (D.taskLab && D.taskLab.cards) || []; }
  function theaterEpisodes(){ return (D.theater && D.theater.episodes) || []; }
  function videoData(id){ return (window.LAB_VIDEOS || {})[id] || null; }
  function theaterAnsweredCount(s){
    s = s || S;
    var eps = theaterEpisodes(), ans = s.theater || {}, n = 0;
    eps.forEach(function(ep){
      if(Object.prototype.hasOwnProperty.call(ans, ep.id)){
        var i = ans[ep.id];
        if(typeof i === 'number' && i >= 0 && i < (ep.options || []).length) n++;
      }
    });
    return n;
  }
  function theaterCorrectCount(s){
    s = s || S;
    var eps = theaterEpisodes(), ans = s.theater || {}, n = 0;
    eps.forEach(function(ep){
      if(Object.prototype.hasOwnProperty.call(ans, ep.id)){
        var i = ans[ep.id];
        if(typeof i === 'number' && ep.options && ep.options[i] && ep.options[i].ok) n++;
      }
    });
    return n;
  }

  /* ---------- collection badges + stamps ---------- */
  function badgeById(id){
    var list = D.badges || [];
    for(var i=0;i<list.length;i++) if(list[i].id === id) return list[i];
    return null;
  }
  function badgeChecks(s){
    var proj = s.project || {};
    var qlist = quizItems();
    var hasCorrect = qlist.some(function(q){ return s.quizAnswers && s.quizAnswers[q.id] === q.answer; });
    var hasGuess = Object.keys(s.nextWord || {}).some(function(k){ return s.nextWord[k] && s.nextWord[k].choice; });
    var hasFact = Object.keys(s.hallucination || {}).some(function(k){ return s.hallucination[k] && s.hallucination[k].opened; });
    var st = s.stats || {};
    var hasMagic = Object.keys(s.magicTried || {}).some(function(k){ return !!s.magicTried[k]; });
    var taskDone = !!(s.task && s.task.viewed && s.task.decision);
    return {
      brave: !!(s.familyProblem || '').trim(),
      timeline: !!s.timelineSolved,
      feeder: (st.classifierTried || []).length >= 2,
      guesser: hasGuess,
      verifier: Array.isArray(s.verifyChecked) && s.verifyChecked.length===3 && s.verifyChecked.every(Boolean),
      factfinder: hasFact,
      sentence: (st.copied || 0) > 0 || hasMagic || !!(s.sentencePractice || '').trim(),
      maker: !!(String(proj.idea||'').trim() && String(proj.asked||'').trim() && String(proj.verified||'').trim() && String(proj.reason||'').trim()) || taskDone,
      agreement: Array.isArray(s.agreement) && s.agreement.filter(Boolean).length >= 3,
      spark: (st.sparkUsed || 0) > 0,
      quiz: hasCorrect,
      theater: theaterEpisodes().length > 0 && theaterCorrectCount(s) === theaterEpisodes().length,
      explorer: Array.isArray(s.done) && s.done.length===8 && s.done.every(Boolean)
    };
  }
  function earnedBadgeList(s){
    var checks = badgeChecks(s || S);
    var out = [];
    (D.badges || []).forEach(function(b){ if(checks[b.id]) out.push(b); });
    return out;
  }
  function syncBadges(){
    var earned = earnedBadgeList(S).map(function(b){ return b.id; });
    if(!Array.isArray(S.seenBadges)) S.seenBadges = [];
    var newly = [];
    earned.forEach(function(id){
      if(S.seenBadges.indexOf(id) < 0){
        S.seenBadges.push(id);
        var b = badgeById(id);
        if(b) newly.push(b.name);
      }
    });
    return newly;
  }
  function takeNewBadges(){
    var out = newBadges.slice();
    newBadges = [];
    return out;
  }
  function stampByStation(i){
    var list = D.stamps || [];
    for(var k=0;k<list.length;k++) if(list[k].station === i) return list[k];
    return null;
  }
  function stampCount(){ var n=0; for(var i=0;i<S.stamps.length;i++) if(S.stamps[i]) n++; return n; }
  function takeNewStamps(){
    var out = newStamps.slice();
    newStamps = [];
    return out;
  }

  /* ---------- step evidence + friendly non-blocking tips ---------- */
  function stepHasEvidence(n, s){
    s = s || S;
    var st = s.stats || {};
    var t = s.task || {};
    var p = s.project || {};
    switch(n){
      case 0: return !!String(s.familyProblem || '').trim();
      case 1: return !!s.timelineSolved;
      case 2: return Array.isArray(st.classifierTried) && st.classifierTried.length > 0;
      case 3: return Object.keys(s.nextWord || {}).some(function(k){ return !!(s.nextWord[k] && s.nextWord[k].choice); });
      case 4: return Object.keys(s.hallucination || {}).some(function(k){ return !!(s.hallucination[k] && s.hallucination[k].opened); });
      case 5: return Object.keys(s.magicTried || {}).some(function(k){ return !!s.magicTried[k]; }) || (st.copied || 0) > 0 || !!String(s.sentencePractice || '').trim();
      case 6: return !!(t.viewed || (t.checks && t.checks.some(Boolean)) || t.decision) || ['idea','asked','verified','reason'].some(function(k){ return !!String(p[k] || '').trim(); });
      case 7: return theaterAnsweredCount(s) >= 3;
    }
    return false;
  }
  function friendlyTip(n){
    var s = S;
    var st = s.stats || {};
    var p = s.project || {};
    var ends = function(v){ return String(v==null?'':v).trim(); };
    switch(n){
      case 0:
        return ends(s.familyProblem) ? '' : '还没写家庭问题也没关系～先往前逛，随时可以回第 1 站补一句。';
      case 1:
        return s.timelineSolved ? '' : '时间线还没排完也没关系～想排了随时回来，先看下一站。';
      case 2:
        return (Array.isArray(st.classifierTried) && st.classifierTried.length > 0) ? '' : '还没喂它例子也没关系～下次回来挑几组例子，看看它怎么认错、怎么认对。';
      case 3: {
        var guessed = Object.keys(s.nextWord || {}).some(function(k){ return !!(s.nextWord[k] && s.nextWord[k].choice); });
        return guessed ? '' : '还没先猜也没关系～下次可以点一个词，再对比 AI 给的概率。';
      }
      case 4: {
        var opened = Object.keys(s.hallucination || {}).some(function(k){ return s.hallucination[k] && s.hallucination[k].opened; });
        return opened ? '' : '还没翻事实卡也没关系～下次回来看看它怎么把不存在的东西说得像真的。';
      }
      case 5: {
        var hasMagic = Object.keys(s.magicTried || {}).some(function(k){ return !!s.magicTried[k]; });
        return (hasMagic || (st.copied || 0) > 0 || ends(s.sentencePractice)) ? '' : '还没试魔法口令也没关系～下次回来念一句，看看预置演示 AI 的回答有什么不一样。';
      }
      case 6: {
        var t = s.task || {};
        var taskAny = !!(t.viewed || (t.checks && t.checks.some(Boolean)) || t.decision);
        var projAny = ['idea','asked','verified','reason'].some(function(k){ return ends(p[k]); });
        return (taskAny || projAny) ? '' : '第 7 站还没开始任务卡也没关系～下次来挑一张卡，或者写下你们家的小任务。';
      }
      case 7: {
        var nAns = theaterAnsweredCount(s);
        if(nAns >= 3) return '';
        if(nAns > 0) return '小剧场已答 '+nAns+' 集，再答 '+(3-nAns)+' 集就自动盖约定守护章～不想答也随时可以走。';
        return '第 8 站还没做判断小剧场～点一集选个答案，答完 3 集就自动盖约定守护章。';
      }
    }
    return '';
  }
  function syncProgress(){
    var changed = false;
    for(var i=0;i<8;i++){
      if(stepHasEvidence(i, S)){
        if(!S.done[i]){ S.done[i] = true; changed = true; }
        if(!S.stamps[i]){
          S.stamps[i] = true;
          var st = stampByStation(i);
          if(st) newStamps.push(st.name);
          changed = true;
        }
      }
    }
    if(changed) save();
  }

  function updateStepStampUI(){
    if(view !== 'step') return;
    var bar = document.querySelector('#view-step .stampbar');
    var label = document.getElementById('stepStampState');
    if(!bar || !label) return;
    var on = !!(S.stamps && S.stamps[curStep]);
    var stp = stampByStation(curStep);
    bar.classList.toggle('on', on);
    var icon = bar.querySelector('.stampicon');
    if(icon && on && stp) icon.textContent = stp.icon;
    label.textContent = on ? '✓ 已盖章' : '完成本关小活动就自动集章';
    var dot = document.querySelector('#view-step .dotbtn.cur');
    if(dot) dot.classList.toggle('done', !!(S.done && S.done[curStep]));
  }

  function continueStep(){
    for(var i=0;i<S.done.length;i++) if(!S.done[i]) return i;
    return 0;
  }

  /* ---------- video feature (inline, offline, click-to-play) ---------- */
  function videoFeature(id){
    var v = videoData(id);
    if(!v) return '';
    var secs = Math.round(v.duration || 0);
    if(S.videoSkipped && S.videoSkipped[id]){
      return '<div class="videoskipped no-print" data-vid="'+esc(id)+'"><span>🎬 动画「'+esc(v.title)+'」已跳过（'+secs+' 秒）</span><button class="btn small ghost" data-act="show-video" data-vid="'+esc(id)+'">▶ 再看动画</button></div>';
    }
    var h = '<section class="videofeature no-print" data-vid="'+esc(id)+'">';
    h += '<div class="vfhead"><span class="vfmark">🎬 预置演示动画</span><strong>'+esc(v.title)+'</strong><span class="vfdur">'+secs+' 秒 · 点一下再播放，不自动出声</span></div>';
    h += '<div class="vfplayer"><video id="video-'+esc(id)+'" class="vfvideo" controls playsinline preload="none" poster="'+esc(v.poster)+'" data-vid="'+esc(id)+'" aria-label="'+esc(v.title)+'"></video>';
    h += '<div class="vfloading hidden" role="status" aria-live="polite">⏳ 动画加载中…</div>';
    h += '<button class="btn primary vfplay" data-act="play-video" data-vid="'+esc(id)+'">▶ 播放动画</button></div>';
    h += '<div class="vfactions"><button class="btn small ghost" data-act="skip-video" data-vid="'+esc(id)+'">跳过动画，直接开始</button><span class="vfnote">不强制看完；想再看可以回首页或这里重播。</span>'+(v.vtt ? '<a class="vttdl" download="'+esc(id)+'.vtt" href="'+esc(v.vtt)+'">字幕文件（.vtt）</a>' : '')+'</div>';
    var tr = v.transcript || [];
    h += '<details class="vftrans"><summary>看文字稿（'+tr.length+' 句）</summary><div class="vftransbody">';
    tr.forEach(function(line){
      h += '<p class="tline"><span class="tspeaker">'+esc(line.speaker||'旁白')+'</span><span class="ttext">'+esc(line.text||'')+'</span></p>';
    });
    h += '</div></details>';
    h += '</section>';
    return h;
  }

  function renderHome(){
    var mode = null;
    for(var mi=0; mi<D.modes.length; mi++) if(D.modes[mi].id===S.mode) mode = D.modes[mi];
    if(!mode) mode = D.modes[0];
    var dc = doneCount();
    var sc = stampCount();
    var primaryAct = (!S.started && dc===0) ? 'start' : 'continue';
    var primaryText = (!S.started && dc===0) ? '开始探索 →' : (dc>=8 ? '再逛一站 →' : '继续探索 →');
    var h = '';
    h += '<section class="mast">';
    h += '<div class="mast-main"><div class="eyebrow">像学一门语言一样 · 人和 AI 的第一句话</div>';
    h += '<h1>家庭 AI <span class="box">实验室</span></h1>';
    h += '<p class="sub"><span>不考谁懂得多，也不赶时间：全家一起做四个小实验——</span>喂它例子、猜下一个词、捉幻觉、把话说清楚。从起源到未来，带走一张家庭 AI 约定。</p>';
    h += '<div class="nowmode"><strong>当前入口：'+esc(mode.name)+'</strong> · '+esc(mode.desc)+'</div>';
    h += '<div class="mast-actions"><button class="btn primary big" data-act="'+primaryAct+'">'+primaryText+'</button>';
    h += '<button class="btn ghost big" data-act="jump-step" data-i="3">先玩猜词实验</button>';
    h += '<button class="btn ghost big" data-act="goto-result">看成果卡</button>';
    h += '<button class="btn ghost big" data-act="open-print">🖨 打印卡包</button></div>';
    h += '</div>';
    h += '<aside class="issue-box"><div class="big">∞<small style="font-size:16px"> 不赶时间</small></div><div class="small">8 个探索站 · 4 个实验<br>孩子操作 / 家长记录 / 长辈核查</div><div class="bar"></div><div class="small" style="margin-top:8px">0 注册 · 离线可玩 · 可打印</div></aside>';
    h += '</section>';

    h += videoFeature('overview');

    h += '<section class="panel route"><div class="rowhead"><div class="panel-title">探索地图 · 从哪一站开始都行</div><span class="tag">已完成 '+dc+' / 8 站 · 已集 '+sc+' / 8 枚印章</span></div><div class="timeline">';
    for(var i=0; i<D.route60.length; i++){
      var r = D.route60[i];
      var stp = stampByStation(i);
      var got = !!S.stamps[i];
      h += '<button class="step'+(S.done[i]?' done':'')+'" data-act="jump-step" data-i="'+i+'"><span class="t">第 '+(i+1)+' 站</span><span class="ch">'+esc(r.chapter||'')+'</span><span class="n">'+esc(r.title)+'</span><span class="a">'+esc(r.action)+'</span>'+(stp?'<span class="stampmark'+(got?' on':'')+'">'+esc(stp.icon)+(got?' 已盖章':' 待集章')+' · '+esc(stp.name)+'</span>':'')+(S.done[i]?'<span class="okmark">✓ 完成</span>':'')+'</button>';
    }
    h += '</div><div class="line-box">不用从第一站开始，也不用一次走完：挑一个现在想玩的，停在哪都算数；下次回来接着玩。每站完成小活动自动集一枚印章，集满 8 枚解锁毕业卡（在成果卡里）。跟着五章走也行——第一章起源、第二章它怎么学、第三章怎么说话、第四章会犯错与边界、第五章未来相处。</div></section>';

    var sparks = sparkItems();
    var si = sparkIndex();
    h += '<section class="panel spark"><div class="rowhead"><div class="panel-title">✨ 灵感签 · 今天想试哪一件？</div><span class="tag">第 '+(si+1)+' / '+sparks.length+' 签</span></div>';
    h += '<div class="sparktext" id="sparkText">'+esc(sparks[si])+'</div>';
    h += '<div class="spark-actions"><button class="btn ghost small" data-act="spark-next" data-i="'+si+'">换一张灵感签</button><button class="btn primary small" data-act="spark-use" data-spark="'+esc(sparks[si])+'">就试这个，放进家庭小项目 →</button></div>';
    h += '<p class="small" style="margin-top:8px">灵感签共 '+sparks.length+' 张，每天自动换一张，也可以点「换一张」；没有真 AI 也能先用句型卡和家人玩。</p></section>';

    var Q = quizItems();
    if(Q.length){
      var qi = quizIndex();
      var q = Q[qi];
      var answered = Object.prototype.hasOwnProperty.call(S.quizAnswers || {}, q.id);
      var ans = answered ? S.quizAnswers[q.id] : null;
      var cc = quizCorrectCount();
      h += '<section class="panel quiz" id="dailyQuiz"><div class="rowhead"><div class="panel-title">🕵 每日小侦探 · 今天的一题</div><span class="tag">第 '+(qi+1)+' / '+Q.length+' 题 · 已答对 '+cc+' 题</span></div>';
      h += '<p class="quizq" id="quizQuestion">'+esc(q.q)+'</p><div class="quizopts">';
      q.options.forEach(function(op, oi){
        var cls = 'quizopt';
        if(answered && oi === q.answer) cls += ' right';
        if(answered && ans === oi && oi !== q.answer) cls += ' wrong';
        h += '<button class="'+cls+'" data-act="quiz-answer" data-i="'+oi+'" data-q="'+esc(q.id)+'">'+esc(op)+'</button>';
      });
      h += '</div>';
      if(answered){
        var ok = ans === q.answer;
        h += '<div class="callout'+(ok?' ok':'')+'" id="quizFeedback"><strong>'+(ok?'✓ 答对啦！':'再想想～正确答案是「'+esc(q.options[q.answer])+'」。')+'</strong> '+esc(q.why)+'</div>';
      } else {
        h += '<p class="small" style="margin-top:8px" id="quizHint">先自己想一想，再点一个答案。</p>';
      }
      h += '<div class="spark-actions"><button class="btn ghost small" data-act="quiz-next" data-i="'+qi+'">换一题</button></div>';
      h += '<p class="small" style="margin-top:8px">每天会换一题，也可以点「换一题」多答几道；答对就收一枚「今日小侦探」徽章。</p></section>';
    }

    var earned = earnedBadgeList(S);
    var earnedIds = earned.map(function(b){ return b.id; });
    var badgeList = D.badges || [];
    h += '<section class="panel collection" id="collection"><div class="rowhead"><div class="panel-title">🎒 我的发现册 · 慢慢收集</div><span class="tag">已获得 <strong id="badgeCount">'+earned.length+'</strong> / '+badgeList.length+' 枚</span></div>';
    h += '<p class="small">每玩一点就收一枚徽章，进度只存在这台设备上；没亮的徽章以后随时回来解锁。</p>';
    h += '<div id="stampTrack"><div class="rowhead"><h3>🎖 探索印章</h3><span class="tag">已集 <strong id="stampCount">'+sc+'</strong> / 8 枚</span></div><div class="stampgrid">';
    (D.stamps || []).forEach(function(st){
      var on = !!S.stamps[st.station];
      h += '<div class="stampcell'+(on?' on':'')+'" data-station="'+st.station+'"><span class="stampicon">'+(on?esc(st.icon):'🔒')+'</span><strong>'+esc(st.name)+'</strong><span class="stamphow">'+(on?'已盖章':'第 '+(st.station+1)+' 站 · '+esc(st.how))+'</span></div>';
    });
    h += '</div>';
    if(sc>=8) h += '<div class="stepinline"><button class="btn primary small" data-act="goto-result">🎓 看毕业卡 / 打印</button></div>';
    h += '<p class="small" style="margin-top:8px">完成每站的小活动就自动盖章；进度存在这台设备上，下次打开还在。</p></div>';
    h += '<div class="badgegrid" id="badgeGrid">';
    badgeList.forEach(function(b){
      var got = earnedIds.indexOf(b.id) >= 0;
      h += '<div class="badge'+(got?' on':'')+'" data-badge="'+esc(b.id)+'"><span class="bicon">'+(got ? esc(b.icon) : '🔒')+'</span><strong>'+esc(b.name)+'</strong><span class="bhow">'+(got ? '已收进发现册' : esc(b.how))+'</span></div>';
    });
    h += '</div></section>';

    h += '<section class="bottom3">';
    for(var j=0; j<D.roles.length; j++){
      var ro = D.roles[j];
      h += '<div class="mini"><span class="mtag">角色 '+(j+1)+'</span><h3>'+esc(ro.name)+' · '+esc(ro.role)+'</h3><p>'+esc(ro.task)+'</p></div>';
    }
    h += '</section>';
    $('#view-home').innerHTML = h;
  }

  /* ---------- step shell ---------- */
  function leaderPanel(step){
    var h = '<div class="leaderpanel"><div class="rowhead"><span class="tag">带领者模式</span><span class="small">不赶时间 · 随时可以停</span></div>';
    h += '<p class="leaderline">「'+esc(step.line)+'」</p>';
    h += '<p class="small" style="margin-top:6px">需要的话读一句提示；不用计时，也不用赶完。</p></div>';
    return h;
  }

  function renderStep(){
    initTempForStep(curStep);
    var step = D.route60[curStep] || D.route60[0];
    var stp = stampByStation(curStep);
    var stOn = !!S.stamps[curStep];
    var h = '';
    h += '<div class="stepper">';
    for(var i=0;i<D.route60.length;i++){
      h += '<button class="dotbtn'+(i===curStep?' cur':'')+(S.done[i]?' done':'')+'" data-act="jump-step" data-i="'+i+'" aria-label="第 '+(i+1)+' 站 '+esc(D.route60[i].title)+'">'+(i+1)+'</button>';
    }
    h += '</div>';
    h += '<div class="stephead"><button class="btn ghost small" data-act="go-home">← 首页</button>';
    h += '<div><span class="timechip">第 '+(curStep+1)+' / 8 站 · 不用按顺序</span><span class="chapterchip">'+esc(step.chapter||'')+'</span><h2>'+esc(step.title)+'</h2></div>';
    h += '<button class="btn ghost small" data-act="toggle-leader">带领者模式：'+(S.leader?'开':'关')+'</button></div>';
    if(stp){
      h += '<div class="stampbar'+(stOn?' on':'')+'" data-station="'+curStep+'"><span class="stampicon">'+esc(stOn?stp.icon:'🎯')+'</span><div><strong>第 '+(curStep+1)+' 站印章 · '+esc(stp.name)+'</strong><span class="stamphow">'+esc(stp.how)+'</span></div><span class="stampstate" id="stepStampState">'+(stOn?'✓ 已盖章':'完成本关小活动就自动集章')+'</span></div>';
    }
    if(S.leader) h += leaderPanel(step);
    var vid = {1:'origin', 2:'learn', 3:'nextword', 4:'hallucination', 7:'boundaries'}[curStep];
    h += '<div class="stepbody">'+ (vid ? videoFeature(vid) : '') + stepContent(curStep) +'</div>';
    h += '<div class="stepnav"><button class="btn ghost" data-act="step-prev"'+(curStep===0?' disabled':'')+'>← 上一步</button>';
    h += '<button class="btn primary" data-act="step-next">'+(curStep===7?'完成，生成成果卡 →':'完成这一步，下一步 →')+'</button></div>';
    $('#view-step').innerHTML = h;
  }

  /* ---------- result ---------- */
  function projSentence(){
    var p = S.project || {};
    return '我们问了什么：'+(p.asked||'____')+'；我们怎么核实：'+(p.verified||'____')+'；我们最后采用/没采用的原因：'+(p.reason||'____')+'。';
  }

  function gradMedalSVG(){
    return '<svg class="gmedal" viewBox="0 0 92 76" xmlns="http://www.w3.org/2000/svg" aria-hidden="true"><path d="M28 36 L14 70 L32 62 L40 74 L46 38 Z" fill="#B99CFF" stroke="#2B2145" stroke-width="3.5" stroke-linejoin="round"/><path d="M64 36 L78 70 L60 62 L52 74 L46 38 Z" fill="#FF8FBF" stroke="#2B2145" stroke-width="3.5" stroke-linejoin="round"/><circle cx="46" cy="30" r="25" fill="#FFE0EF" stroke="#2B2145" stroke-width="4"/><path d="M46 14 L51 23 L61.5 24.5 L54 32 L56 42.5 L46 37.5 L36 42.5 L38 32 L30.5 24.5 L41 23 Z" fill="#FF8FBF" stroke="#2B2145" stroke-width="2.8" stroke-linejoin="round"/></svg>';
  }

  function resultHeroSVG(){
    return '<svg class="rheroart" viewBox="0 0 280 160" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="团团和蓝蓝举着毕业奖章庆祝">'
      + '<defs><linearGradient id="rheroGrad" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#FFF0F8"/><stop offset=".55" stop-color="#F0E9FF"/><stop offset="1" stop-color="#E3F6FF"/></linearGradient></defs>'
      + '<circle cx="140" cy="82" r="76" fill="url(#rheroGrad)" stroke="#2B2145" stroke-width="4"/>'
      + '<g fill="#FFD166" stroke="#2B2145" stroke-width="2" stroke-linejoin="round"><path d="M24 42 l4 9 10 1.5 -7.5 7 2 10 -8.5 -5.5 -8.5 5.5 2 -10 -7.5 -7 10 -1.5 z"/><path d="M252 92 l3 7 8 1 -6 5.5 1.5 8 -6.5 -4 -6.5 4 1.5 -8 -6 -5.5 8 -1 z"/><path d="M140 6 l3 6 7 1 -5 5 1.2 7 -6.2 -3.6 -6.2 3.6 1.2 -7 -5 -5 7 -1 z"/></g>'
      + '<circle cx="34" cy="112" r="5" fill="#FF8FBF" stroke="#2B2145" stroke-width="2.5"/><circle cx="246" cy="40" r="5" fill="#7FD3FF" stroke="#2B2145" stroke-width="2.5"/><circle cx="84" cy="20" r="4" fill="#B99CFF" stroke="#2B2145" stroke-width="2.5"/><circle cx="202" cy="136" r="5" fill="#FFE0EF" stroke="#2B2145" stroke-width="2.5"/><circle cx="118" cy="146" r="4" fill="#7FD3FF" stroke="#2B2145" stroke-width="2.5"/>'
      + '<g transform="translate(68 78) rotate(-8)">'
      + '<path d="M-34 -6 L-27 -44 L-7 -25 Z" fill="#FF8FBF" stroke="#2B2145" stroke-width="4" stroke-linejoin="round"/><path d="M34 -6 L27 -44 L7 -25 Z" fill="#FF8FBF" stroke="#2B2145" stroke-width="4" stroke-linejoin="round"/>'
      + '<path d="M-28 -35 L-25 -31 L-18 -30 Z" fill="#FFF0F7"/><path d="M28 -35 L25 -31 L18 -30 Z" fill="#FFF0F7"/>'
      + '<ellipse cx="0" cy="4" rx="38" ry="34" fill="#FF8FBF" stroke="#2B2145" stroke-width="4"/><ellipse cx="0" cy="17" rx="22" ry="15" fill="#FFF7FB"/>'
      + '<circle cx="-14" cy="-2" r="4.6" fill="#2B2145"/><circle cx="14" cy="-2" r="4.6" fill="#2B2145"/><circle cx="-12.5" cy="-3.5" r="1.6" fill="#fff"/><circle cx="15.5" cy="-3.5" r="1.6" fill="#fff"/>'
      + '<path d="M-6 11 Q0 17 6 11" fill="none" stroke="#2B2145" stroke-width="3" stroke-linecap="round"/><path d="M0 10 v4" stroke="#2B2145" stroke-width="3" stroke-linecap="round"/>'
      + '<circle cx="-25" cy="11" r="4" fill="#FFD1E6"/><circle cx="25" cy="11" r="4" fill="#FFD1E6"/>'
      + '</g>'
      + '<g transform="translate(212 76) rotate(8)">'
      + '<path d="M-27 -31 L-38 -45 L-15 -41 Z" fill="#7FD3FF" stroke="#2B2145" stroke-width="4" stroke-linejoin="round"/><path d="M27 -31 L38 -45 L15 -41 Z" fill="#7FD3FF" stroke="#2B2145" stroke-width="4" stroke-linejoin="round"/>'
      + '<ellipse cx="0" cy="5" rx="36" ry="37" fill="#7FD3FF" stroke="#2B2145" stroke-width="4"/><ellipse cx="0" cy="16" rx="22" ry="21" fill="#F3FCFF"/>'
      + '<circle cx="-15" cy="-3" r="13" fill="#fff" stroke="#2B2145" stroke-width="3.5"/><circle cx="15" cy="-3" r="13" fill="#fff" stroke="#2B2145" stroke-width="3.5"/>'
      + '<circle cx="-15" cy="-3" r="5" fill="#2B2145"/><circle cx="15" cy="-3" r="5" fill="#2B2145"/><circle cx="-13.5" cy="-4.5" r="1.7" fill="#fff"/><circle cx="16.5" cy="-4.5" r="1.7" fill="#fff"/>'
      + '<path d="M-7 11 L0 19 L7 11 Z" fill="#FFD166" stroke="#2B2145" stroke-width="3" stroke-linejoin="round"/>'
      + '</g>'
      + '<g transform="translate(140 86)">'
      + '<path d="M-13 20 L-22 54 L-5 44 L2 52 L7 19 Z" fill="#B99CFF" stroke="#2B2145" stroke-width="4" stroke-linejoin="round"/><path d="M13 20 L22 54 L5 44 L-2 52 L-7 19 Z" fill="#FF8FBF" stroke="#2B2145" stroke-width="4" stroke-linejoin="round"/>'
      + '<circle cx="0" cy="-2" r="26" fill="#FFE0EF" stroke="#2B2145" stroke-width="4"/><path d="M0 -18 L5.5 -7 L17.5 -5.5 L8.5 3 L10.5 15 L0 9 L-10.5 15 L-8.5 3 L-17.5 -5.5 L-5.5 -7 Z" fill="#FF8FBF" stroke="#2B2145" stroke-width="3" stroke-linejoin="round"/>'
      + '</g>'
      + '<path d="M46 136 Q140 154 234 136" fill="none" stroke="#B99CFF" stroke-width="4" stroke-linecap="round" stroke-dasharray="2 12"/>'
      + '</svg>';
  }

  function gradCardHTML(){
    var sc = stampCount();
    var full = sc >= 8;
    var h = '<section id="gradCard" class="gradcard '+(full?'on':'locked')+'">';
    h += '<div class="rowhead"><h3>🎓 家庭 AI 探索毕业卡</h3><span class="tag">已集 '+sc+' / 8 枚探索印章</span></div>';
    if(full){
      h += '<div class="gradcert"><div class="gradmedalwrap">'+gradMedalSVG()+'</div><p class="gradkicker">FAMILY AI EXPLORER</p><h4 class="gradtitle">小小 AI 探索者</h4>';
      h += '<p class="gradsub">和团团、蓝蓝一起走完 8 个探索站：会猜词、会核实、会把话说清楚。</p>';
      h += '<div class="gradstamps">';
      (D.stamps || []).forEach(function(st){
        h += '<span class="gradstamp on"><span class="gsi" aria-hidden="true">'+esc(st.icon)+'</span><span class="gsn">'+esc(st.name)+'</span></span>';
      });
      h += '</div>';
      var fp = (S.familyProblem || '').trim();
      h += '<p class="gradline">我们开场写下的问题：<strong>'+(fp ? '「'+esc(fp)+'」' : '（还没写，随时回第 1 站补）')+'</strong></p>';
      var ag = (S.agreement || []).filter(Boolean).length;
      h += '<p class="gradline">我们勾下了 '+ag+' / 5 条家庭 AI 约定；这份毕业卡和成果卡一起，可以打印贴在家里。</p>';
      h += '<p class="gradsign">日期：'+todayStr()+'　签名：________________</p></div>';
    } else {
      h += '<div class="gradlocked"><div class="gradmedalwrap">'+gradMedalSVG()+'</div><p class="gradsub">还差 '+(8-sc)+' 枚印章，就能解锁毕业卡。任意顺序，想去哪站点哪站；每站完成小活动就自动盖章。</p><div class="gradstamps">';
      (D.stamps || []).forEach(function(st){
        var on = !!S.stamps[st.station];
        h += '<span class="gradstamp'+(on?' on':'')+'"><span class="gsi" aria-hidden="true">'+(on?esc(st.icon):'🔒')+'</span><span class="gsn">'+esc(st.name)+'</span></span>';
      });
      h += '</div></div>';
    }
    h += '</section>';
    return h;
  }

  function renderResult(){
    var gain = [
      '猜词：AI 不是查答案，它在猜最可能接下去的词。',
      '喂例子：它从我们喂的例子和特征里学，例子偏了就会自信地认错。',
      '捉幻觉：说得流畅、肯定都不等于真实；重要的事问核实三问。',
      '和它说话：解释、举例/分步、要依据、再检查；重要的事不让 AI 替我们负责。'
    ];
    var gainIcons = ['🔍','🍎','🕵️','💬'];
    var chIcons = ['🕰️','🍎','💬','🛡️','🤝'];
    var n = doneCount();
    var h = '';
    h += '<div class="sheet resultv2" id="printSheet">';
    h += '<div class="rhero">';
    h += '<div class="rherotext"><span class="mark">FAMILY LAB</span><h2>家庭 AI 实验室 · 成果卡</h2><p class="rherosub">和 AI 说话：像学一门语言一样</p><div class="sheetmeta">完成 '+n+' / 8 站 · 预置演示 · 不联网也能玩</div><div class="rherostars" aria-hidden="true">★ ★ ★</div></div>';
    h += '<div class="rheroartwrap">'+resultHeroSVG()+'</div>';
    h += '<div class="rbigscore" aria-hidden="true"><span class="rnum">'+n+'</span><span class="rden">/ 8 站</span></div>';
    h += '</div>';

    var fp = (S.familyProblem || '').trim();
    h += '<section id="sheetFamilyProblem" class="rsec rproblem">';
    h += '<h3><span class="rsecico" aria-hidden="true">💬</span>我们开场写下的家庭问题</h3>';
    if(fp) h += '<p class="rquotebox"><strong>「'+esc(fp)+'」</strong></p>';
    else h += '<p class="miss">还没写家庭问题——随时回第 1 站补一句也行，成果卡会跟着更新。</p>';
    h += '<p class="reflect" id="familyReflect"><span class="ricon" aria-hidden="true">🔎</span> 现在回头看：这件事，哪些能让 AI 帮忙，哪一步一定要核实？</p>';
    h += '</section>';

    h += '<section id="sheetMap" class="rsec rmap"><h3><span class="rsecico" aria-hidden="true">🗺️</span>我们的探索地图（五章 · 8 站）</h3><ul class="sheetmap">';
    (D.chapters || []).forEach(function(ch, ci){
      var doneAll = ch.stations.every(function(i){ return S.done[i]; });
      h += '<li class="rch rch'+ci+'"><div class="rchhead"><span class="chno" aria-hidden="true">0'+(ci+1)+'</span><span class="chico" aria-hidden="true">'+(chIcons[ci]||'🧭')+'</span><strong>'+esc(ch.label)+'</strong><span class="mchk'+(doneAll?' on':'')+'">'+(doneAll?'✓ 已走完':'○ 还没走完')+'</span></div><div class="mstn">';
      ch.stations.forEach(function(i){
        h += '<span class="mstation'+(S.done[i]?' on':'')+'">'+(S.done[i]?'✓':'○')+' 第 '+(i+1)+' 站 '+esc(D.route60[i].title)+'</span>';
      });
      h += '</div></li>';
    });
    h += '</ul><p class="sheetnote">出发站（第 1 站 '+esc(D.route60[0].title)+'）：'+(S.done[0]?'✓ 已完成':'○ 还没完成')+' · 已走完 '+n+' / 8 站。没走完的站随时可以回来玩。</p></section>';

    h += '<section class="rsec rgains"><h3><span class="rsecico" aria-hidden="true">💡</span>我们家的四句话</h3><ul class="gains">';
    for(var g=0; g<gain.length; g++) h += '<li><span class="gicon" aria-hidden="true">'+gainIcons[g]+'</span><span class="gtext">'+esc(gain[g])+'</span></li>';
    h += '</ul></section>';

    h += '<section class="rsec rproject"><h3><span class="rsecico" aria-hidden="true">🛠️</span>我们的家庭小项目</h3>';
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
    h += '</section>';
    h += gradCardHTML();
    h += '<div class="sheetfoot"><span class="rfootmark" aria-hidden="true">✦</span> 日期：'+todayStr()+' · 这是我们一家一起做出来的家庭卡</div>';
    h += '</div>';
    h += '<div class="result-actions no-print"><button class="btn primary big" data-act="print">打印 / 保存为 PDF</button>';
    h += '<button class="btn ghost big" data-act="open-print">🖨 打印卡包（时间线卡 / 句型卡 / 约定卡 / 带领者脚本）</button>';
    h += '<button class="btn ghost big" data-act="goto-step" data-i="7">回去改约定</button>';
    h += '<button class="btn ghost big" data-act="go-home">回首页继续探索</button>';
    h += '<button class="btn ghost big" data-act="reset">清空重来</button></div>';
    $('#view-result').innerHTML = h;
  }

  /* ---------- printable A4 pack (same data as the web app) ---------- */
  function renderPrint(){
    var h = '';
    h += '<div class="printbar no-print"><button class="btn ghost" data-act="go-home">← 回首页</button><button class="btn primary" data-act="print">🖨 打印这套卡（A4）</button><span class="small">与网页同一份预置数据 · A4 纵向 · 共 4 页：时间线卡 / 句型卡 / 核实与约定卡 / 带领者脚本</span></div>';
    h += '<div class="printpack">';

    h += '<section class="a4sheet"><div class="screentip no-print">第 1 页 · 时间线卡（剪开，打乱顺序排一排）</div>';
    h += '<h2 class="printtitle">和 AI 说话 · 时间线卡</h2><p class="printsub">剪开后打乱，按「哪件事先发生」排一排。答案在带领者脚本里。</p><div class="cutgrid cut6">';
    D.timelineCards.forEach(function(c, i){
      h += '<div class="cutcard"><span class="cutno">卡 '+(i+1)+'</span><strong>'+esc(c.label)+'</strong><p>'+esc(c.text)+'</p></div>';
    });
    h += '</div></section>';

    h += '<section class="a4sheet"><div class="screentip no-print">第 2 页 · 句型卡（沿虚线剪开）</div><h2 class="printtitle">和 AI 说话 · 句型卡</h2><p class="printsub">基础四张：解释、举例/分步、要依据、再检查；进阶四张：重述、说不确定、比较、分角色。读到哪张练哪张。</p><div class="cutgrid cut4">';
    var cards = D.sentenceCards.concat(D.advancedSentenceCards || []);
    cards.forEach(function(c, i){
      h += '<div class="cutcard scut"><span class="cutno">'+(i < D.sentenceCards.length ? '基础' : '进阶')+' · '+esc(c.action)+'</span><p class="printtemplate">'+esc(c.template)+'</p><p class="printexample">例：'+esc(c.example)+'</p></div>';
    });
    h += '</div></section>';

    h += '<section class="a4sheet"><div class="screentip no-print">第 3 页 · 核实三问卡 + 家庭 AI 约定卡</div>';
    h += '<h2 class="printtitle">和 AI 说话 · 核实三问卡</h2><p class="printsub">重要的事（钱、健康、法律、安全）都问这三句，只走官方渠道或找真人核实。</p><div class="verifycard">';
    D.hallucination.verifyQuestions.forEach(function(v, i){
      h += '<div class="vitem"><span class="vnum">'+(i+1)+'</span><div><strong>'+esc(v.q)+'</strong><p>'+esc(v.hint)+'</p></div></div>';
    });
    h += '</div><p class="printsmall">四类常见错误：'+D.hallucination.errorTypes.map(function(e){ return esc(e.name)+' → '+esc(e.fix); }).join('；')+'。</p>';
    h += '<h2 class="printtitle" style="margin-top:10mm">家庭 AI 约定</h2><p class="printsub">一起读，读到哪条同意哪条就在方框里打勾，贴在家里；想改随时改。</p><ul class="printagree">';
    D.agreement.forEach(function(a){ h += '<li><span class="pbox"></span><span>'+esc(a)+'</span></li>'; });
    h += '</ul><p class="printfoot">全家签名：________________　日期：____ 年 __ 月 __ 日</p></section>';

    h += '<section class="a4sheet"><div class="screentip no-print">第 4 页 · 带领者一页脚本</div><h2 class="printtitle">家庭 AI 实验室 · 带领者一页脚本</h2>';
    h += '<p class="printsub">不分先后、不规定时长：8 个探索站想从哪站开始都行，想玩几站就玩几站，随时停、随时再来。每站先让孩子自己猜，再看演示。</p><ol class="leaderscript">';
    D.route60.forEach(function(r, i){
      h += '<li><div class="lhead"><strong>第 '+(i+1)+' 站 · '+esc(r.title)+'</strong><span>'+esc(r.chapter||'')+'</span></div><p class="laction">做什么：'+esc(r.action)+'</p><p class="lline">一句话：「'+esc(r.line)+'」</p></li>';
    });
    h += '</ol><div class="answerkey"><strong>时间线卡答案（按先后）：</strong>'+D.timelineCards.map(function(c){ return esc(c.year)+' '+esc(c.label); }).join(' → ')+'</div>';
    h += '<p class="printsmall">可选：一台设备投屏开一次真 AI（L1）；断网、出错或答偏时说：「'+esc(D.realAI.fallback)+'」</p></section>';

    h += '</div>';
    return h;
  }

  /* ---------- render dispatcher ---------- */
  function updateModeBar(){
    var btns = $all('.mode-btn');
    for(var i=0;i<btns.length;i++){
      var on = btns[i].getAttribute('data-mode') === S.mode;
      btns[i].classList.toggle('active', on);
      btns[i].setAttribute('aria-pressed', on ? 'true' : 'false');
    }
  }
  function updateReadDock(){
    var dock = document.getElementById('readDock');
    if(dock) dock.classList.toggle('min', !!S.fabMin);
    var tg = document.getElementById('readFabToggle');
    if(tg){
      tg.textContent = S.fabMin ? '🔊' : '×';
      tg.setAttribute('aria-label', S.fabMin ? '展开朗读按钮' : '收起朗读按钮');
      tg.setAttribute('aria-expanded', S.fabMin ? 'false' : 'true');
    }
  }
  function render(){
    syncProgress();
    document.body.setAttribute('data-mode', S.mode);
    var vh = $('#view-home'), vs = $('#view-step'), vr = $('#view-result'), vp = $('#view-print');
    vh.classList.toggle('hidden', view !== 'home');
    vs.classList.toggle('hidden', view !== 'step');
    vr.classList.toggle('hidden', view !== 'result');
    if(vp) vp.classList.toggle('hidden', view !== 'print');
    updateModeBar();
    if(view === 'home') renderHome();
    else if(view === 'step') renderStep();
    else if(view === 'print'){ if(vp) vp.innerHTML = renderPrint(); }
    else renderResult();
    var newly = syncBadges();
    if(newly.length){ newBadges = newBadges.concat(newly); save(); }
    updateReadDock();
    updateStepStampUI();
    try{ window.scrollTo(0,0); }catch(e){}
  }

  /* expose for other parts (same closure via concatenation) */
  window.__lab = {
    D:D, get S(){ return S; }, set S(v){ S = v; }, save:save, reset:function(){ S = fresh(); newBadges = []; newStamps = []; save(); }, esc:esc, $:$, $all:$all,
    doneCount:doneCount, MODE_NAME:MODE_NAME, temp:temp, render:render,
    get view(){ return view; }, set view(v){ view = v; },
    get curStep(){ return curStep; }, set curStep(v){ curStep = v; },
    projSentence:projSentence, sparkItems:sparkItems, sparkIndex:sparkIndex, continueStep:continueStep,
    quizItems:quizItems, quizIndex:quizIndex, quizCorrectCount:quizCorrectCount,
    earnedBadges:function(){ return earnedBadgeList(S); }, takeNewBadges:takeNewBadges,
    friendlyTip:friendlyTip, stepHasEvidence:stepHasEvidence, localDayKey:localDayKey,
    stamps:function(){ return S.stamps; }, stampCount:stampCount, stampByStation:stampByStation,
    magicItems:magicItems, taskCards:taskCards, theaterEpisodes:theaterEpisodes, videoData:videoData,
    theaterAnsweredCount:theaterAnsweredCount, theaterCorrectCount:theaterCorrectCount,
    syncProgress:syncProgress, takeNewStamps:takeNewStamps, updateReadDock:updateReadDock, updateStepStampUI:updateStepStampUI
  };
})();
