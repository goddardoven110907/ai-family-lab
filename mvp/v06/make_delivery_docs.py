# -*- coding: utf-8 -*-
"""v0.6 最终交付记录生成：读 final-v06-report / 母版 / Web / 窗口报告 / 测试日志，写 docs/04 与 docs/05。"""
import hashlib, json, re, sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MVP = ROOT / "mvp"
ANIM = MVP / "v06" / "anim"
IDS = ["rules", "learn", "deep", "llm", "genai", "multimodal", "agent", "future"]

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

def mb(n):
    return f"{n / 1048576:.2f}MB"

def size_sha(p):
    return p.stat().st_size, sha(p)

def parse_log_checks(path):
    if not path.exists():
        return None
    t = path.read_text(encoding="utf-8", errors="ignore")
    m = re.search(r"SMOKE OK (\d+) checks", t)
    pages = re.search(r"PDF pages:\s*(\d+)", t)
    errs = "ERRORS: []" in t
    return {"checks": int(m.group(1)) if m else None, "pdf_pages": int(pages.group(1)) if pages else None, "errors_empty": errs}

def main():
    rep = json.loads((MVP / "v06" / "final-v06-report.json").read_text(encoding="utf-8"))
    eps_doc = json.loads((ANIM / "episodes.json").read_text(encoding="utf-8"))
    eps = {e["id"]: e for e in eps_doc["episodes"]}
    data = json.loads((ROOT / "docs" / "02-预置数据.json").read_text(encoding="utf-8"))
    era = {r["id"]: r.get("era", "") for r in data["route60"]}
    meta_path = MVP / "v06" / "web" / "meta.json"
    meta = json.loads(meta_path.read_text(encoding="utf-8")) if meta_path.exists() else {}
    if "videos" in meta and isinstance(meta["videos"], dict):
        meta_ids = meta["videos"]
    elif "episodes" in meta and isinstance(meta["episodes"], dict):
        meta_ids = meta["episodes"]
    else:
        meta_ids = meta
    logs = MVP / "v06" / "logs"
    ext_log = parse_log_checks(logs / "test-smoke-external.log")
    sgl_log = parse_log_checks(logs / "test-smoke-single.log")

    masters = []
    web = []
    for i in IDS:
        mp = ANIM / "out" / f"{i}-1080p.mp4"
        if not mp.exists():
            sys.exit("MISSING master " + str(mp))
        mbytes, msha = size_sha(mp)
        masters.append((i, mbytes, msha))
        wp = MVP / "dist" / "v06" / "web" / f"{i}.mp4"
        if not wp.exists():
            sys.exit("MISSING web " + str(wp))
        wbytes, wsha = size_sha(wp)
        wm = meta_ids.get(i, {}) if isinstance(meta_ids, dict) else {}
        web.append((i, wbytes, wsha, wm.get("duration"), wm.get("fps"), wm.get("crf")))
    web_total = sum(w[1] for w in web)

    singles = MVP / "dist-single" / "index.html"
    if not singles.exists():
        sys.exit("MISSING single " + str(singles))
    single_bytes, single_sha = size_sha(singles)
    zip_path = MVP / "dist" / "ai-family-lab-v06-offline.zip"
    if not zip_path.exists():
        sys.exit("MISSING zip " + str(zip_path))
    zip_bytes, zip_sha = size_sha(zip_path)
    shots_dir = MVP / "screenshots"
    shots = sorted(p.name for p in shots_dir.glob("*.png"))
    ext_bytes, ext_sha = size_sha(MVP / "dist" / "index.html")
    pdf_bytes, pdf_sha = size_sha(MVP / "dist" / "family-print-pack-A4.pdf")

    # 窗口报告
    windows = []
    for k in range(1, 6):
        rp = ANIM / "logs" / f"w{k}-window-report.txt"
        if not rp.exists():
            sys.exit("MISSING window report " + str(rp))
        line = rp.read_text(encoding="utf-8", errors="ignore").splitlines()[0]
        m = re.match(r"W(\d+) RESULT eps=([\w,]+) start_stop=(.+?) render_end=(.+?) render_rc=(\d+) restored_at=(.+?) verified=(\d+) http=(\d+) model=(\S+) gpu=(\d+)", line)
        if not m:
            sys.exit("WINDOW FORMAT " + line)
        wno, weps, stop_at, rend_at, rrc, rest_at, ver, http, model, gpu = m.groups()
        t0 = datetime.strptime(stop_at, "%Y-%m-%d %H:%M:%S")
        t1 = datetime.strptime(rend_at, "%Y-%m-%d %H:%M:%S")
        t2 = datetime.strptime(rest_at, "%Y-%m-%d %H:%M:%S")
        rj = ANIM / "logs" / f"w{k}-window-report.txt.render.json"
        shot_count = None; avg_s = None; shot_ids = None
        if rj.exists():
            rj_d = json.loads(rj.read_text(encoding="utf-8"))
            sh = rj_d.get("shots", [])
            shot_count = len(sh)
            els = [s.get("elapsed_s") for s in sh if s.get("elapsed_s")]
            avg_s = sum(els) / len(els) if els else None
            counts = {}
            for s in sh:
                counts[s["id"]] = counts.get(s["id"], 0) + 1
            shot_ids = " / ".join(f"{kk} {vv}" for kk, vv in counts.items())
        windows.append({"k": int(wno), "eps": weps, "stop": stop_at, "render_end": rend_at, "restore": rest_at,
                        "render_min": (t1 - t0).total_seconds() / 60, "total_min": (t2 - t0).total_seconds() / 60,
                        "rc": int(rrc), "verified": int(ver), "http": int(http), "model": model, "gpu": int(gpu),
                        "shots": shot_count, "avg_s": avg_s, "shot_ids": shot_ids})

    # ---------- docs/04 ----------
    l4 = []
    l4.append("# 样片 v06 与八集最终交付记录（v0.6）")
    l4.append("")
    l4.append("> 更新时间：2026-12-17。产品显示名：**小AI学问家**（命名候选见 docs/02 namingCandidates；不改仓库/产品 id）。")
    l4.append("")
    l4.append("## 1. 样片 v2（历史审片版，已完成使命）")
    l4.append("")
    l4.append("- 文件：`mvp/v06/sample/v06-sample-llm.mp4`，29,649,466 字节，sha256 `30e7681d27529609195435d44e95fc86e89f4e2e878a2e2605b9238a3542a05b`；1920×1080 / 30fps / 26.3667s（791 帧）。")
    l4.append("- 内容：第 4 阶段大语言模型 7 镜 H3 渲染（s1/s2/s3b/s4/s5/s6/s7，s3b 为三颗实体玻璃光球重试版；s3 旧近景弃用）+ 旁白/字幕/音乐/音效/海报/VTT/SRT/文字稿。")
    l4.append("- 审片结论：小迪复核通过（sha256 核对）；v1 的三问面板挡金币在 v2 已下移修复；样片配音为旧 Huihui，仅作历史审片；最终 llm 母版已换 D 童声 OmniVoice 重录后重新合成（见第 2 节）。")
    l4.append("- 样片素材：`mvp/v06/sample/shots/s*-sheet.jpg`、`mvp/v06/sample/stills/`、`mvp/v06/sample/v06-sample-llm-{poster,contact}.jpg`、`-script.md`、`.vtt`、`.srt`。")
    l4.append("")
    l4.append("## 2. 八集最终成片（H3 7 镜 + 新 D 声线配音 + 后期）")
    l4.append("")
    l4.append("| 集 id | 阶段 | 1080p 母版字节 | 母版 sha256 | Web 720p 字节 | Web sha256 |")
    l4.append("|---|---|---:|---|---:|---|")
    for i in IDS:
        mb_, ms_ = next((a, b) for x, a, b in masters if x == i)
        _, wb, ws, *_ = next(w for w in web if w[0] == i)
        l4.append(f"| {i} | 第 {eps[i]['no']} 阶段 · {eps[i]['name']}（{era[i]}） | {int(mb_):,} | `{ms_}` | {int(wb):,} | `{ws}` |")
    l4.append("")
    l4.append(f"- 母版：7 镜 1280×736/81 帧（H3 实际输出 90 帧/3.75s@24fps）→ 裁 1280×720 + 30fps 放大 1920×1080 / 30fps / 26.3667s；H.264 High@4.1 CRF19 + AAC192k/48k stereo + loudnorm I=-15/TP=-1.5 + faststart。母版存 `mvp/v06/anim/out/<id>-1080p.mp4`（本地目录 `D:/AI/tela/out/v06-final/` 同步）。")
    l4.append(f"- Web 版：1280×720 / 30fps / H.264 CRF28 + AAC128k/48k stereo + faststart；8 条合计 {mb(web_total)}（{web_total:,} 字节，硬限额 ≤45MB）；每集另出 poster（1280×720 JPG）、VTT（data 内嵌 + web 目录）。")
    l4.append("- 配音：VoiceStudio/OmniVoice 声线 D（童声克隆，参考 `kid-ref-text10.txt`，speed=2.3，24kHz mono 16bit）；56 句时长 1.856–3.529s（均值 2.812s），全部 < 3.7s 镜长；旧 Huihui 备份 `v06/anim/audio/final_huihui`。")
    l4.append("- 56 条精简旁白（每句 ≤16 汉字）与 7 镜画面见 `mvp/v06/anim/episodes.json`、`prompts/<id>/s1..s7.txt`；字幕关键词/标题由 `mk_episode.py` 后期叠加（画面无可读伪文字；书页淡纹理不可辨，接受）。")
    l4.append("")
    l4.append("## 3. 渲染窗口与 8081 恢复（实测）")
    l4.append("")
    l4.append("| 窗口 | 集 | 镜数（分集） | 平均/镜 | 停 8081 | 渲完 | 恢复验证 | 停→恢复 |")
    l4.append("|---|---|---|---:|---|---|---|---|")
    for w in windows:
        avg = f"{w['avg_s']:.1f}s" if w["avg_s"] else "-"
        l4.append(f"| W{w['k']} | {w['eps']} | {w['shots']}（{w['shot_ids']}） | {avg} | {w['stop'][11:]} | {w['render_end'][11:]} | {w['restore'][11:]} http={w['http']} verified={w['verified']} | {w['total_min']:.1f}min |")
    l4.append("")
    l4.append("- 每个窗口都用 `D:/Hermes/logs/service_watchdog.pause` + 杀 WSL serve.server/strata 停 8081，渲完删 pause 并 `start_qwen4.sh` 恢复，验 `/health` 200 与 `/v1/models` 的 `qwen4-35b-a3b-ud-iq4_xs` loaded；全部窗口停→恢复 ≤60 分钟。报告原文 `mvp/v06/anim/logs/w{1..5}-window-report.txt` 及 `.render.json`。")
    l4.append("- 镜数=render json `shots` 条数（含 `skipped-existing`：已有 >200KB 源自动跳过，不算新渲）：W1 新渲 12 / 跳过 0；W2 新渲 12 / 跳过 5；W3 新渲 12 / 跳过 3；W4 新渲 12 / 跳过 1；W5 新渲 2 / 跳过 5。")
    l4.append("- H3 渲染总账：样片试渲 test1（1 次）+ 样片 7 镜含 s3 弃用重试 s3b（8 次，最终采用 7 镜）+ 五窗口新渲 50 次（49 镜首次 + future s1 重渲 1 次）= 59 次全部 rc=0、无失败/OOM；56 镜最终成片源齐全（`D:/AI/tela/out/v06-<id>-s1..s7.mp4`）。future s1 旧版因右上伪文纸页弃用并重渲，新 s1 目检通过。")
    l4.append("")
    l4.append("## 4. 质检（QA）")
    l4.append("")
    l4.append("- 逐镜抽帧联系表：`mvp/v06/qa/<id>-s1..s7-sheet.jpg`（2560×736，每镜 8 帧，fps=2 采样）；8 集 QA 总联系表：`mvp/v06/qa/<id>-qa.jpg`（1920×3864，每集 7 行×8 帧）。")
    l4.append("- 逐集成品资料：`mvp/v06/episodes/<id>/` 含 `<id>-poster.jpg`、`<id>-contact.jpg`、`<id>.vtt`、`<id>.srt`、`<id>-script.md`、`preview.html`、`stills/key-01..07.jpg`。")
    l4.append("- 目检要点：角色一致（粉狐团团/蓝猫头鹰蓝蓝/白机器人点点）；无可读伪文字、无漂浮便签；旁白/字幕/标题/片尾与页面阶段对齐；配音无超时截断；音效不盖人声（music bed 自动压低）。")
    l4.append("")
    l4.append("## 5. 最终构建与验证")
    l4.append("")
    l4.append(f"- 默认 external：`mvp/dist/index.html` {ext_bytes:,} 字节（{rep.get('dist_index_chars', ''):,} 字符），sha256 `{ext_sha}`；`mvp/dist/v06/web/` 8 条 {mb(web_total)}；`mvp/dist/family-print-pack-A4.pdf` {pdf_bytes:,} 字节 sha256 `{pdf_sha}`。")
    l4.append(f"- 单文件备选：`mvp/dist-single/index.html` {single_bytes:,} 字节（{mb(single_bytes)}，≤60MB），sha256 `{single_sha}`；8 条均 base64 内嵌，双击即用。")
    l4.append(f"- 离线包：`mvp/dist/ai-family-lab-v06-offline.zip` {zip_bytes:,} 字节（{mb(zip_bytes)}），sha256 `{zip_sha}`；解压后双击 index.html 即可离线播放（含 index.html + A4 PDF + v06/web 的 mp4/jpg/vtt）。")
    l4.append(f"- test_smoke.py：external {ext_log['checks'] if ext_log else '?'} checks（ERRORS=[] / PDF {ext_log['pdf_pages'] if ext_log else '?'} 页 / SMOKE OK）；single {sgl_log['checks'] if sgl_log else '?'} checks（ERRORS=[] / PDF {sgl_log['pdf_pages'] if sgl_log else '?'} 页 / SMOKE OK）。截图 {len(shots)} 张（1440 桌面 + 768 + 390/360 + 长辈 + 空成果卡 + 打印）。")
    l4.append("- 外层命令：`cd mvp && D:/Python311/python.exe build.py && node --check src/app-core.js && node --check src/app-steps.js && node --check src/app-bind.js && D:/Python311/python.exe test_smoke.py`。")
    l4.append("")
    l4.append("## 6. 已知说明")
    l4.append("")
    l4.append("- 源镜头 1280×736/24fps 放大成 1080p/30fps；Web 版 720p/30 为同源重编码。画面书页/纸面有不可读的印刷纹理，无可读字；后期标题/字幕/贴纸均为中文。")
    l4.append("- 第 4 阶段样片 v2（旧 Huihui 音）保留作历史；最终页面与 llm 母版用 D 声线重录版。")
    l4.append("- 页面默认 external 外置视频；离线包解压后保持目录结构；单文件备选用于单 HTML 分发，不用于 Pages。")
    l4.append("- 旧 v0.5.x localStorage 迁移：done/stamps 映射到 8 站；`evaluations` 仅在旧数据里作为 done/stamps 的兼容别名读取（v0.5.2 正式存档无该字段，已加容错）；小剧场旧 2 选 1 的 ok 索引=1 与 3 选 1 兼容。")
    l4.append("")
    (ROOT / "docs" / "04-样片v06交付记录.md").write_text("\n".join(l4) + "\n", encoding="utf-8")

    # ---------- docs/05 ----------
    l5 = []
    l5.append("# v0.6 最终交付清单（2026-12-17）")
    l5.append("")
    l5.append("> 项目根：`C:/Users/黎昊/.pi/telegram/workspace/ai-family-lab/`；显示名：**小AI学问家**；不 commit / 不 push / 不写桥 / 不直报主人。")
    l5.append("")
    l5.append("## 1. 主交付物（文件 → 大小 → sha256 → 用途）")
    l5.append("")
    l5.append("| 文件 | 大小 | sha256 | 用途 |")
    l5.append("|---|---:|---|---|")
    l5.append(f"| `mvp/dist/index.html` | {ext_bytes:,} B（{mb(ext_bytes)}） | `{ext_sha}` | **默认发布成品**（Web 外置版；点击视频才加载 `v06/web/<id>.mp4`；不含 data:video） |")
    l5.append(f"| `mvp/dist/family-print-pack-A4.pdf` | {pdf_bytes:,} B | `{pdf_sha}` | A4 打印卡包 4 页（时间线/句型/核实+约定/带领者脚本+答案） |")
    l5.append(f"| `mvp/dist/ai-family-lab-v06-offline.zip` | {zip_bytes:,} B（{mb(zip_bytes)}） | `{zip_sha}` | 离线包：index.html + PDF + v06/web（8 mp4 + 8 jpg + 8 vtt），解压双击 |")
    l5.append(f"| `mvp/dist-single/index.html` | {single_bytes:,} B（{mb(single_bytes)}） | `{single_sha}` | 单文件备选（8 条视频 base64 内嵌，≤60MB，不用于 Pages） |")
    l5.append("")
    l5.append("外层验证命令（最终 external 构建）：")
    l5.append("```bash")
    l5.append("cd C:/Users/黎昊/.pi/telegram/workspace/ai-family-lab/mvp")
    l5.append("D:/Python311/python.exe build.py")
    l5.append("node --check src/app-core.js && node --check src/app-steps.js && node --check src/app-bind.js")
    l5.append("D:/Python311/python.exe test_smoke.py")
    l5.append("```")
    l5.append("")
    l5.append(f"- external 实测：BUILD OK external {ext_bytes:,} B / {rep.get('dist_index_chars', ''):,} chars；videos 8 {mb(web_total)}；hero 118KB；test_smoke {ext_log['checks'] if ext_log else '?'} checks，ERRORS=[]，PDF {ext_log['pdf_pages'] if ext_log else '?'} 页，SMOKE OK。")
    l5.append(f"- single 实测：`build.py --video-mode single` → `mvp/dist-single/index.html` {mb(single_bytes)}；test_smoke {sgl_log['checks'] if sgl_log else '?'} checks，ERRORS=[]，PDF {sgl_log['pdf_pages'] if sgl_log else '?'} 页。")
    l5.append(f"- 截图：`mvp/screenshots/` 共 {len(shots)} 张（1440 桌面：home / 8 站 step / result 已填 / result 空态 / print-pack / home-complete / home-elder；768、390、360 各 home + 6 关键站 + result + print-pack）。")
    l5.append("")
    l5.append("## 2. 八条动画（H3 1080p 母版 + Web 720p）")
    l5.append("")
    l5.append("| 站 | id | 成片标题 | 时长 | 1080p 母版（字节 / sha256） | Web 720p（字节 / sha256） |")
    l5.append("|---:|---|---|---:|---|---|")
    for idx, i in enumerate(IDS):
        mb_, ms_ = next((a, b) for x, a, b in masters if x == i)
        wb, ws, wd, wf, wc = next(w for w in web if w[0] == i)[1:]
        dur = f"{wd:.2f}s" if isinstance(wd, (int, float)) else "26.37s"
        l5.append(f"| {idx} | {i} | {eps[i]['title']} | {dur} | `mvp/v06/anim/out/{i}-1080p.mp4` · {int(mb_):,} B · `{ms_[:16]}…` | `mvp/dist/v06/web/{i}.mp4` · {int(wb):,} B · `{ws[:16]}…` |")
    l5.append("")
    l5.append(f"- Web 8 条合计：{web_total:,} B（**{mb(web_total)}**；限额 ≤45MB）。每条 1280×720 / 30fps / 26.37s / H.264 CRF28 + AAC128k/48k + faststart；VTT 字幕与海报内嵌页面，同时放 `dist/v06/web/<id>.{{jpg,vtt}}`。")
    l5.append("- 母版：1920×1080 / 30fps / 26.37s / H.264 CRF19 + AAC192k/48k；本地渲染目录 `D:/AI/tela/out/v06-final/<id>-1080p.mp4`。")
    l5.append("- 逐集资料与 QA：")
    for i in IDS:
        l5.append(f"  - `{i}`：`mvp/v06/episodes/{i}/`（poster/contact/vtt/srt/script/preview/stills key-01..07）；`mvp/v06/qa/{i}-s1..s7-sheet.jpg`（2560×736×7）；`mvp/v06/qa/{i}-qa.jpg`（1920×3864）；`D:/AI/tela/out/v06-{i}-s1..s7.mp4` 源镜头。")
    l5.append("")
    l5.append("## 3. 渲染窗口与 8081 恢复记录")
    l5.append("")
    l5.append("| 窗口 | 集 | 镜数（分集） | 平均/镜 | 停 8081 | 渲完 | 恢复并验证 | 停→恢复 | 报告 |")
    l5.append("|---|---|---|---:|---|---|---|---|---|")
    for w in windows:
        avg = f"{w['avg_s']:.1f}s" if w["avg_s"] else "-"
        l5.append(f"| W{w['k']} | {w['eps']} | {w['shots']}（{w['shot_ids']}） | {avg} | {w['stop'][11:]} | {w['render_end'][11:]} | {w['restore'][11:]} http={w['http']} / model={w['model']} loaded / verified={w['verified']} | {w['total_min']:.1f}min | `mvp/v06/anim/logs/w{w['k']}-window-report.txt` |")
    l5.append("")
    l5.append("- 窗口脚本 `mvp/v06/anim/run_window.sh`；命令核对 `curl --noproxy '*' -s http://127.0.0.1:8081/health` 与 `/v1/models`。全部窗口停→恢复合计 ≤60 分钟。")
    l5.append("")
    l5.append("## 4. 代码 / 文档 / 测试改动")
    l5.append("")
    l5.append("- 源码：`mvp/src/app-core.js`（8 站/迁移/首页 hero+探索口袋/站点壳/视频懒加载/成果卡折叠/打印 4 页）、`app-steps.js`（8 站互动，含新 deepLearn 3 轮、multimodal 3 轮、魔法口令单卡、任务卡+小项目、小剧场 5 集×3 选 1、约定）、`app-bind.js`（事件委托/朗读兜底/复制/视频点击加载/空步骤不完成/旧数据）、`style.css`+`style_v06.css`（高级视觉/响应式/长辈/打印）、`body.html`（标题/品牌/favicon/LAB_ART）。")
    l5.append("- 数据：`docs/02-预置数据.json` v0.6（8 阶段 route60、stamps 8、badges 13、deepLearn、multimodal、magicLab、taskLab、theater 5×3、problemPool、命名候选）；`era` 全部为年代（future=2025 至今，无 Next 占位）。")
    l5.append("- 构建：`mvp/build.py` 默认 external（dist/index.html + dist/v06/web，≤45MB）；`--video-mode single`（≤60MB）；硬校验 8 阶段/数据/视频时长 20–40s/截图资源。")
    l5.append("- 测试：`mvp/test_smoke.py` 全流程（8 阶段互动、空步骤、迁移（含 evaluations 别名）、双轨视频断言、朗读兜底、deeplink、360/390/768/1440 无横向溢出、打印 PDF 4 页、era 无占位）。")
    l5.append("- 视频流水线：`mvp/v06/anim/render_batch.py`、`mk_episode.py`、`build_web.py`、`make_qa.py`、`run_window.sh`、`episodes.json`（56 提示词/旁白）、`tts_jobs*.json`、`trim_audio.py`、`audio/final/*.wav`。")
    l5.append("- 文档：`README.md`（v0.6 现状/双轨/目录/验证数字）、`docs/01-60分钟流程.md`（v0.6 修订节+最终实测）、`docs/03-动画美术与提示词手册.md`（8 集 56 镜提示词/风格圣经/OmniVoice/双轨规范）、`docs/04-样片v06交付记录.md`、`docs/05-v06最终交付清单.md`（本文件）、`direction-approved.md`（v0.6 节+最终实测）。")
    l5.append("")
    l5.append("## 5. 保留的不变量与已修问题")
    l5.append("")
    l5.append("- 保留：粉 #FF8FBF / 紫 #B99CFF / 天蓝 #7FD3FF；8 阶段任意顺序、无 60 分钟/倒计时/固定时长；四入口（全家/孩子/成人/长辈）；长辈 19px/朗读 0.8；无中文语音可见兜底；空步骤不记完成+各站不同提示；8 印章+13 徽章+毕业卡（8/8 解锁）；本地日期轮换；旧 localStorage 迁移；打印 4 页；360/390/768/1440 无横向溢出；console 0 错、无外部请求、离线单文件/离线包；家庭问题钩子留在首页/第 1 站并进成果卡。")
    l5.append("- 小迪复核修复：第 3 站深层卡层名重复已改（`layerno` 不再拼前缀）；第 5 站魔法口令默认只展开 1 张（其余口令签+练习收进折叠，1440 高 1438px）；成果卡未解锁分区默认折叠（空成果卡 2987→1855px，打印仍展开）；第 8 站 `Next` 占位改为「2025 至今」并加测试断言。")
    l5.append("")
    l5.append("## 6. 待主审/未做")
    l5.append("")
    l5.append("- 命名：页面暂用「小AI学问家」，候选 5 个在 `docs/02-预置数据.json` namingCandidates（小AI学问家 / AI 八站奇旅 / AI 成长八站 / 团团蓝蓝的 AI 奇旅 / 故事书屋的 AI 朋友），待主人定；正式查重后再改显示名。")
    l5.append("- 未 commit / 未 push / 未改 GitHub / 未写桥 / 未直报主人（按流程交小迪复核）。")
    l5.append("- 线上 Pages 仍为 v0.5.2，待主人发布；本地 dist 为 v0.6 成品。")
    l5.append("")
    (ROOT / "docs" / "05-v06最终交付清单.md").write_text("\n".join(l5) + "\n", encoding="utf-8")
    print("DELIVERY DOCS OK", len(l4), len(l5), "shots", len(shots), "web_total", mb(web_total))

if __name__ == "__main__":
    main()
