# -*- coding: utf-8 -*-
"""family AI lab v0.5.1: six animal-hosted explainer animations (bundled offline by build.py)."""
import os, sys, json, math, subprocess, wave, time, random, shutil

BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE)
from anim_engine import *  # noqa
import anim_engine as E

OUT = os.path.join(BASE, "out")
BUILD = os.path.join(BASE, "build")
TTS_DIR = os.path.join(BUILD, "tts")
TTS_PS1 = os.path.join(BASE, "tts.ps1")
TTS_RATE = 2


def _shot(state, tuan, lan, cam, sfx="pop"):
    return {"state": state, "tuan": tuan, "lan": lan, "cam": cam, "sfx": sfx}


CLIPS = [
    {
        "id": "overview", "idx": 0, "place": "首页开场总览", "stations": [],
        "title": "家庭 AI 实验室", "subtitle": "团团和蓝蓝的 AI 大冒险",
        "label": "预置演示动画 · 可随时跳过",
        "end_title": "八个探索站，从哪一站开始都行！", "end_sub": "想动手？点一站，马上开玩 →",
        "intro": 1.65, "outro": 2.15, "min_dur": 45, "max_dur": 60, "seed": 11,
        "lines": [
            {"speaker": "lan", "text": "团团，你觉得 AI 是什么？会说话的魔法盒吗？"},
            {"speaker": "tuan", "text": "它好像什么都懂，还能帮我写作业呢！"},
            {"speaker": "lan", "text": "先别急着相信。七十多年前，图灵就在问：机器能像人一样对话吗？"},
            {"speaker": "tuan", "text": "哇，原来它从好多例子里学，还会猜下一个词！"},
            {"speaker": "lan", "text": "可它也会一本正经地说错。重要的事，要核实来源。"},
            {"speaker": "tuan", "text": "那哪些话不能告诉它，哪些事不能让它替我们负责？"},
            {"speaker": "lan", "text": "我们一起定家庭约定。八个探索站，从哪一站开始都行！"},
            {"speaker": "both", "text": "欢迎来到，家庭 AI 实验室！"},
        ],
        "shots": [
            _shot("ask", "curious", "thinking", (640, 360, 1.0), "pop"),
            _shot("proud", "excited", "thinking", (620, 360, 1.04), "sparkle"),
            _shot("history", "curious", "thinking", (640, 345, 1.02), "whoosh"),
            _shot("learn", "excited", "happy", (640, 350, 1.03), "sparkle"),
            _shot("limits", "shock", "determined", (640, 350, 1.04), "bonk"),
            _shot("rules", "curious", "thinking", (640, 350, 1.03), "pop"),
            _shot("eight", "happy", "happy", (640, 360, 1.0), "whoosh"),
            _shot("welcome", "happy", "happy", (640, 360, 1.0), "pop"),
        ],
    },
    {
        "id": "origin", "idx": 1, "place": "第 2 站开头", "stations": [1],
        "title": "AI 不是新东西：七十多年大事记", "subtitle": "第 2 站 · 从图灵到 ChatGPT",
        "label": "预置演示动画 · 可随时跳过",
        "end_title": "AI 走了七十多年，一直在学说话", "end_sub": "去第 2 站，排一排 AI 大事记 →",
        "intro": 1.3, "outro": 1.8, "min_dur": 25, "max_dur": 38, "seed": 15,
        "lines": [
            {"speaker": "lan", "text": "AI 不是这三年才有的，已经走了七十多年。"},
            {"speaker": "tuan", "text": "七十多年前，图灵问：机器能像人一样说话吗？"},
            {"speaker": "lan", "text": "1950 年他问了这个问题，1955 年科学家们想让机器学会语言。"},
            {"speaker": "tuan", "text": "那时候，是把规则一条条写进去吗？"},
            {"speaker": "lan", "text": "对，可真实世界太复杂，规则写不完，还经历过两次寒冬。"},
            {"speaker": "tuan", "text": "那后来呢？"},
            {"speaker": "lan", "text": "它改从例子里学；2022 年 ChatGPT 走进我们生活。"},
        ],
        "shots": [
            _shot("old", "curious", "thinking", (640, 360, 1.0), "pop"),
            _shot("turing", "curious", "thinking", (640, 345, 1.02), "whoosh"),
            _shot("dartmouth", "excited", "happy", (640, 345, 1.03), "pop"),
            _shot("rules", "thinking", "thinking", (640, 342, 1.03), "pop"),
            _shot("winter", "worried", "worried", (640, 340, 1.04), "bonk"),
            _shot("learn", "excited", "happy", (640, 345, 1.03), "sparkle"),
            _shot("modern", "happy", "happy", (640, 345, 1.0), "ding"),
        ],
    },
    {
        "id": "learn", "idx": 2, "place": "第 3 站开头", "stations": [2],
        "title": "AI 是怎么学会的？", "subtitle": "第 3 站 · 从例子里学",
        "label": "预置演示动画 · 可随时跳过",
        "end_title": "例子偏了，它就会自信地认错", "end_sub": "去第 3 站，亲手喂它例子 →",
        "intro": 1.3, "outro": 1.8, "min_dur": 20, "max_dur": 40, "seed": 21,
        "lines": [
            {"speaker": "lan", "text": "AI 怎么学会认东西？不是背规则，是看你喂给它的例子。"},
            {"speaker": "tuan", "text": "只喂红苹果试试！"},
            {"speaker": "lan", "text": "看，它把所有圆的、红的都当成苹果，连番茄也认错啦。"},
            {"speaker": "tuan", "text": "再喂它几个番茄呢？"},
            {"speaker": "lan", "text": "苹果和番茄都喂上，边界才慢慢清楚；没喂过的，它只好硬猜。"},
            {"speaker": "tuan", "text": "原来例子偏了，它就会自信地认错呀！"},
        ],
        "shots": [
            _shot("empty", "curious", "thinking", (640, 345, 1.0), "pop"),
            _shot("feed_red", "excited", "thinking", (640, 345, 1.03), "whoosh"),
            _shot("wrong", "shock", "worried", (640, 340, 1.04), "bonk"),
            _shot("feed_more", "curious", "happy", (640, 345, 1.03), "pop"),
            _shot("boundary", "thinking", "determined", (640, 340, 1.03), "sparkle"),
            _shot("lesson", "excited", "happy", (640, 345, 1.0), "pop"),
        ],
    },
    {
        "id": "nextword", "idx": 3, "place": "第 4 站开头", "stations": [3],
        "title": "AI 怎么说话？", "subtitle": "第 4 站 · 猜下一个词",
        "label": "预置演示动画 · 可随时跳过",
        "end_title": "概率在排队，不是查字典", "end_sub": "去第 4 站，先猜再看概率 →",
        "intro": 1.3, "outro": 1.75, "min_dur": 20, "max_dur": 40, "seed": 31,
        "lines": [
            {"speaker": "lan", "text": "AI 说话，是一步一步猜下一个词。"},
            {"speaker": "tuan", "text": "我猜“下雨要带——”后面是“伞”！"},
            {"speaker": "lan", "text": "它也在几个词里算概率：伞最可能，雨衣、帽子也有可能。"},
            {"speaker": "tuan", "text": "换一个开头呢？"},
            {"speaker": "lan", "text": "开头一变，概率就跟着变。它不是查答案，是在猜最可能接下去的词。"},
            {"speaker": "tuan", "text": "调一调稳定和发散，它还敢说更意外的话呢！"},
        ],
        "shots": [
            _shot("stream", "curious", "thinking", (640, 345, 1.0), "pop"),
            _shot("guess", "excited", "happy", (620, 355, 1.03), "sparkle"),
            _shot("prob", "thinking", "determined", (640, 340, 1.04), "whoosh"),
            _shot("newcontext", "curious", "thinking", (620, 350, 1.03), "pop"),
            _shot("lesson", "thinking", "happy", (640, 345, 1.02), "ding"),
            _shot("temp", "excited", "happy", (640, 340, 1.04), "pop"),
        ],
    },
    {
        "id": "hallucination", "idx": 4, "place": "第 5 站开头", "stations": [4],
        "title": "AI 也会一本正经胡说？", "subtitle": "第 5 站 · 捉幻觉与核实",
        "label": "预置演示动画 · 可随时跳过",
        "end_title": "说得肯定，不等于说得对", "end_sub": "去第 5 站，用核实三问捉幻觉 →",
        "intro": 1.3, "outro": 1.85, "min_dur": 20, "max_dur": 40, "seed": 41,
        "lines": [
            {"speaker": "lan", "text": "糟糕！团团，AI 刚刚说有一本《会飞的土豆历险记》。"},
            {"speaker": "tuan", "text": "听起来好真！作者、年份都说得清清楚楚。"},
            {"speaker": "lan", "text": "可是查一查——根本没有这本书。它在一本正经地胡说。"},
            {"speaker": "tuan", "text": "为什么呀？"},
            {"speaker": "lan", "text": "它只管把最像答案的词接下去，不知道自己在编。"},
            {"speaker": "lan", "text": "要紧的事，先问：谁说的？原文在哪？还有别的来源吗？"},
            {"speaker": "tuan", "text": "我记住啦：说得肯定，不等于说得对！"},
        ],
        "shots": [
            _shot("book", "curious", "worried", (640, 340, 1.0), "whoosh"),
            _shot("believe", "love", "thinking", (640, 340, 1.03), "sparkle"),
            _shot("check", "shock", "determined", (640, 340, 1.04), "bonk"),
            _shot("why", "curious", "thinking", (640, 345, 1.02), "pop"),
            _shot("makeup", "thinking", "worried", (640, 340, 1.03), "whoosh"),
            _shot("verify", "curious", "determined", (640, 340, 1.03), "ding"),
            _shot("lesson", "excited", "happy", (640, 345, 1.0), "pop"),
        ],
    },
    {
        "id": "boundaries", "idx": 5, "place": "第 8 站开头", "stations": [7],
        "title": "和 AI 相处，先约好边界", "subtitle": "第 8 站 · 家庭 AI 约定",
        "label": "预置演示动画 · 可随时跳过",
        "end_title": "家庭 AI 约定，一起记住", "end_sub": "去第 8 站，一起定下我们的约定 →",
        "intro": 1.3, "outro": 1.8, "min_dur": 20, "max_dur": 40, "seed": 51,
        "lines": [
            {"speaker": "tuan", "text": "蓝蓝，AI 说把住址和密码发给它，就能领礼物，能信吗？"},
            {"speaker": "lan", "text": "不能！姓名、住址、学校、照片和密码，都不告诉 AI。"},
            {"speaker": "tuan", "text": "那它让我自己决定吃什么药呢？"},
            {"speaker": "lan", "text": "钱、健康和安全的大事，先查官方渠道或问大人。"},
            {"speaker": "tuan", "text": "它说得肯定，也不等于说得对！"},
            {"speaker": "lan", "text": "遇到奇怪或吓人的回答，停下来，告诉家人。"},
            {"speaker": "both", "text": "家庭 AI 约定，我们一起记住啦！"},
        ],
        "shots": [
            _shot("scam", "worried", "thinking", (640, 340, 1.0), "pop"),
            _shot("private", "worried", "determined", (640, 340, 1.03), "bonk"),
            _shot("medicine", "worried", "thinking", (640, 340, 1.02), "pop"),
            _shot("bigthings", "curious", "determined", (640, 340, 1.03), "ding"),
            _shot("sure", "determined", "happy", (620, 340, 1.03), "pop"),
            _shot("tell", "worried", "determined", (640, 340, 1.04), "ding"),
            _shot("promise", "happy", "happy", (640, 345, 1.0), "pop"),
        ],
    },
]
CLIP_BY_ID = {c["id"]: c for c in CLIPS}
SPEAKER_NAME = {"lan": "蓝蓝", "tuan": "团团", "both": "合", "narr": "旁白"}


def sparkles_around(p, x, y, age, radius=120, n=6, seed=1, colors=None, dur=0.9):
    rnd = random.Random(seed)
    colors = colors or [YELLOW, PAPER, PINK, SKY]
    q = ease_out(clamp(age / dur))
    for i in range(n):
        ang = rnd.random() * 6.283
        rr = radius * (0.45 + rnd.random() * 0.55) * q
        tw = 0.55 + 0.45 * math.sin(age * 6 + i * 1.7)
        draw_sparkle(p, x + math.cos(ang) * rr, y + math.sin(ang) * rr * 0.72, (5 + rnd.random() * 6) * tw, fill=colors[i % len(colors)], rot=0.2 * math.sin(age * 2 + i))


def arrow_line(p, x1, y1, x2, y2, fill=INK, width=5, head=14, cap=True):
    p.line([(x1, y1), (x2, y2)], fill=fill, width=width, cap=cap)
    ang = math.atan2(y2 - y1, x2 - x1)
    for s in (-1, 1):
        p.line([(x2, y2), (x2 - head * math.cos(ang - s * 0.55), y2 - head * math.sin(ang - s * 0.55))], fill=fill, width=width, cap=True)


def arrow_down(p, x, y1, y2, fill=INK, width=5, head=12):
    arrow_line(p, x, y1, x, y2, fill=fill, width=width, head=head)


def draw_pair(p, ctx, tx=220, ty=604, lx=1080, ly=602, ts=0.9, ls=0.94, face_t=1, face_l=-1,
              tuan_mood="happy", lan_mood="happy", tuan_hop=0.0, lan_hop=0.0, tuan_wave=False, lan_wave=False,
              tuan_arm=None, lan_arm=None, tuan_tail=0.0):
    t = ctx["t"]
    sp = ctx["speaker"]
    spk = ctx["speaking"]
    tk = dict(s=ts, face=face_t, mood=tuan_mood, speaking=(spk and sp in ("tuan", "both")), arm_l=0.12, arm_r=0.20,
              wave=bool(tuan_wave), hop=tuan_hop, tail_wag=tuan_tail)
    lk = dict(s=ls, face=face_l, mood=lan_mood, speaking=(spk and sp in ("lan", "both")), arm_l=0.18, arm_r=0.10,
              wave=bool(lan_wave), hop=lan_hop)
    if spk and sp == "tuan":
        tk["arm_r"] = 0.35
    if spk and sp == "lan":
        lk["arm_l"] = 0.37
    if spk and sp == "both":
        tk["arm_r"] = 0.31
        lk["arm_l"] = 0.31
    if tuan_arm is not None:
        tk["arm_l"], tk["arm_r"] = tuan_arm
    if lan_arm is not None:
        lk["arm_l"], lk["arm_r"] = lan_arm
    draw_fox(p, tx, ty, t, **tk)
    draw_owl(p, lx, ly, t, **lk)


# ================= scene: overview / hub =================
def scene_hub(p, ctx, clip):
    t, age, shot = ctx["t"], ctx["age"], ctx["shot"]
    state = shot.get("state")
    draw_common_bg(p, t, floor=(255, 235, 246), hill=(244, 228, 255), seed=3)
    # ----- props -----
    if state == "ask":
        bubble(p, 505, 292, 270, 80, "AI 是什么？", tail=(640, 438), fill=PAPER, size=32, bold=True)
        for k, (bx, by) in enumerate([(360, 320), (940, 300), (470, 430), (850, 430)]):
            draw_sparkle(p, bx + math.sin(t * 1.6 + k) * 8, by + math.sin(t * 1.3 + k) * 6, 12 + 3 * math.sin(t * 2 + k), fill=[YELLOW, LILAC, SKY, PINK][k])
    elif state == "proud":
        bubble(p, 24, 276, 280, 80, "我什么都懂！", tail=(190, 408), fill=YELLOW, size=30, bold=True)
        sparkles_around(p, 215, 420, age, radius=150, n=7, seed=2)
        pill(p, 640, 340, 300, 46, "还能帮我写作业！", fill=SKY_SOFT, size=22)
    elif state == "history":
        card(p, 300, 292, 680, 140, fill=PAPER, r=24, width=5)
        p.text(640, 318, "七十多年前，图灵就在问：", size=21, bold=True, fill=(74, 55, 120))
        labels = [("1950 · 图灵的问题", SKY_SOFT), ("后来 · 会看会听", PINK_SOFT), ("现在 · 聊天机器人", YELLOW)]
        cxs = [432, 640, 848]
        for i, (lab, col) in enumerate(labels):
            q = ease_back(clamp((age - 0.18 - i * 0.18) / 0.38))
            yoff = (1 - clamp(q, 0, 1.05)) * 18
            pill(p, cxs[i], 366 + yoff, 196, 50, lab, fill=col, size=19)
        p.text(536, 366, "→", size=26, bold=True)
        p.text(744, 366, "→", size=26, bold=True)
        p.text(640, 412, "机器能像人一样对话吗？", size=21, bold=True, fill=INK)
    elif state == "learn":
        defs = [("① 看例子", "苹果、番茄…", SKY_SOFT), ("② 找最像", "圆的、红的…", PINK_SOFT), ("③ 猜词", "概率在排队", LILAC_SOFT)]
        xs = [335, 545, 755]
        for i, (title, body, col) in enumerate(defs):
            q = ease_back(clamp((age - 0.12 - i * 0.16) / 0.36))
            y = 296 + (1 - clamp(q, 0, 1.05)) * 20
            card(p, xs[i], y, 190, 112, fill=col, r=20, width=4, shadow=True)
            p.text(xs[i] + 95, y + 32, title, size=24, bold=True)
            p.text(xs[i] + 95, y + 72, body, size=18, fill=(68, 48, 110))
        p.text(535, 350, "→", size=30, bold=True)
        p.text(745, 350, "→", size=30, bold=True)
        pill(p, 640, 432, 380, 38, "从例子里学，不是背规则", fill=PAPER, size=20)
        sparkles_around(p, 640, 360, age, radius=280, n=5, seed=8)
    elif state == "limits":
        card(p, 356, 284, 256, 156, fill=LILAC_SOFT, r=16, width=5)
        p.rounded_rect(358, 286, 28, 152, 10, fill=LILAC, outline=INK, width=4)
        p.text(500, 322, "会飞的", size=27, bold=True)
        p.text(500, 356, "土豆历险记", size=27, bold=True)
        p.text(500, 394, "王小明 著", size=17, fill=(74, 55, 120))
        # tiny flying potato on cover
        p.ellipse(716, 402, 22, 16, fill=(255, 205, 130), outline=INK, width=4)
        p.ellipse(700, 392, 14, 7, fill=(255, 255, 255), outline=INK, width=3)
        p.ellipse(733, 392, 14, 7, fill=(255, 255, 255), outline=INK, width=3)
        p.circle(712, 402, 2.2, fill=INK); p.circle(722, 402, 2.2, fill=INK)
        draw_magnifier(p, 780, 326, 52, handle=0.72)
        q = ease_back(clamp((age - 0.25) / 0.35))
        pill(p, 860, 396 + (1 - clamp(q, 0, 1.05)) * 14, 180, 40, "先核实来源", fill=PINK_SOFT, size=20)
        sparkles_around(p, 780, 330, age, radius=90, n=4, seed=5)
    elif state == "rules":
        draw_shield(p, 640, 356, s=0.82)
        items = [("姓名 · 住址", 424, 324, 176), ("学校 · 照片", 856, 324, 176)]
        for i, (lab, cx, cy, w) in enumerate(items):
            q = ease_out(clamp((age - 0.1 - i * 0.12) / 0.3))
            pill(p, cx, cy + (1 - q) * 12, w, 42, lab, fill=[SKY_SOFT, LILAC_SOFT][i], size=22)
        pill(p, 640, 452, 300, 42, "这些都不告诉 AI", fill=YELLOW, size=23)
    elif state in ("eight", "welcome"):
        cols = [PINK, LILAC, SKY, YELLOW]
        if state == "eight":
            centers = [(475, 306), (585, 306), (695, 306), (805, 306), (475, 376), (585, 376), (695, 376), (805, 376)]
            rr = 30
        else:
            centers = [(505, 300), (585, 300), (665, 300), (745, 300), (505, 360), (585, 360), (665, 360), (745, 360)]
            rr = 24
        for i, (cx, cy) in enumerate(centers):
            q = ease_back(clamp((age - 0.05 - i * 0.06) / 0.3))
            sc = clamp(q, 0, 1.08)
            if sc <= 0.01:
                continue
            p.circle(cx, cy + 5, rr * sc, fill=SHADOW)
            p.circle(cx, cy + math.sin(t * 2 + i) * 3, rr * sc, fill=cols[i % 4], outline=INK, width=4.5)
            p.text(cx, cy + math.sin(t * 2 + i) * 3, str(i + 1), size=rr * 0.95 * sc, bold=True)
        if state == "eight":
            pill(p, 640, 438, 440, 42, "8 个探索站 · 从哪一站开始都行", fill=PAPER, size=22)
        else:
            pill(p, 640, 426, 380, 46, "欢迎来到家庭 AI 实验室！", fill=YELLOW, size=25)
            sparkles_around(p, 640, 360, age, radius=300, n=6, seed=9)
    # ----- robot + characters -----
    rmood = {"ask": "happy", "proud": "proud", "history": "happy", "learn": "happy", "limits": "suspicious",
             "rules": "worried", "eight": "happy", "welcome": "happy"}.get(state, "happy")
    draw_robot(p, 640, 590, t, s=0.80, mood=rmood, label="小 AI", wave=(state == "welcome"))
    thop = lhop = 0.0
    if state == "proud" and age < 0.7:
        thop = 20 * math.sin(math.pi * clamp(age / 0.7))
    if state == "welcome":
        thop = 14 * abs(math.sin(age * math.pi * 1.4))
        lhop = 12 * abs(math.sin(age * math.pi * 1.4 + 0.6))
    if state == "eight":
        lhop = 6 * abs(math.sin(age * math.pi * 1.2))
    draw_pair(p, ctx, tx=215, ty=602, lx=1065, ly=600, ts=0.86, ls=0.89,
              tuan_mood=shot.get("tuan", "happy"), lan_mood=shot.get("lan", "happy"),
              tuan_hop=thop, lan_hop=lhop, tuan_wave=(state == "welcome"), lan_wave=(state == "welcome"))


# ================= scene: origin =================
def scene_origin(p, ctx, clip):
    t, age, shot = ctx["t"], ctx["age"], ctx["shot"]
    state = shot.get("state")
    draw_common_bg(p, t, floor=(243, 242, 255), hill=(231, 228, 252), seed=13)
    card(p, 250, 80, 780, 330, fill=PAPER, r=28, width=5)
    heads = {"old": "AI 已经七十多岁啦", "turing": "1950 · 图灵的问题",
             "dartmouth": "1955 · 达特茅斯会议", "rules": "那时候：人把规则写进去",
             "winter": "两次 AI 寒冬", "learn": "2012 · 改从例子里学",
             "modern": "2017 Transformer → 2022 ChatGPT"}
    hcol = {"old": SKY_SOFT, "turing": LILAC_SOFT, "dartmouth": SKY_SOFT, "rules": PINK_SOFT,
            "winter": (228, 244, 255), "learn": YELLOW, "modern": PINK_SOFT}.get(state, SKY_SOFT)
    pill(p, 640, 114, 430, 36, heads.get(state, "AI 大事记 · 预置演示"), fill=hcol, size=20)
    # timeline strip inside the board
    years = ["1950", "1955", "1970s", "2012", "2017", "2022"]
    xs = [356, 470, 598, 716, 822, 924]
    p.line([(340, 366), (940, 366)], fill=(196, 186, 220), width=5, cap=True)
    act = {"old": -1, "turing": 0, "dartmouth": 1, "rules": 1, "winter": 2, "learn": 3, "modern": 5}.get(state, -1)
    for i, (yy, xx) in enumerate(zip(years, xs)):
        on = act >= 0 and i <= act
        hot = i == act
        c = INK if on else (210, 200, 230)
        p.circle(xx, 366, 11 if hot else 9, fill=(PINK if hot else c), outline=INK, width=2.5)
        p.text(xx, 392, yy, size=13, bold=True, fill=(INK if on else (140, 128, 165)))
    if state == "old":
        p.text(640, 205, "七十多年啦！", size=42, bold=True)
        pill(p, 500, 278, 150, 46, "1950", fill=LILAC_SOFT, size=24)
        p.text(640, 278, "→", size=34, bold=True)
        pill(p, 780, 278, 150, 46, "2022", fill=SKY_SOFT, size=24)
        p.text(640, 326, "不是这三年才有的", size=21, bold=True, fill=(74, 55, 120))
    elif state == "turing":
        p.rounded_rect(410, 150, 460, 132, 20, fill=SKY_SOFT, outline=INK, width=4)
        p.text(640, 188, "图灵问：", size=22, bold=True, fill=(74, 55, 120))
        p.text(640, 232, "机器能像人一样", size=31, bold=True)
        p.text(640, 268, "说话吗？", size=31, bold=True)
        draw_magnifier(p, 850, 186, 30, handle=0.72)
        pill(p, 838, 262, 100, 34, "1950", fill=YELLOW, size=18)
        sparkles_around(p, 640, 214, age, radius=250, n=5, seed=14)
    elif state == "dartmouth":
        p.text(640, 176, "一群科学家开会，想让机器：", size=22, bold=True, fill=(74, 55, 120))
        labs = [("学语言", 458, PINK_SOFT), ("形成概念", 640, SKY_SOFT), ("解决问题", 822, LILAC_SOFT)]
        for i, (lab, cx, col) in enumerate(labs):
            q = ease_back(clamp((age - 0.14 - i * 0.16) / 0.36))
            pill(p, cx, 250 + (1 - clamp(q, 0, 1.05)) * 16, 172, 52, lab, fill=col, size=23)
        pill(p, 640, 322, 300, 32, "1956 年夏天开会研究", fill=YELLOW, size=17)
    elif state == "rules":
        rules = ["如果圆的 → 苹果", "如果红的 → 苹果", "如果甜的 → 苹果", "如果……"]
        for i, rr in enumerate(rules):
            q = ease_out(clamp((age - 0.12 - i * 0.18) / 0.34))
            cx = 640 + (1 - q) * (120 if i % 2 == 0 else -120)
            pill(p, cx, 176 + i * 37, 360, 32, rr, fill=(255, 244, 250) if i % 2 == 0 else SKY_SOFT, size=18)
        p.text(640, 332, "真实世界太复杂，规则写不完…", size=20, bold=True, fill=RED)
    elif state == "winter":
        for k in range(9):
            sx = 310 + ((k * 97 + t * (12 + k % 3 * 4)) % 640)
            sy = 150 + ((k * 53 + t * (20 + k % 4 * 6)) % 160)
            p.circle(sx, sy, 4 + (k % 2) * 2, fill=(255, 255, 255), outline=SKY, width=2)
        p.text(640, 172, "规则写不完，钱也花完了…", size=21, bold=True, fill=(74, 55, 120))
        for i, cx in enumerate([480, 800]):
            q = ease_back(clamp((age - 0.14 - i * 0.2) / 0.36))
            pill(p, cx, 236 + (1 - clamp(q, 0, 1.05)) * 14, 250, 54, ("第一次寒冬" if i == 0 else "第二次寒冬"), fill=(226, 244, 255), size=23)
        p.text(640, 248, "→", size=34, bold=True)
        p.text(640, 312, "演示很漂亮，一到真实世界就露馅", size=20, bold=True)
    elif state == "learn":
        p.text(640, 170, "不再全靠手写规则，改从例子里学：", size=21, bold=True, fill=(74, 55, 120))
        for i, (ax, kind) in enumerate([(500, "red"), (640, "tomato"), (780, "green")]):
            q = clamp((age - 0.14 - i * 0.16) / 0.5)
            yy = 232 - math.sin(math.pi * q) * 46
            draw_apple(p, ax, yy, 34, kind)
        p.text(640, 316, "苹果、番茄、青提……大量例子", size=21, bold=True)
        sparkles_around(p, 640, 250, age, radius=260, n=6, seed=16)
    elif state == "modern":
        q1 = ease_back(clamp((age - 0.10) / 0.35))
        q2 = ease_back(clamp((age - 0.34) / 0.35))
        pill(p, 440 + (1 - clamp(q1, 0, 1.05)) * 20, 192, 250, 46, "2017 · Transformer", fill=LILAC_SOFT, size=20)
        p.text(590, 192, "→", size=28, bold=True)
        pill(p, 790 + (1 - clamp(q2, 0, 1.05)) * 20, 192, 230, 46, "2022 · ChatGPT", fill=PINK_SOFT, size=21)
        bubble(p, 470, 246, 300, 54, "你好！帮我讲个故事", tail=(740, 302), fill=SKY_SOFT, size=21, bold=True)
        reply_q = ease_back(clamp((age - 0.55) / 0.35))
        pill(p, 820, 246 + (1 - clamp(reply_q, 0, 1.05)) * 12, 200, 50, "好呀，想听什么？", fill=YELLOW, size=20)
        p.text(640, 326, "AI 用聊天走进普通人的生活", size=20, bold=True, fill=(74, 55, 120))
        sparkles_around(p, 640, 190, age, radius=300, n=6, seed=17)
    rm = {"old": "happy", "turing": "thinking", "dartmouth": "happy", "rules": "confused",
          "winter": "worried", "learn": "happy", "modern": "proud"}.get(state, "happy")
    draw_robot(p, 640, 590, t, s=0.78, mood=rm, label="小 AI", wave=(state == "modern" and not ctx["speaking"]))
    thop = lhop = 0.0
    if state == "old":
        lhop = 6 * abs(math.sin(age * math.pi * 1.2))
    if state == "modern":
        thop = 8 * abs(math.sin(age * math.pi * 1.4))
    draw_pair(p, ctx, tx=190, ty=604, lx=1090, ly=602, ts=0.90, ls=0.94,
              tuan_mood=shot.get("tuan", "happy"), lan_mood=shot.get("lan", "happy"),
              tuan_hop=thop, lan_hop=lhop)
    if state in ("old", "modern"):
        sparkles_around(p, 640, 210, age, radius=280, n=5, seed=18)


# ================= scene: learn =================
def scene_learn(p, ctx, clip):
    t, age, shot = ctx["t"], ctx["age"], ctx["shot"]
    state = shot.get("state")
    draw_common_bg(p, t, floor=(250, 240, 255), hill=(235, 228, 255), seed=5)
    # machine board
    card(p, 320, 86, 640, 232, fill=PAPER, r=28, width=5)
    heads = {"empty": "AI 学习机 · 预置演示", "feed_red": "只喂红苹果，它会怎么想？", "wrong": "它把番茄认成了苹果",
             "feed_more": "再喂几个番茄", "boundary": "苹果和番茄都喂上", "lesson": "例子偏了，会怎样？"}
    hcol = {"empty": SKY_SOFT, "feed_red": PINK_SOFT, "wrong": YELLOW, "feed_more": LILAC_SOFT, "boundary": SKY_SOFT, "lesson": YELLOW}.get(state, SKY_SOFT)
    pill(p, 640, 112, 342, 36, heads.get(state, "AI 学习机 · 预置演示"), fill=hcol, size=19)
    p.rounded_rect(344, 134, 592, 164, 20, fill=SKY_SOFT, outline=INK, width=4)
    # screen content
    if state == "empty":
        p.text(640, 184, "还没喂例子，它会怎么认？", size=28, bold=True)
        p.text(640, 234, "先别背规则——看例子！", size=22, fill=(74, 55, 120))
    elif state == "feed_red":
        p.text(640, 164, "只喂过：红苹果 × 3", size=26, bold=True)
        for i in range(3):
            q = clamp((age - 0.22 - i * 0.16) / 0.5)
            ex, ey = 560 + i * 80, 236
            if q >= 1:
                qq = ease_back(clamp((age - 0.72 - i * 0.16) / 0.3))
                draw_apple(p, ex, ey - 2 * math.sin(t * 2 + i), 25, "red")
            else:
                sx, sy = 350 + i * 16, 426
                x = lerp(sx, ex, q)
                y = lerp(sy, ey, q) - math.sin(math.pi * q) * 80
                draw_apple(p, x, y, 22, "red")
        p.text(640, 280, "它只见过红苹果", size=20, fill=(74, 55, 120))
    elif state == "wrong":
        p.text(640, 160, "它看到番茄：", size=22, fill=(74, 55, 120))
        p.text(640, 208, "番茄 → 苹果", size=38, bold=True)
        p.text(640, 254, "而且非常确定！", size=21, bold=True, fill=(200, 47, 114))
        draw_cross(p, 884, 204, 24, width=8, bg=PAPER)
    elif state == "feed_more":
        p.text(640, 164, "再喂几个番茄", size=26, bold=True)
        for i in range(3):
            q = clamp((age - 0.22 - i * 0.16) / 0.5)
            ex, ey = 560 + i * 80, 236
            if q >= 1:
                draw_apple(p, ex, ey - 2 * math.sin(t * 2 + i), 25, "tomato")
            else:
                sx, sy = 940 - i * 16, 426
                x = lerp(sx, ex, q)
                y = lerp(sy, ey, q) - math.sin(math.pi * q) * 80
                draw_apple(p, x, y, 22, "tomato")
        p.text(640, 280, "多喂几个例子", size=20, fill=(74, 55, 120))
    elif state == "boundary":
        p.text(384, 180, "红苹果 → 苹果", size=27, bold=True, anchor="lm")
        draw_check(p, 900, 180, 13, width=6)
        p.text(384, 226, "番茄 → 番茄", size=27, bold=True, anchor="lm")
        draw_check(p, 900, 226, 13, width=6)
        p.text(384, 270, "没喂过的青提 → 它只好硬猜", size=21, anchor="lm", fill=(74, 55, 120))
        draw_apple(p, 900, 268, 16, "grape")
    elif state == "lesson":
        q = ease_back(clamp((age - 0.15) / 0.35))
        pill(p, 486, 196 + (1 - clamp(q, 0, 1.05)) * 14, 236, 60, "例子少 / 偏", fill=PINK_SOFT, size=26)
        p.text(640, 196, "→", size=42, bold=True)
        q2 = ease_back(clamp((age - 0.38) / 0.35))
        pill(p, 796, 196 + (1 - clamp(q2, 0, 1.05)) * 14, 236, 60, "自信认错", fill=YELLOW, size=26)
        p.text(640, 256, "例子够多、够全，边界才清楚", size=22, bold=True)
    # tray + example fruits
    p.rounded_rect(310, 452, 660, 16, 8, fill=(255, 247, 252), outline=INK, width=3.5)
    for i in range(3):
        draw_apple(p, 372 + i * 58, 420, 25, "red")
        if state != "wrong":
            draw_apple(p, 792 + i * 58, 420, 25, "tomato")
    pill(p, 430, 382, 150, 32, "红苹果", fill=PINK_SOFT, size=18)
    pill(p, 850, 382, 150, 32, "番茄", fill=(255, 238, 214), size=18)
    if state == "wrong":
        draw_apple(p, 690, 412, 40, "tomato", face="?", t=t)
    if state in ("feed_more", "boundary"):
        # a few extra tomatoes on the tray right side already drawn; pop highlight
        sparkles_around(p, 850, 410, age, radius=70, n=4, seed=7)
    # robot
    rm = {"empty": "happy", "feed_red": "happy", "wrong": "confused", "feed_more": "happy", "boundary": "confused", "lesson": "proud"}.get(state, "happy")
    draw_robot(p, 640, 590, t, s=0.78, mood=rm, label="小 AI", wave=(state == "lesson" and not ctx["speaking"]))
    draw_pair(p, ctx, tx=190, ty=604, lx=1090, ly=602, ts=0.90, ls=0.94,
              tuan_mood=shot.get("tuan", "happy"), lan_mood=shot.get("lan", "happy"))
    if state in ("lesson", "feed_red"):
        sparkles_around(p, 640, 240, age, radius=260, n=6, seed=11)
    if state == "boundary":
        for k, (bx, by) in enumerate([(470, 168), (800, 168), (630, 290)]):
            tw = 0.6 + 0.4 * math.sin(age * 4 + k)
            draw_sparkle(p, bx, by, 8 * tw, fill=YELLOW)


# ================= scene: nextword =================
def scene_nextword(p, ctx, clip):
    t, age, shot = ctx["t"], ctx["age"], ctx["shot"]
    state = shot.get("state")
    draw_common_bg(p, t, floor=(236, 244, 255), hill=(224, 236, 255), seed=7)
    card(p, 300, 78, 680, 310, fill=PAPER, r=28, width=5)
    heads = {"stream": "它在猜下一个词", "guess": "先猜，再看", "prob": "它算的是概率",
             "newcontext": "换个开头试试", "lesson": "不是查字典", "temp": "调一调：稳定 ←→ 发散"}
    hcol = {"stream": SKY_SOFT, "guess": YELLOW, "prob": PINK_SOFT, "newcontext": LILAC_SOFT, "lesson": SKY_SOFT, "temp": YELLOW}.get(state, SKY_SOFT)
    pill(p, 640, 104, 320, 36, heads.get(state, "猜下一个词"), fill=hcol, size=20)
    p.rounded_rect(326, 132, 628, 236, 20, fill=SKY_SOFT, outline=INK, width=4)
    if state == "stream":
        p.text(640, 184, "下雨要带 ___", size=42, bold=True)
        toks = ["下", "雨", "要", "带", "___"]
        cols = [PINK_SOFT, LILAC_SOFT, SKY_SOFT, YELLOW, PAPER]
        for i, tk in enumerate(toks):
            q = ease_back(clamp((age - 0.12 - i * 0.13) / 0.3))
            cx = 640 + (i - 2) * 72
            yoff = (1 - clamp(q, 0, 1.05)) * 16
            pill(p, cx, 256 + yoff, 60, 48, tk, fill=cols[i], size=25 if tk != "___" else 22)
        p.text(640, 326, "一个字一个字往下猜", size=22, fill=(74, 55, 120))
    elif state == "guess":
        p.text(640, 180, "下雨要带 ___", size=42, bold=True)
        pill(p, 640, 270, 240, 62, "是「伞」！", fill=YELLOW, size=32)
        p.text(640, 328, "先猜一猜，再看概率", size=22, fill=(74, 55, 120))
    elif state in ("prob", "newcontext"):
        sent = "下雨要带 ___" if state == "prob" else "太阳好大，要带 ___"
        rows = [("伞", 68), ("雨衣", 22), ("帽子", 10)] if state == "prob" else [("帽子", 58), ("水", 27), ("伞", 15)]
        p.text(640, 164, sent, size=39, bold=True)
        draw_bars(p, 352, 206, 576, rows, animate=ease_out(clamp(age / 0.85)), size=24, gap=8, bar_h=24, highlight=0)
        cap = "概率最高的，接下去最可能" if state == "prob" else "开头变了，概率也跟着变"
        p.text(640, 332, cap, size=21, fill=(74, 55, 120))
    elif state == "lesson":
        q = ease_back(clamp((age - 0.1) / 0.32))
        pill(p, 480, 194 + (1 - clamp(q, 0, 1.05)) * 14, 236, 62, "不是查答案", fill=PAPER, size=26)
        p.text(640, 194, "→", size=42, bold=True)
        q2 = ease_back(clamp((age - 0.32) / 0.32))
        pill(p, 802, 194 + (1 - clamp(q2, 0, 1.05)) * 14, 252, 62, "猜最可能的词", fill=YELLOW, size=26)
        p.text(640, 262, "开头一变，概率就跟着变", size=24, bold=True)
        p.text(640, 316, "它不是在查字典，是在排队猜词", size=21, fill=(74, 55, 120))
    elif state == "temp":
        p.text(640, 164, "下雨要带 ___", size=38, bold=True)
        rows = [("伞", 52), ("雨衣", 28), ("西瓜", 20)]
        draw_bars(p, 352, 198, 576, rows, animate=ease_out(clamp(age / 0.8)), size=23, gap=8, bar_h=22, highlight=0)
        p.rounded_rect(404, 304, 472, 12, 6, fill=PAPER, outline=INK, width=3)
        q = ease(clamp(age / 1.5))
        kx = lerp(430, 850, q)
        p.circle(kx, 310, 16, fill=PINK, outline=INK, width=5)
        p.text(384, 336, "稳定", size=19, bold=True, anchor="rm")
        p.text(896, 336, "发散", size=19, bold=True, anchor="lm")
    if state == "guess":
        bubble(p, 26, 272, 252, 74, "我猜是「伞」！", tail=(182, 420), fill=YELLOW, size=25, bold=True)
    rm = {"stream": "happy", "guess": "happy", "prob": "proud", "newcontext": "confused", "lesson": "happy", "temp": "happy"}.get(state, "happy")
    draw_robot(p, 640, 590, t, s=0.78, mood=rm, label="小 AI", wave=(state == "temp" and not ctx["speaking"]))
    draw_pair(p, ctx, tx=200, ty=604, lx=1080, ly=602, ts=0.90, ls=0.94,
              tuan_mood=shot.get("tuan", "happy"), lan_mood=shot.get("lan", "happy"))
    if state == "temp":
        for k, (bx, by) in enumerate([(930, 330), (350, 280), (950, 200)]):
            tw = 0.6 + 0.4 * math.sin(age * 5 + k)
            draw_sparkle(p, bx, by, 9 * tw, fill=[YELLOW, PAPER, PINK][k])
    if state == "lesson":
        sparkles_around(p, 640, 200, age, radius=240, n=5, seed=4)


# ================= scene: hallucination =================
def draw_book_prop(p, cx, cy, s=1.0, t=0.0):
    w, h = 280 * s, 176 * s
    x, y = cx - w / 2, cy - h / 2 + math.sin(t * 2.0) * 4
    card(p, x, y, w, h, fill=LILAC_SOFT, r=16, width=5)
    p.rounded_rect(x + 2, y + 2, 30 * s, h - 4, 12 * s, fill=LILAC, outline=INK, width=4)
    p.text(cx + 12 * s, y + 52 * s, "会飞的", size=29 * s, bold=True)
    p.text(cx + 12 * s, y + 90 * s, "土豆历险记", size=29 * s, bold=True)
    p.text(cx + 12 * s, y + 132 * s, "王小明 著", size=17 * s, fill=(74, 55, 120))
    # flying potato on cover
    px, py = x + w - 50 * s, y + h - 48 * s
    p.ellipse(px - 22 * s, py - 8 * s, 14 * s, 7 * s, fill=(255, 255, 255), outline=INK, width=3)
    p.ellipse(px + 22 * s, py - 8 * s, 14 * s, 7 * s, fill=(255, 255, 255), outline=INK, width=3)
    p.ellipse(px, py, 25 * s, 17 * s, fill=(255, 205, 130), outline=INK, width=4)
    p.circle(px - 8 * s, py - 2 * s, 2.4 * s, fill=INK)
    p.circle(px + 8 * s, py - 2 * s, 2.4 * s, fill=INK)
    p.arc(px, py + 3 * s, 7 * s, 4 * s, 20, 160, INK, 2.5)


def scene_hallucination(p, ctx, clip):
    t, age, shot = ctx["t"], ctx["age"], ctx["shot"]
    state = shot.get("state")
    draw_common_bg(p, t, floor=(246, 236, 255), hill=(228, 220, 255), seed=9, moon=True, stars=True)
    if state in ("book", "believe", "check"):
        if state == "book":
            s = 0.86 + 0.14 * ease_back(clamp(age / 0.5))
            draw_book_prop(p, 640, 244 - (1 - s) * 90, s=s, t=t)
            pill(p, 640, 384, 240, 38, "AI 说：出了本新书！", fill=PINK_SOFT, size=19)
            sparkles_around(p, 640, 244, age, radius=180, n=5, seed=3)
        else:
            dx = 0.0
            if state == "check" and age < 0.7:
                dx = math.sin(age * 28) * 6 * (1 - age / 0.7)
            draw_book_prop(p, 640 + dx, 244, s=1.0, t=t)
            for i, (lab, cx, col) in enumerate([("作者：王小明", 392, SKY_SOFT), ("2016 年出版", 888, YELLOW)]):
                q = ease_back(clamp((age - 0.1 - i * 0.14) / 0.34))
                pill(p, cx, 360 + (1 - clamp(q, 0, 1.05)) * 16, 200, 40, lab, fill=col, size=20)
            if state == "believe":
                sparkles_around(p, 640, 244, age, radius=200, n=7, seed=6)
            if state == "check":
                q = clamp(age / 1.25)
                mx, my = lerp(500, 790, q), 244 + math.sin(q * math.pi * 2) * 20
                draw_magnifier(p, mx, my, 54, handle=0.72)
                if age > 0.52:
                    q2 = ease_back(clamp((age - 0.52) / 0.35))
                    qq = clamp(q2, 0, 1.05)
                    card(p, 640 - 140 * qq, 208, 280 * qq, 68, fill=PAPER, r=12, outline=(200, 47, 114), width=6, shadow=False)
                    if qq > 0.75:
                        p.text(640, 242, "查无此书！", size=38, bold=True, fill=(200, 47, 114))
    elif state == "why":
        bubble(p, 470, 196, 340, 124, "为什么？", tail=(560, 336), fill=PAPER, size=46, bold=True)
        for k, (bx, by) in enumerate([(360, 330), (920, 300), (860, 390)]):
            p.text(bx, by, "？", size=56 + 10 * math.sin(t * 2 + k), bold=True, fill=[LILAC, SKY, PINK][k], stroke_width=4, stroke_fill=INK)
    elif state == "makeup":
        toks = [("最像", 512, SKY_SOFT), ("答案", 640, PINK_SOFT), ("的词", 768, YELLOW)]
        for i, (lab, cx, col) in enumerate(toks):
            q = ease_back(clamp((age - 0.08 - i * 0.12) / 0.3))
            pill(p, cx, 184 + (1 - clamp(q, 0, 1.05)) * 14, 104, 46, lab, fill=col, size=25)
        p.text(576, 184, "+", size=28, bold=True)
        p.text(704, 184, "+", size=28, bold=True)
        arrow_down(p, 640, 216, 258, width=5, head=12)
        q = ease_back(clamp((age - 0.42) / 0.32))
        card(p, 640 - 170, 268 + (1 - clamp(q, 0, 1.05)) * 14, 340, 78, fill=PAPER, r=18, width=4)
        p.text(640, 307 + (1 - clamp(q, 0, 1.05)) * 14, "它不知道自己在编", size=28, bold=True)
        p.text(640, 382, "接下去，就成了一段话", size=21, fill=(74, 55, 120))
    elif state == "verify":
        cards = [("谁说的？", "看作者 / 来源", SKY_SOFT), ("原文在哪？", "找原文 / 出处", PINK_SOFT), ("还有来源吗？", "找第二个来源", YELLOW)]
        cxs = [430, 640, 850]
        for i, (title, body, col) in enumerate(cards):
            q = ease_back(clamp((age - 0.15 - i * 0.24) / 0.34))
            qq = clamp(q, 0, 1.05)
            y = 164 + (1 - qq) * 22
            card(p, cxs[i] - 98, y, 196, 124, fill=PAPER, r=18, width=4, shadow=True)
            p.rounded_rect(cxs[i] - 78, y + 10, 156, 34, 12, fill=col)
            p.text(cxs[i], y + 27, title, size=25, bold=True)
            p.text(cxs[i], y + 78, body, size=18, fill=(68, 48, 110))
            if i == 0:
                p.circle(cxs[i] - 62, y + 96, 10, fill=col, outline=INK, width=3)
            elif i == 1:
                draw_magnifier(p, cxs[i] - 62, y + 94, 10, handle=0.7)
            else:
                p.circle(cxs[i] - 68, y + 92, 7, fill=col, outline=INK, width=3); p.circle(cxs[i] - 56, y + 100, 7, fill=col, outline=INK, width=3)
        pill(p, 640, 342, 440, 42, "重要的事，至少核实一次", fill=YELLOW, size=22)
    elif state == "lesson":
        card(p, 300, 186, 680, 144, fill=PAPER, r=28, width=6)
        p.text(640, 240, "说得肯定 ≠ 说得对", size=50, bold=True)
        pill(p, 640, 302, 380, 38, "重要的事：先核实来源", fill=SKY_SOFT, size=21)
        sparkles_around(p, 640, 250, age, radius=300, n=6, seed=8)
    rm = {"book": "proud", "believe": "proud", "check": "guilty", "why": "confused", "makeup": "guilty", "verify": "suspicious", "lesson": "happy"}.get(state, "happy")
    draw_robot(p, 640, 590, t, s=0.76, mood=rm, label="小 AI", wave=(state == "lesson" and not ctx["speaking"]))
    draw_pair(p, ctx, tx=200, ty=604, lx=1080, ly=602, ts=0.90, ls=0.94,
              tuan_mood=shot.get("tuan", "happy"), lan_mood=shot.get("lan", "happy"))
    if state == "check":
        for k, (bx, by) in enumerate([(340, 200), (930, 300), (520, 150)]):
            if age > 0.55:
                tw = 0.6 + 0.4 * math.sin(age * 8 + k)
                draw_sparkle(p, bx, by, 9 * tw, fill=[PINK, YELLOW, SKY][k])


# ================= scene: boundaries =================
def scene_boundaries(p, ctx, clip):
    t, age, shot = ctx["t"], ctx["age"], ctx["shot"]
    state = shot.get("state")
    draw_common_bg(p, t, floor=(255, 240, 230), hill=(255, 228, 236), seed=13)
    card(p, 310, 86, 660, 330, fill=PAPER, r=28, width=5)
    heads = {"scam": "AI 这样说 · 预置演示", "private": "不能告诉 AI 的秘密", "medicine": "AI 这样说 · 预置演示",
             "bigthings": "要紧的事，谁来决定？", "sure": "它说得肯定，就一定对吗？",
             "tell": "遇到奇怪或吓人的回答", "promise": "我们的家庭 AI 约定"}
    hcol = {"scam": PINK_SOFT, "private": SKY_SOFT, "medicine": YELLOW, "bigthings": LILAC_SOFT, "sure": PINK_SOFT, "tell": YELLOW, "promise": SKY_SOFT}.get(state, SKY_SOFT)
    pill(p, 640, 112, 350, 36, heads.get(state, "预置演示"), fill=hcol, size=19)
    if state == "scam":
        p.rounded_rect(350, 150, 580, 100, 20, fill=SKY_SOFT, outline=INK, width=4)
        p.text(640, 200, "把住址和密码发给我，\n就能领礼物！", size=29, bold=True)
        p.text(520, 312, "能信吗？", size=34, bold=True)
        # gift box
        p.rounded_rect(810, 306, 76, 62, 8, fill=YELLOW, outline=INK, width=5)
        p.rect(840, 306, 16, 62, fill=PINK)
        p.ellipse(834, 300, 16, 10, fill=PINK, outline=INK, width=4)
        p.ellipse(862, 300, 16, 10, fill=PINK, outline=INK, width=4)
        p.text(640, 376, "先停一下，别急着发", size=21, fill=(74, 55, 120))
    elif state == "private":
        items = [("姓名", 470, 176), ("住址", 640, 176), ("学校", 810, 176), ("照片", 555, 238), ("密码", 725, 238)]
        for i, (lab, cx, cy) in enumerate(items):
            q = ease_back(clamp((age - 0.08 - i * 0.1) / 0.3))
            pill(p, cx, cy + (1 - clamp(q, 0, 1.05)) * 12, 150, 46, lab, fill=[SKY_SOFT, PINK_SOFT, LILAC_SOFT, YELLOW, (255, 238, 214)][i], size=24)
        draw_shield(p, 640, 338, s=0.62)
        p.text(640, 398, "这些都不告诉 AI", size=22, bold=True)
    elif state == "medicine":
        p.rounded_rect(350, 150, 580, 100, 20, fill=SKY_SOFT, outline=INK, width=4)
        p.text(640, 200, "你自己决定\n吃什么药吧！", size=29, bold=True)
        p.rounded_rect(550, 292, 180, 52, 26, fill=PAPER, outline=INK, width=5)
        p.rounded_rect(550, 292, 96, 52, 26, fill=PINK, outline=INK, width=5)
        p.circle(598, 318, 5, fill=(255, 255, 255))
        p.text(640, 378, "药不能随便自己选，要问医生或大人", size=21, fill=(74, 55, 120))
    elif state == "bigthings":
        for i, (lab, cx, col) in enumerate([("钱", 470, YELLOW), ("健康", 640, PINK_SOFT), ("安全", 810, SKY_SOFT)]):
            q = ease_back(clamp((age - 0.06 - i * 0.1) / 0.3))
            pill(p, cx, 176 + (1 - clamp(q, 0, 1.05)) * 12, 150, 48, lab, fill=col, size=25)
        arrow_down(p, 640, 208, 240, width=5, head=12)
        q = ease_back(clamp((age - 0.36) / 0.3))
        pill(p, 510, 266 + (1 - clamp(q, 0, 1.05)) * 12, 226, 50, "查官方渠道", fill=GREEN_SOFT, size=24)
        pill(p, 782, 266 + (1 - clamp(q, 0, 1.05)) * 12, 180, 50, "问大人", fill=LILAC_SOFT, size=24)
        p.text(640, 332, "要紧的事，不靠 AI 拍板", size=22, bold=True)
        p.text(640, 374, "钱、健康、安全，先查官方渠道或问大人", size=19, fill=(74, 55, 120))
    elif state == "sure":
        q1 = ease_back(clamp(age / 0.32))
        card(p, 360, 160 + (1 - clamp(q1, 0, 1.05)) * 14, 230, 92, fill=SKY_SOFT, r=18, width=4, shadow=False)
        p.text(475, 206 + (1 - clamp(q1, 0, 1.05)) * 14, "说得很肯定", size=28, bold=True)
        p.text(640, 206, "≠", size=52, bold=True)
        q2 = ease_back(clamp((age - 0.2) / 0.32))
        card(p, 690, 160 + (1 - clamp(q2, 0, 1.05)) * 14, 230, 92, fill=PINK_SOFT, r=18, width=4, shadow=False)
        p.text(805, 206 + (1 - clamp(q2, 0, 1.05)) * 14, "就一定对吗？", size=27, bold=True)
        pill(p, 640, 296, 440, 52, "不一定！先核实来源", fill=YELLOW, size=27)
        p.text(640, 356, "说得肯定，不等于说得对", size=21, fill=(74, 55, 120))
    elif state == "tell":
        p.circle(470, 244, 52, fill=YELLOW, outline=INK, width=6)
        p.text(470, 240, "!", size=72, bold=True, fill=(200, 47, 114))
        pill(p, 470, 326, 150, 40, "停下来", fill=PINK_SOFT, size=22)
        arrow_line(p, 548, 244, 694, 244, width=6, head=14)
        p.poly([(770, 176), (696, 240), (844, 240)], fill=PINK, outline=INK, width=5)
        p.rounded_rect(712, 238, 116, 92, 10, fill=PAPER, outline=INK, width=5)
        p.rounded_rect(750, 284, 40, 46, 8, fill=SKY, outline=INK, width=4)
        draw_heart(p, 770, 252, 13, fill=PINK, outline=INK, width=3)
        pill(p, 770, 336, 168, 40, "告诉家人", fill=SKY_SOFT, size=22)
        p.text(640, 386, "奇怪、吓人的回答，不要一个人扛", size=20, fill=(74, 55, 120))
        for k in range(3):
            draw_heart(p, 700 + k * 66, 140 + math.sin(t * 2 + k) * 5, 11 + 2 * math.sin(t * 2 + k), fill=[PINK, LILAC, SKY][k], outline=INK, width=3)
    elif state == "promise":
        rows = [("1 隐私不告诉：姓名、住址、学校、照片、密码", PINK_SOFT),
                ("2 大事（钱、健康、安全）问大人或查官方", SKY_SOFT),
                ("3 作业先自己想，AI 当陪练", LILAC_SOFT),
                ("4 说得肯定不等于说得对，至少核实一次", YELLOW),
                ("5 遇到奇怪或吓人的回答，告诉家人", (255, 238, 214))]
        for i, (lab, col) in enumerate(rows):
            q = ease_back(clamp((age - 0.1 - i * 0.12) / 0.32))
            qq = clamp(q, 0, 1.05)
            y = 156 + i * 46 + (1 - qq) * 12
            pill(p, 640, y, 548, 38, lab, fill=col, size=20)
            draw_check(p, 390, y, 9, width=5.5)
        p.text(640, 398, "这条约定不是给 AI 的，是给我们自己的。", size=20, bold=True, fill=(74, 55, 120))
    rm = {"scam": "confused", "private": "guilty", "medicine": "worried", "bigthings": "guilty", "sure": "suspicious", "tell": "worried", "promise": "happy"}.get(state, "happy")
    draw_robot(p, 640, 590, t, s=0.72, mood=rm, label="小 AI", wave=(state == "promise" and not ctx["speaking"]))
    thop = lhop = 0.0
    if state == "promise":
        thop = 13 * abs(math.sin(age * math.pi * 1.4))
        lhop = 11 * abs(math.sin(age * math.pi * 1.4 + 0.6))
    draw_pair(p, ctx, tx=195, ty=604, lx=1085, ly=602, ts=0.90, ls=0.94,
              tuan_mood=shot.get("tuan", "happy"), lan_mood=shot.get("lan", "happy"),
              tuan_hop=thop, lan_hop=lhop, tuan_wave=(state == "promise"), lan_wave=(state == "promise"))
    if state in ("promise", "tell"):
        sparkles_around(p, 640, 250, age, radius=300, n=6, seed=12)


SCENES = {"overview": scene_hub, "origin": scene_origin, "learn": scene_learn, "nextword": scene_nextword, "hallucination": scene_hallucination, "boundaries": scene_boundaries}


# ================= timeline / TTS / pipeline =================
def tts_path(clip, i):
    return os.path.join(TTS_DIR, clip["id"], f"line_{i:02d}.wav")


def wav_duration(path):
    with wave.open(path, "rb") as w:
        return w.getnframes() / float(w.getframerate())


def ensure_tts(clips, force=False):
    os.makedirs(TTS_DIR, exist_ok=True)
    jobs = []
    for c in clips:
        os.makedirs(os.path.join(TTS_DIR, c["id"]), exist_ok=True)
        for i, ln in enumerate(c["lines"]):
            fp = tts_path(c, i)
            if force or not os.path.exists(fp) or os.path.getsize(fp) < 800:
                jobs.append({"path": fp.replace("\\", "/"), "text": ln["text"]})
    if not jobs:
        return
    if not os.path.exists(TTS_PS1):
        raise FileNotFoundError(f"missing TTS script: {TTS_PS1}")
    jf = os.path.join(TTS_DIR, "jobs.json")
    with open(jf, "w", encoding="utf-8") as f:
        json.dump(jobs, f, ensure_ascii=False, indent=1)
    env = os.environ.copy()
    env["TTS_RATE"] = str(TTS_RATE)
    cmd = ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", TTS_PS1, "-JobsFile", jf]
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", env=env, timeout=180)
    if r.returncode != 0:
        raise RuntimeError(f"TTS failed rc={r.returncode}: {r.stdout[-800:]} {r.stderr[-800:]}")
    for j in jobs:
        if not os.path.exists(j["path"]) or os.path.getsize(j["path"]) < 800:
            raise RuntimeError("TTS did not produce " + j["path"])
    print(f"TTS: generated {len(jobs)} lines (rate={TTS_RATE})", flush=True)


def build_timeline(clip):
    n = len(clip["lines"])
    assert len(clip["shots"]) == n, f"{clip['id']}: shots/lines mismatch"
    intro, outro = clip["intro"], clip["outro"]
    gap = 0.16
    durs = [wav_duration(tts_path(clip, i)) for i in range(n)]
    cues, shots, sfx_events = [], [], []
    tcur = intro
    for i, (ln, dur) in enumerate(zip(clip["lines"], durs)):
        cues.append({"i": i, "speaker": ln["speaker"], "text": ln["text"], "wav": tts_path(clip, i).replace("\\", "/"),
                     "start": round(tcur, 3), "end": round(tcur + dur, 3), "dur": round(dur, 3)})
        tcur += dur + gap
    voice_end = tcur - gap
    total = voice_end + 0.05 + outro
    if total < clip["min_dur"]:
        outro += clip["min_dur"] - total
        total = clip["min_dur"]
    if total > clip["max_dur"]:
        raise RuntimeError(f"{clip['id']} too long: {total:.2f}s > {clip['max_dur']}s (voice_end={voice_end:.2f})")
    total = round(total, 2)
    outro_start = round(total - outro, 2)
    t0s = [0.0] + [max(0.0, cues[i]["start"] - 0.10) for i in range(1, n)]
    shots = []
    for i, sh in enumerate(clip["shots"]):
        t0 = t0s[i]
        t1 = t0s[i + 1] if i + 1 < n else outro_start
        s2 = dict(sh)
        s2.update({"idx": i, "t0": round(t0, 3), "t1": round(t1, 3)})
        shots.append(s2)
    for i, sh in enumerate(shots):
        kind = sh.get("sfx")
        if kind:
            ts = intro * 0.55 if i == 0 else sh["t0"] + 0.03
            sfx_events.append((kind, round(ts, 3)))
    sfx_events.append(("sparkle", 0.06))
    sfx_events.append(("tada", round(outro_start + 0.04, 3)))
    sfx_events = sorted({(k, round(t, 2)) for k, t in sfx_events}, key=lambda x: x[1])
    c = dict(clip)
    c.update({"total": total, "cues": cues, "shots": shots, "sfx_events": sfx_events, "outro_start": outro_start,
              "voice_end": round(voice_end, 2), "gap": gap})
    return c


def vtt_time(sec):
    ms = int(round(sec * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d}.{ms:03d}"


def build_vtt(cues):
    out = ["WEBVTT", ""]
    for k, c in enumerate(cues, 1):
        out += [str(k), f"{vtt_time(c['start'])} --> {vtt_time(c['end'])}", c["text"], ""]
    return "\n".join(out)


def transcript_of(cues):
    return [{"start": c["start"], "end": c["end"], "speaker": SPEAKER_NAME.get(c["speaker"], c["speaker"]), "text": c["text"]} for c in cues]


def render_one(clip, crf=26):
    os.makedirs(OUT, exist_ok=True)
    mp4 = os.path.join(OUT, clip["id"] + ".mp4")
    poster = os.path.join(OUT, "poster-" + clip["id"] + ".jpg")
    preview = os.path.join(OUT, "preview-" + clip["id"] + ".jpg")
    render_clip(clip, SCENES[clip["id"]], mp4, poster, preview_jpg=preview, crf=crf)
    return mp4, poster


def write_manifest(timelines, outdir, force_all=True):
    eps = []
    total_bytes = 0
    for c in timelines:
        mp4 = os.path.join(outdir, c["id"] + ".mp4")
        poster = os.path.join(outdir, "poster-" + c["id"] + ".jpg")
        if not os.path.exists(mp4):
            continue
        vtt = build_vtt(c["cues"])
        vtt_path = os.path.join(outdir, c["id"] + ".vtt")
        with open(vtt_path, "w", encoding="utf-8") as f:
            f.write(vtt)
        size = os.path.getsize(mp4)
        total_bytes += size
        eps.append({
            "id": c["id"], "idx": c["idx"], "title": c["title"], "subtitle": c["subtitle"], "place": c["place"],
            "stations": c["stations"], "duration": c["total"], "width": E.W, "height": E.H, "fps": E.FPS,
            "mp4": c["id"] + ".mp4", "poster": "poster-" + c["id"] + ".jpg", "vtt": c["id"] + ".vtt",
            "bytes": size, "poster_bytes": os.path.getsize(poster) if os.path.exists(poster) else 0,
            "intro": c["intro"], "outro_start": c["outro_start"],
            "transcript": transcript_of(c["cues"]),
            "voice": "Microsoft Huihui Desktop（本机离线中文语音合成，rate=2）",
            "audio": "原创本地合成：轻音乐底 + 每镜提示音效（无外部素材）",
            "captions": "全程中文字幕已烧录进画面，并附 transcript 文字稿与 .vtt",
        })
    manifest = {"version": "0.5.1", "generated_at": time.strftime("%Y-%m-%d %H:%M:%S"), "episodes": eps, "total_bytes": total_bytes}
    with open(os.path.join(outdir, "manifest.json"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=1)
    return manifest


def main():
    args = sys.argv[1:]
    only = None
    do_tts_only = "--tts-only" in args
    do_preview = "--preview" in args
    skip_existing = "--skip-existing" in args
    crf = 26
    for i, a in enumerate(args):
        if a == "--only" and i + 1 < len(args):
            only = args[i + 1].split(",")
        if a == "--crf" and i + 1 < len(args):
            crf = int(args[i + 1])
    clips = [c for c in CLIPS if only is None or c["id"] in only]
    ensure_tts(clips, force=True)
    timelines = []
    for c in clips:
        tl = build_timeline(c)
        timelines.append(tl)
        print(f"TIMELINE {c['id']}: total={tl['total']:.2f}s intro={tl['intro']:.2f} outro_start={tl['outro_start']:.2f} cues={len(tl['cues'])}")
        for cue in tl["cues"]:
            print(f"   {cue['start']:6.2f}-{cue['end']:6.2f} [{SPEAKER_NAME[cue['speaker']]}] {cue['text']}")
    if do_tts_only:
        print("TTS_ONLY OK total_seconds=%.2f" % sum(t["total"] for t in timelines))
        return
    if do_preview:
        for tl in timelines:
            os.makedirs(OUT, exist_ok=True)
            preview_contact_sheet(tl, SCENES[tl["id"]], os.path.join(OUT, "preview-" + tl["id"] + ".jpg"))
        print("PREVIEW OK")
        return
    for tl in timelines:
        mp4 = os.path.join(OUT, tl["id"] + ".mp4")
        if skip_existing and os.path.exists(mp4):
            print(f"SKIP existing {mp4}")
            continue
        render_one(tl, crf=crf)
    os.makedirs(OUT, exist_ok=True)
    all_timelines = [build_timeline(c) for c in CLIPS]
    manifest = write_manifest(all_timelines, OUT)
    print("MANIFEST episodes=%d total_bytes=%d (%.2f MB)" % (len(manifest["episodes"]), manifest["total_bytes"], manifest["total_bytes"] / 1024 / 1024))
    for ep in manifest["episodes"]:
        print(f"  {ep['id']}: {ep['duration']:.2f}s {ep['bytes']/1024/1024:.2f} MB  {ep['title']}")


if __name__ == "__main__":
    main()
