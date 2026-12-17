(function(){
  'use strict';
  var L = window.__lab;
  var D = L.D;
  var esc = L.esc;

  var toastTimer = null;
  function toastOverlap(tr, vr){
    return !(tr.right < vr.left || tr.left > vr.right || tr.bottom < vr.top || tr.top > vr.bottom);
  }
  function visibleVideoRects(){
    var out = [], nodes = document.querySelectorAll('video, .videofeature');
    for(var i=0;i<nodes.length;i++){
      var r = nodes[i].getBoundingClientRect();
      if(r.width > 0 && r.height > 0 && r.bottom > 0 && r.top < window.innerHeight) out.push(r);
    }
    return out;
  }
  // On narrow screens keep the toast clear of any visible animation player/controls.
  function placeToast(t){
    t.classList.remove('toast-top');
    t.style.top = '';
    t.style.bottom = '';
    if(window.innerWidth > 640) return;
    var vids = visibleVideoRects();
    if(!vids.length) return;
    var h = t.offsetHeight || 44;
    var W = window.innerWidth, H = window.innerHeight;
    var tw = t.offsetWidth || Math.min(360, W - 24);
    var cands = [12, H - 96 - h];
    for(var i=0;i<vids.length;i++){
      cands.push(vids[i].top - h - 10);
      cands.push(vids[i].bottom + 10);
    }
    var best = null;
    for(var c=0;c<cands.length;c++){
      var top = Math.round(cands[c]);
      if(top < 8 || top + h > H - 8) continue;
      var tr = {left:(W - tw)/2, right:(W + tw)/2, top:top, bottom:top + h};
      var hit = false;
      for(var j=0;j<vids.length;j++){
        if(toastOverlap(tr, vids[j])){ hit = true; break; }
      }
      if(!hit){ best = top; break; }
    }
    if(best === null) best = 8;
    if(best <= 24) t.classList.add('toast-top');
    t.style.top = best + 'px';
    t.style.bottom = 'auto';
  }
  function toast(msg){
    var t = document.getElementById('toast');
    if(!t){
      t = document.createElement('div');
      t.id = 'toast';
      t.setAttribute('role', 'status');
      t.setAttribute('aria-live', 'polite');
      document.body.appendChild(t);
    }
    t.textContent = msg;
    t.className = 'show';
    placeToast(t);
    if(toastTimer) clearTimeout(toastTimer);
    toastTimer = setTimeout(function(){
      t.className = '';
      t.classList.remove('toast-top');
      t.style.top = '';
      t.style.bottom = '';
    }, 2800);
  }

  function fallbackCopy(txt){
    var ta = document.createElement('textarea');
    ta.value = txt;
    ta.style.position = 'fixed';
    ta.style.top = '0';
    ta.style.opacity = '0';
    document.body.appendChild(ta);
    ta.focus();
    ta.select();
    var ok = false;
    try{ ok = document.execCommand('copy'); }catch(e){}
    document.body.removeChild(ta);
    toast(ok ? '已复制' : '复制不了，请手动选中文字');
  }
  function copyText(txt){
    try{
      if(navigator.clipboard && navigator.clipboard.writeText){
        navigator.clipboard.writeText(txt).then(function(){ toast('已复制'); }, function(){ fallbackCopy(txt); });
        return;
      }
    }catch(e){}
    fallbackCopy(txt);
  }

  var READ_FALLBACK_TEXT = '没有检测到中文朗读语音：点朗读后如果没有声音，请家人读这一页，或换一台有中文语音的设备。';
  function readHasChineseVoice(){
    try{
      var vs = window.speechSynthesis && window.speechSynthesis.getVoices ? window.speechSynthesis.getVoices() : [];
      for(var i=0;i<vs.length;i++){
        var lang = String(vs[i].lang || '').toLowerCase();
        if(lang === 'zh' || lang.indexOf('zh-') === 0 || lang.indexOf('zh_') === 0) return true;
      }
    }catch(e){}
    return false;
  }
  function showReadFallback(msg){
    var el = document.getElementById('readFallback');
    if(!el) return;
    el.textContent = msg || READ_FALLBACK_TEXT;
    el.classList.remove('hidden');
  }
  function updateReadFallback(){
    var el = document.getElementById('readFallback');
    if(!el) return;
    if(!('speechSynthesis' in window) || typeof SpeechSynthesisUtterance !== 'function'){
      el.textContent = '这台设备不支持朗读：请家人读这一页。';
      el.classList.remove('hidden');
      return;
    }
    if(readHasChineseVoice()){
      el.classList.add('hidden');
      el.textContent = '';
    } else if(el.classList.contains('hidden') || !el.textContent){
      el.textContent = READ_FALLBACK_TEXT;
      el.classList.remove('hidden');
    }
  }
  function speak(txt){
    if(!txt){ toast('这一页还没有可朗读的内容'); return false; }
    if(!('speechSynthesis' in window) || typeof SpeechSynthesisUtterance !== 'function'){
      showReadFallback('这台设备不支持朗读：请家人读这一页。');
      toast('这台设备不能朗读，请家人读出来');
      return false;
    }
    if(!readHasChineseVoice()) showReadFallback(READ_FALLBACK_TEXT);
    try{
      window.speechSynthesis.cancel();
      var u = new SpeechSynthesisUtterance(txt);
      u.lang = 'zh-CN';
      u.rate = L.S.mode === 'elder' ? 0.8 : 0.95;
      window.speechSynthesis.speak(u);
      return true;
    }catch(e){
      showReadFallback('朗读没打开：请家人读这一页。');
      toast('朗读没打开，请家人读出来');
      return false;
    }
  }

  function clean(s){ return String(s == null ? '' : s).replace(/\s+/g, ' ').trim(); }
  function collectTexts(sel){
    var nodes = L.$all(sel), out = [];
    for(var i=0;i<nodes.length;i++){
      var t = clean(nodes[i].textContent);
      if(t && out.indexOf(t) < 0) out.push(t);
    }
    return out;
  }
  function pageReadText(){
    var s = L.S;
    var parts = [];
    function push(t){ t = clean(t); if(t && parts.indexOf(t) < 0) parts.push(t); }
    function texts(sel){ collectTexts(sel).forEach(push); }
    if(L.view === 'home'){
      push('家庭 AI 实验室。像学一门语言一样，人和 AI 的第一句话。');
      push('当前入口：' + (L.MODE_NAME[s.mode] || s.mode) + '。');
      push('探索地图，已完成 ' + L.doneCount() + ' / 8 站，已集 ' + L.stampCount() + ' / 8 枚印章。从哪一站开始都行，不规定顺序，也不用赶时间。');
      push('想听某一站的要点，点开那一站，再按朗读本页。');
      var ov = L.videoData ? L.videoData('overview') : null;
      if(ov && !(s.videoSkipped && s.videoSkipped.overview)) push('开场有一段预置演示动画《' + ov.title + '》，点一下才会播放，不自动出声，也可以跳过。');
      push('今天的灵感签：' + L.sparkItems()[L.sparkIndex()]);
      var Q = L.quizItems();
      if(Q.length){
        var q = Q[L.quizIndex()];
        push('每日小侦探：' + q.q);
        if(q.options && q.options.length) push('选项：' + q.options.join('；') + '。');
      }
      push('我的发现册，已收集 ' + L.earnedBadges().length + ' 枚徽章，' + L.stampCount() + ' 枚探索印章。');
    } else if(L.view === 'step'){
      var n = L.curStep, step = D.route60[n];
      push('第 ' + (n+1) + ' 站，' + step.title + '。' + (step.chapter || '') + '。');
      if(s.leader) push('带领者提示：' + step.line);
      texts('#view-step .stepbody .lead');
      if(n === 0){
        push('我们家想让 AI 帮忙的一件事：' + ((s.familyProblem || '').trim() || '还没有填写。没关系，想到了随时回来写。'));
      } else if(n === 1){
        var seq = L.temp.tlSeq || [];
        push(seq.length >= D.timelineCards.length ? '时间线已经排对啦。' : '时间线已经排了 ' + seq.length + ' 张，还没排完也没关系。');
        push('AI 不只聊天：' + D.aiElsewhere.map(function(a){ return a.name; }).join('、') + '。');
      } else if(n === 2){
        texts('#view-step .stepbody .callout');
      } else if(n === 3){
        texts('#view-step .stepbody .prefix, #view-step .stepbody .nwmeta, #view-step .stepbody .callout, #view-step .stepbody .tempstate');
      } else if(n === 4){
        texts('#view-step .stepbody .panel h3, #view-step .stepbody .aibubble p, #view-step .stepbody .factcard p');
        push('核实三问：' + D.hallucination.verifyQuestions.map(function(v){ return v.q; }).join(' '));
      } else if(n === 5){
        var M = (D.magicLab && D.magicLab.items) || [];
        var lit = 0;
        M.forEach(function(it){ if(s.magicTried && s.magicTried[it.n]) lit++; });
        push('魔法口令大挑战：已点亮 ' + lit + ' / ' + M.length + ' 句。');
        M.forEach(function(it){
          if(s.magicTried && s.magicTried[it.n]) push(it.icon + it.title + '：' + it.win);
        });
        (D.advancedSentenceCards || []).forEach(function(c){ push('进阶句型 · ' + c.action + '：' + c.template); });
        if((s.sentencePractice || '').trim()) push('我写下的句子：' + s.sentencePractice);
      } else if(n === 6){
        var cards = (D.taskLab && D.taskLab.cards) || [];
        var cur = null;
        for(var ci=0; ci<cards.length; ci++) if(cards[ci].id === (s.task && s.task.cardId || (cards[0] && cards[0].id))) cur = cards[ci];
        if(!cur && cards.length) cur = cards[0];
        if(cur){
          push('家庭任务卡：' + cur.title + '。' + cur.question);
          if(s.task && s.task.viewed) push('预置演示 AI 回答：' + cur.answer);
          var ck = (s.task && s.task.checks) || [];
          push('核实三问：' + cur.checks.map(function(c, i){ return c.label + (ck[i] ? '，已核实' : ''); }).join('；'));
          if(s.task && s.task.decision) push('我们的决定：' + ({use:'采用这个方案', verify:'先核实再决定', reject:'不采用'}[s.task.decision] || ''));
        }
        push(L.projSentence());
        push('还没填完也没关系，想到再回来补全。');
      } else if(n === 7){
        var eps = (D.theater && D.theater.episodes) || [];
        var ti = L.temp.theaterIdx || 0;
        if(ti >= eps.length) ti = 0;
        var ep = eps[ti];
        var ansN0 = L.theaterAnsweredCount ? L.theaterAnsweredCount(s) : 0;
        var okN0 = L.theaterCorrectCount ? L.theaterCorrectCount(s) : 0;
        push('判断小剧场：已答 ' + ansN0 + ' / ' + eps.length + ' 集，答对 ' + okN0 + ' 集。答完 3 集就自动盖约定守护章；5 集全对解锁小剧场通关徽章。');
        if(ep){
          push('这一集：' + ep.title + '。' + ep.scene);
          if(s.theater && Object.prototype.hasOwnProperty.call(s.theater, ep.id)){
            var chosen = ep.options[s.theater[ep.id]];
            if(chosen) push('这一集的选择：' + chosen.reply + ' ' + ep.why);
          } else {
            push('选项：' + ep.options.map(function(o){ return o.text; }).join('；') + '。');
          }
        }
        D.agreement.forEach(function(a, i){ push((s.agreement[i] ? '已勾选：' : '未勾选：') + a); });
      }
      var stp = L.stampByStation ? L.stampByStation(n) : null;
      if(stp) push('第 ' + (n+1) + ' 站印章：' + (L.stamps()[n] ? '已集章' : '待集章') + '，' + stp.name + '。');
      texts('#view-step .stepbody .takeaway');
      if(n === 2) texts('#view-step .stepbody .verdict');
    } else if(L.view === 'result'){
      push('家庭 AI 实验室成果卡。已完成 ' + L.doneCount() + ' / 8 站，已集 ' + L.stampCount() + ' / 8 枚探索印章。');
      var fp = (s.familyProblem || '').trim();
      push('我们开场写下的家庭问题：' + (fp || '还没写，随时可以回第一站补。'));
      push('现在回头看：这件事，哪些能让 AI 帮忙，哪一步一定要核实？');
      texts('#printSheet .gains li');
      push(L.projSentence());
      D.sentenceCards.forEach(function(c){ push(c.action + '：' + c.template); });
      D.agreement.forEach(function(a, i){ push((s.agreement[i] ? '已同意：' : '未勾选：') + a); });
      push('我的发现册，已收集 ' + L.earnedBadges().length + ' 枚徽章。');
      if(L.stampCount() >= 8) push('毕业卡已解锁：小小 AI 探索者。你已经和团团、蓝蓝一起走完八个探索站，这张卡可以打印出来。');
      else push('毕业卡还差 ' + (8 - L.stampCount()) + ' 枚印章，慢慢来。');
    } else if(L.view === 'print'){
      push('可打印的 A4 家庭卡：时间线卡、句型卡、核实三问卡和家庭 AI 约定卡，还有带领者一页脚本和答案。点打印按钮就能打印或保存为 PDF。');
    }
    return parts.join(' ');
  }

  function updatePreview(){
    var el = document.getElementById('projPreview');
    if(el) el.textContent = L.projSentence();
  }
  function renderKeepScroll(){
    var y = window.scrollY || window.pageYOffset || 0;
    L.render();
    if(window.scrollTo) window.scrollTo(0, y);
  }
  function afterFieldEdit(){
    L.save();
    if(L.syncProgress){
      L.syncProgress();
      if(L.updateStepStampUI) L.updateStepStampUI();
      var ns = L.takeNewStamps ? L.takeNewStamps() : [];
      if(ns.length) toast('🎖 集章成功：' + ns.join('、'));
    }
  }

  document.addEventListener('click', function(ev){
    var el = ev.target;
    while(el && el !== document && !(el.getAttribute && el.getAttribute('data-act'))) el = el.parentNode;
    if(!el || el === document) return;
    var act = el.getAttribute('data-act');
    var s = L.S;
    var i, id, val, actionTip = null, alreadyMsg = false;
    switch(act){
      case 'mode':
        s.mode = el.getAttribute('data-mode');
        L.temp.nw = null;
        L.save();
        L.render();
        break;
      case 'start':
        s.started = true;
        L.curStep = 0;
        L.view = 'step';
        L.save();
        L.render();
        break;
      case 'continue':
        s.started = true;
        L.curStep = L.continueStep();
        L.view = 'step';
        L.save();
        L.render();
        break;
      case 'spark-next': {
        var spLen = L.sparkItems().length || 1;
        i = parseInt(el.getAttribute('data-i'), 10);
        if(isNaN(i)) i = L.sparkIndex();
        var spNext = ((i + 1) % spLen + spLen) % spLen;
        s.sparkPick = { day: L.localDayKey(), i: spNext };
        s.sparkIdx = null;
        L.save();
        L.render();
        break;
      }
      case 'spark-use':
        s.started = true;
        s.project.idea = el.getAttribute('data-spark') || '';
        s.stats.sparkUsed = (s.stats.sparkUsed || 0) + 1;
        L.curStep = 6;
        L.view = 'step';
        L.save();
        L.render();
        alreadyMsg = true;
        toast('已经把灵感签放进家庭小项目');
        break;
      case 'quiz-answer': {
        var qid = el.getAttribute('data-q');
        var oi = parseInt(el.getAttribute('data-i'), 10);
        var Q = L.quizItems();
        var qq = null;
        for(i=0; i<Q.length; i++) if(Q[i].id === qid) qq = Q[i];
        if(qq && !isNaN(oi) && oi >= 0 && oi < qq.options.length){
          s.quizAnswers[qid] = oi;
          L.save();
          L.render();
        }
        break;
      }
      case 'quiz-next': {
        var cur = parseInt(el.getAttribute('data-i'), 10);
        var qLen = L.quizItems().length;
        if(!qLen) break;
        if(isNaN(cur)) cur = L.quizIndex();
        var qNext = ((cur + 1) % qLen + qLen) % qLen;
        s.quizPick = { day: L.localDayKey(), i: qNext };
        s.quizIdx = null;
        L.save();
        L.render();
        break;
      }
      case 'open-print':
        L.view = 'print';
        L.render();
        break;
      case 'speak-page':
        if(speak(pageReadText())){
          alreadyMsg = true;
          toast('正在朗读这一页要点…');
        }
        break;
      case 'toggle-fab':
        s.fabMin = !s.fabMin;
        L.save();
        if(L.updateReadDock) L.updateReadDock();
        alreadyMsg = true;
        toast(s.fabMin ? '朗读按钮已收起，点右下角小按钮再打开' : '朗读按钮已展开');
        break;
      case 'play-video': {
        id = el.getAttribute('data-vid');
        var vid = document.getElementById('video-' + id);
        var vd = L.videoData ? L.videoData(id) : null;
        if(vid && vd){
          var box = vid.parentNode;
          while(box && box !== document && !(box.classList && box.classList.contains('videofeature'))) box = box.parentNode;
          if(box){
            var pb = box.querySelector('.vfplay'); if(pb) pb.classList.add('hidden');
            var ld = box.querySelector('.vfloading'); if(ld) ld.classList.remove('hidden');
          }
          if(!vid.getAttribute('src')) vid.src = vd.mp4;
          try{
            var pr = vid.play();
            if(pr && pr.catch) pr.catch(function(){
              var b2 = vid.closest ? vid.closest('.vfplayer') : null;
              var l2 = b2 ? b2.querySelector('.vfloading') : null;
              if(l2) l2.classList.add('hidden');
              toast('点一下画面里的播放键也可以');
            });
          }catch(e){
            if(box){ var l3 = box.querySelector('.vfloading'); if(l3) l3.classList.add('hidden'); }
            toast('点一下画面里的播放键也可以');
          }
          alreadyMsg = true;
        }
        break;
      }
      case 'skip-video':
        id = el.getAttribute('data-vid');
        if(!s.videoSkipped) s.videoSkipped = {};
        s.videoSkipped[id] = true;
        L.save();
        alreadyMsg = true;
        toast('已跳过动画，直接开始');
        L.render();
        break;
      case 'show-video':
        id = el.getAttribute('data-vid');
        if(s.videoSkipped) delete s.videoSkipped[id];
        L.save();
        alreadyMsg = true;
        L.render();
        break;
      case 'go-home':
        L.view = 'home';
        L.render();
        break;
      case 'jump-step':
        L.curStep = parseInt(el.getAttribute('data-i'), 10) || 0;
        L.view = 'step';
        L.render();
        break;
      case 'goto-step':
        L.curStep = parseInt(el.getAttribute('data-i'), 10) || 0;
        L.view = 'step';
        L.render();
        break;
      case 'goto-result':
        L.view = 'result';
        L.render();
        break;
      case 'toggle-leader':
        s.leader = !s.leader;
        L.save();
        L.render();
        break;
      case 'step-prev':
        if(L.curStep > 0){ L.curStep = L.curStep - 1; L.render(); }
        break;
      case 'step-next': {
        var fromStep = L.curStep;
        actionTip = L.friendlyTip(fromStep);
        if(L.stepHasEvidence(fromStep)){
          s.done[fromStep] = true;
          L.save();
        }
        if(fromStep < 7){ L.curStep = fromStep + 1; L.render(); }
        else { L.view = 'result'; L.render(); }
        break;
      }
      case 'tl-pick':
        i = parseInt(el.getAttribute('data-i'), 10);
        if(i === L.temp.tlSeq.length){
          L.temp.tlSeq.push(i);
          L.temp.tlWrong = 0;
          if(L.temp.tlSeq.length >= D.timelineCards.length){
            s.timelineSolved = true;
            L.save();
          }
        } else { L.temp.tlWrong++; }
        L.render();
        break;
      case 'tl-reset':
        L.temp.tlSeq = [];
        L.temp.tlWrong = 0;
        L.render();
        break;
      case 'cls-preset':
        id = el.getAttribute('data-id');
        for(i=0;i<D.classifier.presets.length;i++){
          if(D.classifier.presets[i].id === id){
            s.classifierFeed = D.classifier.presets[i].feed.slice();
            s.classifierPreset = id;
            if(!s.stats.classifierTried) s.stats.classifierTried = [];
            if(s.stats.classifierTried.indexOf(id) < 0) s.stats.classifierTried.push(id);
          }
        }
        L.save();
        L.render();
        break;
      case 'nw-aud':
        if(!L.temp.nw) L.temp.nw = { aud:'child', itemIdx:0, sub:0 };
        L.temp.nw.aud = el.getAttribute('data-aud');
        L.temp.nw.itemIdx = 0;
        L.temp.nw.sub = 0;
        L.render();
        break;
      case 'nw-item':
        if(!L.temp.nw) L.temp.nw = { aud:'child', itemIdx:0, sub:0 };
        L.temp.nw.itemIdx = parseInt(el.getAttribute('data-i'), 10) || 0;
        L.render();
        break;
      case 'nw-sub':
        if(!L.temp.nw) L.temp.nw = { aud:'child', itemIdx:0, sub:0 };
        L.temp.nw.sub = parseInt(el.getAttribute('data-sub'), 10) || 0;
        L.render();
        break;
      case 'nw-choice':
        if(L.temp.nw){
          var items = D.nextWord.items[L.temp.nw.aud] || D.nextWord.items.child;
          var item = items[L.temp.nw.itemIdx] || items[0];
          if(!s.nextWord[item.id]) s.nextWord[item.id] = { choice:'', tval:50 };
          s.nextWord[item.id].choice = el.getAttribute('data-w');
          L.save();
          L.render();
        }
        break;
      case 'hall-tab':
        L.temp.hallTab = parseInt(el.getAttribute('data-i'), 10) || 0;
        L.render();
        break;
      case 'hall-open':
        id = el.getAttribute('data-id');
        if(!s.hallucination[id]) s.hallucination[id] = {};
        s.hallucination[id].opened = true;
        L.save();
        L.render();
        break;
      case 'copy':
      case 'copy-ex': {
        var key = el.getAttribute('data-n');
        var allCards = (D.sentenceCards || []).concat(D.advancedSentenceCards || []);
        var found = null;
        for(i=0; i<allCards.length; i++){
          if(String(allCards[i].n) === String(key)){ found = allCards[i]; break; }
        }
        if(found){
          copyText(act === 'copy' ? found.template : found.example);
          s.stats.copied = (s.stats.copied || 0) + 1;
          L.save();
          if(L.syncProgress){
            L.syncProgress();
            renderKeepScroll();
          }
        }
        break;
      }
      case 'magic-say':
        i = parseInt(el.getAttribute('data-n'), 10);
        if(!isNaN(i)){
          if(!s.magicTried) s.magicTried = {};
          s.magicTried[i] = true;
          L.save();
          L.render();
        }
        break;
      case 'task-tab':
        id = el.getAttribute('data-id');
        if(id){
          s.task = { cardId: id, viewed: false, checks: [false, false, false], decision: '' };
          L.save();
          L.render();
        }
        break;
      case 'task-ask':
        id = el.getAttribute('data-id');
        if(!s.task) s.task = { cardId: id || '', viewed: false, checks: [false,false,false], decision: '' };
        if(id) s.task.cardId = id;
        s.task.viewed = !s.task.viewed;
        L.save();
        L.render();
        break;
      case 'task-check':
        i = parseInt(el.getAttribute('data-i'), 10);
        if(!isNaN(i) && s.task && s.task.checks){
          s.task.checks[i] = true;
          L.save();
          L.render();
        }
        break;
      case 'task-decide':
        val = el.getAttribute('data-dec');
        if(val && ['use','verify','reject'].indexOf(val) >= 0){
          if(!s.task) s.task = { cardId:'', viewed:false, checks:[false,false,false], decision:'' };
          s.task.decision = val;
          L.save();
          L.render();
        }
        break;
      case 'theater-tab':
        L.temp.theaterIdx = parseInt(el.getAttribute('data-i'), 10) || 0;
        L.render();
        break;
      case 'theater-answer': {
        var eps = (D.theater && D.theater.episodes) || [];
        var ti = L.temp.theaterIdx || 0;
        if(ti >= eps.length) ti = 0;
        var ep = eps[ti];
        var oi2 = parseInt(el.getAttribute('data-i'), 10);
        if(ep && !isNaN(oi2) && oi2 >= 0 && oi2 < ep.options.length){
          if(!s.theater) s.theater = {};
          s.theater[ep.id] = oi2;
          L.save();
          L.render();
        }
        break;
      }
      case 'speak':
        alreadyMsg = true;
        speak(el.getAttribute('data-text') || '');
        break;
      case 'chip':
        var target = el.getAttribute('data-target');
        var text = el.getAttribute('data-text') || '';
        if(target === 'familyProblem'){
          s.familyProblem = text;
          var ta = document.getElementById('famProb');
          if(ta) ta.value = text;
        } else if(target === 'proj-idea'){
          s.project.idea = text;
          var inp = document.querySelector('input[data-input="proj-idea"]');
          if(inp) inp.value = text;
          updatePreview();
        }
        L.save();
        if(target === 'familyProblem' && L.updateStepStampUI) L.updateStepStampUI();
        if(L.syncProgress){
          L.syncProgress();
          var cns = L.takeNewStamps ? L.takeNewStamps() : [];
          if(cns.length) toast('🎖 集章成功：' + cns.join('、'));
        }
        break;
      case 'fam-random': {
        var pool = (D.familyProject && D.familyProject.problemPool) || [];
        if(!pool.length){
          L.$all('#view-step .chip[data-target="familyProblem"]').forEach(function(b){ pool.push(b.getAttribute('data-text')); });
        }
        if(pool.length){
          var curTxt = String(s.familyProblem || '').trim();
          var opts = pool.filter(function(x){ return x !== curTxt; });
          if(!opts.length) opts = pool;
          var pick = opts[Math.floor(Math.random() * opts.length)];
          s.familyProblem = pick;
          var ta2 = document.getElementById('famProb');
          if(ta2) ta2.value = pick;
          L.save();
          if(L.syncProgress) L.syncProgress();
          if(L.updateStepStampUI) L.updateStepStampUI();
          var ns2 = L.takeNewStamps ? L.takeNewStamps() : [];
          toast(ns2.length ? ('🎲 给你一个：「' + pick + '」　🎖 集章成功：' + ns2.join('、')) : ('🎲 换了一个：「' + pick + '」'));
        }
        break;
      }
      case 'agree-all':
        s.agreement = [true,true,true,true,true];
        L.save();
        L.render();
        break;
      case 'print':
        try{ window.print(); }catch(e){ toast('请用浏览器菜单打印'); }
        break;
      case 'reset':
        if(window.confirm('清空这台设备上的全部进度？')){
          L.reset();
          L.temp.tlSeq = []; L.temp.tlWrong = 0; L.temp.tlInit = false; L.temp.nw = null; L.temp.hallTab = 0; L.temp.theaterIdx = 0;
          L.curStep = 0;
          L.view = 'home';
          L.render();
          alreadyMsg = true;
          toast('已清空');
        }
        break;
    }
    var nb = L.takeNewBadges ? L.takeNewBadges() : [];
    var ns = L.takeNewStamps ? L.takeNewStamps() : [];
    if(ns.length){
      var smsg = '🎖 集章成功：' + ns.join('、');
      if(actionTip) toast(actionTip + '　' + smsg);
      else if(nb.length) toast(smsg + '　🎉 解锁发现徽章：' + nb.join('、'));
      else toast(smsg);
    } else if(nb.length){
      var bmsg = '🎉 解锁发现徽章：' + nb.join('、');
      if(actionTip) toast(actionTip + '　' + bmsg);
      else toast(bmsg);
    } else if(actionTip){
      toast(actionTip);
    }
  });

  document.addEventListener('change', function(ev){
    var t = ev.target;
    if(!t || !t.getAttribute) return;
    var c = t.getAttribute('data-change');
    var s = L.S;
    if(c === 'cls-toggle'){
      var id = t.value;
      var idx = s.classifierFeed.indexOf(id);
      if(t.checked && idx < 0) s.classifierFeed.push(id);
      if(!t.checked && idx >= 0) s.classifierFeed.splice(idx, 1);
      if(!s.classifierFeed.length){
        s.classifierFeed = [id];
        t.checked = true;
        toast('至少留一个例子，不然它什么也学不到');
        return;
      }
      if(!s.stats.classifierTried) s.stats.classifierTried = [];
      if(s.stats.classifierTried.indexOf('custom') < 0) s.stats.classifierTried.push('custom');
      s.classifierPreset = 'custom';
      L.save();
      L.render();
    } else if(c === 'hall-verify'){
      var i = parseInt(t.getAttribute('data-i'), 10);
      s.verifyChecked[i] = !!t.checked;
      L.save();
    } else if(c === 'agreement'){
      var j = parseInt(t.getAttribute('data-i'), 10);
      s.agreement[j] = !!t.checked;
      L.save();
      if(L.syncProgress) L.syncProgress();
      renderKeepScroll();
      var ns = L.takeNewStamps ? L.takeNewStamps() : [];
      if(ns.length) toast('🎖 集章成功：' + ns.join('、'));
    }
  });

  document.addEventListener('input', function(ev){
    var t = ev.target;
    if(!t || !t.getAttribute) return;
    var k = t.getAttribute('data-input');
    if(!k) return;
    var s = L.S;
    if(k === 'nw-temp'){
      var id = t.getAttribute('data-id');
      if(!s.nextWord[id]) s.nextWord[id] = { choice:'', tval:50 };
      s.nextWord[id].tval = parseInt(t.value, 10) || 50;
      L.save();
      var item = L.helpers.findNWItem(id);
      if(item){
        var box = document.getElementById('tempBars');
        if(box) box.innerHTML = L.helpers.candBars(L.helpers.tempCandidates(item.candidates, s.nextWord[id].tval), null);
        var ts = document.getElementById('tempState');
        if(ts) ts.textContent = L.helpers.tempStateText(s.nextWord[id].tval);
      }
      return;
    }
    if(k === 'familyProblem'){ s.familyProblem = t.value; afterFieldEdit(); return; }
    if(k === 'sentencePractice'){ s.sentencePractice = t.value; afterFieldEdit(); return; }
    if(k === 'proj-idea'){ s.project.idea = t.value; updatePreview(); afterFieldEdit(); return; }
    if(k === 'proj-asked'){ s.project.asked = t.value; updatePreview(); afterFieldEdit(); return; }
    if(k === 'proj-verified'){ s.project.verified = t.value; updatePreview(); afterFieldEdit(); return; }
    if(k === 'proj-reason'){ s.project.reason = t.value; updatePreview(); afterFieldEdit(); return; }
  });

  function setVideoLoading(videoEl, show){
    if(!videoEl || !videoEl.closest) return;
    var box = videoEl.closest('.vfplayer');
    if(!box) return;
    var ld = box.querySelector('.vfloading');
    if(ld) ld.classList.toggle('hidden', !show);
  }
  ['loadstart','waiting'].forEach(function(name){
    document.addEventListener(name, function(ev){
      var t = ev.target;
      if(t && t.tagName === 'VIDEO' && t.classList && t.classList.contains('vfvideo')) setVideoLoading(t, true);
    }, true);
  });
  ['loadeddata','canplay','playing','error','emptied'].forEach(function(name){
    document.addEventListener(name, function(ev){
      var t = ev.target;
      if(t && t.tagName === 'VIDEO' && t.classList && t.classList.contains('vfvideo')) setVideoLoading(t, false);
    }, true);
  });
  if('speechSynthesis' in window){
    try{
      if(window.speechSynthesis.addEventListener) window.speechSynthesis.addEventListener('voiceschanged', updateReadFallback);
    }catch(e){}
  }
  function repositionToast(){
    var t = document.getElementById('toast');
    if(t && t.classList && t.classList.contains('show')) placeToast(t);
  }
  window.addEventListener('scroll', repositionToast, {passive:true});
  window.addEventListener('resize', repositionToast);
  L.render();
  updateReadFallback();
  if(L.takeNewBadges) L.takeNewBadges();
  if(L.takeNewStamps) L.takeNewStamps();
})();
