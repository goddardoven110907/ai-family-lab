(function(){
  'use strict';
  var L = window.__lab;
  var D = L.D, S = null;
  function st(){ return L.S; }
  var esc = L.esc;

  function classObj(id){
    for(var i=0;i<D.classifier.classes.length;i++) if(D.classifier.classes[i].id===id) return D.classifier.classes[i];
    return {id:id, name:id};
  }
  function featName(id){
    for(var i=0;i<D.classifier.features.length;i++) if(D.classifier.features[i].id===id) return D.classifier.features[i].name;
    return id;
  }
  function exById(id){
    for(var i=0;i<D.classifier.examples.length;i++) if(D.classifier.examples[i].id===id) return D.classifier.examples[i];
    return null;
  }
  function jaccard(a, b){
    var set = {}, common = 0, i, uni = {}, uk = 0;
    for(i=0;i<a.length;i++) set[a[i]] = 1;
    for(i=0;i<b.length;i++) if(set[b[i]]) common++;
    for(i=0;i<a.length;i++) if(!uni[a[i]]){ uni[a[i]] = 1; uk++; }
    for(i=0;i<b.length;i++) if(!uni[b[i]]){ uni[b[i]] = 1; uk++; }
    return uk ? common/uk : 0;
  }
  function predict(feats, feedIds){
    var classes = D.classifier.classes;
    var raw = classes.map(function(c){
      var best = -1;
      D.classifier.examples.forEach(function(e){
        if(e.classId === c.id && feedIds.indexOf(e.id) >= 0){
          var s = jaccard(feats, e.feats);
          if(s > best) best = s;
        }
      });
      return best < 0 ? 0.05 : Math.exp(3 * best);
    });
    var sum = 0; for(var i=0;i<raw.length;i++) sum += raw[i];
    return raw.map(function(x){ return x / sum; });
  }
  function topWord(cands){
    var t = cands[0];
    for(var i=1;i<cands.length;i++) if(cands[i].p > t.p) t = cands[i];
    return t;
  }
  function candBars(cands, choice){
    var s = '<div class="bars">';
    var top = topWord(cands);
    for(var i=0;i<cands.length;i++){
      var c = cands[i];
      var pct = Math.round(c.p * 100);
      var cls = 'barfill' + (c.p === top.p ? ' top' : '') + (choice && c.w === choice ? ' user' : '');
      s += '<div class="barrow"><span class="barword">' + esc(c.w) + '</span><span class="bartrack"><span class="' + cls + '" style="width:' + Math.max(pct, 2) + '%"></span></span><span class="barnum">' + pct + '%</span></div>';
    }
    s += '</div>';
    return s;
  }
  function tempCandidates(cands, tval){
    var T = 0.35 + (tval/100) * 1.45;
    var raw = cands.map(function(c){ return Math.pow(Math.max(c.p, 0.001), 1/T); });
    var sum = 0; for(var i=0;i<raw.length;i++) sum += raw[i];
    return cands.map(function(c, i){ return { w:c.w, p: raw[i]/sum }; });
  }
  function tempStateText(tval){
    if(tval < 55) return '现在：偏稳定——它总挑最常见的接法，稳但可能没意思。';
    if(tval < 110) return '现在：中间——常见的为主，偶尔换个说法。';
    return '现在：偏发散——它更敢挑少见的词，也更容易说出离谱的话。';
  }
  function findNWItem(id){
    var items = D.nextWord.items, k, arr;
    for(k in items){
      arr = items[k];
      for(var i=0;i<arr.length;i++) if(arr[i].id === id) return arr[i];
    }
    return null;
  }

  var MODE_CHIPS = {
    family: ['帮我整理明天的书包有没有漏东西','给班级足球队想一个加油口号','把数学题讲成一个小故事'],
    child: ['帮我整理明天的书包有没有漏东西','给班级足球队想一个加油口号','把数学题讲成一个小故事'],
    adult: ['把今天的会议记录整理成三条要点','写一封请假邮件','帮我对比两个牌子的电饭锅'],
    elder: ['帮我看看这条中奖短信是不是骗人的','写一条给老同学的聚会通知','明天降温，提醒我穿什么']
  };

  /* ---------- step 0 ---------- */
  function renderOpen(){
    var s = st();
    var chips = MODE_CHIPS[s.mode] || MODE_CHIPS.family;
    var h = '';
    h += '<p class="lead">先写一件你们家真的想让 AI 帮的事。没有标准答案，写下来就好——等会儿做完实验，再回头看它靠不靠谱。</p>';
    h += '<label class="fieldlabel" for="famProb">我们家想让 AI 帮忙的一件事：</label>';
    h += '<textarea id="famProb" data-input="familyProblem" rows="2" placeholder="例如：帮我整理明天的书包清单">' + esc(s.familyProblem) + '</textarea>';
    h += '<div class="spark-actions"><button class="btn small ghost" id="famRandom" data-act="fam-random">🎲 不会写？随机给我一个</button><span class="small">点一下帮你起个头，之后想改随时改。</span></div>';
    h += '<div class="chips">';
    chips.forEach(function(c){ h += '<button class="chip" data-act="chip" data-target="familyProblem" data-text="' + esc(c) + '">' + esc(c) + '</button>'; });
    h += '</div>';
    h += '<div class="callout"><strong>分工建议：</strong>孩子当操作员（点选、猜词），家长当记录员（记下猜测和理由），长辈当核查员（判断像不像真的、拿核实三问追问）。两个人就合并角色，一个人也能玩。</div>';
    return h;
  }

  /* ---------- step 1 ---------- */
  function renderOrigin(){
    var cards = D.timelineCards;
    var poolOrder = [2,5,0,3,1,4];
    var seq = L.temp.tlSeq;
    var h = '';
    h += '<p class="lead">AI 不是这三年才有的。1950 年图灵问「机器能不能像人一样对话」，1955 年 Dartmouth 提案想让机器使用语言、形成概念；那时靠的是人把规则一条条写进去。七十多年里有过两次「AI 寒冬」：小世界里漂亮的演示，一到真实世界就露馅。2012 年以后换成「从例子里学」，2017 年 Transformer、2022 年 ChatGPT，AI 才以语言为主界面来到普通人面前。</p>';
    h += '<div class="twocol">';
    h += '<div class="panel"><div class="rowhead"><h3>① 排一排：AI 大事记</h3><span class="tag">点卡片按时间先后排</span></div>';
    h += '<div class="tlseq">';
    if(!seq.length) h += '<div class="tlhint">先点最早发生的那个（提示：从 1950 年代开始）。</div>';
    for(var p=0; p<seq.length; p++){
      var idx = seq[p], c = cards[idx];
      h += '<div class="tlcard placed"><span class="tlyear">'+esc(c.year)+'</span><div><strong>'+esc(c.plain || c.label)+'</strong><details class="tldetail"><summary>展开看说明</summary><p>'+esc(c.text)+'</p></details></div><span class="tlok">✓ 第 '+(p+1)+' 张</span></div>';
    }
    h += '</div>';
    if(seq.length < cards.length){
      h += '<div class="tlpool">';
      for(var k=0; k<poolOrder.length; k++){
        var pi = poolOrder[k];
        if(seq.indexOf(pi) >= 0) continue;
        h += '<div class="tlpoolitem"><button class="tlcard poolbtn" data-act="tl-pick" data-i="'+pi+'"><span class="tlyear">'+esc(cards[pi].year)+'</span><strong>'+esc(cards[pi].plain || cards[pi].label)+'</strong></button><details class="tldetail"><summary>展开看说明</summary><p>'+esc(cards[pi].text)+'</p></details></div>';
      }
      h += '</div>';
    } else {
      h += '<div class="callout ok">排对了！从 1950 图灵的问题，到 2022 ChatGPT：AI 走了七十多年。</div>';
    }
    h += '<div class="tlmsg">'+(L.temp.tlWrong ? '再想想：刚才那张不是剩下卡片里最早的。' : '')+'</div>';
    h += '<button class="btn small ghost" data-act="tl-reset">重排</button></div>';
    h += '<div class="panel"><div class="rowhead"><h3>② AI 还在哪里？</h3><span class="tag blue">不只会聊天</span></div><div class="elsegrid">';
    D.aiElsewhere.forEach(function(a){
      h += '<div class="elsecard"><strong>'+esc(a.name)+'</strong><p>'+esc(a.text)+'</p></div>';
    });
    h += '</div><p class="small" style="margin-top:10px">看看屋里、书包里、手机里，还能找到哪几个？</p></div>';
    h += '</div>';
    return h;
  }

  /* ---------- step 2: classifier ---------- */
  function vsHint(feed){
    var a=0, t=0;
    feed.forEach(function(id){ var e = exById(id); if(e){ if(e.classId==='apple') a++; else t++; } });
    if(!t) return '它只见过苹果，所以把所有「圆的、红的」都当成苹果——番茄也几乎总被认成苹果。';
    if(!a) return '它只见过番茄，所以把所有「圆的、红的」都当成番茄——苹果也遭殃。';
    if(feed.length < 4) return '苹果和番茄都喂了，但例子还少——番茄认对了，可苹果和番茄都有点犹豫：边界不稳。';
    return '四种都喂了，没喂过的青提也被硬猜成苹果：它不是在「懂」，是在找最像的例子。';
  }
  function renderClassifier(){
    var C = D.classifier;
    var s = st();
    var feed = s.classifierFeed;
    var h = '';
    h += '<p class="lead">它怎么学？不是把规则一条条写进去，是看你喂给它的例子。挑挑看：只喂红苹果，它会怎么认番茄？</p>';
    h += '<div class="twocol">';
    h += '<div class="panel"><div class="rowhead"><h3>① 挑例子喂给它</h3><span class="tag">预置演示</span></div>';
    h += '<div class="presets">';
    C.presets.forEach(function(p){
      h += '<button class="btn small '+(s.classifierPreset===p.id?'primary':'ghost')+' sel" data-act="cls-preset" data-id="'+esc(p.id)+'" aria-pressed="'+(s.classifierPreset===p.id?'true':'false')+'">'+esc(p.name)+'</button>';
    });
    h += '</div><div class="exgrid">';
    C.examples.forEach(function(e){
      var on = feed.indexOf(e.id) >= 0;
      var cls = classObj(e.classId);
      h += '<label class="excard'+(on?' on':'')+'"><input type="checkbox" data-change="cls-toggle" value="'+esc(e.id)+'"'+(on?' checked':'')+'>';
      h += '<span class="exname">'+esc(e.name)+'</span><span class="excls">喂给：'+esc(cls.name)+'</span>';
      h += '<span class="featchips">'+e.feats.map(function(f){ return '<span class="fchip">'+esc(featName(f))+'</span>'; }).join('')+'</span></label>';
    });
    h += '</div>';
    var appleN = 0, tomatoN = 0;
    feed.forEach(function(id){ var e = exById(id); if(e){ if(e.classId==='apple') appleN++; else tomatoN++; } });
    h += '<p class="small" style="margin-top:8px">现在喂给它的例子：'+feed.length+' 张（苹果 '+appleN+' 张 / 番茄 '+tomatoN+' 张）</p></div>';
    h += '<div class="panel"><div class="rowhead"><h3>② 让新例子来考试</h3><span class="tag blue">它说 / 其实</span></div><div class="testgrid">';
    C.tests.forEach(function(t){
      var ps = predict(t.feats, feed);
      var best = 0;
      for(var i=1;i<ps.length;i++) if(ps[i] > ps[best]) best = i;
      var pred = C.classes[best];
      var ok = (pred.id === t.truth);
      var verdict;
      if(ok) verdict = '✓ 猜对了：'+esc(t.truthNote);
      else if(t.truth === 'none') verdict = '✗ 它硬说是「'+esc(pred.name)+'」——'+esc(t.truthNote)+'，它没见过，只能找最像的';
      else verdict = '✗ 它说是「'+esc(pred.name)+'」，其实是'+esc(t.truthNote)+'——认错了';
      h += '<div class="testcard '+(ok?'ok':'bad')+'">';
      h += '<div class="testname">'+esc(t.name)+' <span class="featchips">'+t.feats.map(function(f){ return '<span class="fchip">'+esc(featName(f))+'</span>'; }).join('')+'</span></div>';
      h += '<div class="probrows">';
      C.classes.forEach(function(c, i){
        var pct = Math.round(ps[i]*100);
        h += '<div class="probrow"><span class="pname">'+esc(c.name)+'</span><span class="ptrack"><span class="pfill'+(i===best?' top':'')+'" style="width:'+Math.max(pct,2)+'%"></span></span><span class="pnum">'+pct+'%</span></div>';
      });
      h += '</div><div class="verdict">'+verdict+'</div></div>';
    });
    h += '</div></div></div>';
    var preset = null;
    C.presets.forEach(function(p){ if(p.id === s.classifierPreset) preset = p; });
    var hint = preset ? preset.hint : vsHint(feed);
    h += '<div class="callout"><strong>看它认错：</strong>'+esc(hint)+'</div>';
    h += '<p class="takeaway">'+esc(C.takeaway)+'</p>';
    return h;
  }

  /* ---------- step 3: next word ---------- */
  function renderNextWord(){
    var s = st();
    if(!L.temp.nw){
      var aud0 = s.mode === 'family' ? 'child' : s.mode;
      if(!D.nextWord.items[aud0]) aud0 = 'child';
      L.temp.nw = { aud: aud0, itemIdx: 0, sub: 0 };
    }
    var nw = L.temp.nw;
    var auds = ['child','adult','elder'];
    var audNames = { child:'孩子', adult:'成人', elder:'长辈' };
    var items = D.nextWord.items[nw.aud] || D.nextWord.items.child;
    if(nw.itemIdx >= items.length) nw.itemIdx = 0;
    var item = items[nw.itemIdx];
    if(!s.nextWord[item.id]) s.nextWord[item.id] = { choice:'', tval:50 };
    var ns = s.nextWord[item.id];
    if(typeof ns.tval !== 'number') ns.tval = 50;
    var sub = nw.sub;
    var h = '';
    h += '<p class="lead">AI 说话，是一步一步猜下一个词。先自己猜，再看它给的可能性怎么排队。</p>';
    h += '<div class="nwtabs"><div class="tabgroup">';
    auds.forEach(function(a){ h += '<button class="tab'+(nw.aud===a?' active':'')+'" data-act="nw-aud" data-aud="'+a+'" aria-pressed="'+(nw.aud===a?'true':'false')+'">'+audNames[a]+'的例子</button>'; });
    h += '</div><div class="tabgroup">';
    items.forEach(function(it, i){ h += '<button class="tab'+(nw.itemIdx===i?' active':'')+'" data-act="nw-item" data-i="'+i+'" aria-pressed="'+(nw.itemIdx===i?'true':'false')+'">题目 '+(i+1)+'</button>'; });
    h += '</div></div>';
    h += '<div class="substeps">';
    D.nextWord.steps.forEach(function(name, i){
      h += '<button class="subtab'+(sub===i?' active':'')+'" data-act="nw-sub" data-sub="'+i+'"><span class="sn">'+(i+1)+'</span>'+esc(name)+'</button>';
    });
    h += '</div>';
    h += '<div class="panel nwpanel">';
    if(sub === 0){
      h += '<p class="prefix">'+esc(item.prefix)+' <span class="blank">'+esc(item.target)+'</span></p>';
      h += '<p class="small">先别问 AI：你觉得横线上最可能接哪个词？点一个。</p>';
      h += '<div class="candbtns">';
      item.candidates.forEach(function(c){
        h += '<button class="candbtn'+(ns.choice===c.w?' picked':'')+'" data-act="nw-choice" data-w="'+esc(c.w)+'">'+esc(c.w)+'</button>';
      });
      h += '</div>';
      if(ns.choice) h += '<div class="callout">你猜的是「'+esc(ns.choice)+'」。记住它，点「下一步：看概率条」。</div>';
      else h += '<div class="callout ghostc">还没有猜？先自己猜一个，再看概率——不然容易被它牵着走。</div>';
      h += '<div class="stepinline"><button class="btn primary" data-act="nw-sub" data-sub="1">下一步：看概率条 →</button></div>';
    } else if(sub === 1){
      h += '<p class="prefix">'+esc(item.prefix)+' <span class="blank">'+esc(item.target)+'</span></p>';
      h += '<div class="nwmeta">它可能在下面几个词里选；每个词旁边是它的「可能性」：</div>';
      h += candBars(item.candidates, ns.choice);
      h += '<p class="caption">它在给可能性排队，不是查字典。</p>';
      if(ns.choice){
        var top = topWord(item.candidates);
        h += '<div class="callout">你猜「'+esc(ns.choice)+'」，它排第一的是「'+esc(top.w)+'」（'+Math.round(top.p*100)+'%）。'+(ns.choice===top.w?'猜中了！不过它只是在算概率，不是知道答案。':'没关系，概率第二名也可能被选中。')+'</div>';
      }
      h += '<div class="stepinline"><button class="btn ghost" data-act="nw-sub" data-sub="0">← 回去改猜</button><button class="btn primary" data-act="nw-sub" data-sub="2">下一步：换个上下文 →</button></div>';
    } else if(sub === 2){
      h += '<div class="twocol">';
      h += '<div class="altpanel"><h4>原来的开头</h4><p class="prefix smallprefix">'+esc(item.prefix)+' <span class="blank">____</span></p>'+candBars(item.candidates, ns.choice)+'</div>';
      h += '<div class="altpanel"><h4>换一个开头</h4><p class="prefix smallprefix">'+esc(item.altPrefix)+' <span class="blank">____</span></p>'+candBars(item.altCandidates, null)+'</div>';
      h += '</div>';
      var t1 = topWord(item.candidates), t2 = topWord(item.altCandidates);
      h += '<div class="callout">同一个空，换了开头：原来最可能是「'+esc(t1.w)+'」，现在最可能是「'+esc(t2.w)+'」。'+esc(item.takeaway)+'</div>';
      h += '<div class="stepinline"><button class="btn primary" data-act="nw-sub" data-sub="3">下一步：调稳定/发散 →</button></div>';
    } else {
      h += '<div class="nwmeta">用同一句话，拖一拖「稳定 ←→ 发散」：</div>';
      h += '<p class="prefix">'+esc(item.prefix)+' <span class="blank">'+esc(item.target)+'</span></p>';
      h += '<div class="sliderbox"><label for="tempRange">稳定（常见、稳） ←→ 发散（意外、敢冒险）</label><input type="range" id="tempRange" min="20" max="180" value="'+ns.tval+'" data-input="nw-temp" data-id="'+esc(item.id)+'"><div class="tempstate" id="tempState">'+tempStateText(ns.tval)+'</div></div>';
      h += '<div id="tempBars">'+candBars(tempCandidates(item.candidates, ns.tval), null)+'</div>';
      h += '<div class="callout">它不是越高越聪明；温度只是让它更敢冒险。低一点更稳、更常见；高一点更容易说出意外甚至离谱的话。</div>';
    }
    h += '</div>';
    h += '<p class="takeaway">复盘：「AI 不是在查答案，它在猜最可能接下去的词；它猜得准，是因为看过大量例子；它会变，是因为它在抽一个概率，而不是在『想』。」</p>';
    return h;
  }

  /* ---------- step 4: hallucination ---------- */
  function renderHallucination(){
    var H = D.hallucination;
    var s = st();
    var idx = L.temp.hallTab || 0;
    if(idx >= H.tasks.length) idx = 0;
    var task = H.tasks[idx];
    var opened = !!(s.hallucination[task.id] && s.hallucination[task.id].opened);
    var h = '';
    h += '<p class="lead">AI 会自信地说错。这里有六关任选（只玩其中三关也行），一边看它怎么编，一边学会一套「核实三问」：谁说的？原文在哪？还有第二个来源吗？</p>';
    h += '<div class="tabgroup halltabs">';
    H.tasks.forEach(function(t, i){ h += '<button class="tab'+(i===idx?' active':'')+'" data-act="hall-tab" data-i="'+i+'" aria-pressed="'+(i===idx?'true':'false')+'">第 '+(i+1)+' 关</button>'; });
    h += '</div>';
    h += '<div class="hallnow">现在看：第 '+(idx+1)+' 关 · <strong>'+esc(task.title)+'</strong></div>';
    h += '<div class="panel"><h3>'+esc(task.title)+'</h3>';
    h += '<p class="promptlabel">我们问它：</p><p class="prefix smallprefix">'+esc(task.prompt)+'</p>';
    h += '<div class="aibubble"><span class="tag red">预置演示的回答</span><p>'+esc(task.presetAnswer)+'</p></div>';
    if(opened){
      h += '<div class="factcard"><span class="tag">事实卡</span><p><strong>'+esc(task.factCard)+'</strong></p><p>一句话：'+esc(task.conclusion)+'</p></div>';
    } else {
      h += '<div class="stepinline"><button class="btn primary" data-act="hall-open" data-id="'+esc(task.id)+'">翻开事实卡</button></div>';
    }
    h += '</div>';
    h += '<div class="panel"><div class="rowhead"><h3>核实三问</h3><span class="tag blue">重要的事都问这三句</span></div><div class="verifylist">';
    H.verifyQuestions.forEach(function(v, i){
      h += '<label class="verifyitem"><input type="checkbox" data-change="hall-verify" data-i="'+i+'"'+(s.verifyChecked[i]?' checked':'')+'><div><strong>'+esc(v.q)+'</strong><span>'+esc(v.hint)+'</span></div></label>';
    });
    h += '</div></div>';
    h += '<div class="errorgrid">';
    H.errorTypes.forEach(function(e){ h += '<div class="errcard"><strong>'+esc(e.name)+'</strong><span>→ '+esc(e.fix)+'</span></div>'; });
    h += '</div>';
    if(s.mode === 'family'){
      h += '<p class="small" style="margin-top:10px"><strong>给不同年龄的例子：</strong>孩子——'+esc(H.audienceExamples.child)+' 成人——'+esc(H.audienceExamples.adult)+' 长辈——'+esc(H.audienceExamples.elder)+'</p>';
    } else {
      var who = { child:'10 岁孩子', adult:'成人', elder:'长辈' }[s.mode] || '10 岁孩子';
      var audEx = H.audienceExamples[s.mode] || H.audienceExamples.child;
      h += '<p class="small" style="margin-top:10px"><strong>给'+who+'的例子：</strong>'+esc(audEx)+'</p>';
    }
    return h;
  }

  /* ---------- step 5: sentence cards ---------- */
  function renderSentence(){
    var s = st();
    var h = '';
    var M = D.magicLab || { items: [] };
    var items = M.items || [];
    var lit = 0;
    items.forEach(function(it){ if(s.magicTried && s.magicTried[it.n]) lit++; });
    h += '<p class="lead">像学一门语言一样，先练四个可迁移的基础句型：解释、举例/分步、要依据、再检查。念一句『魔法口令』，看看预置演示 AI 的回答有什么不一样。</p>';
    h += '<div class="panel magicpanel"><div class="rowhead"><h3>✨ 魔法口令大挑战</h3><span class="tag">预置演示 · 不是真 AI</span></div>';
    h += '<p class="small m-hide">同样是问 AI，普通问法和魔法口令，得到的回答可能完全不同。点一下口令，马上看对照；不强制每一句都念。</p>';
    h += '<p class="magicprog">已点亮 <strong id="magicLit">'+lit+'</strong> / '+items.length+' 句魔法口令 <span class="magicdots">';
    items.forEach(function(it){ h += '<span class="mdot'+(s.magicTried && s.magicTried[it.n] ? ' on':'')+'">'+(s.magicTried && s.magicTried[it.n] ? '✨':'○')+'</span>'; });
    h += '</span></p>';
    h += '<div class="magicgrid">';
    items.forEach(function(it){
      var tried = !!(s.magicTried && s.magicTried[it.n]);
      var base = null;
      for(var b=0;b<D.sentenceCards.length;b++) if(D.sentenceCards[b].n === it.n) base = D.sentenceCards[b];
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
      h += '</div>';
    });
    h += '</div>';
    if(items.length && lit >= items.length){
      h += '<div class="magicdone">🎉 四句魔法口令全点亮！记住这四把钥匙：<strong>解释、举例/分步、要依据、再检查</strong>。下面四张进阶卡，想升级时再练。</div>';
    }
    h += '</div>';
    var adv = D.advancedSentenceCards || [];
    if(adv.length){
      h += '<div class="panel optpanel"><div class="rowhead"><h3>进阶句型卡 · 想升级时再练</h3><span class="tag">'+adv.length+' 张 · 可玩可不玩</span></div><div class="sentencegrid">';
      adv.forEach(function(c){
        h += '<div class="scard adv"><div class="scardhead"><span class="snum">'+esc(String(c.n).replace('a','A'))+'</span><strong>'+esc(c.action)+'</strong></div>';
        h += '<p class="stemplate">'+esc(c.template)+'</p><p class="sexample">例：'+esc(c.example)+'</p>';
        h += '<div class="scardbtns"><button class="btn small primary" data-act="copy" data-n="'+esc(c.n)+'">复制句型</button><button class="btn small ghost" data-act="copy-ex" data-n="'+esc(c.n)+'">复制例句</button><button class="btn small ghost" data-act="speak" data-text="'+esc(c.example)+'">🔊 朗读</button></div></div>';
      });
      h += '</div></div>';
    }
    h += '<div class="panel"><div class="rowhead"><h3>把它变成你想问的</h3><span class="tag">可写可不写</span></div><textarea data-input="sentencePractice" rows="2" placeholder="例如：请解释一下什么叫『预测下一个词』，像第一次听的人那样说。">'+esc(s.sentencePractice)+'</textarea></div>';
    h += '<div class="panel optional"><div class="rowhead"><h3>带领者投屏 · 真 AI 演示（可选）</h3><span class="tag">L1 · 不做也能完成</span></div>';
    h += '<ol class="l1list">'+D.realAI.L1Steps.map(function(x){ return '<li>'+esc(x)+'</li>'; }).join('')+'</ol>';
    h += '<div class="callout"><strong>没网 / 出错 / 它答偏了，就说这一句：</strong>「'+esc(D.realAI.fallback)+'」</div>';
    h += '</div>';
    return h;
  }

  /* ---------- step 6: family project ---------- */
  function field(label, key, val, ph){
    return '<label class="field"><span>'+esc(label)+'</span><input type="text" data-input="'+key+'" value="'+esc(val)+'" placeholder="'+esc(ph)+'"></label>';
  }
  function renderProject(){
    var s = st();
    var P = s.project;
    var T = s.task || {};
    var cards = (D.taskLab && D.taskLab.cards) || [];
    var curId = T.cardId || (cards[0] ? cards[0].id : '');
    var cur = null;
    for(var ci=0; ci<cards.length; ci++) if(cards[ci].id === curId) cur = cards[ci];
    if(!cur && cards.length){ cur = cards[0]; curId = cur.id; }
    var h = '';
    h += '<p class="lead">用 AI 帮家里做一件小事。先选一张任务卡：按 ① 选题 → ② 问 AI → ③ 核实 → ④ 决定 走一遍，重点不是做得多漂亮，是你们怎么问、怎么核实。</p>';
    h += '<div class="panel taskpanel"><div class="rowhead"><div><h3>🧰 家庭任务卡 · 分步挑战</h3><span class="tag">预置演示 · 不是真 AI</span></div><span class="tag blue">已核实 '+((T.checks||[]).filter(Boolean).length)+' / 3</span></div>';
    h += '<p class="small m-hide">'+esc((D.taskLab && D.taskLab.notice) || '')+'</p>';
    h += '<div class="tasktabs">';
    cards.forEach(function(c){
      var doneC = (c.id===curId) && !!(T.viewed || T.decision || (T.checks||[]).some(Boolean));
      h += '<button class="tab tasktab'+(c.id===curId?' active':'')+(doneC?' done':'')+'" data-act="task-tab" data-id="'+esc(c.id)+'">'+esc(c.icon)+' '+esc(c.title)+(doneC?' ✓':'')+'</button>';
    });
    h += '</div>';
    if(cur){
      h += '<div class="taskcard" data-id="'+esc(cur.id)+'"><div class="taskhead"><span class="taskicon">'+esc(cur.icon)+'</span><div><h4>'+esc(cur.title)+'</h4><p>'+esc(cur.task)+'</p></div></div>';
      h += '<div class="taskq"><span class="taskqlabel">要问 AI 的问题</span><p>'+esc(cur.question)+'</p></div>';
      h += '<div class="tasksteps">';
      h += '<div class="tstep on"><span>①</span><div><strong>选题</strong><p>'+esc(cur.title)+'</p></div></div>';
      h += '<div class="tstep'+(T.viewed?' on':'')+'"><span>②</span><div><strong>问 AI</strong><p>点一下看预置演示回答</p></div></div>';
      h += '<div class="tstep'+(((T.checks||[]).filter(Boolean).length)>=3?' on':'')+'"><span>③</span><div><strong>核实</strong><p>把三个核实问题都查一遍</p></div></div>';
      h += '<div class="tstep'+(T.decision?' on':'')+'"><span>④</span><div><strong>决定</strong><p>采用 / 先核实 / 不采用</p></div></div>';
      h += '</div>';
      h += '<div class="stepinline"><button class="btn primary" data-act="task-ask" data-id="'+esc(cur.id)+'">🤖 '+(T.viewed?'🙈 收起预置 AI 回答':'看预置 AI 回答（点开前先自己想想）')+'</button></div>';
      if(T.viewed){
        h += '<div class="aibubble taskanswer"><span class="tag red">预置演示 · 不是真 AI</span><p>'+esc(cur.answer)+'</p><div class="stepinline"><button class="btn small ghost" data-act="speak" data-text="'+esc(cur.answer)+'">🔊 朗读回答</button></div></div>';
      }
      h += '<div class="taskverify"><div class="rowhead"><h3>核实三问</h3><span class="tag blue">已核实 '+((T.checks||[]).filter(Boolean).length)+' / 3</span></div>';
      h += '<p class="small taskhint">点一下问题标签就查一条，查完自动打勾；三条都查完再决定。</p><div class="taskchips">';
      (cur.checks||[]).forEach(function(ch, i){
        var on = !!(T.checks && T.checks[i]);
        h += '<button class="taskchip'+(on?' on':'')+'" data-act="task-check" data-i="'+i+'" aria-pressed="'+(on?'true':'false')+'">'+(on?'✓ ':'🔍 ')+esc(ch.label)+'</button>';
      });
      h += '</div>';
      var checkedList = (cur.checks||[]).map(function(ch, i){ return (T.checks && T.checks[i]) ? '<div class="taskcheck on"><strong>'+esc(ch.label)+'</strong><p class="taskdetail">'+esc(ch.detail)+'</p></div>' : ''; }).join('');
      if(checkedList) h += '<div class="taskdetails">'+checkedList+'</div>';
      h += '</div>';
      h += '<div class="taskdecide"><span class="taskqlabel">④ 你们的决定</span><div class="taskdecidebtns">';
      [['use','采用这个方案'],['verify','先核实再决定'],['reject','不采用']].forEach(function(d){
        h += '<button class="btn small '+(T.decision===d[0]?'primary':'ghost')+'" data-act="task-decide" data-dec="'+d[0]+'" aria-pressed="'+(T.decision===d[0]?'true':'false')+'">'+d[1]+'</button>';
      });
      h += '</div></div>';
      if(T.decision && cur.verdicts && cur.verdicts[T.decision]){
        h += '<div class="taskfeedback"><strong>'+(T.decision==='verify'?'🕵 先核实':(T.decision==='use'?'✅ 采用':'✋ 不采用'))+'：</strong>'+esc(cur.verdicts[T.decision])+'<p class="taskbest">小提示：'+esc(cur.best)+'</p></div>';
      }
      h += '</div>';
    }
    h += '</div>';
    h += '<div class="panel"><div class="rowhead"><h3>或者：写下你们自己的家庭小任务</h3><span class="tag">可写可不写</span></div>';
    h += '<div class="chips">';
    D.familyProject.ideas.forEach(function(it){ h += '<button class="chip" data-act="chip" data-target="proj-idea" data-text="'+esc(it)+'">'+esc(it)+'</button>'; });
    h += '</div>';
    h += '<div class="formgrid">';
    h += field('我们选的家庭小任务', 'proj-idea', P.idea, '例如：给周末安排一条半日行程');
    h += field('① 我们问了什么', 'proj-asked', P.asked, '把问题写清楚：请解释…… / 请举一个例子…… / 依据是什么……');
    h += field('② 我们怎么核实', 'proj-verified', P.verified, '谁说的？原文在哪？还有第二个官方来源吗？');
    h += field('③ 最后采用 / 没采用的原因', 'proj-reason', P.reason, '为什么信 / 为什么不信 / 怎么改');
    h += '</div>';
    h += '<div class="previewbox"><span class="tag">展示句预览</span><p id="projPreview">'+esc(L.projSentence())+'</p></div>';
    h += '<p class="small m-hide" style="margin-top:8px">没有网也能做。还没填完也能继续，想到再回来补全就行；填了任意一项、或玩过上面的任务卡，这一站就自动记进度。</p>';
    h += '</div>';
    return h;
  }

  /* ---------- step 7: agreement ---------- */
  function renderAgreement(){
    var s = st();
    var eps = (D.theater && D.theater.episodes) || [];
    var ti = L.temp.theaterIdx || 0;
    var ansN = L.theaterAnsweredCount ? L.theaterAnsweredCount(s) : Object.keys(s.theater || {}).length;
    var okN = L.theaterCorrectCount ? L.theaterCorrectCount(s) : 0;
    var stampOn = !!(s.stamps && s.stamps[7]);
    if(ti < 0 || ti >= eps.length) ti = 0;
    var ep = eps[ti] || null;
    var h = '';
    h += '<p class="lead">先当小侦探：看看下面的小剧场，哪句话不能听、哪一步做错了？再一起定下我们家的 5 条 AI 约定。</p>';
    if(ep){
      h += '<div class="panel theaterpanel"><div class="rowhead"><div><h3>🎭 判断小剧场 · 找找哪里不对</h3><span class="tag">预置演示 · 不联网也能玩</span></div><span class="tag blue">已答 '+ansN+' / '+eps.length+' 集 · 答对 '+okN+' 集</span></div>';
      h += '<p class="small m-hide">'+esc((D.theater && D.theater.notice) || '')+'</p>';
      h += '<p class="small theatergoal"><strong>约定守护章：</strong>'+(stampOn ? '✓ 已盖约定守护章（答完 3 集）' : '再答 '+(3-Math.min(3,ansN))+' 集就自动盖章，答错可以改') + '；5 集全对还能解锁「小剧场通关」徽章。</p>';
      h += '<div class="theatertabs">';
      eps.forEach(function(e, i){
        var answered = Object.prototype.hasOwnProperty.call(s.theater || {}, e.id);
        h += '<button class="tab theatertab'+(i===ti?' active':'')+(answered?' done':'')+'" data-act="theater-tab" data-i="'+i+'">'+esc(e.icon)+' '+(i+1)+(answered?' ✓':'')+'</button>';
      });
      h += '</div>';
      var answer = (s.theater && Object.prototype.hasOwnProperty.call(s.theater, ep.id)) ? s.theater[ep.id] : null;
      h += '<div class="theatercard" data-theater-id="'+esc(ep.id)+'"><div class="thead"><span class="theatericon">'+esc(ep.icon)+'</span><h4>'+esc(ep.title)+'</h4></div><p class="theaterscene">'+esc(ep.scene)+'</p>';
      h += '<p class="small"><strong>你会怎么做？点一个（3 个里只有 1 个对，看仔细）：</strong></p><div class="theateropts">';
      ep.options.forEach(function(op, oi){
        var cls = 'theateropt';
        if(answer !== null){
          if(op.ok) cls += ' ok';
          if(answer === oi && !op.ok) cls += ' bad';
          if(answer === oi) cls += ' sel';
        }
        h += '<button class="'+cls+'" data-act="theater-answer" data-i="'+oi+'">'+esc(op.text)+'</button>';
      });
      h += '</div>';
      if(answer !== null && ep.options[answer]){
        var chosen = ep.options[answer];
        h += '<div class="theaterfb '+(chosen.ok?'right':'wrong')+'"><strong>'+(chosen.ok?'✓ 判断正确！':'再想想～')+'</strong><span>'+esc(chosen.reply)+'</span><p class="theaterwhy">'+esc(ep.why)+'</p>';
        h += '<p class="theaterhint">'+(chosen.ok?'这一集过了，换下一集或读下面的约定。':'可以再点另一个选项试试。')+'</p></div>';
      }
      h += '</div></div>';
    }
    h += '<div class="agreebox">';
    D.agreement.forEach(function(a, i){
      h += '<label class="agreeitem'+(s.agreement[i]?' on':'')+'"><input type="checkbox" data-change="agreement" data-i="'+i+'"'+(s.agreement[i]?' checked':'')+'><span>'+esc(a)+'</span></label>';
    });
    h += '</div>';
    h += '<div class="stepinline"><button class="btn ghost" data-act="agree-all">全部同意 ✓</button></div>';
    h += '<p class="small" style="margin-top:8px">这条约定不是给 AI 的，是给我们自己的。</p>';
    return h;
  }

  L.stepContent = function(n){
    switch(n){
      case 0: return renderOpen();
      case 1: return renderOrigin();
      case 2: return renderClassifier();
      case 3: return renderNextWord();
      case 4: return renderHallucination();
      case 5: return renderSentence();
      case 6: return renderProject();
      case 7: return renderAgreement();
      default: return '';
    }
  };
  L.helpers = {
    tempCandidates: tempCandidates, candBars: candBars, tempStateText: tempStateText,
    findNWItem: findNWItem, topWord: topWord
  };
})();
