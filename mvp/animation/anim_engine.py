# -*- coding: utf-8 -*-
"""family AI lab v0.5 animation engine: Pillow vector-style 2D, TTS/SFX/music mix, ffmpeg encode."""
import math, os, random, shutil, subprocess, sys, time, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1280, 720, 24
SS = 1.5
INK = (43, 33, 69)
PAPER = (255, 253, 255)
PINK = (255, 143, 191)
PINK_DEEP = (236, 104, 164)
PINK_SOFT = (255, 237, 246)
LILAC = (185, 156, 255)
LILAC_SOFT = (240, 233, 255)
SKY = (127, 211, 255)
SKY_SOFT = (227, 246, 255)
SKY_DEEP = (94, 185, 238)
CREAM = (255, 250, 244)
YELLOW = (255, 224, 143)
RED = (200, 47, 114)
GREEN = (78, 168, 121)
GREEN_SOFT = (186, 235, 198)
ORANGE = (255, 159, 90)
SHADOW = (216, 202, 242)
FONT_DIR = "C:/Windows/Fonts"
_FONT_CACHE = {}


def clamp(v, a=0.0, b=1.0):
    return max(a, min(b, v))


def lerp(a, b, u):
    return a + (b - a) * u


def ease(u):
    u = clamp(u)
    return u * u * (3 - 2 * u)


def ease_out(u):
    u = clamp(u)
    return 1 - (1 - u) ** 3


def ease_in(u):
    u = clamp(u)
    return u * u * u


def ease_back(u):
    u = clamp(u)
    c = 1.70158
    return 1 + (c + 1) * (u - 1) ** 3 + c * (u - 1) ** 2


def kf(t, pts):
    """piecewise eased keyframes [(time, value), ...]"""
    if t <= pts[0][0]:
        return pts[0][1]
    for i in range(1, len(pts)):
        if t <= pts[i][0]:
            a, b = pts[i - 1], pts[i]
            u = (t - a[0]) / max(1e-6, b[0] - a[0])
            if isinstance(a[1], (tuple, list)):
                return tuple(lerp(x, y, ease(u)) for x, y in zip(a[1], b[1]))
            return lerp(a[1], b[1], ease(u))
    return pts[-1][1]


def wrap_cn(text, max_chars):
    out, line = [], ""
    closing = "。，、；：？！）》」』”’…,.;:?!)]}"
    for ch in str(text):
        if ch == "\n":
            out.append(line)
            line = ""
            continue
        if len(line) >= max_chars:
            if ch in closing and len(line) < max_chars + 2:
                line += ch
                continue
            out.append(line)
            line = ""
        line += ch
    if line or not out:
        out.append(line)
    return out


def font(size, bold=False):
    key = (max(8, int(round(size))), bool(bold))
    if key not in _FONT_CACHE:
        cands = ["msyhbd.ttc", "msyh.ttc"] if bold else ["msyh.ttc", "msyhbd.ttc"]
        path = None
        for c in cands:
            p = os.path.join(FONT_DIR, c)
            if os.path.exists(p):
                path = p
                break
        if not path:
            path = os.path.join(FONT_DIR, "simhei.ttf")
        _FONT_CACHE[key] = ImageFont.truetype(path, key[0])
    return _FONT_CACHE[key]


def ellipse_poly(cx, cy, rx, ry, rot=0.0, n=28):
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n
        x, y = rx * math.cos(a), ry * math.sin(a)
        if rot:
            x, y = x * math.cos(rot) - y * math.sin(rot), x * math.sin(rot) + y * math.cos(rot)
        pts.append((cx + x, cy + y))
    return pts


def star_poly(cx, cy, r, n=5, inner=0.46, rot=-math.pi / 2):
    pts = []
    for i in range(n * 2):
        rr = r if i % 2 == 0 else r * inner
        a = rot + math.pi * i / n
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    return pts


class Painter:
    def __init__(self, img, draw, cam=(640, 360, 1.0), ss=SS):
        self.img, self.draw = img, draw
        self.cx, self.cy, self.zoom = cam
        self.ss = ss

    def set_cam(self, cam):
        self.cx, self.cy, self.zoom = cam

    def _x(self, x):
        return ((x - self.cx) * self.zoom + W / 2) * self.ss

    def _y(self, y):
        return ((y - self.cy) * self.zoom + H / 2) * self.ss

    def _s(self, v):
        return v * self.zoom * self.ss

    def _w(self, w):
        return max(1, int(round(w * self.zoom * self.ss)))

    def ellipse(self, cx, cy, rx, ry, fill=None, outline=None, width=0):
        box = [self._x(cx - rx), self._y(cy - ry), self._x(cx + rx), self._y(cy + ry)]
        self.draw.ellipse(box, fill=fill, outline=outline, width=self._w(width) if outline else 0)

    def circle(self, cx, cy, r, fill=None, outline=None, width=0):
        self.ellipse(cx, cy, r, r, fill, outline, width)

    def rounded_rect(self, x, y, w, h, r=18, fill=None, outline=None, width=0):
        box = [self._x(x), self._y(y), self._x(x + w), self._y(y + h)]
        rad = self._s(min(r, min(w, h) / 2))
        self.draw.rounded_rectangle(box, radius=rad, fill=fill, outline=outline, width=self._w(width) if outline else 0)

    def rect(self, x, y, w, h, fill=None, outline=None, width=0):
        self.draw.rectangle([self._x(x), self._y(y), self._x(x + w), self._y(y + h)], fill=fill,
                            outline=outline, width=self._w(width) if outline else 0)

    def poly(self, pts, fill=None, outline=None, width=0, close=True):
        p2 = [(self._x(x), self._y(y)) for x, y in pts]
        if fill is not None:
            self.draw.polygon(p2, fill=fill)
        if outline and width:
            seq = p2 + [p2[0]] if close else p2
            self.draw.line(seq, fill=outline, width=self._w(width), joint="curve")

    def line(self, pts, fill=INK, width=4, cap=False):
        p2 = [(self._x(x), self._y(y)) for x, y in pts]
        self.draw.line(p2, fill=fill, width=self._w(width), joint="curve")
        if cap and len(p2) >= 1:
            r = self._w(width) / 2
            for x, y in (p2[0], p2[-1]):
                self.draw.ellipse([x - r, y - r, x + r, y + r], fill=fill)

    def limb(self, pts, fill, width, outline=INK, ow=5, cap=True):
        if outline:
            self.line(pts, fill=outline, width=width + 2 * ow, cap=cap)
        self.line(pts, fill=fill, width=width, cap=cap)

    def arc(self, cx, cy, rx, ry, start, end, fill=INK, width=5):
        box = [self._x(cx - rx), self._y(cy - ry), self._x(cx + rx), self._y(cy + ry)]
        self.draw.arc(box, start=start, end=end, fill=fill, width=self._w(width))

    def text(self, x, y, s, size=24, fill=INK, bold=False, anchor="mm", align="center", stroke_width=0, stroke_fill=None):
        fs = max(6, int(round(size * self.zoom * self.ss)))
        f = font(fs, bold)
        sw = self._w(stroke_width) if stroke_width else 0
        self.draw.text((self._x(x), self._y(y)), str(s), font=f, fill=fill, anchor=anchor, align=align,
                       stroke_width=sw, stroke_fill=stroke_fill, spacing=int(5 * self.zoom * self.ss))


def pill(p, cx, cy, w, h, text, fill=PAPER, text_fill=INK, size=22, bold=True, outline=INK, width=4, shadow=False):
    x, y = cx - w / 2, cy - h / 2
    if shadow:
        p.rounded_rect(x + 5, y + 6, w, h, min(h / 2, 18), fill=SHADOW)
    p.rounded_rect(x, y, w, h, min(h / 2, 18), fill=fill, outline=outline, width=width)
    p.text(cx, cy - 1, text, size=size, fill=text_fill, bold=bold)


def card(p, x, y, w, h, fill=PAPER, r=22, outline=INK, width=5, shadow=True):
    if shadow:
        p.rounded_rect(x + 7, y + 9, w, h, r, fill=SHADOW)
    p.rounded_rect(x, y, w, h, r, fill=fill, outline=outline, width=width)


def bubble(p, x, y, w, h, text, tail=None, fill=PAPER, size=24, bold=False, tail_down=True, text_fill=INK):
    """x,y = top-left; tail = tip point (world)"""
    if tail:
        tx, ty = tail
        base_y = y + h if tail_down else y
        bx = clamp(tx, x + 28, x + w - 28)
        p.poly([(bx - 18, base_y - 4), (tx, ty), (bx + 18, base_y - 4)], fill=fill, outline=INK, width=5)
    card(p, x, y, w, h, fill=fill, r=22, outline=INK, width=5, shadow=True)
    if tail:
        # hide seam
        base_y = y + h if tail_down else y
        bx = clamp(tail[0], x + 28, x + w - 28)
        p.poly([(bx - 17, base_y + (2 if tail_down else -2)), (bx + 17, base_y + (2 if tail_down else -2)),
                (bx + 12, base_y + (-8 if tail_down else 8)), (bx - 12, base_y + (-8 if tail_down else 8))], fill=fill)
    p.text(x + w / 2, y + h / 2 - 1, text, size=size, fill=text_fill, bold=bold)


def draw_sparkle(p, x, y, r, fill=(255, 255, 255), rot=0.0):
    p.poly(star_poly(x, y, r, n=4, inner=0.24, rot=rot), fill=fill)


def draw_star(p, x, y, r, fill=YELLOW, outline=INK, width=4, rot=-math.pi / 2):
    pts = star_poly(x, y, r, n=5, inner=0.46, rot=rot)
    p.poly(pts, fill=fill, outline=outline, width=width)


def draw_heart(p, x, y, r, fill=PINK, outline=INK, width=4, rot=0.0):
    pts = []
    for i in range(30):
        a = 2 * math.pi * i / 30
        px = 16 * math.sin(a) ** 3
        py = -(13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a))
        px, py = px * r / 16, py * r / 16
        if rot:
            px, py = px * math.cos(rot) - py * math.sin(rot), px * math.sin(rot) + py * math.cos(rot)
        pts.append((x + px, y + py))
    p.poly(pts, fill=fill, outline=outline, width=width)


def draw_cloud(p, x, y, s=1.0, fill=(255, 255, 255)):
    for dx, dy, rx, ry in [(-45, 5, 38, 26), (0, -8, 50, 36), (48, 6, 36, 25), (4, 14, 58, 22)]:
        p.ellipse(x + dx * s, y + dy * s, rx * s, ry * s, fill=fill)


def draw_confetti(ui, t, colors, count=34, seed=5, y0=0.0, height=760):
    rnd = random.Random(seed)
    for i in range(count):
        x0 = rnd.random() * W
        speed = 55 + rnd.random() * 95
        y = (rnd.random() * height + (t - y0) * speed) % height - 30
        phase = rnd.random() * 6.28
        x = x0 + math.sin(t * 2.2 + phase) * 26
        size = 7 + rnd.random() * 8
        col = colors[i % len(colors)]
        rot = t * (2 + rnd.random() * 3) + phase
        w = max(2.0, abs(math.cos(rot)) * size)
        ui.rect(x - w / 2, y - size / 2, w, size, fill=col)


# ---------------- characters ----------------

def _eyes_fox(p, hx, hy, mood, t, speaking, face, s):
    blink = ((t + hx * 0.003) % 3.5) < 0.085
    ox, oy = face * 2.2 * s, 0
    if mood in ("happy", "love", "proud"):
        for sx in (-1, 1):
            p.arc(hx + sx * 21 * s, hy + 2 * s, 11 * s, 9 * s, 200, 340, INK, 5.5 * s / 0.92)
        return
    if mood == "wink" and not blink:
        p.arc(hx - 21 * s, hy + 2 * s, 11 * s, 9 * s, 200, 340, INK, 5.5 * s / 0.92)
        p.ellipse(hx + 21 * s + ox, hy + oy, 9 * s, 11.5 * s, fill=INK)
        p.circle(hx + 18.5 * s, hy - 4 * s, 2.8 * s, fill=(255, 255, 255))
        return
    if blink or mood == "closed":
        for sx in (-1, 1):
            p.line([(hx + sx * 21 * s - 9 * s, hy + 2 * s), (hx + sx * 21 * s + 9 * s, hy + 2 * s)], fill=INK, width=4.5)
        return
    if mood in ("shock", "excited"):
        for sx in (-1, 1):
            p.ellipse(hx + sx * 21 * s, hy, 13 * s, 15 * s, fill=(255, 255, 255), outline=INK, width=4)
            p.circle(hx + sx * 21 * s + ox, hy + 1 * s, 7.5 * s, fill=INK)
            p.circle(hx + sx * 21 * s + ox - 2.5 * s, hy - 2 * s, 2.5 * s, fill=(255, 255, 255))
        return
    # open / curious / thinking / worried / sad / determined
    for sx in (-1, 1):
        p.ellipse(hx + sx * 21 * s + ox, hy + oy, 9 * s, 11.5 * s, fill=INK)
        p.circle(hx + sx * 21 * s + ox - 3 * s, hy - 4 * s, 2.8 * s, fill=(255, 255, 255))
    if mood in ("worried", "sad", "thinking"):
        for sx in (-1, 1):
            p.line([(hx + sx * 21 * s - 10 * s, hy - 19 * s + (2 * s if sx * face > 0 else 0)),
                    (hx + sx * 21 * s + 10 * s, hy - 19 * s + (0 if sx * face > 0 else 2 * s))], fill=INK, width=4)


def _mouth_fox(p, hx, hy, mood, speaking, t, s):
    my = hy + 28 * s
    if speaking:
        open_ = 0.5 + 0.5 * math.sin(t * 13.0 + 0.5)
        p.ellipse(hx, my, 13 * s, (4 + 7 * open_) * s, fill=(74, 42, 84), outline=INK, width=3.5)
        p.ellipse(hx, my + 4 * s, 7 * s, 2.6 * s, fill=(255, 158, 180))
        return
    if mood in ("happy", "love", "proud", "wink"):
        p.arc(hx, my - 1 * s, 15 * s, 10 * s, 20, 160, INK, 4.6)
    elif mood in ("excited", "shock"):
        p.ellipse(hx, my + 1 * s, 12 * s, 13 * s, fill=(74, 42, 84), outline=INK, width=4)
        p.ellipse(hx, my + 6 * s, 6 * s, 3 * s, fill=(255, 158, 180))
    elif mood in ("worried", "sad"):
        p.arc(hx, my + 7 * s, 12 * s, 8 * s, 200, 340, INK, 4.5)
    elif mood == "thinking":
        p.line([(hx - 8 * s, my + 1 * s), (hx + 8 * s, my + 2 * s)], fill=INK, width=4.5)
    else:
        p.arc(hx, my - 1 * s, 14 * s, 9 * s, 20, 160, INK, 4.5)


def draw_fox(p, x, y, t, s=1.0, face=1, mood="happy", speaking=False, arm_l=0.0, arm_r=0.0, wave=False, hop=0.0, tail_wag=0.0):
    by = y - hop
    shade = 0.75 + 0.25 * clamp(1 - hop / 120.0)
    p.ellipse(x, y + 2 * s, 64 * s * shade, 13 * s * shade, fill=(221, 205, 244))
    bob = math.sin(t * 2.3 + x * 0.013) * 3.2 * s
    body_y = by - 62 * s + bob * 0.6
    head_x = x + face * 4 * s
    head_y = by - 137 * s + bob * 1.15
    # tail
    m = -face
    wag = math.sin(t * 3.1 + 0.4) * 0.2 + tail_wag
    t0 = (x + m * 38 * s, body_y - 2 * s)
    t1 = (x + m * 86 * s, body_y + 12 * s + wag * 34 * s)
    t2 = (x + m * 122 * s, body_y - 26 * s + wag * 58 * s)
    p.limb([t0, t1, t2], PINK, 30 * s, INK, 6 * s, cap=True)
    p.circle(t2[0] + m * 4 * s, t2[1] - 4 * s, 17 * s, fill=(255, 244, 250), outline=INK, width=5)
    # feet
    for sx in (-1, 1):
        p.ellipse(x + sx * 23 * s, by - 8 * s, 16 * s, 22 * s, fill=PINK, outline=INK, width=5.5)
        p.ellipse(x + sx * 24 * s, by - 1 * s, 19 * s, 11 * s, fill=(232, 96, 155), outline=INK, width=5)
    # body
    p.ellipse(x, body_y, 54 * s, 60 * s, fill=PINK, outline=INK, width=6)
    p.ellipse(x, body_y + 6 * s, 33 * s, 40 * s, fill=(255, 244, 250))
    draw_star(p, x - face * 23 * s, body_y + 12 * s, 9 * s, fill=YELLOW, outline=INK, width=3)
    # arms
    def arm(side, r, wv=False):
        sx = x + side * 43 * s
        sy = body_y - 24 * s
        if wv:
            r = 0.55 + 0.25 * math.sin(t * 8.5)
        hx_ = sx + side * (16 + 12 * r) * s
        hy_ = sy + (24 - 48 * r) * s
        p.limb([(sx, sy), (hx_, hy_)], PINK, 17 * s, INK, 5.5 * s, cap=True)
        p.circle(hx_, hy_, 11 * s, fill=PINK, outline=INK, width=5)
    arm(-1, arm_l, wave and face > 0)
    arm(1, arm_r, wave and face < 0)
    # ears (behind head)
    for sx in (-1, 1):
        bx = head_x + sx * 43 * s
        top = head_y - 82 * s
        p.poly([(bx - sx * 18 * s, head_y - 42 * s), (bx + sx * 8 * s, top), (bx + sx * 26 * s, head_y - 33 * s)], fill=PINK, outline=INK, width=6)
        p.poly([(bx - sx * 4 * s, head_y - 48 * s), (bx + sx * 7 * s, top + 18 * s), (bx + sx * 16 * s, head_y - 43 * s)], fill=(255, 208, 228))
    # head
    p.ellipse(head_x, head_y, 66 * s, 60 * s, fill=PINK, outline=INK, width=6)
    # muzzle + cheeks
    p.ellipse(head_x, head_y + 16 * s, 31 * s, 24 * s, fill=(255, 246, 251))
    for sx in (-1, 1):
        p.ellipse(head_x + sx * 43 * s, head_y + 15 * s, 12 * s, 8 * s, fill=(255, 190, 218))
    _eyes_fox(p, head_x, head_y - 5 * s, mood, t, speaking, face, s)
    p.ellipse(head_x + face * 2 * s, head_y + 9 * s, 6 * s, 4.5 * s, fill=INK)
    _mouth_fox(p, head_x, head_y - 3 * s, mood, speaking, t, s)


def draw_owl(p, x, y, t, s=1.0, face=-1, mood="happy", speaking=False, arm_l=0.0, arm_r=0.0, wave=False, hop=0.0, tail_wag=0.0):
    by = y - hop
    shade = 0.75 + 0.25 * clamp(1 - hop / 120.0)
    p.ellipse(x, y + 2 * s, 62 * s * shade, 13 * s * shade, fill=(221, 205, 244))
    bob = math.sin(t * 2.1 + x * 0.011) * 3.0 * s
    body_y = by - 80 * s + bob * 0.55
    head_x = x + face * 3 * s
    head_y = by - 160 * s + bob * 1.1
    # tail feathers
    for dx in (-18, 0, 18):
        p.poly([(x + dx * s - 9 * s, body_y + 46 * s), (x + dx * s + 9 * s, body_y + 46 * s), (x + dx * s - face * 5 * s, body_y + 70 * s)], fill=SKY_DEEP, outline=INK, width=4.5)
    # feet
    for sx in (-1, 1):
        p.ellipse(x + sx * 22 * s, by - 8 * s, 15 * s, 8 * s, fill=ORANGE, outline=INK, width=5)
    # body
    p.ellipse(x, body_y, 57 * s, 69 * s, fill=SKY, outline=INK, width=6)
    p.ellipse(x, body_y + 9 * s, 36 * s, 48 * s, fill=SKY_SOFT)
    for k in (-1, 0, 1):
        p.arc(x + k * 15 * s, body_y + 10 * s, 9 * s, 7 * s, 20, 160, fill=(107, 188, 233), width=3.0)
    draw_star(p, x - face * 26 * s, body_y - 18 * s, 8.5 * s, fill=YELLOW, outline=INK, width=3)
    # wings
    def wing(side, r, wv=False):
        if wv:
            r = 0.55 + 0.3 * math.sin(t * 8.0 + (0.0 if side > 0 else 1.0))
        cx = x + side * (59 + 14 * r) * s
        cy = body_y - (10 + 36 * r) * s
        rot = side * (0.18 - 1.05 * r)
        pts = ellipse_poly(cx, cy, 24 * s, 49 * s, rot=rot)
        p.poly(pts, fill=SKY_DEEP, outline=INK, width=5.5)
        pts2 = ellipse_poly(cx, cy + 3 * s, 11 * s, 32 * s, rot=rot)
        p.poly(pts2, fill=(180, 232, 255))
    wing(-1, arm_l, wave and face > 0)
    wing(1, arm_r, wave and face < 0)
    # ear tufts
    for sx in (-1, 1):
        bx = head_x + sx * 42 * s
        p.poly([(bx - sx * 16 * s, head_y - 40 * s), (bx + sx * 6 * s, head_y - 78 * s), (bx + sx * 22 * s, head_y - 33 * s)], fill=LILAC, outline=INK, width=6)
    # head
    p.ellipse(head_x, head_y, 63 * s, 56 * s, fill=SKY, outline=INK, width=6)
    # cheeks
    for sx in (-1, 1):
        p.ellipse(head_x + sx * 42 * s, head_y + 21 * s, 11 * s, 7.5 * s, fill=(255, 190, 218))
    # eyes: big owl eyes
    blink = ((t + x * 0.004) % 3.8) < 0.08
    for sx in (-1, 1):
        ex = head_x + sx * 23 * s
        ey = head_y - 3 * s
        if mood in ("happy", "love", "proud") or blink or mood == "closed":
            p.ellipse(ex, ey, 18 * s, 20 * s, fill=(255, 255, 255), outline=INK, width=4)
            if blink or mood == "closed":
                p.line([(ex - 11 * s, ey), (ex + 11 * s, ey)], fill=INK, width=5)
            else:
                p.arc(ex, ey + 4 * s, 11 * s, 9 * s, 200, 340, INK, 5)
        else:
            big = 1.08 if mood in ("shock", "curious") else 1.0
            p.ellipse(ex, ey, 20 * s * big, 22 * s * big, fill=(255, 255, 255), outline=INK, width=4.2)
            if mood == "thinking":
                p.arc(ex, ey - 2 * s, 19 * s, 19 * s, 190, 350, INK, 5)
                p.circle(ex + face * 4 * s, ey + 2 * s, 7 * s, fill=INK)
            elif mood in ("worried", "sad"):
                p.circle(ex + face * 2 * s, ey + 3 * s, 8 * s, fill=INK)
                p.circle(ex - 2 * s, ey - 1 * s, 2.6 * s, fill=(255, 255, 255))
                p.line([(ex + sx * 12 * s - 9 * s, ey - 19 * s), (ex + sx * 12 * s + 9 * s, ey - 22 * s)], fill=INK, width=4)
            else:
                p.circle(ex + face * 3 * s, ey + 2 * s, 9.5 * s, fill=INK)
                p.circle(ex + face * 3 * s - 3 * s, ey - 2 * s, 3.2 * s, fill=(255, 255, 255))
            if mood == "determined":
                p.line([(ex - 16 * s, ey - 24 * s - sx * 3 * s), (ex + 16 * s, ey - 20 * s + sx * 3 * s)], fill=INK, width=4.5)
            # sparkle highlight for curious
            if mood == "curious":
                draw_sparkle(p, ex + 12 * s, ey - 12 * s, 5 * s, fill=YELLOW)
    # beak
    bx, by2 = head_x, head_y + 16 * s
    if speaking:
        op = 0.5 + 0.5 * math.sin(t * 13.0 + 0.8)
        p.poly([(bx - 13 * s, by2 - 6 * s), (bx + 13 * s, by2 - 6 * s), (bx, by2 + 1 * s)], fill=ORANGE, outline=INK, width=4.5)
        p.ellipse(bx, by2 + 7 * s, 9 * s, (3 + 5 * op) * s, fill=(90, 46, 58), outline=INK, width=3)
        p.poly([(bx - 9 * s, by2 + 5 * s), (bx + 9 * s, by2 + 5 * s), (bx, by2 + (12 + 5 * op) * s)], fill=ORANGE, outline=INK, width=4)
    else:
        p.poly([(bx - 14 * s, by2 - 6 * s), (bx + 14 * s, by2 - 6 * s), (bx, by2 + 14 * s)], fill=ORANGE, outline=INK, width=5)
    # tiny head feather
    p.line([(head_x - 8 * s, head_y - 44 * s), (head_x - 2 * s, head_y - 56 * s)], fill=INK, width=4)
    p.line([(head_x + 2 * s, head_y - 46 * s), (head_x + 10 * s, head_y - 56 * s)], fill=INK, width=4)


def draw_robot(p, x, y, t, s=1.0, mood="happy", speaking=False, label="小 AI", wave=False):
    p.ellipse(x, y + 2 * s, 48 * s, 11 * s, fill=(221, 205, 244))
    bob = math.sin(t * 2.5 + 1.1) * 2.6 * s
    by = y - bob
    # feet
    for sx in (-1, 1):
        p.ellipse(x + sx * 24 * s, by - 5 * s, 15 * s, 8 * s, fill=(206, 190, 245), outline=INK, width=4.5)
    # arms
    for sx in (-1, 1):
        if wave and sx > 0:
            r = 0.6 + 0.25 * math.sin(t * 8.5)
        else:
            r = 0.15
        p.limb([(x + sx * 42 * s, by - 78 * s), (x + sx * (58 + 10 * r) * s, by - (70 + 34 * r) * s)], LILAC, 11 * s, INK, 4.5 * s, cap=True)
        p.circle(x + sx * (58 + 10 * r) * s, by - (70 + 34 * r) * s, 7 * s, fill=(255, 246, 251), outline=INK, width=4)
    # body
    body_top = by - 112 * s
    p.rounded_rect(x - 46 * s, body_top, 92 * s, 84 * s, 22 * s, fill=(246, 240, 255), outline=INK, width=5.5)
    # screen
    p.rounded_rect(x - 32 * s, body_top + 14 * s, 64 * s, 42 * s, 13 * s, fill=SKY_SOFT, outline=INK, width=4.5)
    if mood in ("happy", "proud", "idle"):
        for sx in (-1, 1):
            p.arc(x + sx * 13 * s, body_top + 33 * s, 7 * s, 6 * s, 200, 340, INK, 4)
    elif mood in ("confused", "worried", "guilty"):
        for sx in (-1, 1):
            p.circle(x + sx * 13 * s, body_top + 34 * s, 4 * s, fill=INK)
        p.arc(x, body_top + 46 * s, 8 * s, 5 * s, 200, 340, INK, 3.8)
    elif mood == "suspicious":
        for sx in (-1, 1):
            p.circle(x + sx * 13 * s, body_top + 34 * s, 4.2 * s, fill=INK)
            p.line([(x + sx * 13 * s - 7 * s, body_top + 25 * s), (x + sx * 13 * s + 7 * s, body_top + 25 * s)], fill=INK, width=3.8)
    else:
        for sx in (-1, 1):
            p.circle(x + sx * 13 * s, body_top + 34 * s, 4.2 * s, fill=INK)
    if speaking:
        p.ellipse(x, body_top + 46 * s, 6 * s, 5 * s, fill=(200, 47, 114))
    # chest lights
    for k, col in enumerate((PINK, LILAC, SKY)):
        p.circle(x - 18 * s + k * 18 * s, body_top + 70 * s, 5 * s, fill=col, outline=INK, width=2.5)
    # antenna
    p.line([(x, body_top), (x, body_top - 18 * s)], fill=INK, width=4.5)
    p.circle(x, body_top - 24 * s, 8 * s, fill=YELLOW, outline=INK, width=4)
    # label
    if label:
        pill(p, x, by + 18 * s, 84 * s, 26 * s, label, fill=PAPER, size=15 * s, outline=INK, width=3)


def draw_character(p, who, x, y, t, **kw):
    if who == "tuan":
        draw_fox(p, x, y, t, **kw)
    else:
        draw_owl(p, x, y, t, **kw)


# ---------------- props ----------------

def draw_apple(p, x, y, r, kind="red", t=0.0, rot=0.0, face=None, s=1.0):
    if kind == "grape":
        for dx, dy, rr in [(-0.45, 0.18, 0.5), (0.05, -0.28, 0.52), (0.48, 0.2, 0.5), (0.0, 0.42, 0.48)]:
            p.circle(x + dx * r + 5 * s, y + dy * r + 5 * s, rr * r, fill=(222, 206, 246))
        for dx, dy, rr in [(-0.45, 0.18, 0.5), (0.05, -0.28, 0.52), (0.48, 0.2, 0.5), (0.0, 0.42, 0.48)]:
            p.circle(x + dx * r, y + dy * r, rr * r, fill=(196, 235, 172), outline=INK, width=4.5)
        p.line([(x + 6 * s, y - 0.72 * r), (x + 16 * s, y - 1.02 * r)], fill=INK, width=5)
        return
    body_col = {"red": (255, 122, 144), "tomato": (255, 126, 98), "green": (165, 221, 132)}.get(kind, (255, 122, 144))
    light_col = {"red": (255, 190, 200), "tomato": (255, 190, 165), "green": (214, 244, 190)}.get(kind, (255, 190, 200))
    if kind == "tomato":
        p.ellipse(x, y, r * 1.06, r * 0.94, fill=body_col, outline=INK, width=5.5)
        # star leaves
        for a in range(5):
            ang = -math.pi / 2 + a * 2 * math.pi / 5
            p.poly([(x + math.cos(ang) * r * 0.1, y - r * 0.72), (x + math.cos(ang + 0.35) * r * 0.42, y - r * 0.94), (x + math.cos(ang - 0.3) * r * 0.42, y - r * 0.86)], fill=GREEN, outline=INK, width=3)
        p.circle(x, y - r * 0.76, r * 0.13, fill=INK)
    else:
        p.ellipse(x, y, r, r * 0.94, fill=body_col, outline=INK, width=5.5)
        p.ellipse(x - r * 0.36, y - r * 0.3, r * 0.25, r * 0.34, fill=light_col)
        p.line([(x, y - r * 0.86), (x + r * 0.12, y - r * 1.18)], fill=INK, width=5.5)
        p.poly(ellipse_poly(x + r * 0.46, y - r * 1.04, r * 0.34, r * 0.18, rot=-0.35), fill=GREEN, outline=INK, width=4)
    if face:
        ey = y - r * 0.08
        if face == "worried":
            for sx in (-1, 1):
                p.circle(x + sx * r * 0.28, ey, r * 0.085, fill=INK)
                p.line([(x + sx * r * 0.28 - r * 0.12, ey - r * 0.24 - sx * r * 0.04), (x + sx * r * 0.28 + r * 0.12, ey - r * 0.24 + sx * r * 0.04)], fill=INK, width=3.5)
            p.arc(x, ey + r * 0.28, r * 0.18, r * 0.12, 200, 340, INK, 4)
        elif face == "happy":
            for sx in (-1, 1):
                p.arc(x + sx * r * 0.28, ey, r * 0.11, r * 0.09, 200, 340, INK, 4)
            p.arc(x, ey + r * 0.16, r * 0.18, r * 0.12, 20, 160, INK, 4)
        elif face == "?":
            for sx in (-1, 1):
                p.circle(x + sx * r * 0.28, ey, r * 0.085, fill=INK)
            p.ellipse(x, ey + r * 0.32, r * 0.12, r * 0.12, fill=INK)
            p.text(x + r * 0.9, y - r * 0.9, "?", size=r * 1.1, fill=INK, bold=True)


def draw_magnifier(p, x, y, r, handle=0.75, lens=(227, 246, 255), rot=0.0):
    hx = x + math.cos(handle + rot) * r * 1.05
    hy = y + math.sin(handle + rot) * r * 1.05
    p.limb([(x + math.cos(handle + rot) * r * 0.72, y + math.sin(handle + rot) * r * 0.72), (hx, hy)], LILAC, 13, INK, 5)
    p.circle(x, y, r, fill=lens, outline=INK, width=8)
    p.arc(x, y, r * 0.66, r * 0.66, 200, 275, fill=(255, 255, 255), width=5)


def draw_shield(p, x, y, s=1.0, label=None, mood="solid"):
    pts = [(x - 62 * s, y - 72 * s), (x + 62 * s, y - 72 * s), (x + 62 * s, y - 4 * s), (x + 42 * s, y + 44 * s), (x, y + 74 * s),
           (x - 42 * s, y + 44 * s), (x - 62 * s, y - 4 * s)]
    p.poly(pts, fill=SKY, outline=INK, width=7)
    pts2 = [(x - 44 * s, y - 54 * s), (x + 44 * s, y - 54 * s), (x + 44 * s, y - 8 * s), (x + 28 * s, y + 28 * s), (x, y + 50 * s),
            (x - 28 * s, y + 28 * s), (x - 44 * s, y - 8 * s)]
    p.poly(pts2, fill=(234, 248, 255), outline=INK, width=4)
    draw_check(p, x, y - 2 * s, 30 * s, fill=GREEN, width=9 * s)
    if label:
        pill(p, x, y + 100 * s, 156 * s, 34 * s, label, fill=PAPER, size=20 * s)


def draw_check(p, x, y, r, fill=GREEN, width=7, bg=None):
    if bg:
        p.circle(x, y, r * 1.35, fill=bg, outline=INK, width=4)
    p.line([(x - r * 0.85, y + r * 0.05), (x - r * 0.15, y + r * 0.7), (x + r * 0.95, y - r * 0.7)], fill=fill, width=width, cap=True)


def draw_cross(p, x, y, r, fill=RED, width=8, bg=None):
    if bg:
        p.circle(x, y, r * 1.35, fill=bg, outline=INK, width=4)
    p.line([(x - r * 0.7, y - r * 0.7), (x + r * 0.7, y + r * 0.7)], fill=fill, width=width, cap=True)
    p.line([(x - r * 0.7, y + r * 0.7), (x + r * 0.7, y - r * 0.7)], fill=fill, width=width, cap=True)


def draw_bars(p, x, y, w, rows, animate=1.0, size=24, gap=14, show_pct=True, bar_h=26, highlight=None):
    """rows: [(word, pct), ...]; x,y = top-left"""
    for i, (word, pct) in enumerate(rows):
        yy = y + i * (bar_h + gap)
        top = bool(highlight is not None and i == highlight)
        p.text(x, yy + bar_h / 2, str(word), size=size, fill=INK, bold=True, anchor="lm")
        bx = x + 112
        bw = w - 112 - 74
        p.rounded_rect(bx, yy, bw, bar_h, bar_h / 2, fill=(255, 255, 255), outline=INK, width=3.5)
        fill_col = PINK if top else LILAC
        fw = max(bar_h, bw * (pct / 100.0) * animate)
        p.rounded_rect(bx + 3, yy + 3, fw - 6 if fw > 12 else 4, bar_h - 6, (bar_h - 6) / 2, fill=fill_col)
        if show_pct:
            p.text(x + w - 24, yy + bar_h / 2, str(int(round(pct))) + "%", size=size - 2, fill=INK, bold=True, anchor="rm")


# ---------------- background / overlays ----------------
_GRAD_CACHE = {}


def gradient_bg(size):
    if size not in _GRAD_CACHE:
        w, h = size
        top = np.array([255, 232, 246], dtype=np.float64)
        mid = np.array([239, 229, 255], dtype=np.float64)
        bot = np.array([223, 245, 255], dtype=np.float64)
        yy = np.linspace(0, 1, h)[:, None]
        arr = np.zeros((h, w, 3), dtype=np.float64)
        for y in range(h):
            u = y / max(1, h - 1)
            if u < 0.52:
                c = top + (mid - top) * (u / 0.52)
            else:
                c = mid + (bot - mid) * ((u - 0.52) / 0.48)
            arr[y, :, :] = c
        _GRAD_CACHE[size] = Image.fromarray(arr.astype(np.uint8), "RGB")
    return _GRAD_CACHE[size].copy()


def draw_common_bg(p, t, floor=(255, 235, 246), hill=(244, 228, 255), seed=0, sun=True, moon=False, stars=True):
    # sun / moon
    if moon:
        p.circle(1100, 122, 58, fill=(255, 244, 196), outline=INK, width=5)
        p.circle(1128, 104, 46, fill=(240, 232, 255))
    elif sun:
        p.circle(1120, 120, 66, fill=(255, 238, 170))
        p.circle(1120, 120, 50, fill=(255, 248, 205))
    # clouds
    for i, (bx, by, sc) in enumerate([(190, 150, 0.82), (520, 92, 0.58), (860, 158, 0.7), (1180, 230, 0.5)]):
        x = ((bx + t * (10 + i * 3) + 260) % 1560) - 140
        draw_cloud(p, x, by + math.sin(t * 0.7 + i) * 5, sc, fill=(255, 255, 255))
    if stars:
        rnd = random.Random(seed + 11)
        for i in range(10):
            x, y = rnd.uniform(40, 1240), rnd.uniform(50, 260)
            r = (5 + rnd.random() * 5) * (0.65 + 0.35 * math.sin(t * 2.0 + i * 1.7))
            draw_sparkle(p, x, y, max(2, r), fill=(255, 255, 255), rot=0.3 * math.sin(t + i))
    # hills + ground
    p.ellipse(640, 790, 1220, 335, fill=hill)
    p.ellipse(180, 760, 640, 260, fill=floor)
    p.ellipse(1100, 780, 620, 280, fill=floor)
    p.ellipse(640, 826, 1200, 300, fill=floor)
    # little ground dots / flowers
    for k, x0 in enumerate((110, 300, 980, 1170)):
        yy = 540 + (k % 2) * 46
        p.circle(x0 + math.sin(t * 0.8 + k) * 4, yy, 6, fill=(255, 255, 255))
        p.circle(x0 + 18 + math.sin(t * 0.8 + k) * 4, yy + 10, 4, fill=(255, 220, 235))


def draw_top_tags(ui, tag="家庭 AI 实验室 · 团团和蓝蓝", right="预置演示动画"):
    if tag:
        pill(ui, 20, 36, 332, 40, tag, fill=PAPER, size=18, outline=INK, width=3)
    if right:
        pill(ui, W - 20 - 136, 36, 272, 40, right, fill=PINK_SOFT, size=18, outline=INK, width=3)


def draw_intro_overlay(ui, clip, t):
    intro = clip["intro"]
    if t >= intro:
        return
    slide = 0.0
    if t > intro - 0.26:
        slide = -ease((t - (intro - 0.26)) / 0.26) * 260
    pop = ease_out(clamp(t / 0.42))
    yoff = (1 - pop) * 34 + slide
    x, y, w, h = 190, 66 + yoff, 900, 212
    card(ui, x, y, w, h, fill=PAPER, r=32, outline=INK, width=6, shadow=True)
    # accent strip
    for k, col in enumerate((PINK, LILAC, SKY)):
        ui.rounded_rect(x + 26 + k * 96, y + 20, 86, 9, 5, fill=col)
    pill(ui, 640, y + 48, 310, 36, clip.get("label", "预置演示动画 · 可随时跳过"), fill=LILAC_SOFT, size=18, outline=INK, width=3)
    ui.text(640, y + 108, clip["title"], size=56, fill=INK, bold=True, anchor="mm", stroke_width=0)
    ui.text(640, y + 170, clip["subtitle"], size=27, fill=(74, 55, 120), bold=True, anchor="mm")


def draw_end_overlay(ui, clip, t, outro_start):
    if t < outro_start:
        return
    age = t - outro_start
    pop = ease_back(clamp(age / 0.45))
    y = 78 + (1 - clamp(pop, 0, 1.08)) * -60
    x, w, h = 200, 880, 158
    card(ui, x, y, w, h, fill=PAPER, r=28, outline=INK, width=6, shadow=True)
    for k, col in enumerate((PINK, LILAC, SKY)):
        ui.rounded_rect(x + 26 + k * 96, y + 16, 86, 8, 4, fill=col)
    ui.text(640, y + 68, clip["end_title"], size=39, fill=INK, bold=True)
    pill(ui, 640, y + 122, 430, 36, clip["end_sub"], fill=SKY_SOFT, size=19, outline=INK, width=3)


def draw_subtitle(ui, clip, t):
    cue = None
    for c in clip["cues"]:
        if c["start"] - 0.06 <= t <= c["end"] + 0.18:
            cue = c
            break
    if not cue or t >= clip["outro_start"] - 0.12:
        return
    text = cue["text"]
    lines = wrap_cn(text, 32)
    lines = lines[:2]
    band_h = 64 if len(lines) == 1 else 98
    by = 700 - band_h
    ui.rounded_rect(44, by, 1192, band_h, 20, fill=INK)
    if len(lines) == 1:
        ui.text(640, by + 32, lines[0], size=28, fill=(255, 247, 251), bold=True)
    else:
        ui.text(640, by + 32, lines[0], size=25, fill=(255, 247, 251), bold=True)
        ui.text(640, by + 70, lines[1], size=25, fill=(255, 247, 251), bold=True)
    name = {"lan": "蓝蓝", "tuan": "团团", "both": "合", "narr": "旁白"}.get(cue.get("speaker"), "")
    if name:
        pill(ui, 76, by - 20, 66, 30, name, fill=YELLOW, size=17, outline=INK, width=3)


def common_cam(cam, t, amp=1.0):
    """subtle continuous camera drift on top of target cam."""
    cx, cy, zoom = cam
    return (cx + math.sin(t * 0.37) * 4 * amp, cy + math.sin(t * 0.31 + 1.2) * 3 * amp, zoom * (1 + 0.008 * math.sin(t * 0.42 + 0.5)))


def render_frame(clip, t, scene_fn, draw_ui=True, poster=False):
    size = (int(round(W * SS)), int(round(H * SS)))
    img = gradient_bg(size)
    draw = ImageDraw.Draw(img)
    ui = Painter(img, draw, cam=(W / 2, H / 2, 1.0), ss=SS)
    ctx = build_ctx(clip, t)
    cam = common_cam(ctx["cam"], t)
    sp = Painter(img, draw, cam=cam, ss=SS)
    scene_fn(sp, ctx, clip)
    if t < clip["intro"]:
        draw_confetti(ui, t, [PINK, LILAC, SKY, YELLOW], count=18, seed=3, y0=-1.2, height=760)
        draw_intro_overlay(ui, clip, t)
    elif t >= clip["outro_start"]:
        draw_confetti(ui, t, [PINK, LILAC, SKY, YELLOW], count=32, seed=4, y0=clip["outro_start"], height=760)
        draw_end_overlay(ui, clip, t, clip["outro_start"])
    if draw_ui and not poster:
        draw_top_tags(ui)
        draw_subtitle(ui, clip, t)
    out = img.resize((W, H), Image.LANCZOS) if size != (W, H) else img
    return out


def build_ctx(clip, t):
    shots = clip["shots"]
    idx = 0
    for i, sh in enumerate(shots):
        if t >= sh["t0"]:
            idx = i
        else:
            break
    sh = shots[idx]
    cue = None
    cue_idx = -1
    for i, c in enumerate(clip["cues"]):
        if c["start"] - 0.04 <= t <= c["end"] + 0.12:
            cue = c
            cue_idx = i
            break
    speaker = cue["speaker"] if cue else ""
    speaking = bool(cue and (t - cue["start"]) <= (cue["end"] - cue["start"]) - 0.08)
    return {
        "t": t, "shotIdx": idx, "shot": sh, "age": t - sh["t0"],
        "shot_t0": sh["t0"], "shot_t1": sh["t1"],
        "cue": cue, "cueIdx": cue_idx, "speaker": speaker, "speaking": speaking,
        "cam": sh.get("cam", (640, 360, 1.0)), "total": clip["total"],
        "intro": clip["intro"], "outro_start": clip["outro_start"],
    }


def lead_shot(clip, t):
    ctx = build_ctx(clip, t)
    return ctx


# ---------------- audio synthesis ----------------

def _note_freq(midi):
    return 440.0 * (2 ** ((midi - 69) / 12.0))


def _sfx(kind, sr=44100):
    if kind == "pop":
        dur = 0.16
        t = np.arange(int(dur * sr)) / sr
        f = 520 + 380 * (t / dur)
        sig = np.sin(2 * np.pi * np.cumsum(f) / sr) * np.exp(-28 * t)
    elif kind == "whoosh":
        dur = 0.42
        t = np.arange(int(dur * sr)) / sr
        f = 260 + 520 * np.sin(np.pi * t / dur)
        sig = np.sin(2 * np.pi * np.cumsum(f) / sr) * np.sin(np.pi * t / dur) ** 2 * 0.7
    elif kind == "ding":
        dur = 0.9
        t = np.arange(int(dur * sr)) / sr
        sig = (np.sin(2 * np.pi * 880 * t) + 0.55 * np.sin(2 * np.pi * 1320 * t)) * np.exp(-5.2 * t)
    elif kind == "sparkle":
        dur = 0.85
        t = np.arange(int(dur * sr)) / sr
        sig = np.zeros_like(t)
        for k, f in enumerate((1318, 1568, 1976, 2637)):
            d = int(0.013 * sr)
            tt = np.arange(int(dur * sr)) - k * int(0.07 * sr)
            env = np.where(tt >= 0, np.exp(-8.5 * np.clip(tt, 0, None) / sr), 0)
            sig += np.sin(2 * np.pi * f * t) * env * 0.42
    elif kind == "bonk":
        dur = 0.32
        t = np.arange(int(dur * sr)) / sr
        f = 240 * np.exp(-3.2 * t) + 75
        sig = np.sin(2 * np.pi * np.cumsum(f) / sr) * np.exp(-10 * t) + 0.3 * np.sin(2 * np.pi * 90 * t) * np.exp(-24 * t)
    elif kind == "tada":
        dur = 1.35
        t = np.arange(int(dur * sr)) / sr
        sig = np.zeros_like(t)
        for k, f in enumerate((523.25, 659.25, 783.99, 1046.5)):
            sig += 0.4 * np.sin(2 * np.pi * f * t) * np.exp(-3.0 * t) * (0.55 + 0.45 * np.exp(-18 * t))
    else:
        dur = 0.2
        t = np.arange(int(dur * sr)) / sr
        sig = np.sin(2 * np.pi * 660 * t) * np.exp(-14 * t)
    peak = np.max(np.abs(sig)) + 1e-9
    return (sig / peak).astype(np.float32)


def synth_bed(total, sfx_events, seed=7, sr=44100, style="warm"):
    """music loop + sfx at absolute times; returns (n,2) float32, music quiet."""
    n = int(round(total * sr))
    out = np.zeros((n, 2), dtype=np.float64)
    rnd = random.Random(seed)
    bpm = 92
    beat = 60.0 / bpm
    bar = beat * 4
    # C - Am - F - G  (soft warm pad + plucked arpeggio)
    chords = [(60, 64, 67), (57, 60, 64), (53, 57, 60), (55, 59, 62)]
    bars = int(math.ceil(total / bar)) + 1
    t_all = np.arange(n) / sr
    for bi in range(bars):
        t0 = bi * bar
        if t0 >= total:
            break
        ch = chords[bi % 4]
        # pad
        dur = min(bar + 0.3, total - t0)
        m = int(dur * sr)
        tt = np.arange(m) / sr
        env = np.minimum(tt / 0.25, 1.0) * np.minimum((dur - tt) / 0.35, 1.0)
        env = np.clip(env, 0, 1)
        pad = np.zeros(m)
        for j, mi in enumerate(ch):
            f = _note_freq(mi - 12)
            pad += np.sin(2 * np.pi * f * tt + 0.15 * j) * 0.6 + 0.2 * np.sin(2 * np.pi * 2 * f * tt)
        start = int(t0 * sr)
        out[start:start + m, 0] += pad * env * 0.045
        out[start:start + m, 1] += pad * env * 0.045 * 0.94
        # bass
        for k in range(4):
            bt = t0 + k * beat
            if bt >= total:
                break
            m2 = int(min(beat * 0.95, total - bt) * sr)
            tt2 = np.arange(m2) / sr
            f = _note_freq(ch[0] - 24)
            sig = np.sin(2 * np.pi * f * tt2) * np.exp(-3.2 * tt2) * 0.085
            st = int(bt * sr)
            out[st:st + m2, 0] += sig
            out[st:st + m2, 1] += sig
        # arpeggio plucks (8th notes), gentle
        pattern = [0, 1, 2, 1, 0, 2, 1, 2] if bi % 2 == 0 else [0, 2, 1, 2, 0, 1, 2, 1]
        for k in range(8):
            if rnd.random() < 0.13:
                continue
            nt = t0 + k * beat / 2
            if nt >= total - 0.1:
                break
            mi = ch[pattern[k]] + 12
            m3 = int(min(0.55, total - nt) * sr)
            tt3 = np.arange(m3) / sr
            f = _note_freq(mi)
            sig = (np.sin(2 * np.pi * f * tt3) + 0.18 * np.sin(2 * np.pi * 2 * f * tt3)) * np.exp(-7.0 * tt3) * np.minimum(tt3 / 0.012, 1.0) * 0.05
            st = int(nt * sr)
            pan = 0.7 if k % 2 == 0 else 0.95
            out[st:st + m3, 0] += sig * pan
            out[st:st + m3, 1] += sig * (1.0 - 0.18 * (1 - pan) / 0.3)
    # light chime twinkles every 2 bars
    for bi in range(0, bars, 2):
        if rnd.random() < 0.4:
            nt = bi * bar + beat * (1 + rnd.randint(0, 2))
            if 0.2 < nt < total - 0.6:
                m = int(0.7 * sr)
                tt = np.arange(m) / sr
                f = _note_freq(84 + rnd.randint(0, 5))
                sig = np.sin(2 * np.pi * f * tt) * np.exp(-6 * tt) * 0.022
                st = int(nt * sr)
                out[st:st + m, 0] += sig
                out[st:st + m, 1] += sig * 0.8
    # fade in/out
    fi = int(min(0.8, total * 0.2) * sr)
    fo = int(min(1.2, total * 0.25) * sr)
    if fi > 0:
        out[:fi] *= np.linspace(0, 1, fi)[:, None]
    if fo > 0:
        out[-fo:] *= np.linspace(1, 0, fo)[:, None]
    # normalize music RMS to a quiet bed
    rms = math.sqrt(float(np.mean(out ** 2)) + 1e-12)
    out *= 0.034 / rms if rms > 1e-5 else 0.0
    # sfx
    for ev in sfx_events or []:
        kind, ts = ev[0], float(ev[1])
        if ts < 0 or ts >= total - 0.05:
            continue
        s = _sfx(kind, sr)
        if kind == "ding":
            s = s * 0.35
        elif kind == "tada":
            s = s * 0.32
        elif kind == "sparkle":
            s = s * 0.30
        elif kind == "bonk":
            s = s * 0.26
        elif kind == "whoosh":
            s = s * 0.20
        else:
            s = s * 0.26
        st = int(ts * sr)
        m = min(len(s), n - st)
        if m > 0:
            out[st:st + m, 0] += s[:m]
            out[st:st + m, 1] += s[:m] * 0.92
    return out.astype(np.float32)


def mix_clip_audio(clip, sr=44100):
    total = clip["total"]
    n = int(round(total * sr))
    voice = np.zeros(n, dtype=np.float64)
    for c in clip["cues"]:
        wav_path = c["wav"]
        if not os.path.exists(wav_path):
            raise FileNotFoundError(wav_path)
        with wave.open(wav_path, "rb") as w:
            ns = w.getnframes()
            sw = w.getsampwidth()
            sr_n = w.getframerate()
            raw = w.readframes(ns)
        if sw == 2:
            arr = np.frombuffer(raw, dtype="<i2").astype(np.float64) / 32768.0
        else:
            arr = np.frombuffer(raw, dtype=np.uint8).astype(np.float64)
            arr = (arr - 128) / 128.0
        if w.getnchannels() > 1:
            arr = arr.reshape(-1, w.getnchannels()).mean(axis=1)
        if sr_n != sr:
            old_t = np.arange(len(arr)) / sr_n
            new_t = np.arange(int(len(arr) * sr / sr_n)) / sr
            arr = np.interp(new_t, old_t, arr)
        st = int(round(c["start"] * sr))
        m = min(len(arr), n - st)
        if m > 0:
            voice[st:st + m] += arr[:m]
    # normalize voice RMS to 0.14 (peak-capped)
    nz = voice[np.abs(voice) > 0.005]
    vr = math.sqrt(float(np.mean(nz ** 2)) + 1e-12) if len(nz) else 0.0
    if vr > 1e-5:
        voice *= 0.14 / vr
    peak = float(np.max(np.abs(voice))) + 1e-9
    if peak > 0.9:
        voice *= 0.9 / peak
    bed = synth_bed(total, clip.get("sfx_events", []), seed=clip.get("seed", 7), sr=sr)
    mix = np.stack([voice, voice], axis=1).astype(np.float32) + bed
    pk = float(np.max(np.abs(mix))) + 1e-9
    if pk > 0.96:
        mix *= 0.96 / pk
    return mix


def write_wav(path, arr, sr=44100):
    arr = np.clip(arr, -1.0, 1.0)
    pcm = (arr * 32767.0).astype("<i2")
    with wave.open(path, "wb") as w:
        w.setnchannels(arr.shape[1] if arr.ndim > 1 else 1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(pcm.tobytes())


# ---------------- render pipeline ----------------

def render_clip(clip, scene_fn, out_mp4, poster_jpg, preview_jpg=None, crf=26, preset="medium"):
    os.makedirs(os.path.dirname(out_mp4), exist_ok=True)
    os.makedirs(os.path.dirname(poster_jpg), exist_ok=True)
    audio = mix_clip_audio(clip)
    audio_path = os.path.join(os.path.dirname(out_mp4), clip["id"] + "_audio.wav")
    write_wav(audio_path, audio)
    if preview_jpg:
        preview_contact_sheet(clip, scene_fn, preview_jpg)
    # poster at intro midpoint
    poster = render_frame(clip, clip["intro"] * 0.55, scene_fn, draw_ui=True, poster=True)
    poster.save(poster_jpg, quality=86, optimize=True)
    total = clip["total"]
    nframes = int(math.ceil(total * FPS))
    ffmpeg = shutil.which("ffmpeg") or "ffmpeg"
    cmd = [ffmpeg, "-y", "-loglevel", "error",
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-i", audio_path,
           "-c:v", "libx264", "-preset", preset, "-crf", str(crf), "-pix_fmt", "yuv420p",
           "-profile:v", "high", "-level", "4.0", "-movflags", "+faststart",
           "-c:a", "aac", "-b:a", "64k", "-ar", "44100", "-ac", "2", "-shortest", out_mp4]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    t_start = time.time()
    try:
        for fi in range(nframes):
            t = fi / FPS
            frame = render_frame(clip, t, scene_fn, draw_ui=True)
            proc.stdin.write(frame.tobytes())
            if fi % (FPS * 8) == 0:
                print(f"  [{clip['id']}] {fi}/{nframes} frames  {time.time()-t_start:.1f}s", flush=True)
        proc.stdin.close()
        rc = proc.wait()
    except Exception:
        try:
            proc.kill()
        except Exception:
            pass
        raise
    if rc != 0:
        raise RuntimeError(f"ffmpeg failed rc={rc} for {clip['id']}")
    print(f"  [{clip['id']}] done {nframes} frames in {time.time()-t_start:.1f}s -> {out_mp4} ({os.path.getsize(out_mp4)/1024/1024:.2f} MB)", flush=True)


def preview_contact_sheet(clip, scene_fn, path, n=6):
    shots = clip["shots"]
    idxs = list(range(len(shots)))
    if len(idxs) > n:
        step = (len(idxs) - 1) / (n - 1)
        idxs = sorted({int(round(i * step)) for i in range(n)})
    samples = [(clip["intro"] * 0.55, "intro")]
    for i in idxs:
        t0, t1 = shots[i]["t0"], shots[i]["t1"]
        samples.append((min(t1 - 0.15, t0 + (t1 - t0) * 0.62), shots[i].get("state", "shot")[:16]))
    cols = 3
    rows = int(math.ceil(len(samples) / cols))
    tw, th = 640, 360
    sheet = Image.new("RGB", (cols * tw, rows * th), (245, 238, 255))
    sd = ImageDraw.Draw(sheet)
    for k, (ts, label) in enumerate(samples):
        im = render_frame(clip, ts, scene_fn, draw_ui=True).resize((tw, th), Image.LANCZOS)
        x, y = (k % cols) * tw, (k // cols) * th
        sheet.paste(im, (x, y))
        sd.rectangle([x, y, x + tw - 1, y + th - 1], outline=(43, 33, 69), width=2)
        sd.rectangle([x + 8, y + 8, x + 190, y + 38], fill=(43, 33, 69))
        sd.text((x + 16, y + 12), f"{ts:.1f}s {label}", fill=(255, 247, 251), font=font(18, True))
    sheet.save(path, quality=86, optimize=True)
    print(f"  [{clip['id']}] preview -> {path}", flush=True)
