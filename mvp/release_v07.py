# -*- coding: utf-8 -*-
"""重建 v0.7 离线 zip 并同步局域网副本（先备份），打印 sha256 与校验结果。"""
import zipfile, hashlib, shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent
dist = ROOT / "dist"
out = dist / "ai-family-lab-v07-offline.zip"
files = [dist / "index.html", dist / "family-print-pack-A4.pdf"] + sorted((dist / "v06" / "web").glob("*"))
files = [f for f in files if f.is_file()]
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
    for f in files:
        z.write(f, f.relative_to(dist).as_posix())
z = zipfile.ZipFile(out)
print("ZIP OK", out.name, out.stat().st_size, "files", len(z.namelist()), "sha256", hashlib.sha256(out.read_bytes()).hexdigest())
print("zip index == dist/index.html:", z.read("index.html") == (dist / "index.html").read_bytes())

dst = Path("D:/SH-Phonics/dist/ai-family-lab/index.html")
bak = Path("D:/SH-Phonics/dist/ai-family-lab/index.html.bak_20261219_before_v07")
src = dist / "index.html"
if dst.exists() and not bak.exists():
    shutil.copy2(dst, bak)
shutil.copy2(src, dst)
print("LAN SYNC", dst.stat().st_size, "sha256", hashlib.sha256(dst.read_bytes()).hexdigest(), "match", dst.read_bytes() == src.read_bytes())
single = ROOT / "dist-single" / "index.html"
print("SINGLE", single.stat().st_size, "sha256", hashlib.sha256(single.read_bytes()).hexdigest())
print("DIST", src.stat().st_size, "sha256", hashlib.sha256(src.read_bytes()).hexdigest())
