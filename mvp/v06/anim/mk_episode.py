# -*- coding: utf-8 -*-
"""v0.6 batch episode compositor (stages 1,2,3,5,6,7,8; stage 4 uses sample/mk_sample.py).
Usage: python mk_episode.py --id rules [--out DIR] [--dry-run]
"""
import os, sys, json, math, wave, subprocess, time, argparse
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont
import numpy as np

BASE = os.path.dirname(os.path.abspath(__file__))
V06 = os.path.abspath(os.path.join(BASE, ".."))
MVP = os.path.abspath(os.path.join(V06, ".."))
sys.path.insert(0, os.path.join(MVP, "animation"))
import anim_engine as AE

SRC_DIR = "D:/AI/tela/out"
DEFAULT_MASTER_DIR = "D:/AI/tela/out/v06-final"
W, H, FPS = 1920, 1080, 30
SHOT_FRAMES = 113
SHOT_LEN = SHOT_FRAMES / FPS
N_SHOTS = 7
TOTAL = N_SHOTS * SHOT_LEN
FB = "C:/Windows/Fonts/msyhbd.ttc"
FR = "C:/Windows/Fonts/msyh.ttc"
PLUM = (43, 33, 69)
GOLD = (255, 210, 125)
CREAM = (255, 247, 235)
PINK = (255, 143, 191)
LILAC = (185, 156, 255)
SKY = (127, 211, 255)

@lru_cache(maxsize=None)
def font(path, size):
    return ImageFont.truetype(path, size)

FADE_CACHE = {}
def faded(layer, a):
    if a >= 0.999:
        return layer
    if a <= 0.001:
        return None
    q = int(round(a * 24))
    if q <= 0:
        return None
    key = (id(layer), q)
    if key not in FADE_CACHE:
        c = layer.copy()
        al = c.getchannel("A").point(lambda v: int(v * q / 24))
        c.putalpha(al)
        FADE_CACHE[key] = c
    return FADE_CACHE[key]

def envelope(t, t_in, t_out, fi=0.18, fo=0.20):
    if t < t_in or t > t_out:
        return 0.0
    if t < t_in + fi:
        return (t - t_in) / fi
    if t > t_out - fo:
        return max(0.0, (t_out - t) / fo)
    return 1.0

def new_layer():
    return Image.new("RGBA", (W, H), (0, 0, 0, 0))

def measure(draw, text, f):
    return draw.textlength(text, font=f)

def draw_centered(draw, cx, cy, text, f, fill, stroke=2, stroke_fill=PLUM):
    draw.text((cx, cy), text, font=f, fill=fill, anchor="mm", stroke_width=stroke, stroke_fill=stroke_fill)

def make_banner(lines, top_y=106, padx=38, pady=22, gap=12, bg_alpha=186):
    layer = new_layer()
    d = ImageDraw.Draw(layer)
    items = []
    maxw = 0
    for (txt, size, col) in lines:
        f = font(FB, size)
        w = measure(d, txt, f)
        asc, desc = f.getmetrics()
        lh = asc + desc
        items.append((txt, f, lh, col))
        maxw = max(maxw, w)
    total_h = sum(x[2] for x in items) + gap * (len(items) - 1)
    bw = int(maxw + padx * 2)
    bh = int(total_h + pady * 2)
    x0 = (W - bw) // 2
    y0 = top_y
    d.rounded_rectangle((x0, y0, x0 + bw, y0 + bh), radius=28, fill=(PLUM[0], PLUM[1], PLUM[2], bg_alpha), outline=(255, 222, 160, 150), width=2)
    y = y0 + pady
    for (txt, f, lh, col) in items:
        draw_centered(d, W // 2, y + lh // 2, txt, f, col)
        y += lh + gap
    return layer

def make_endcard(title, line, pill, sub, title_size=74):
    layer = new_layer()
    d = ImageDraw.Draw(layer)
    bw, bh = 860, 380
    x0 = (W - bw) // 2
    y0 = 92
    d.rounded_rectangle((x0, y0, x0 + bw, y0 + bh), radius=36, fill=(PLUM[0], PLUM[1], PLUM[2], 180), outline=(255, 222, 160, 160), width=2)
    draw_centered(d, W // 2, y0 + 78, title, font(FB, title_size), GOLD, stroke=3)
    draw_centered(d, W // 2, y0 + 160, line, font(FB, 44), CREAM, stroke=2)
    d.line((W // 2 - 170, y0 + 208, W // 2 + 170, y0 + 208), fill=(255, 222, 160, 160), width=2)
    pill_w, pill_h = 410, 68
    px = (W - pill_w) // 2
    py = y0 + 232
    d.rounded_rectangle((px, py, px + pill_w, py + pill_h), radius=34, fill=(255, 210, 125, 245))
    draw_centered(d, W // 2, py + pill_h // 2, pill, font(FB, 38), PLUM, stroke=0)
    draw_centered(d, W // 2, y0 + 342, sub, font(FB, 28), (255, 247, 235, 220), stroke=1)
    return layer

def make_subtitle(segs, size=44, center_y=1016):
    layer = new_layer()
    d = ImageDraw.Draw(layer)
    f = font(FB, size)
    widths = [measure(d, t, f) for t, c in segs]
    total_w = sum(widths)
    padx = 34
    bw, bh = int(total_w + padx * 2), 80
    x0 = (W - bw) // 2
    y0 = int(center_y - bh // 2)
    d.rounded_rectangle((x0, y0, x0 + bw, y0 + bh), radius=22, fill=(PLUM[0], PLUM[1], PLUM[2], 198), outline=(255, 222, 160, 70), width=2)
    x = x0 + padx
    for (t, c), w in zip(segs, widths):
        d.text((x, center_y), t, font=f, fill=c, anchor="lm", stroke_width=2, stroke_fill=(28, 20, 48))
        x += w
    return layer

# ---------------- per-episode overlay config ----------------
# stickers[i] = ("banner", [(text, size, color)...]) or ("end", (title, line, pill, sub))
CONFIG = {
 "rules": {
   "no": 1, "name": "规则时代",
   "stickers": [
     ("banner", [("很久以前", 34, CREAM), ("人想教机器思考", 50, GOLD)]),
     ("banner", [("1950 · 图灵之问", 32, GOLD), ("机器能思考吗？", 48, CREAM)]),
     ("banner", [("1955 · 一份提案", 32, GOLD), ("教机器用语言思考", 48, CREAM)]),
     ("banner", [("一条条规则", 34, CREAM), ("看到什么，就做什么", 48, GOLD)]),
     ("banner", [("现实太复杂", 34, CREAM), ("规则写不完", 48, GOLD)]),
     ("banner", [("两次寒冬", 48, GOLD), ("AI 安静了好多年", 42, CREAM)]),
     ("end", ("规则时代", "规则写不完，就换个办法", "让机器从例子学", "第 1 站 · 去页面排一排大事记")),
   ],
   "hi": ["人想教机器思考", "图灵", "提案", "规则", "规则写不完", "两次寒冬", "喂例子"],
 },
 "learn": {
   "no": 2, "name": "机器学习",
   "stickers": [
     ("banner", [("换个办法", 34, CREAM), ("不写规则，喂例子", 50, GOLD)]),
     ("banner", [("只喂红苹果", 34, CREAM), ("让它自己找规律", 50, GOLD)]),
     ("banner", [("圆圆的、红红的", 34, CREAM), ("就是苹果", 50, GOLD)]),
     ("banner", [("第一次见到番茄", 34, CREAM), ("它自信说是苹果", 46, GOLD)]),
     ("banner", [("多喂些不同的例子", 42, CREAM), ("才慢慢改对", 44, GOLD)]),
     ("banner", [("喂什么，很重要", 32, GOLD), ("例子偏了，它也会偏", 46, CREAM)]),
     ("end", ("机器学习", "从例子里找规律", "还要人把关", "第 2 站 · 亲手喂它例子")),
   ],
   "hi": ["喂例子", "红苹果", "圆圆的、红红的", "自信说是苹果", "慢慢改对", "跟着偏", "人把关"],
 },
 "deep": {
   "no": 3, "name": "深度学习",
   "stickers": [
     ("banner", [("一层一层地看", 34, CREAM), ("不再只看一两个特征", 46, GOLD)]),
     ("banner", [("边缘 → 形状 → 番茄", 44, GOLD), ("一层层拼出来", 40, CREAM)]),
     ("banner", [("这就是深度学习", 34, CREAM), ("把复杂特征，一层层拼出来", 42, GOLD)]),
     ("banner", [("层数太多", 34, CREAM), ("我们也很难说清它怎么想", 42, GOLD)]),
     ("banner", [("只差一点光影", 34, CREAM), ("它也会看错", 50, GOLD)]),
     ("banner", [("越会看", 34, CREAM), ("越像一个黑盒子", 50, GOLD)]),
     ("end", ("深度学习", "越会看，越要多看一眼", "黑盒子？多试试看", "第 3 站 · 玩一转层层看图")),
   ],
   "hi": ["一层一层地看", "形状", "深度学习", "很难说清", "光影", "黑盒子", "多看一眼"],
 },
 "genai": {
   "no": 5, "name": "生成式 AI",
   "stickers": [
     ("banner", [("不光会认", 34, CREAM), ("还会写、会画了", 50, GOLD)]),
     ("banner", [("说一句想要什么", 34, CREAM), ("写故事、画图、做音乐", 44, GOLD)]),
     ("banner", [("把学过的重新组合", 34, CREAM), ("变成新东西", 50, GOLD)]),
     ("banner", [("同一个题目", 34, CREAM), ("每次画得不太一样", 46, GOLD)]),
     ("banner", [("不一定是真的", 34, CREAM), ("细节也会错", 50, GOLD)]),
     ("banner", [("材料偏了会带偏见", 38, CREAM), ("要人把关", 46, GOLD)]),
     ("banner", [("说清要求、多改几遍、再检查", 34, CREAM), ("会创作，也要你做主", 46, GOLD)]),
     ("end", ("生成式 AI", "会创作，也要你做主", "魔法口令，一起试试", "第 5 站 · 给 AI 一句魔法口令")),
   ],
   "hi": ["会写、会画", "写故事、画图、做音乐", "重新组合", "不太一样", "细节也会错", "偏见", "你做主"],
 },
 "multimodal": {
   "no": 6, "name": "多模态",
   "stickers": [
     ("banner", [("看图、听声、读字", 34, CREAM), ("这叫多模态", 50, GOLD)]),
     ("banner", [("看到一只小鸟", 34, CREAM), ("先看清照片里的样子", 44, GOLD)]),
     ("banner", [("听听它的叫声", 34, CREAM), ("照片和声音放在一起", 42, GOLD)]),
     ("banner", [("画面模糊、声音嘈杂", 40, CREAM), ("它也会看错听错", 44, GOLD)]),
     ("banner", [("随手发的照片和录音", 40, CREAM), ("也可能泄露隐私", 44, GOLD)]),
     ("banner", [("图、声、字合起来", 36, CREAM), ("是它厉害的地方", 46, GOLD)]),
     ("end", ("多模态", "看得更多，也要保护自己", "图片、声音、文字一起看", "第 6 站 · 当一次多模态侦探")),
   ],
   "hi": ["多模态", "小鸟", "叫声", "看错听错", "泄露隐私", "厉害的地方", "保护自己"],
 },
 "agent": {
   "no": 7, "name": "推理与智能体",
   "stickers": [
     ("banner", [("大任务", 34, CREAM), ("先拆成一小步一小步", 46, GOLD)]),
     ("banner", [("先做什么，后做什么", 38, CREAM), ("一步一步去试", 48, GOLD)]),
     ("banner", [("会用工具", 34, CREAM), ("查一查、算一算", 44, GOLD)]),
     ("banner", [("也会走错", 34, CREAM), ("一步没踩稳就跟着偏", 42, GOLD)]),
     ("banner", [("重要的事", 34, CREAM), ("先停一下，请大人确认", 44, GOLD)]),
     ("banner", [("会拆任务、会试错", 40, CREAM), ("是它能干的地方", 48, GOLD)]),
     ("end", ("推理与智能体", "能帮忙，方向我们定", "先核实，再决定", "第 7 站 · 完成一张任务卡")),
   ],
   "hi": ["拆成一小步一小步", "一步步去试", "用工具", "一步没踩稳", "请大人确认", "能干的地方", "方向我们定"],
 },
 "future": {
   "no": 8, "name": "未来与边界",
   "stickers": [
     ("banner", [("越来越强", 34, CREAM), ("有些事，要我们自己拿主意", 42, GOLD)]),
     ("banner", [("住址、密码、家里的事", 38, CREAM), ("别随便告诉它", 44, GOLD)]),
     ("banner", [("陌生人、礼物、奇怪问题", 38, CREAM), ("先停下来，告诉家人", 42, GOLD)]),
     ("banner", [("吃药、花钱、身体的事", 38, CREAM), ("问医生、家人和官方", 42, GOLD)]),
     ("banner", [("说得再肯定", 34, CREAM), ("也可能是错的", 50, GOLD)]),
     ("banner", [("AI 是工具，不是答案", 44, CREAM), ("未来我们一起定", 42, GOLD)]),
     ("end", ("未来与边界", "会提问，也会保护自己", "八个阶段，走完啦", "第 8 站 · 去看看成果卡")),
   ],
   "hi": ["自己拿主意", "别随便告诉它", "告诉家人", "问医生", "也可能是错的", "未来我们一起定", "轮到你啦"],
 },
 "llm": {
   "no": 4, "name": "大语言模型",
   "stickers": [
     ("banner", [("它怎么说话？", 34, CREAM), ("一个词一个词猜下一个", 46, GOLD)]),
     ("banner", [("每个词都算个概率", 34, CREAM), ("下雨出门带什么？", 48, GOLD)]),
     ("banner", [("挑最像的词", 34, CREAM), ("接着往下猜", 50, GOLD)]),
     ("banner", [("猜得多了", 34, CREAM), ("它也会编故事：会飞的土豆", 42, GOLD)]),
     ("banner", [("这本书？这个人？", 34, CREAM), ("它不知道，只是猜的", 44, GOLD)]),
     ("banner", [("说得肯定，不等于对", 36, CREAM), ("核实三问：谁说的？原文？第二来源？", 34, GOLD)]),
     ("end", ("大语言模型", "会猜词，也会犯错", "说得肯定不等于对", "第 4 站 · 猜词与捉幻觉")),
   ],
   "hi": ["一个词一个词猜下一个", "概率", "最像的", "编故事", "不知道", "先核实", "会犯错"],
 },
}
def load_episode(eid):
    with open(os.path.join(BASE, "episodes.json"), encoding="utf-8") as f:
        data = json.load(f)
    for e in data["episodes"]:
        if e["id"] == eid:
            return e
    raise SystemExit("unknown episode: " + eid)

def split_hi(text, hi):
    if not hi or hi not in text:
        return [(text, CREAM)]
    i = text.index(hi)
    segs = []
    if i > 0:
        segs.append((text[:i], CREAM))
    segs.append((hi, GOLD))
    if i + len(hi) < len(text):
        segs.append((text[i + len(hi):], CREAM))
    return segs

def build_overlays(ep, cfg, narr, dur):
    chrome = new_layer()
    arr = np.zeros((H, W, 4), dtype=np.uint8)
    arr[:, :, 0] = 20; arr[:, :, 1] = 14; arr[:, :, 2] = 38
    for y in range(H):
        if y < 220:
            a = int(115 * (1 - y / 220))
        elif y > 800:
            a = int(165 * ((y - 800) / (H - 800)) ** 1.35)
        else:
            a = 0
        arr[y, :, 3] = a
    chrome.alpha_composite(Image.fromarray(arr, "RGBA"))
    d = ImageDraw.Draw(chrome)
    f_stage = font(FB, 28)
    st = "第 %d 站 · %s" % (cfg["no"], cfg["name"])
    tw = measure(d, st, f_stage)
    sw = int(60 + tw + 24)
    d.rounded_rectangle((48, 36, 48 + sw, 90), radius=27, fill=(PLUM[0], PLUM[1], PLUM[2], 190), outline=(255, 222, 160, 130), width=2)
    d.ellipse((48 + 10, 36 + 9, 48 + 46, 36 + 45), fill=GOLD)
    d.text((48 + 28, 62), str(cfg["no"]), font=font(FB, 25), fill=PLUM, anchor="mm")
    d.text((48 + 60, 62), st, font=f_stage, fill=CREAM, anchor="lm", stroke_width=1, stroke_fill=PLUM)
    f_demo = font(FB, 24)
    dt = "预置演示动画"
    dw = int(measure(d, dt, f_demo) + 38)
    dx = W - 48 - dw
    d.rounded_rectangle((dx, 40, dx + dw, 86), radius=23, fill=(PLUM[0], PLUM[1], PLUM[2], 158), outline=(255, 255, 255, 65), width=1)
    d.text((dx + dw // 2, 63), dt, font=f_demo, fill=(255, 247, 235, 238), anchor="mm")
    stickers = []
    for i, spec in enumerate(cfg["stickers"]):
        if spec[0] == "banner":
            stickers.append((make_banner(spec[1]), 0.30, 3.56))
        else:
            stickers.append((make_endcard(*spec[1]), 0.45, 3.64))
    subtitles = []
    sub_sizes = []
    for i in range(N_SHOTS):
        ln = len(narr[i])
        size = 46 if ln <= 25 else (44 if ln <= 29 else (42 if ln <= 32 else 40))
        sub_sizes.append(size)
        subtitles.append(make_subtitle(split_hi(narr[i], cfg["hi"][i]), size=size))
    cues_start = [0.06 if dur[i] > 3.5 else 0.10 for i in range(N_SHOTS)]
    return chrome, stickers, subtitles, cues_start, sub_sizes

def build_audio(eid, narr, cues_start):
    adir = os.path.join(BASE, "audio", "final")
    files = []
    lines = []
    for i in range(N_SHOTS):
        p = os.path.join(adir, "%s-%02d.wav" % (eid, i + 1))
        with wave.open(p, "rb") as w:
            d = w.getnframes() / float(w.getframerate())
        files.append(p); lines.append(d)
    cues = [{"wav": files[i], "start": i * SHOT_LEN + cues_start[i]} for i in range(N_SHOTS)]
    sfx_times = [(SHOT_LEN * 1 + 0.08, "pop"), (SHOT_LEN * 2 + 0.10, "whoosh"), (SHOT_LEN * 3 + 0.10, "pop"),
                 (SHOT_LEN * 3 + 2.30, "sparkle"), (SHOT_LEN * 4 + 0.55, "bonk"),
                 (SHOT_LEN * 5 + 0.15, "ding"), (SHOT_LEN * 6 + 0.35, "tada")]
    sfx = [(k, float(t)) for (t, k) in sfx_times] + [("sparkle", 0.05)]
    clip = {"total": TOTAL, "cues": cues, "sfx_events": sfx, "seed": 1214}
    mix = AE.mix_clip_audio(clip, sr=48000)
    epdir = os.path.join(V06, "episodes", eid)
    os.makedirs(epdir, exist_ok=True)
    wav = os.path.join(epdir, "_mix.wav")
    AE.write_wav(wav, mix, sr=48000)
    pk = float(np.max(np.abs(mix)))
    rms = float(np.sqrt(np.mean(mix ** 2)))
    print("audio mixed: total=%.3f peak=%.3f rms=%.3f" % (TOTAL, pk, rms), flush=True)
    return wav, lines

def fmt_vtt(t):
    ms = int(round(t * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return "%02d:%02d:%02d.%03d" % (h, m, s, ms)

def fmt_srt(t):
    ms = int(round(t * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return "%02d:%02d:%02d,%03d" % (h, m, s, ms)

def write_text_files(eid, cfg, narr, dur, lines, cues_start, total_len):
    epdir = os.path.join(V06, "episodes", eid)
    cues = []
    for i in range(N_SHOTS):
        st0 = i * SHOT_LEN
        st = st0 + max(0.02, cues_start[i] - 0.06)
        en = min(st0 + SHOT_LEN - 0.04, st0 + cues_start[i] + lines[i] + 0.15)
        cues.append((st, en, narr[i]))
    vtt = ["WEBVTT", ""]
    srt = []
    for k, (st, en, txt) in enumerate(cues, 1):
        vtt += [str(k), "%s --> %s" % (fmt_vtt(st), fmt_vtt(en)), txt, ""]
        srt += [str(k), "%s --> %s" % (fmt_srt(st), fmt_srt(en)), txt, ""]
    with open(os.path.join(epdir, "%s.vtt" % eid), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(vtt))
    with open(os.path.join(epdir, "%s.srt" % eid), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(srt))
    return cues

def make_script_md(eid, cfg, ep, narr, dur, cues, cues_start, sub_sizes, master_out):
    lines = []
    lines.append("# v0.6 动画：第 %d 阶段 · %s（%s）" % (cfg["no"], cfg["name"], eid))
    lines.append("")
    lines.append("- 母版：%s｜1920×1080 / 30fps / H.264 High CRF19 + AAC 192k 48k stereo｜%.2f 秒（791 帧）。" % (master_out, TOTAL))
    lines.append("- 源镜头：7 镜 × 1280×736/81 帧请求→实际 90 帧 @24fps/3.75s；裁 1280×720 后 Lanczos 放大 1080p、转 30fps；每镜 %d 帧合 3.7667 秒。" % SHOT_FRAMES)
    sizes = "/".join(str(x) for x in sorted(set(sub_sizes)))
    lines.append("- 后期叠层：阶段标签「第 %d 站 · %s」/ 预置演示动画标签 / 7 个关键词条或片尾卡 / 逐句中文烧录字幕（单行，字号 %s）；中文标题全部后期叠加，H3 画面内无文字、无漂浮便签。" % (cfg["no"], cfg["name"], sizes))
    lines.append("- 配音：VoiceStudio / OmniVoice 声线 D 童声克隆（speed=2.3，24kHz mono，能量法去首尾+淡入出；56 句 1.86–3.53s，平均 2.81s，零超 3.7s）；cue 起点（镜内秒）：[%s]；单句最长 %.2fs 落在 3.75s 镜内。" % (", ".join("%.2f" % x for x in cues_start), max(dur)))
    lines.append("- 音乐/音效：anim_engine.synth_bed 原创暖色音乐垫 + pop/whoosh/sparkle/bonk/ding/tada；人声 RMS 0.14 归一；loudnorm -15 LUFS / TP -1.5。")
    lines.append("- 台词与 8 阶段数据对齐；说明以 docs/02-预置数据.json 与 docs/03 手册为准。")
    lines.append("")
    lines.append("## 旁白与字幕（VTT/SRT 同文）")
    lines.append("")
    for i, (st, en, txt) in enumerate(cues):
        lines.append("- %.2f–%.2f  %s" % (st, en, txt))
    lines.append("")
    lines.append("## 镜头表")
    lines.append("")
    lines.append("| 镜头 | 成片时间 | 源文件 | 旁白 | 后期叠层 | 音效 |")
    lines.append("|---|---|---|---|---|---|")
    sfx_map = {0: "sparkle", 1: "pop", 2: "whoosh", 3: "pop+sparkle", 4: "bonk", 5: "ding", 6: "tada"}
    for i in range(N_SHOTS):
        spec = cfg["stickers"][i]
        if spec[0] == "banner":
            ov = " / ".join(x[0] for x in spec[1])
        else:
            ov = "片尾卡：%s / %s / %s" % (spec[1][0], spec[1][1], spec[1][2])
        lines.append("| %d | %.2f–%.2f | v06-%s-s%d.mp4 | %s（%.2fs） | %s | %s |" % (i + 1, i * SHOT_LEN, (i + 1) * SHOT_LEN, eid, i + 1, narr[i], dur[i], ov, sfx_map[i]))
    lines.append("")
    lines.append("## 验收要点")
    lines.append("")
    lines.append("- 7 镜构图/角色/色调一致；每镜字幕、关键词条不出 1920×1080 安全区；不与阶段标签、预置演示标签重叠。")
    lines.append("- 画面无可读伪文字；若某镜出现文字/招牌/便签，重渲或后期遮罩，成片 0 容忍。")
    lines.append("- 音频响度实测见交付记录；视频点击才播放、海报首帧、可跳过。")
    with open(os.path.join(V06, "episodes", eid, "%s-script.md" % eid), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines))

def make_preview_html(eid, cfg):
    html = """<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><title>v0.6 第 %d 站 · %s</title>
<style>body{font-family:system-ui,'Microsoft YaHei',sans-serif;background:#2B2145;color:#FFF7EB;margin:0;padding:24px}h1{color:#FFD27D}video{width:min(1080px,100%%);border-radius:18px;display:block;margin:14px 0}small{opacity:.8}</style></head>
<body><h1>v0.6 第 %d 站 · %s</h1><small>1920×1080 / 30fps / 26.37 秒 / 预置演示动画，点击才播放</small>
<video controls poster="%s-poster.jpg" preload="metadata"><source src="%s.mp4" type="video/mp4">你的浏览器不能播放视频。</video>
<p>字幕：<a href="%s.vtt" style="color:#FFD27D">vtt</a> · <a href="%s.srt" style="color:#FFD27D">srt</a> · <a href="%s-script.md" style="color:#FFD27D">文字稿</a></p>
</body></html>""" % (cfg["no"], cfg["name"], cfg["no"], cfg["name"], eid, eid, eid, eid, eid)
    with open(os.path.join(V06, "episodes", eid, "preview.html"), "w", encoding="utf-8", newline="\n") as f:
        f.write(html)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--id", required=True)
    ap.add_argument("--out", default=DEFAULT_MASTER_DIR)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--keep-mix", action="store_true")
    args = ap.parse_args()
    eid = args.id
    if eid not in CONFIG:
        raise SystemExit("mk_episode.py handles: %s " % ", ".join(CONFIG))
    cfg = CONFIG[eid]
    ep = load_episode(eid)
    narr = ep["narr"]
    dur = []
    for i in range(N_SHOTS):
        with wave.open(os.path.join(BASE, "audio", "final", "%s-%02d.wav" % (eid, i + 1)), "rb") as w:
            dur.append(w.getnframes() / float(w.getframerate()))
    if args.dry_run:
        for i in range(N_SHOTS):
            size = 46 if len(narr[i]) <= 25 else (44 if len(narr[i]) <= 29 else (42 if len(narr[i]) <= 32 else 40))
            print("shot %d dur=%.2f sub_size=%d narr=%s" % (i + 1, dur[i], size, narr[i]))
        print("DRY OK", eid, "total=%.3f" % TOTAL)
        return
    t_start = time.time()
    os.makedirs(args.out, exist_ok=True)
    epdir = os.path.join(V06, "episodes", eid)
    os.makedirs(epdir, exist_ok=True)
    print("building overlays...", flush=True)
    chrome, stickers, subtitles, cues_start, sub_sizes = build_overlays(ep, cfg, narr, dur)
    wav, lines = build_audio(eid, narr, cues_start)
    cues = write_text_files(eid, cfg, narr, dur, lines, cues_start, TOTAL)
    master_out = os.path.join(args.out, "%s-1080p.mp4" % eid)
    make_script_md(eid, cfg, ep, narr, dur, cues, cues_start, sub_sizes, master_out)
    enc_cmd = ["ffmpeg", "-y", "-loglevel", "error",
               "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (W, H), "-r", str(FPS), "-i", "-",
               "-i", wav, "-af", "loudnorm=I=-15:TP=-1.5:LRA=11",
               "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", "-profile:v", "high", "-level", "4.1",
               "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
               "-shortest", "-movflags", "+faststart", master_out]
    enc = subprocess.Popen(enc_cmd, stdin=subprocess.PIPE)
    plum_img = Image.new("RGB", (W, H), PLUM)
    frame_bytes = W * H * 3
    total_written = 0
    for i in range(N_SHOTS):
        src = os.path.join(SRC_DIR, "v06-%s-s%d.mp4" % (eid, i + 1))
        if not os.path.exists(src):
            enc.kill()
            raise SystemExit("missing shot: " + src)
        dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", src,
                                "-vf", "crop=1280:720:0:8,fps=30,scale=1920:1080:flags=lanczos",
                                "-frames:v", str(SHOT_FRAMES), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
        last_raw = None
        shot_layer = stickers[i][0]
        sub_layer = subtitles[i]
        t_in = 0.30 if i < 6 else 0.45
        t_out = 3.64 if i == 6 else 3.56
        for lf in range(SHOT_FRAMES):
            raw = dec.stdout.read(frame_bytes)
            if len(raw) < frame_bytes:
                if last_raw is None:
                    raise RuntimeError("no frame from %s at %d" % (src, lf))
                raw = last_raw
            else:
                last_raw = raw
            t = lf / FPS
            frame = Image.frombytes("RGB", (W, H), raw)
            frame.paste(chrome, (0, 0), chrome)
            a = envelope(t, t_in, t_out)
            if a > 0:
                ov = faded(shot_layer, a)
                if ov is not None:
                    frame.paste(ov, (0, 0), ov)
            sub_st = max(0.02, cues_start[i] - 0.06)
            sub_en = min(SHOT_LEN - 0.04, cues_start[i] + lines[i] + 0.15)
            sa = envelope(t, sub_st, sub_en, fi=0.10, fo=0.12)
            if sa > 0:
                sv = faded(sub_layer, sa)
                if sv is not None:
                    frame.paste(sv, (0, 0), sv)
            if lf < 3:
                frame = Image.blend(frame, plum_img, [0.30, 0.18, 0.08][lf])
            elif lf >= SHOT_FRAMES - 3:
                frame = Image.blend(frame, plum_img, [0.08, 0.18, 0.30][lf - (SHOT_FRAMES - 3)])
            enc.stdin.write(frame.tobytes())
            total_written += 1
        dec.stdout.close()
        dec.wait()
        print("shot %d composed, elapsed %.1fs" % (i + 1, time.time() - t_start), flush=True)
    enc.stdin.close()
    rc = enc.wait()
    if rc != 0:
        raise SystemExit("encode failed rc=%d" % rc)
    poster = os.path.join(epdir, "%s-poster.jpg" % eid)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", "1.25", "-i", master_out, "-frames:v", "1", "-q:v", "2", poster], check=True)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", master_out, "-vf", "fps=16/%0.4f,scale=480:-1,tile=4x4" % TOTAL, "-frames:v", "1", "-q:v", "3", os.path.join(epdir, "%s-contact.jpg" % eid)], check=True)
    stills = os.path.join(epdir, "stills")
    os.makedirs(stills, exist_ok=True)
    for k, tt in enumerate([1.6, 5.3, 9.2, 13.0, 16.8, 20.6, 24.4], 1):
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", "%.2f" % tt, "-i", master_out, "-frames:v", "1", "-q:v", "2", os.path.join(stills, "key-%02d.jpg" % k)], check=True)
    make_preview_html(eid, cfg)
    if not args.keep_mix and os.path.exists(wav):
        os.remove(wav)
    print("DONE", eid, master_out, os.path.getsize(master_out), "bytes, elapsed %.1fs" % (time.time() - t_start), flush=True)

if __name__ == "__main__":
    main()
