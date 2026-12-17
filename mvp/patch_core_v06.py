# -*- coding: utf-8 -*-
import re, io, os
p = r'C:/Users/黎昊/.pi/telegram/workspace/ai-family-lab/mvp/src/app-core.js'
src = io.open(p, encoding='utf-8').read()

def sub_once(pattern, repl, s, flags=re.S):
    out, n = re.subn(pattern, lambda m: repl, s, count=1, flags=flags)
    assert n == 1, 'pattern not matched: ' + pattern[:80]
    return out

# 1) fresh state
fresh_new = """  function fresh(){
    return {
      ver: 2,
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
      deepAnswers: {},
      multiAnswers: {},
      llmTab: 'guess',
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
      fabMin: false,
      pocketOpen: false
    };
  }
"""
src = sub_once(r'  function fresh\(\)\{.*?\n  \}\n\n  function load\(\)\{', fresh_new + '\n  function load(){', src)

# 2) load + migration
load_new = """  function load(){
    var f = fresh();
    try{
      var raw = localStorage.getItem(KEY);
      if(!raw) return f;
      var o = JSON.parse(raw);
      if(!o || typeof o !== 'object') return f;
      var s = f;
      for(var k in f){
        if(Object.prototype.hasOwnProperty.call(f, k) && Object.prototype.hasOwnProperty.call(o, k)) s[k] = o[k];
      }
      var oldDone = (Array.isArray(o.done) && o.done.length===8) ? o.done.map(Boolean) : null;
      var oldStamps = (Array.isArray(o.stamps) && o.stamps.length===8) ? o.stamps.map(Boolean) : null;
      if(o.ver !== 2){
        // migrate v0.5.x 8 stations to the 8 AI stages
        if(oldDone){
          s.done = [oldDone[0]||oldDone[1], oldDone[2], false, oldDone[3]||oldDone[4], oldDone[5], false, oldDone[6], oldDone[7]];
        } else s.done = f.done.slice();
        if(oldStamps){
          s.stamps = [oldStamps[0]||oldStamps[1], oldStamps[2], false, oldStamps[3]||oldStamps[4], oldStamps[5], false, oldStamps[6], oldStamps[7]];
        } else s.stamps = s.done.slice();
      } else {
        if(!Array.isArray(s.done) || s.done.length!==8) s.done = f.done.slice();
        if(!Array.isArray(s.stamps) || s.stamps.length!==8) s.stamps = s.done.slice();
      }
      s.ver = 2;
      s.done = s.done.map(Boolean);
      s.stamps = s.stamps.map(Boolean);
      if(!Array.isArray(s.agreement) || s.agreement.length!==5) s.agreement = f.agreement.slice();
      if(!Array.isArray(s.classifierFeed) || !s.classifierFeed.length) { s.classifierFeed = f.classifierFeed.slice(); s.classifierPreset = f.classifierPreset; }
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
      if(!s.deepAnswers || typeof s.deepAnswers!=='object' || Array.isArray(s.deepAnswers)) s.deepAnswers = {};
      if(!s.multiAnswers || typeof s.multiAnswers!=='object' || Array.isArray(s.multiAnswers)) s.multiAnswers = {};
      if(['guess','hall'].indexOf(s.llmTab) < 0) s.llmTab = 'guess';
      if(typeof s.fabMin !== 'boolean') s.fabMin = false;
      if(typeof s.pocketOpen !== 'boolean') s.pocketOpen = false;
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
      if(['family','child','adult','elder'].indexOf(s.mode)<0) s.mode = 'family';
      return s;
    }catch(e){ return f; }
  }
"""
src = sub_once(r'  function load\(\)\{.*?\n  \}\n\n  var S = load\(\);', load_new + '\n  var S = load();', src)

# 3) temp add deepIdx, multiIdx
src = src.replace("var temp = { tlSeq:[], tlWrong:0, tlInit:false, hallTab:0, nw:null, theaterIdx:0 };",
                  "var temp = { tlSeq:[], tlWrong:0, tlInit:false, hallTab:0, nw:null, theaterIdx:0, deepIdx:0, multiIdx:0 };")

# 4) helpers deep/multi count + badge checks
old_badge = """  function badgeChecks(s){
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
"""
badge_new = """  function deepRounds(){ return (D.deepLearn && D.deepLearn.rounds) || []; }
  function multiRounds(){ return (D.multimodal && D.multimodal.rounds) || []; }
  function deepAnsweredCount(s){
    s = s || S;
    var rs = deepRounds(), n = 0;
    rs.forEach(function(r){
      if(s.deepAnswers && Object.prototype.hasOwnProperty.call(s.deepAnswers, r.id)){
        var i = s.deepAnswers[r.id];
        if(typeof i === 'number' && i >= 0 && i < (r.options || []).length) n++;
      }
    });
    return n;
  }
  function multiAnsweredCount(s){
    s = s || S;
    var rs = multiRounds(), n = 0;
    rs.forEach(function(r){
      if(s.multiAnswers && Object.prototype.hasOwnProperty.call(s.multiAnswers, r.id)){
        var i = s.multiAnswers[r.id];
        if(typeof i === 'number' && i >= 0 && i < (r.options || []).length) n++;
      }
    });
    return n;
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
"""
assert old_badge in src
src = src.replace(old_badge, badge_new)

# 5) stepHasEvidence + friendlyTip + syncProgress
new_evidence = """  function stepHasEvidence(n, s){
    s = s || S;
    var st = s.stats || {};
    var t = s.task || {};
    var p = s.project || {};
    switch(n){
      case 0: return !!String(s.familyProblem || '').trim() || !!s.timelineSolved;
      case 1: return Array.isArray(st.classifierTried) && st.classifierTried.length > 0;
      case 2: return deepAnsweredCount(s) > 0;
      case 3: return Object.keys(s.nextWord || {}).some(function(k){ return !!(s.nextWord[k] && s.nextWord[k].choice); }) || Object.keys(s.hallucination || {}).some(function(k){ return !!(s.hallucination[k] && s.hallucination[k].opened); });
      case 4: return Object.keys(s.magicTried || {}).some(function(k){ return !!s.magicTried[k]; }) || (st.copied || 0) > 0 || !!String(s.sentencePractice || '').trim();
      case 5: return multiAnsweredCount(s) > 0;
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
        return (ends(s.familyProblem) || s.timelineSolved) ? '' : '第 1 站还没写下想请 AI 帮的事也没关系～先往前逛，随时可以回来补一句，或者排对时间线卡也算。';
      case 1:
        return (Array.isArray(st.classifierTried) && st.classifierTried.length > 0) ? '' : '还没喂它例子也没关系～下次回来挑一组例子，看看它怎么认错、怎么认对。';
      case 2:
        return deepAnsweredCount(s) > 0 ? '' : '还没做「层层看特征」也没关系～下次回来点一轮，看看它怎么一层层认。';
      case 3: {
        var guessed = Object.keys(s.nextWord || {}).some(function(k){ return !!(s.nextWord[k] && s.nextWord[k].choice); });
        var opened = Object.keys(s.hallucination || {}).some(function(k){ return !!(s.hallucination[k] && s.hallucination[k].opened); });
        return (guessed || opened) ? '' : '还没猜词、也没翻事实卡也没关系～下次回来点一个词，再看它怎么把故事说圆。';
      }
      case 4: {
        var hasMagic = Object.keys(s.magicTried || {}).some(function(k){ return !!s.magicTried[k]; });
        return (hasMagic || (st.copied || 0) > 0 || ends(s.sentencePractice)) ? '' : '还没试魔法口令也没关系～下次回来念一句，看看预置演示 AI 的回答有什么不一样。';
      }
      case 5:
        return multiAnsweredCount(s) > 0 ? '' : '还没答「看图 + 听声 + 读字」也没关系～下次回来点一轮，看看三条线索怎么合起来。';
      case 6: {
        var t = s.task || {};
        var taskAny = !!(t.viewed || (t.checks && t.checks.some(Boolean)) || t.decision);
        var projAny = ['idea','asked','verified','reason'].some(function(k){ return ends(p[k]); });
        return (taskAny || projAny) ? '' : '第 7 站还没开始任务卡也没关系～下次来挑一张卡，或者写下你们家的小任务。';
      }
      case 7: {
        var nAns = theaterAnsweredCount(s);
        if(nAns >= 3) return '';
        if(nAns > 0) return '小剧场已答 '+nAns+' 集，再答 '+(3-nAns)+' 集就自动盖未来约定章～不想答也随时可以走。';
        return '第 8 站还没做判断小剧场～点一集选个答案，答完 3 集就自动盖未来约定章。';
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
"""
src = sub_once(r'  function stepHasEvidence\(n, s\)\{.*?\n  \}\n  function friendlyTip\(n\)\{.*?\n  \}\n  function syncProgress\(\)\{.*?\n  \}\n', new_evidence, src)

# 6) videoFeature tweak (compact copy)
old_vf = "  function videoFeature(id){\n    var v = videoData(id);\n    if(!v) return '';\n    var secs = Math.round(v.duration || 0);\n    if(S.videoSkipped && S.videoSkipped[id]){\n      return '<div class=\"videoskipped no-print\" data-vid=\"'+esc(id)+'\"><span>🎬 动画「'+esc(v.title)+'」已跳过（'+secs+' 秒）</span><button class=\"btn small ghost\" data-act=\"show-video\" data-vid=\"'+esc(id)+'\">▶ 再看动画</button></div>';\n    }\n    var h = '<section class=\"videofeature no-print\" data-vid=\"'+esc(id)+'\">';\n    h += '<div class=\"vfhead\"><span class=\"vfmark\">🎬 预置演示动画</span><strong>'+esc(v.title)+'</strong><span class=\"vfdur\">'+secs+' 秒 · 点一下再播放，不自动出声</span></div>';\n    h += '<div class=\"vfplayer\"><video id=\"video-'+esc(id)+'\" class=\"vfvideo\" controls playsinline preload=\"none\" poster=\"'+esc(v.poster)+'\" data-vid=\"'+esc(id)+'\" aria-label=\"'+esc(v.title)+'\"></video>';\n    h += '<div class=\"vfloading hidden\" role=\"status\" aria-live=\"polite\">⏳ 动画加载中…</div>';\n    h += '<button class=\"btn primary vfplay\" data-act=\"play-video\" data-vid=\"'+esc(id)+'\">▶ 播放动画</button></div>';\n    h += '<div class=\"vfactions\"><button class=\"btn small ghost\" data-act=\"skip-video\" data-vid=\"'+esc(id)+'\">跳过动画，直接开始</button><span class=\"vfnote\">不强制看完；想再看可以回首页或这里重播。</span>'+(v.vtt ? '<a class=\"vttdl\" download=\"'+esc(id)+'.vtt\" href=\"'+esc(v.vtt)+'\">字幕文件（.vtt）</a>' : '')+'</div>';\n    var tr = v.transcript || [];\n    h += '<details class=\"vftrans\"><summary>看文字稿（'+tr.length+' 句）</summary><div class=\"vftransbody\">';\n    tr.forEach(function(line){\n      h += '<p class=\"tline\"><span class=\"tspeaker\">'+esc(line.speaker||'旁白')+'</span><span class=\"ttext\">'+esc(line.text||'')+'</span></p>';\n    });\n    h += '</div></details>';\n    h += '</section>';\n    return h;\n  }\n"
assert old_vf in src, 'videoFeature old not found'
new_vf = old_vf.replace('<span class="vfdur">\'+secs+\' 秒 · 点一下再播放，不自动出声</span>', '<span class="vfdur">\'+secs+\' 秒 · 点击才播放</span>').replace('<span class="vfnote">不强制看完；想再看可以回首页或这里重播。</span>', '<span class="vfnote">不强制看完，可跳过</span>')
src = src.replace(old_vf, new_vf)

# 7) renderHome new
new_home = r"""  function renderHome(){
    var mode = D.modes[0];
    for(var mi=0; mi<D.modes.length; mi++) if(D.modes[mi].id===S.mode) mode = D.modes[mi];
    var dc = doneCount();
    var sc = stampCount();
    var primaryAct = (!S.started && dc===0) ? 'start' : 'continue';
    var primaryText = (!S.started && dc===0) ? '开始探索 →' : (dc>=8 ? '再逛一站 →' : '继续探索 →');
    var h = '';
    h += '<section class="hero6">';
    h += '<div class="hero6copy"><span class="eyebrow">八阶段探索版 · 从图灵的问题到你家的一句话</span>';
    h += '<h1>家庭 AI <span class="box">实验室</span></h1>';
    h += '<p class="hero6lead">不考谁懂得多，也不赶时间：一家人在 8 个小站里边玩边弄懂 AI。</p>';
    h += '<p class="hero6sub">每个阶段 1 段预置动画 + 1 个小实验 · 离线可玩 · 可打印 · 零注册</p>';
    h += '<div class="hero6cta"><button class="btn primary big" data-act="'+primaryAct+'">'+primaryText+'</button>';
    h += '<button class="btn ghost big" data-act="open-print">🖨 打印卡包</button>';
    h += '<button class="btn ghost big" data-act="goto-result">看成果卡 / 毕业卡</button></div>';
    h += '<p class="hero6mode">当前入口：<strong>'+esc(mode.name)+'</strong> · '+esc(mode.desc)+'</p>';
    h += '</div>';
    h += '<div class="hero6art">'+resultHeroSVG()+'<span class="hero6badge">8 阶段 · 8 印章</span></div>';
    h += '</section>';
    h += videoFeature('overview');

    h += '<section class="panel stagemapsec"><div class="rowhead"><div class="panel-title">🗺 8 个阶段 · 从哪一站开始都行</div><span class="tag">已完成 '+dc+' / 8 站 · 已集 <strong id="homeStampN">'+sc+'</strong> / 8 枚印章</span></div>';
    h += '<div class="stagemap">';
    for(var i=0; i<D.route60.length; i++){
      var r = D.route60[i];
      var stp = stampByStation(i);
      var got = !!S.stamps[i];
      h += '<button class="stagecard'+(got?' stamped':'')+(S.done[i]?' done':'')+'" data-act="jump-step" data-i="'+i+'" aria-label="第 '+(i+1)+' 站 '+esc(r.short||r.title)+'">';
      h += '<span class="scno">0'+(i+1)+'</span><span class="scicon" aria-hidden="true">'+(stp?esc(stp.icon):'✦')+'</span>';
      h += '<strong class="sctitle">'+esc(r.short || r.title)+'</strong>';
      h += '<span class="scera">'+esc(r.era||'')+'</span><span class="sctag">'+esc(r.tagline||r.action||'')+'</span>';
      h += '<span class="scstate">'+(got?'🎖 已盖章':(S.done[i]?'✓ 已走完':'待探索'))+'</span></button>';
    }
    h += '</div><p class="homeline">任意顺序 · 不用赶完 · 每站完成小活动自动盖章，集满 8 枚解锁毕业卡。</p></section>';

    var sparkN = sparkItems().length;
    var si = sparkIndex();
    var sparks = sparkItems();
    var Q = quizItems();
    var qi = Q.length ? quizIndex() : 0;
    var earned = earnedBadgeList(S);
    var earnedIds = earned.map(function(b){ return b.id; });
    var badgeList = D.badges || [];
    h += '<details class="pocket panel" id="pocket"'+(S.pocketOpen?' open':'')+'><summary>🎒 探索口袋 <span class="pocketmeta">灵感签 · 每日小侦探 · 发现册（已收集 '+earned.length+' / '+badgeList.length+' 徽章 · '+sc+' / 8 印章）</span></summary><div class="pocketbody">';
    h += '<section class="panel spark"><div class="rowhead"><div class="panel-title">✨ 灵感签 · 今天想试哪一件？</div><span class="tag">第 '+(si+1)+' / '+sparkN+' 签</span></div>';
    h += '<div class="sparktext" id="sparkText">'+esc(sparks[si])+'</div>';
    h += '<div class="spark-actions"><button class="btn ghost small" data-act="spark-next" data-i="'+si+'">换一张灵感签</button><button class="btn primary small" data-act="spark-use" data-spark="'+esc(sparks[si])+'">就试这个，放进家庭小项目 →</button></div>';
    h += '<p class="small" style="margin-top:8px">灵感签共 '+sparkN+' 张，每天自动换一张，也可以点「换一张」；没有真 AI 也能先用句型卡和家人玩。</p></section>';

    if(Q.length){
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

    h += '<details class="morefold rolefold"><summary>三种角色怎么分工？</summary><div class="bottom3">';
    for(var j=0; j<D.roles.length; j++){
      var ro = D.roles[j];
      h += '<div class="mini"><span class="mtag">角色 '+(j+1)+'</span><h3>'+esc(ro.name)+' · '+esc(ro.role)+'</h3><p>'+esc(ro.task)+'</p></div>';
    }
    h += '</div></details>';
    h += '</div></details>';
    $('#view-home').innerHTML = h;
  }
"""
src = sub_once(r'  function renderHome\(\)\{.*?\n  \}\n\n  /\* ---------- step shell ---------- \*/', new_home + '\n  /* ---------- step shell ---------- */', src)

# 8) renderStep new
new_step = r"""  function renderStep(){
    initTempForStep(curStep);
    var step = D.route60[curStep] || D.route60[0];
    var stp = stampByStation(curStep);
    var stOn = !!S.stamps[curStep];
    var vidMap = {0:'rules',1:'learn',2:'deep',3:'llm',4:'genai',5:'multimodal',6:'agent',7:'future'};
    var vid = vidMap[curStep];
    var h = '';
    h += '<div class="stepbar6">';
    h += '<button class="btn ghost small" data-act="go-home">← 首页</button>';
    h += '<div class="stepper">';
    for(var i=0;i<D.route60.length;i++){
      h += '<button class="dotbtn'+(i===curStep?' cur':'')+(S.done[i]?' done':'')+'" data-act="jump-step" data-i="'+i+'" aria-label="第 '+(i+1)+' 站 '+esc(D.route60[i].title)+'">'+(i+1)+'</button>';
    }
    h += '</div>';
    h += '<button class="btn ghost small" data-act="toggle-leader">带领者：'+(S.leader?'开':'关')+'</button></div>';
    h += '<header class="stephead stagehead6">';
    h += '<div class="stagekicker"><span class="timechip stagenum">第 '+(curStep+1)+' / 8 站 · 不用按顺序</span><span class="chapterchip">'+esc(step.chapter||'')+'</span><span class="erachip">'+esc(step.era||'')+'</span></div>';
    h += '<h2>'+esc(step.title)+'</h2>';
    h += '<p class="stagelead">'+esc(step.sub||step.line||'')+'</p>';
    h += '<div class="stagecan"><div class="can"><strong>✓ 能做到</strong><span>'+esc(step.can||'')+'</span></div><div class="cant"><strong>✗ 还做不到</strong><span>'+esc(step.cant||'')+'</span></div></div>';
    if(stp){
      h += '<div class="stampbar'+(stOn?' on':'')+'" data-station="'+curStep+'"><span class="stampicon">'+esc(stOn?stp.icon:'🎯')+'</span><div><strong>第 '+(curStep+1)+' 站印章 · '+esc(stp.name)+'</strong><span class="stamphow">'+esc(stp.how)+'</span></div><span class="stampstate" id="stepStampState">'+(stOn?'✓ 已盖章':'完成本关小活动就自动集章')+'</span></div>';
    }
    h += '</header>';
    if(S.leader) h += leaderPanel(step);
    h += videoFeature(vid);
    h += '<div class="stepbody">'+stepContent(curStep)+'</div>';
    h += '<div class="stepnav"><button class="btn ghost" data-act="step-prev"'+(curStep===0?' disabled':'')+'>← 上一步</button>';
    h += '<button class="btn primary" data-act="step-next">'+(curStep===7?'完成，生成成果卡 →':'完成这一步，下一步 →')+'</button></div>';
    $('#view-step').innerHTML = h;
  }
"""
src = sub_once(r'  function renderStep\(\)\{.*?\n  \}\n\n  /\* ---------- result ---------- \*/', new_step + '\n  /* ---------- result ---------- */', src)

# 9) __lab exports
src = src.replace("    syncProgress:syncProgress, takeNewStamps:takeNewStamps, updateReadDock:updateReadDock, updateStepStampUI:updateStepStampUI\n",
                  "    syncProgress:syncProgress, takeNewStamps:takeNewStamps, updateReadDock:updateReadDock, updateStepStampUI:updateStepStampUI,\n    deepRounds:deepRounds, multiRounds:multiRounds, deepAnsweredCount:deepAnsweredCount, multiAnsweredCount:multiAnsweredCount\n")
assert 'deepRounds:deepRounds' in src

io.open(p, 'w', encoding='utf-8', newline='\n').write(src)
print('CORE PATCH OK', len(src), 'chars')
