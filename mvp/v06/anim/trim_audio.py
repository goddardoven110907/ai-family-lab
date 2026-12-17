# -*- coding: utf-8 -*-
"""v0.6 8集配音裁剪：raw/<id>-NN.wav -> final/<id>-NN.wav（22050Hz mono 16bit）。
阈值0.008裁首尾(头0.04s尾0.10s)+20ms淡入+50ms淡出，输出 durations.json，>3.7s 标红。"""
import os, sys, glob, json, wave
import numpy as np

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'audio')
RAW = os.path.join(BASE, 'raw')
FIN = os.path.join(BASE, 'final')
os.makedirs(FIN, exist_ok=True)
durs = {}
for p in sorted(glob.glob(os.path.join(RAW, '*.wav'))):
    name = os.path.basename(p)
    if name.startswith('llm-'):
        continue
    with wave.open(p, 'rb') as w:
        sr = w.getframerate(); ch = w.getnchannels(); sw = w.getsampwidth(); n = w.getnframes()
        raw = w.readframes(n)
    if sw != 2:
        raise SystemExit('unsupported sample width: ' + name)
    a = np.frombuffer(raw, dtype='<i2').astype(np.float64) / 32768.0
    if ch > 1:
        a = a.reshape(-1, ch).mean(axis=1)
    idx = np.where(np.abs(a) > 0.008)[0]
    if len(idx):
        s = max(0, idx[0] - int(0.04 * sr)); e = min(len(a), idx[-1] + int(0.10 * sr))
        a = a[s:e]
    fi = int(0.02 * sr); fo = int(0.05 * sr)
    if len(a) > fi + fo:
        a[:fi] *= np.linspace(0, 1, fi); a[-fo:] *= np.linspace(1, 0, fo)
    out = os.path.join(FIN, name)
    with wave.open(out, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes((np.clip(a, -1, 1) * 32767).astype('<i2').tobytes())
    d = round(len(a) / sr, 2)
    durs[name[:-4]] = d
    print(name, 'sr=', sr, 'dur=', d, 'LONG!' if d > 3.7 else '')
# final llm 已从复用文件复制；读其时长补进 durations
for p in sorted(glob.glob(os.path.join(FIN, 'llm-*.wav'))):
    with wave.open(p, 'rb') as w:
        d = round(w.getnframes() / w.getframerate(), 2)
    durs.setdefault(os.path.basename(p)[:-4], d)
with open(os.path.join(BASE, 'durations.json'), 'w', encoding='utf-8') as f:
    json.dump(dict(sorted(durs.items())), f, ensure_ascii=False, indent=1)
longs = {k: v for k, v in durs.items() if v > 3.7}
print('TOTAL', len(durs), 'LONG', len(longs), sorted(longs.items(), key=lambda x: -x[1])[:10])
