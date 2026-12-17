# -*- coding: utf-8 -*-
"""v0.6 QA: per-shot 8-frame contact sheets + per-episode 7-shot QA sheet."""
import os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
QA = os.path.join(ROOT, 'v06', 'qa')
SRC = 'D:/AI/tela/out'
IDS = ['rules','learn','deep','llm','genai','multimodal','agent','future']

def font(sz):
    for p in ('C:/Windows/Fonts/msyhbd.ttc','C:/Windows/Fonts/arialbd.ttf'):
        try: return ImageFont.truetype(p, sz)
        except Exception: pass
    return ImageFont.load_default()

def main():
    os.makedirs(QA, exist_ok=True)
    only = sys.argv[1:] or IDS
    for eid in only:
        sheets = []
        for n in range(1, 8):
            src = os.path.join(SRC, f'v06-{eid}-s{n}.mp4')
            if not os.path.isfile(src):
                print('MISSING', src); continue
            out = os.path.join(QA, f'{eid}-s{n}-sheet.jpg')
            vf = 'fps=2,scale=640:368:flags=lanczos,tile=4x2'
            rc = subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-i',src,'-vf',vf,'-frames:v','1','-q:v','2',out])
            if rc.returncode != 0:
                print('FFMPEG FAIL', src); continue
            sheets.append((n, out))
        if not sheets:
            continue
        # stacked QA sheet 1920 wide, each shot 1920x552 with sN tag
        W = 1920
        rows = []
        f = font(30)
        for n, sp in sheets:
            im = Image.open(sp).convert('RGB').resize((W, 552), Image.LANCZOS)
            d = ImageDraw.Draw(im)
            d.rectangle([8, 8, 150, 48], fill=(43, 33, 69))
            d.text((18, 10), f'shot {n}', font=f, fill=(255, 232, 170))
            rows.append(im)
        H = sum(r.height for r in rows)
        canvas = Image.new('RGB', (W, H), (43,33,69))
        y = 0
        for r in rows:
            canvas.paste(r, (0, y)); y += r.height
        out2 = os.path.join(QA, f'{eid}-qa.jpg')
        canvas.save(out2, quality=84)
        print('QA', eid, len(sheets), 'shots ->', out2, canvas.size, os.path.getsize(out2))

if __name__ == '__main__':
    main()
