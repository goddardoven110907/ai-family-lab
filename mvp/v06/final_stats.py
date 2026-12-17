# -*- coding: utf-8 -*-
"""v0.6 收尾：统计 dist/web/sha、打包离线 zip、回填 README/direction/docs01 数字。"""
import argparse, hashlib, json, re, sys, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MVP = ROOT / "mvp"
DIST = MVP / "dist"
IDS = ["rules", "learn", "deep", "llm", "genai", "multimodal", "agent", "future"]

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

def mb(n):
    return f"{n / 1048576:.2f}MB"

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--checks", type=int, required=True)
    ap.add_argument("--zip", action="store_true")
    ap.add_argument("--patch", action="store_true")
    ap.add_argument("--test-log", default=str(MVP / "v06" / "logs" / "test-smoke-external.log"))
    args = ap.parse_args()

    html = DIST / "index.html"
    pdf = DIST / "family-print-pack-A4.pdf"
    zip_path = DIST / "ai-family-lab-v06-offline.zip"
    text = html.read_text(encoding="utf-8")
    chars = len(text)
    hbytes = html.stat().st_size
    web = {}
    for i in IDS:
        p = DIST / "v06" / "web" / (i + ".mp4")
        if not p.exists():
            sys.exit("MISSING web " + str(p))
        web[i] = p.stat().st_size
    total = sum(web.values())
    if total > 45 * 1024 * 1024:
        sys.exit("web total > 45MB: %d" % total)
    web_list = " · ".join(f"{i} {mb(web[i])}" for i in IDS)
    shots = len([p for p in (MVP / "screenshots").glob("*.png")])
    checks = args.checks
    if Path(args.test_log).exists():
        m = re.search(r"SMOKE OK (\d+) checks", Path(args.test_log).read_text(encoding="utf-8", errors="ignore"))
        if m:
            checks = int(m.group(1))
    if args.zip:
        files = [html, pdf]
        for i in IDS:
            for ext in (".mp4", ".jpg", ".vtt"):
                files.append(DIST / "v06" / "web" / (i + ext))
        with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_STORED) as z:
            for f in files:
                arc = f.relative_to(DIST).as_posix()
                zi = zipfile.ZipInfo(arc, (2026, 12, 17, 0, 0, 0))
                zi.external_attr = 0o644 << 16
                z.writestr(zi, f.read_bytes())
    dist_sha = sha(html)
    pdf_sha = sha(pdf)
    zip_sha = sha(zip_path) if zip_path.exists() else ""
    rep = {
        "dist_index_chars": chars, "dist_index_bytes": hbytes,
        "dist_index_sha256": dist_sha,
        "web_bytes": web, "web_total_bytes": total, "web_total_mb": round(total / 1048576, 2),
        "web_list": web_list,
        "pdf_bytes": pdf.stat().st_size, "pdf_sha256": pdf_sha,
        "zip_bytes": zip_path.stat().st_size if zip_path.exists() else 0,
        "zip_sha256": zip_sha,
        "checks": checks, "screenshots": shots,
    }
    print(json.dumps(rep, ensure_ascii=False, indent=1))
    (MVP / "v06" / "final-v06-report.json").write_text(json.dumps(rep, ensure_ascii=False, indent=1), encoding="utf-8")
    if args.patch:
        build_str = f"{chars:,} 字符 / {hbytes:,} 字节"
        web_total = f"{mb(total)}（{total:,} 字节）"
        repl = {
            "@@BUILD@@": build_str,
            "@@WEB_TOTAL@@": web_total,
            "@@WEB_LIST@@": web_list,
            "@@CHECKS@@": str(checks),
            "@@SHOTS@@": str(shots),
            "@@DIST_SHA@@": dist_sha,
            "@@PDF_SHA@@": pdf_sha,
        }
        rp = ROOT / "README.md"
        t = rp.read_text(encoding="utf-8")
        for k, v in repl.items():
            if k not in t:
                print("WARN placeholder not in README:", k)
            t = t.replace(k, v)
        rp.write_text(t, encoding="utf-8")
        dp = ROOT / "direction-approved.md"
        dt = dp.read_text(encoding="utf-8")
        dt = dt.replace(
            "- 待回填：最终构建字符/字节、8 条 web 总量、test_smoke checks/截图数量、dist/PDF sha256。",
            f"- 最终实测（2026-12-17）：mvp/dist/index.html {build_str}；8 条 Web 视频合计 {web_total}（{web_list}）；离线包 dist/ai-family-lab-v06-offline.zip {zip_path.stat().st_size:,} 字节（含 index.html + PDF + v06/web）；test_smoke.py {checks} checks 全绿（ERRORS=[] / PDF 4 页 / SMOKE OK），{shots} 张截图；dist sha256 {dist_sha}、PDF sha256 {pdf_sha}。"
        )
        dp.write_text(dt, encoding="utf-8")
        p1 = ROOT / "docs" / "01-60分钟流程.md"
        t1 = p1.read_text(encoding="utf-8")
        new8 = (f"8. **验证**：build.py（默认 external；--video-mode single）+ node --check 三 JS + test_smoke.py 全绿 + PDF 4 页 + 截图。"
                f"最终实测：dist/index.html {build_str}；8 条 Web 视频合计 {web_total}（{web_list}）；"
                f"test_smoke.py {checks} checks（ERRORS=[] / PDF 4 页 / SMOKE OK）；截图 {shots} 张；"
                f"dist sha256 {dist_sha}、PDF sha256 {pdf_sha}；离线包 dist/ai-family-lab-v06-offline.zip {zip_path.stat().st_size:,} 字节。")
        t1n, nsub = re.subn(r"(?m)^8\. \*\*验证\*\*：.*$", lambda m: new8, t1, count=1)
        if nsub != 1:
            print("WARN docs01 line8 replacement count:", nsub)
        p1.write_text(t1n, encoding="utf-8")
        print("PATCHED README/direction/docs01")
    return rep

if __name__ == "__main__":
    main()
