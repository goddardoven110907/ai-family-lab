(function(){
  'use strict';
  var L = window.__lab, D = L.D, esc = L.esc;
  var KEY = 'ai_family_lab_camp_v1';
  var CAMP = D.camp || { days: [] };

  function fresh(){
    return {
      ver: 1, day: 1, done: {}, session: null, answers: {}, wrong: [],
      mastery: {}, useDone: {}, useRecord: {}, agreement: [false,false,false,false,false],
      selfEval: [-1,-1,-1,-1], muted: false, audience: 'child'
    };
  }
  function load(){
    var f = fresh();
    try{
      var raw = localStorage.getItem(KEY);
      if(!raw) return f;
      var o = JSON.parse(raw);
      if(!o || typeof o !== 'object') return f;
      for(var k in f){
        if(Object.prototype.hasOwnProperty.call(f, k) && Object.prototype.hasOwnProperty.call(o, k) && o[k] != null) f[k] = o[k];
      }
      if(typeof f.day !== 'number' || f.day < 1 || f.day > 14) f.day = 1;
      if(!f.done || typeof f.done !== 'object') f.done = {};
      if(!f.answers || typeof f.answers !== 'object') f.answers = {};
      if(!f.mastery || typeof f.mastery !== 'object') f.mastery = {};
      if(!Array.isArray(f.wrong)) f.wrong = [];
      if(!f.useDone || typeof f.useDone !== 'object') f.useDone = {};
      if(!f.useRecord || typeof f.useRecord !== 'object') f.useRecord = {};
      if(!Array.isArray(f.agreement) || f.agreement.length !== 5) f.agreement = [false,false,false,false,false];
      if(!Array.isArray(f.selfEval) || f.selfEval.length !== 4) f.selfEval = [-1,-1,-1,-1];
      if(['child','elder','adult'].indexOf(f.audience) < 0) f.audience = 'child';
      if(f.session && (typeof f.session !== 'object' || !f.session.day)) f.session = null;
      return f;
    }catch(e){ return f; }
  }
  var C = load();
  function save(){ try{ localStorage.setItem(KEY, JSON.stringify(C)); }catch(e){ if(!window.__saveWarned){ window.__saveWarned=1; if(L&&L.toast) L.toast('这台设备暂时存不了进度：这次照常能玩，但下次打开可能不保留记录。'); } } }

  function campDays(){ return (CAMP && CAMP.days) || []; }
  function dayData(n){
    var ds = campDays();
    for(var i=0;i<ds.length;i++) if(ds[i].day === n) return ds[i];
    return null;
  }
  function allQuestions(){
    var out = [];
    campDays().forEach(function(dd){
      (dd.lab.extraQuestions || []).forEach(function(q){ out.push({q:q, day:dd.day, kind:'lab'}); });
      (dd.judge || []).forEach(function(q){ out.push({q:q, day:dd.day, kind:'judge'}); });
      (dd.challenge || []).forEach(function(q){ out.push({q:q, day:dd.day, kind:'challenge'}); });
    });
    return out;
  }
  var QIDX = null;
  function qIndex(){
    if(QIDX) return QIDX;
    QIDX = {};
    allQuestions().forEach(function(x){ QIDX[x.q.id] = x; });
    return QIDX;
  }
  function qById(id){
    var idx = qIndex();
    return idx[id] ? idx[id].q : null;
  }
  function qPrompt(q){ return q.q || q.scene || ''; }

  function reviewFor(day){
    var picks = [];
    var offs = [1, 3, 7];
    for(var i=0;i<offs.length && picks.length<2;i++){
      var pd = day - offs[i];
      if(pd < 1) continue;
      var dd = dayData(pd);
      if(!dd) continue;
      var pool = (dd.lab.extraQuestions || []).concat(dd.judge || []);
      if(!pool.length) continue;
      var ordered = pool.filter(function(q){ return !(C.mastery[q.id] && C.mastery[q.id].mastered); });
      if(!ordered.length) ordered = pool;
      var pick = ordered[(day + i) % ordered.length];
      if(picks.indexOf(pick.id) < 0) picks.push(pick.id);
    }
    return picks;
  }

  function labQueue(day){
    var dd = dayData(day);
    if(!dd) return [];
    if(dd.challenge && dd.challenge.length) return dd.challenge.slice();
    var qs = (dd.lab.extraQuestions || []).slice();
    if(day === 13 && C.wrong.length){
      var have = {};
      qs.forEach(function(q){ have[q.id] = true; });
      var extra = [];
      for(var i=0;i<C.wrong.length && extra.length<6;i++){
        var wq = qById(C.wrong[i]);
        if(wq && !have[wq.id]){ have[wq.id] = true; extra.push(wq); }
      }
      qs = qs.concat(extra);
    }
    return qs;
  }
  function dayHasLab(day){
    var dd = dayData(day);
    if(!dd) return false;
    return !!(dd.lab.ref != null || (dd.challenge && dd.challenge.length) || (dd.lab.extraQuestions || []).length || (day === 13));
  }

  function ensureSession(day){
    if(!dayData(day)) day = 1;
    if(C.session && C.session.day === day && Array.isArray(C.session.seq)) return C.session;
    var dd = dayData(day);
    var seq = ['story'];
    var rq = reviewFor(day);
    if(rq.length) seq.push('review');
    if(dayHasLab(day)) seq.push('lab');
    seq.push('use');
    if((dd.judge || []).length) seq.push('judge');
    seq.push('done');
    C.session = {
      day: day, seq: seq, screen: seq[0], reviewIds: rq,
      labIds: labQueue(day).map(function(q){ return q.id; }),
      judgeIds: (dd.judge || []).map(function(q){ return q.id; }),
      qIdx: {}, doneAt: ''
    };
    save();
    return C.session;
  }
  function nextUnfinishedDay(){
    for(var d=1; d<=14; d++) if(!C.done[String(d)]) return d;
    return 14;
  }
  function doneDays(){
    var n = 0; for(var d=1; d<=14; d++) if(C.done[String(d)]) n++; return n;
  }
  function allDone(){ return doneDays() >= 14; }
  function todayDay(){
    if(C.session && C.session.day && C.session.screen !== 'done') return C.session.day;
    return C.day;
  }

  /* ---------------- answer / mastery ---------------- */
  function recordAnswer(qid, choice){
    var q = qById(qid);
    if(!q) return null;
    var correct = choice === q.answer;
    C.answers[qid] = { choice: choice, correct: correct, day: todayDay() };
    var dk = L.localDayKey();
    var m = C.mastery[qid] || { streak: 0, lastOkDay: '', recent: [], days: [], mastered: false };
    if(!Array.isArray(m.recent)) m.recent = [];
    if(!Array.isArray(m.days)) m.days = [];
    m.recent.push(correct);
    if(m.recent.length > 5) m.recent.shift();
    if(correct){
      if(m.lastOkDay !== dk){
        m.streak = (m.streak || 0) + 1;
        m.lastOkDay = dk;
        if(m.days.indexOf(dk) < 0) m.days.push(dk);
      }
      if(m.streak >= 3){
        var wi = C.wrong.indexOf(qid);
        if(wi >= 0) C.wrong.splice(wi, 1);
      }
    } else {
      m.streak = 0; m.lastOkDay = '';
      if(C.wrong.indexOf(qid) < 0) C.wrong.push(qid);
    }
    var okN = m.recent.filter(Boolean).length;
    m.mastered = (m.streak >= 3) && (m.days.length >= 2) && ((okN / m.recent.length) >= 0.8);
    C.mastery[qid] = m;
    save();
    return correct;
  }

  /* ---------------- state helpers ---------------- */
  var showMap = false;
  var hintOpen = {};
  var lastSpokenKey = '';
  var lastSpokenAge = 0;

  function curScreen(){ return C.session ? C.session.screen : 'story'; }
  function curSession(){ return C.session; }
  function currentQId(screen){
    var s = C.session; if(!s) return '';
    if(screen === 'review'){
      var i = s.qIdx.review || 0;
      return s.reviewIds[i] || '';
    }
    if(screen === 'lab' || screen === 'judge'){
      var ids = screen === 'lab' ? s.labIds : s.judgeIds;
      var j = s.qIdx[screen] || 0;
      return ids[j] || '';
    }
    return '';
  }
  function screenSpeech(){
    var s = C.session, dd = s ? dayData(s.day) : null;
    if(!s || !dd) return '';
    var screen = s.screen;
    if(screen === 'story'){
      var lines = (dd.story.lines || []).slice();
      return '第 ' + dd.day + ' 天，' + dd.title + '。' + lines.join('');
    }
    if(screen === 'review' || screen === 'lab' || screen === 'judge'){
      var qid = currentQId(screen);
      var q = qById(qid);
      if(!q) return '';
      var txt = qPrompt(q);
      var opts = q.options || [];
      for(var i=0;i<opts.length;i++) txt += '。' + (i === q.answer ? '' : '') + opts[i];
      var ans = C.answers[qid];
      if(ans && ans.choice != null){
        txt += '。' + (ans.correct ? '答对了。' : '再想想。正确答案是' + opts[q.answer] + '。') + (q.why || '');
      }
      return txt;
    }
    if(screen === 'use'){
      var u = dd.useTask || {};
      return '用 AI 任务：' + (u.title || '') + '。' + (u.steps || []).join('。') + '。' + (u.fallback || '');
    }
    if(screen === 'done'){
      return '第 ' + dd.day + ' 天完成了！' + '今天的印章已经盖好。';
    }
    return '';
  }

  /* ---------------- render: question card ---------------- */
  function qCard(q, kindLabel, idx, total){
    var s = C.session;
    var screen = curScreen();
    var qid = q.id;
    var ans = C.answers[qid];
    var used = (screen === 'review' || screen === 'lab' || screen === 'judge') && (s.qIdx[screen] || 0) === idx;
    var h = '<div class="campcard campq" data-qid="'+esc(qid)+'">';
    h += '<div class="campqmeta"><span class="campbadge">'+esc(kindLabel)+'</span>'+(total ? '<span class="campcount">第 '+(idx+1)+' / '+total+' 题</span>' : '')+'</div>';
    h += '<p class="campqtext">'+esc(qPrompt(q))+'</p>';
    h += '<div class="campqspeak"><button class="btn ghost small" data-cact="speak" data-text="'+esc(qPrompt(q))+'">🔊 读题</button></div>';
    h += '<div class="campopts">';
    (q.options || []).forEach(function(op, oi){
      var cls = 'campopt';
      if(ans && ans.choice === oi) cls += ' picked';
      if(ans && oi === q.answer) cls += ' right';
      if(ans && ans.choice === oi && ans.choice !== q.answer) cls += ' wrong';
      h += '<button class="'+cls+'" data-cact="answer" data-qid="'+esc(qid)+'" data-i="'+oi+'">'
        + '<span class="campoptno">'+String.fromCharCode(65 + oi)+'</span><span class="campoptxt">'+esc(op)+'</span>'
        + '<span class="campopt-say" data-cact="speak" data-text="'+esc(op)+'" role="button" aria-label="读这个选项">🔊</span></button>';
    });
    h += '</div>';
    h += '<div class="camphintrow"><button class="linkbtn" data-cact="hint" data-qid="'+esc(qid)+'">💡 听提示</button>';
    if(hintOpen[qid]) h += '<button class="linkbtn" data-cact="speak" data-text="'+esc(q.hint || '再想一想题目的意思。')+'">🔊 读提示</button>';
    h += '</div>';
    if(hintOpen[qid]) h += '<div class="camphint">'+esc(q.hint || '再读一遍题，找找关键字。')+'</div>';
    if(ans && ans.choice != null){
      var ok = ans.choice === q.answer;
      h += '<div class="campwhy'+(ok ? ' ok' : ' bad')+'"><strong>'+(ok ? '✓ 答对啦！' : '✗ 再想想～正确答案是「'+esc(q.options[q.answer])+'」')+'</strong> '+esc(q.why || '')+'</div>';
      h += '<div class="campactions"><button class="btn primary big" data-cact="next">继续 →</button></div>';
    }
    h += '</div>';
    return h;
  }

  /* ---------------- render screens ---------------- */
  function renderStory(dd){
    var h = '<div class="campcard campstory">';
    h += '<div class="campqmeta"><span class="campbadge">故事 · 5 分钟</span><span class="campcount">第 '+dd.day+' / 14 天</span></div>';
    h += '<h2 class="campdaytitle">'+esc(dd.title)+'</h2>';
    var vd = dd.story.videoId ? L.videoData(dd.story.videoId) : null;
    if(vd){
      h += '<div class="campvideo"><video id="camp-video-'+esc(vd.id)+'" controls playsinline preload="metadata" poster="'+esc(vd.poster)+'" src="'+esc(vd.mp4)+'"></video>';
      h += '<p class="small">动画约 '+Math.round(vd.duration||26)+' 秒，可以直接看，也可以不看，听下面的故事。</p></div>';
    }
    h += '<div class="campstorylines">';
    (dd.story.lines || []).forEach(function(ln){
      h += '<p class="campstoryline">'+esc(ln)+'<button class="campsay" data-cact="speak" data-text="'+esc(ln)+'" aria-label="读这一句">🔊</button></p>';
    });
    h += '</div>';
    h += '<div class="campactions"><button class="btn primary big" data-cact="next">我听完了，继续 →</button></div>';
    h += '</div>';
    return h;
  }
  function renderQuestionScreen(dd, screen){
    var s = C.session;
    var label = screen === 'review' ? '复习' : (screen === 'lab' ? '背后逻辑实验 · 15 分钟' : '判断卡 · 5 分钟');
    var ids = screen === 'review' ? s.reviewIds : (screen === 'lab' ? s.labIds : s.judgeIds);
    var idx = s.qIdx[screen] || 0;
    var qid = ids[idx];
    if(!qid){
      return '<div class="campcard"><p class="campqtext">这一段完成啦。</p><div class="campactions"><button class="btn primary big" data-cact="next">继续 →</button></div></div>';
    }
    var q = qById(qid);
    if(!q) return '<div class="campcard"><p class="campqtext">题目走丢了。</p><div class="campactions"><button class="btn primary big" data-cact="next">继续 →</button></div></div>';
    var h = '';
    if(screen === 'lab'){
      var ref = dd.lab ? dd.lab.ref : null;
      if(ref != null && L.stepContent){
        if(ref === 3) L.S.llmTab = (dd.day === 5) ? 'hall' : 'guess';
        L.initTempForStep(ref);
        var stage = (D.route60 || [])[ref] || {};
        h += '<details class="campold" open><summary>🧪 先动手玩一玩：'+esc(stage.title || ('第 '+(ref+1)+' 站'))+'</summary><div class="campoldbody">'+L.stepContent(ref)+'</div></details>';
      }
      if(dd.challenge && dd.challenge.length) label = '结营挑战 · 10 题';
      else if(idx >= (dd.lab.extraQuestions || []).length) label = '错题重练';
    }
    var src = qIndex()[qid];
    var srcTag = '';
    if(screen === 'review' && src && src.day) srcTag = '复习 · 第 ' + src.day + ' 天';
    h += qCard(q, srcTag || label, idx, ids.length);
    return h;
  }
  function renderUse(dd){
    var u = dd.useTask || {};
    var done = !!C.useDone[String(dd.day)];
    var rec = C.useRecord[String(dd.day)] || '';
    var h = '<div class="campcard campusecard">';
    h += '<div class="campqmeta"><span class="campbadge">用 AI 任务 · 5 分钟</span><span class="campcount">第 '+dd.day+' / 14 天</span></div>';
    h += '<h2 class="campsechead">'+esc(u.title || '真实任务')+'</h2>';
    h += '<ol class="campsteps">';
    (u.steps || []).forEach(function(st){ h += '<li>'+esc(st)+'</li>'; });
    h += '</ol>';
    if(u.script){
      h += '<div class="camptalk"><span class="camptalklabel">照读这句</span><p>「'+esc(u.script)+'」</p><button class="btn ghost small" data-cact="speak" data-text="'+esc(u.script)+'">🔊 读给我听</button></div>';
    }
    if(u.fallback){
      h += '<details class="campfallback"><summary>没有设备也能做</summary><p>'+esc(u.fallback)+'</p></details>';
    }
    h += '<label class="campreclabel">写一句我做了什么（可不写）</label>';
    h += '<input class="camprecinput" type="text" data-cinput="userecord" data-day="'+dd.day+'" value="'+esc(rec)+'" placeholder="比如：我找到了红绿灯的规则">';
    h += '<div class="campactions campusecheckrow">';
    h += '<button class="btn '+(done ? 'primary' : 'ghost')+' big" data-cact="usecheck" data-day="'+dd.day+'">'+(done ? '✓ 已勾：'+esc(u.doneLabel || '我做好了') : '□ 我做好了（点一下勾上）')+'</button>';
    h += '</div>';
    h += '<div class="campactions"><button class="btn primary big" data-cact="next"'+(done ? '' : ' disabled')+'>下一段 →</button></div>';
    h += '</div>';
    return h;
  }
  function renderDone(dd){
    var s = C.session;
    var h = '<div class="campcard campdone">';
    h += '<div class="campstampbig" aria-hidden="true">🎖</div>';
    h += '<h2 class="campdaytitle">第 '+dd.day+' 天完成！</h2>';
    h += '<p class="campqtext">'+esc(dd.parentCard ? '今天的判断卡都做完了。' : '')+'</p>';
    h += '<p class="campdonetip">日章已盖好，已解锁 '+(dd.day < 14 ? '第 '+(dd.day+1)+' 天' : '结营证书')+'。</p>';
    if(dd.certificate){
      var se = dd.selfEval || [];
      h += '<div class="campcert">';
      h += '<div class="campcerttitle">结业证书</div>';
      h += '<p class="campcertline">兹证明 ______ 同学 / 长辈</p>';
      h += '<p class="campcertline">完成「14 天 AI 成长营」全部 14 天学习：</p>';
      h += '<p class="campcertline small">懂规则、会分辨、会核实、会给 AI 下指令。</p>';
      h += '<p class="campcertdate">小AI学问家 · '+esc(L.localDayKey())+'</p>';
      h += '<div class="campactions no-print"><button class="btn ghost" data-cact="printer">🖨 打印证书</button></div>';
      h += '</div>';
      h += '<div class="campselfeval"><h3>结营自评 4 问</h3>';
      se.forEach(function(q, i){
        h += '<div class="campse"><p>'+esc(q.q)+'</p><div class="campseopts">';
        (q.options || []).forEach(function(op, oi){
          h += '<button class="campseopt'+(C.selfEval[i] === oi ? ' on' : '')+'" data-cact="selfeval" data-i="'+i+'" data-v="'+oi+'">'+esc(op)+'</button>';
        });
        h += '</div></div>';
      });
      h += '</div>';
    }
    h += '<div class="campactions">';
    if(dd.day < 14) h += '<button class="btn primary big" data-cact="nextday" data-day="'+(dd.day+1)+'">明天继续：第 '+(dd.day+1)+' 天 →</button>';
    h += '<button class="btn ghost big" data-cact="home">🏠 回首页</button>';
    h += '</div>';
    h += '</div>';
    return h;
  }
  function renderMap(){
    var h = '<div class="campcard campmap">';
    h += '<div class="campqmeta"><span class="campbadge">14 天地图</span><span class="campcount">已完成 '+doneDays()+' / 14 天</span></div>';
    h += '<h2 class="campdaytitle">每天 30 分钟，一天一关</h2>';
    h += '<p class="campentrysub">成长营是主线，营里的实验会带你玩对应的 8 站；8 站地图也可以单独自由逛。</p>';
    h += '<div class="campmapgrid">';
    campDays().forEach(function(dd){
      var d = dd.day;
      var done = !!C.done[String(d)];
      var unlocked = done || d <= C.day + 1;
      var cls = 'campdaycell' + (done ? ' done' : '') + (d === C.day ? ' today' : '') + (unlocked ? '' : ' locked');
      h += '<button class="'+cls+'" data-cact="open-day" data-day="'+d+'"'+(unlocked ? '' : ' disabled')+'>';
      h += '<span class="campdayno">第 '+d+' 天</span>';
      h += '<span class="campdayico" aria-hidden="true">'+(done ? '✅' : (unlocked ? '🎯' : '🔒'))+'</span>';
      h += '<strong>'+esc(dd.title)+'</strong>';
      h += '<span class="campdaystate">'+(done ? '已完成' : (d === C.day ? '今天' : (unlocked ? (d < C.day ? '可重玩' : '可提前玩下一天') : '完成前一天解锁')))+' </span>';
      h += '</button>';
    });
    h += '</div>';
    h += '<div class="campactions"><button class="btn primary big" data-cact="home">🏠 回首页</button></div>';
    h += '</div>';
    return h;
  }

  function speechRate(){ return C.audience === 'elder' ? 0.72 : (C.audience === 'child' ? 0.95 : 1.0); }
  function autoSpeak(key, text){
    if(C.muted || !text) return;
    var age = Date.now();
    if(key === lastSpokenKey && age - lastSpokenAge < 800) return;
    lastSpokenKey = key; lastSpokenAge = age;
    if(L.speak) L.speak(text, speechRate());
  }
  function voiceNoteText(){
    if(!L.speechReady || !L.speechReady()) return '这台设备不能自动朗读：可以请家人读，或者点每题旁边的 🔊 再试。';
    if(!L.readHasChineseVoice || !L.readHasChineseVoice()) return '没有检测到中文朗读语音：可以请家人读，或者点 🔇 关掉提示。';
    return '';
  }

  function renderCamp(){
    var vc = document.getElementById('view-camp');
    if(!vc) return;
    // 同步顶栏模式到成长营受众（family 不覆盖成长营自己的选择）
    if(L.S && (L.S.mode === 'elder' || L.S.mode === 'adult' || L.S.mode === 'child') && C.audience !== L.S.mode){
      C.audience = L.S.mode; save();
    }
    vc.className = 'view aud-' + C.audience;
    if(showMap){ vc.innerHTML = campChrome(renderMap()); afterCampRender('map|' + C.audience, '14 天地图。' + doneDays() + ' 天完成。'); return; }
    var day = (C.session && C.session.day) ? C.session.day : C.day;
    var s = ensureSession(day);
    var dd = dayData(s.day) || campDays()[0];
    if(!dd){ vc.innerHTML = '<div class="panel">成长营数据还没有准备好。</div>'; return; }
    var screen = s.screen;
    var body = '';
    if(screen === 'story') body = renderStory(dd);
    else if(screen === 'review' || screen === 'lab' || screen === 'judge') body = renderQuestionScreen(dd, screen);
    else if(screen === 'use') body = renderUse(dd);
    else body = renderDone(dd);
    if(screen === 'done'){
      if(!C.done[String(dd.day)]){
        C.done[String(dd.day)] = true;
        if(dd.day >= C.day && dd.day < 14) C.day = dd.day + 1;
        save();
      }
      // 回到首页按钮文字更新由下面 chrome 处理
    }
    vc.innerHTML = campChrome(body);
    var qid = currentQId(screen);
    var ans = qid ? C.answers[qid] : null;
    var k = [dd.day, screen, qid || '', ans && ans.choice != null ? 'a' + ans.choice : '', C.audience].join('|');
    afterCampRender(k, screenSpeech());
  }
  function afterCampRender(key, text){
    var fb = document.getElementById('campVoiceFb');
    if(fb){
      var note = voiceNoteText();
      fb.textContent = note;
      fb.classList.toggle('hidden', !note);
    }
    if(text) autoSpeak(key, text);
  }
  function campChrome(body){
    var day = (C.session && C.session.day) ? C.session.day : C.day;
    var dd = dayData(day) || {};
    var s = ensureSession(day);
    var screen = showMap ? 'map' : s.screen;
    var phaseNames = { story: '① 故事', review: '复习', lab: '② 实验', use: '③ 用 AI', judge: '④ 判断卡', done: '完成' };
    var old = D.done; void old;
    var h = '<div class="campwrap">';
    h += '<div class="campbar no-print">';
    h += '<button class="btn ghost small" data-cact="home">← 首页</button>';
    h += '<div class="camptitlebar"><span class="camplogo">🎓</span><span class="camptitle">14 天 AI 成长营</span></div>';
    h += '<div class="campbartools">';
    h += '<button class="btn ghost small'+(C.muted ? ' on' : '')+'" data-cact="mute" aria-pressed="'+(C.muted ? 'true' : 'false')+'">'+(C.muted ? '🔇 已静音' : '🔊 会自动读')+'</button>';
    h += '<button class="btn ghost small" data-cact="map">🗺 地图</button>';
    h += '</div></div>';
    h += '<div class="campaudbar no-print" role="group" aria-label="选择谁在玩"><span class="campaudlabel">谁在玩：</span>';
    [['child','小朋友'],['elder','长辈'],['adult','成人']].forEach(function(p){
      h += '<button class="campaudbtn'+(C.audience === p[0] ? ' on' : '')+'" data-cact="aud" data-aud="'+p[0]+'" aria-pressed="'+(C.audience === p[0] ? 'true' : 'false')+'">'+p[1]+'</button>';
    });
    h += '</div>';
    if(!showMap){
      var seq = s.seq || [];
      h += '<div class="campprogress no-print" aria-label="今日进度">';
      seq.forEach(function(sc, i){
        var cur = sc === screen;
        var past = i < seq.indexOf(screen);
        h += '<span class="campprog'+(cur ? ' cur' : '')+(past ? ' past' : '')+'">'+esc(phaseNames[sc] || sc)+'</span>';
      });
      h += '<span class="campprogday">第 '+day+' / 14 天</span></div>';
      h += '<div id="campVoiceFb" class="campvoicefb hidden" role="status" aria-live="polite"></div>';
    } else {
      h += '<div id="campVoiceFb" class="campvoicefb hidden" role="status" aria-live="polite"></div>';
    }
    h += '<div id="campBody" class="campbody">'+body+'</div>';
    // 家长卡独立入口
    if(!showMap){
      var pdd = dayData(day) || {};
      h += '<div class="campfoot no-print"><button class="linkbtn" data-cact="parent" data-day="'+day+'">👨‍👩‍👧 家长卡（每天 5 分钟复盘 · 大人点这里）</button>';
      h += '<button class="linkbtn" data-cact="reset">重新开始成长营</button></div>';
      void pdd;
    }
    h += '<div id="campOverlay" class="campoverlay hidden" role="dialog" aria-modal="true"><div class="campdialog"><div class="campdialoghead"><strong id="campOvTitle"></strong><button class="btn ghost small" data-cact="closeoverlay">关闭 ✕</button></div><div id="campOvBody" class="campdialogbody"></div></div></div>';
    h += '</div>';
    return h;
  }
  function openParent(day){
    var dd = dayData(day || todayDay());
    var ov = document.getElementById('campOverlay');
    if(!ov || !dd) return;
    document.getElementById('campOvTitle').textContent = '第 ' + dd.day + ' 天 · 家长卡';
    document.getElementById('campOvBody').innerHTML = '<p class="campParentQ">'+esc(dd.parentCard || '')+'</p>'
      + '<p class="small">这一页只给家长看，孩子不点开也能完成今天的全部内容。可以问孩子今天做的那道判断卡，听他说说为什么。</p>'
      + (dd.day === 13 ? '<div class="campagree"><h4>我家 AI 约定（可勾选）</h4>' + (CAMP.agreementOptions || []).map(function(a, i){
          return '<label class="campagreeitem"><input type="checkbox" data-cagreement="'+i+'"'+(C.agreement[i] ? ' checked' : '')+'>'+esc(a)+'</label>';
        }).join('') + '</div>' : '');
    ov.classList.remove('hidden');
  }
  function closeOverlay(){
    var ov = document.getElementById('campOverlay');
    if(ov) ov.classList.add('hidden');
  }
  function campHomeHTML(){
    if(!campDays().length) return '';
    var day = todayDay();
    var dd = dayData(day) || {};
    var all = allDone();
    var h = '<section class="panel campentry" aria-label="14 天 AI 成长营入口">';
    h += '<div class="campentryhead"><span class="campentrykicker">14 天 AI 成长营 · 小学生和长辈都能自己玩</span>';
    h += '<span class="campentrycount">已完成 '+doneDays()+' / 14 天</span></div>';
    h += '<h2 class="campentrytitle">'+(all ? '14 天全部完成 🎉' : '今天第 '+day+' 天：'+esc(dd.title || ''))+'</h2>';
    h += '<p class="campentrysub">'+(all ? '可以重玩任意一天，或者打印你的结业证书。' : '每天约 30 分钟 · 全程语音朗读 · 一屏一步 · 不用家长陪也能玩')+'</p>';
    h += '<div class="campentrycta">';
    h += '<button class="btn primary big campstartbtn" data-cact="camp-open"'+(all ? ' data-day="14"' : '')+'>'+(all ? '看结营证书 / 重玩 →' : '进入今天第 '+day+' 天 →')+'</button>';
    h += '<button class="btn ghost" data-cact="camp-map">看 14 天地图</button>';
    h += '</div>';
    h += '<p class="campentryaud">入口：小朋友（大按钮 + 自动朗读）· 长辈（大字慢读）· 成人（完整解析），进去后右上角可切换。</p>';
    h += '</section>';
    return h;
  }

  /* ---------------- actions ---------------- */
  function openToday(){
    showMap = false;
    var day = todayDay();
    C.session = null;
    ensureSession(day);
    L.view = 'camp';
    L.render();
  }
  function openDay(day){
    if(!dayData(day)) return;
    var unlocked = !!C.done[String(day)] || day <= C.day + 1;
    if(!unlocked) return;
    showMap = false;
    C.session = null;
    ensureSession(day);
    L.view = 'camp';
    L.render();
  }
  function openMap(){
    showMap = true;
    L.view = 'camp';
    L.render();
  }
  function advance(){
    var s = C.session; if(!s) return;
    var screen = s.screen;
    if(screen === 'story'){ s.screen = s.seq[s.seq.indexOf('story') + 1] || 'done'; save(); L.render(); return; }
    if(screen === 'review' || screen === 'lab' || screen === 'judge'){
      var ids = screen === 'review' ? s.reviewIds : (screen === 'lab' ? s.labIds : s.judgeIds);
      var idx = s.qIdx[screen] || 0;
      var qid = ids[idx];
      var ans = qid ? C.answers[qid] : null;
      if(qid && (!ans || ans.choice == null)){ L.toast ? L.toast('先选一个答案吧') : 0; return; }
      if(idx + 1 < ids.length){ s.qIdx[screen] = idx + 1; }
      else { s.screen = s.seq[s.seq.indexOf(screen) + 1] || 'done'; }
      save(); L.render(); return;
    }
    if(screen === 'use'){
      if(!C.useDone[String(s.day)]){ return; }
      s.screen = s.seq[s.seq.indexOf('use') + 1] || 'done';
      save(); L.render(); return;
    }
  }
  function campReset(){
    var keepMuted = C.muted;
    var aud = C.audience;
    C = fresh(); C.muted = keepMuted; C.audience = aud;
    save(); showMap = false; hintOpen = {}; lastSpokenKey = '';
    if(L.view === 'camp') L.render(); else L.render();
  }
  function setAudience(aud){
    if(['child','elder','adult'].indexOf(aud) < 0) return;
    C.audience = aud; save();
    if(L.S){ L.S.mode = aud; L.save(); }
    L.render();
  }

  document.addEventListener('click', function(e){
    var el = e.target && e.target.closest ? e.target.closest('[data-cact]') : null;
    if(!el || el.disabled) return;
    // 选项里的 🔊 小按钮：只读，不触发选项作答
    if(el.classList.contains('campopt-say')){
      e.preventDefault(); e.stopPropagation();
      if(L.speak) L.speak(el.getAttribute('data-text') || '', speechRate());
      return;
    }
    var act = el.getAttribute('data-cact');
    try{
      if(act === 'camp-open'){
        if(el.getAttribute('data-day')) openDay(parseInt(el.getAttribute('data-day'), 10) || 14);
        else openToday();
      }
      else if(act === 'camp-map' || act === 'map'){ openMap(); }
      else if(act === 'open-day'){ openDay(parseInt(el.getAttribute('data-day'), 10) || 1); }
      else if(act === 'next'){ advance(); }
      else if(act === 'answer'){
        var qid = el.getAttribute('data-qid');
        var choice = parseInt(el.getAttribute('data-i'), 10);
        var s = C.session;
        if(!qid || !s || !qid) return;
        // 只允许当前屏幕当前题作答，防止旧 DOM 误答
        if(currentQId(s.screen) !== qid) return;
        recordAnswer(qid, choice);
        lastSpokenKey = '';
        L.render();
      }
      else if(act === 'hint'){
        var hq = el.getAttribute('data-qid');
        hintOpen[hq] = !hintOpen[hq];
        var q = qById(hq);
        if(hintOpen[hq] && q && L.speak) L.speak(q.hint || '再读一遍题目，找找关键字。', speechRate());
        L.render();
      }
      else if(act === 'speak'){
        if(L.speak) L.speak(el.getAttribute('data-text') || '', speechRate());
      }
      else if(act === 'mute'){
        C.muted = !C.muted; save(); L.render();
      }
      else if(act === 'aud'){
        setAudience(el.getAttribute('data-aud'));
      }
      else if(act === 'usecheck'){
        var d = el.getAttribute('data-day');
        C.useDone[d] = !C.useDone[d]; save();
        L.render();
      }
      else if(act === 'selfeval'){
        var si = parseInt(el.getAttribute('data-i'), 10);
        var sv = parseInt(el.getAttribute('data-v'), 10);
        if(si >= 0 && si < 4){ C.selfEval[si] = sv; save(); L.render(); }
      }
      else if(act === 'nextday'){
        var nd = parseInt(el.getAttribute('data-day'), 10);
        openDay(nd);
      }
      else if(act === 'home'){
        showMap = false; L.view = 'home'; L.render();
      }
      else if(act === 'parent'){ openParent(parseInt(el.getAttribute('data-day'), 10) || todayDay()); }
      else if(act === 'closeoverlay'){ closeOverlay(); }
      else if(act === 'printer'){ try{ window.print(); }catch(_e){} }
      else if(act === 'reset'){
        if(window.confirm('清空成长营的进度，从第 1 天重新开始？')) campReset();
      }
    }catch(err){
      try{ console.error(err); }catch(_e){}
      if(L.toast) L.toast('这一步出了点小问题：' + (err && err.message ? err.message : err));
    }
  });

  document.addEventListener('input', function(e){
    var el = e.target;
    if(!el || !el.getAttribute) return;
    if(el.getAttribute('data-cinput') === 'userecord'){
      var d = el.getAttribute('data-day');
      C.useRecord[String(d)] = el.value;
      save();
    }
  });
  document.addEventListener('change', function(e){
    var el = e.target;
    if(!el || !el.getAttribute) return;
    var ag = el.getAttribute('data-cagreement');
    if(ag != null){
      var i = parseInt(ag, 10);
      if(i >= 0 && i < 5){ C.agreement[i] = !!el.checked; save(); }
    }
  });

  L.campHomeHTML = campHomeHTML;
  L.renderCamp = renderCamp;
  L.campScreenText = screenSpeech;
  L.camp = {
    get state(){ return C; },
    save: save,
    openToday: openToday,
    openDay: openDay,
    openMap: openMap,
    reset: campReset,
    dayData: dayData,
    question: qById,
    answer: recordAnswer,
    screen: curScreen,
    todayDay: todayDay,
    doneDays: doneDays,
    reviewFor: reviewFor,
    labQueue: labQueue,
    speechRate: speechRate
  };
})();
