"""QA: extract one frame (1.5s) from each of 7 shots -> <id>-montage.jpg (4x2 tiles)."""
import subprocess, sys, os
from PIL import Image
QA = "C:/Users/黎昊/.pi/telegram/workspace/ai-family-lab/mvp/v06/qa"
OUT = "D:/AI/tela/out"
eid = sys.argv[1]
os.makedirs(QA, exist_ok=True)
frames = []
for n in range(1, 8):
    src = os.path.join(OUT, "v06-%s-s%d.mp4" % (eid, n))
    jpg = os.path.join(QA, "%s-s%d.jpg" % (eid, n))
    if not os.path.exists(src):
        print("MISSING", src); sys.exit(2)
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-ss", "1.5", "-i", src, "-frames:v", "1", "-q:v", "2", jpg], check=True)
    frames.append(Image.open(jpg).convert("RGB").resize((640, 368), Image.LANCZOS))
tile = Image.new("RGB", (2560, 736), (43, 33, 69))
for i, im in enumerate(frames):
    tile.paste(im, ((i % 4) * 640, (i // 4) * 368))
dst = os.path.join(QA, "%s-montage.jpg" % eid)
tile.save(dst, quality=88)
print("MONTAGE", dst, os.path.getsize(dst))
