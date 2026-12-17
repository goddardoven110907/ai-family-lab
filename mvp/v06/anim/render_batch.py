
# -*- coding: utf-8 -*-
"""Batch H3 renderer for v0.6 stage clips with window cutoff and resume."""
import argparse, json, os, subprocess, sys, time, datetime

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
TELA = "D:/AI/tela/bin/tela.exe"
PROMPTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "prompts")
ALL = ["rules", "learn", "deep", "genai", "multimodal", "agent", "future"]


def now():
    return datetime.datetime.now().strftime("%H:%M:%S")


def probe_duration(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", path], capture_output=True, text=True)
    try:
        return float(r.stdout.strip())
    except Exception:
        return 0.0


def render_shot(eid, n, out_dir, log_dir, force=False):
    out = os.path.join(out_dir, "v06-%s-s%d.mp4" % (eid, n))
    prompt = os.path.join(PROMPTS, eid, "s%d.txt" % n)
    if not os.path.exists(prompt):
        raise SystemExit("missing prompt: " + prompt)
    if os.path.exists(out) and os.path.getsize(out) > 200000 and probe_duration(out) > 3.0 and not force:
        return {"id": eid, "shot": n, "status": "skipped-existing", "out": out, "bytes": os.path.getsize(out), "duration": probe_duration(out), "rc": 0}
    log = os.path.join(log_dir, "v06-%s-s%d.log" % (eid, n))
    cmd = [TELA, "render", "--preset", "D:/AI/tela/tela_fl2va_int4.txt",
           "--lora", "minimax_h3_fl2v_turbo_8step_v1.0_comfyui_bf16.safetensors:1.0:branch",
           "--prompt", "@" + prompt, "--width", "1280", "--height", "736", "--frames", "81",
           "--steps", "8", "--sampler", "euler", "--cfg", "1.0", "--seed", "1214", "--audio", "none",
           "--quant", "dit=w4a8", "--quant", "vae-video-dec=int8",
           "--text-encoder", "qwen3vl_32b_minimax_h3_int4.safetensors",
           "--vram-budget", "12gb", "--preview", "off", "-o", out]
    env = dict(os.environ); env["TELA_MODELS"] = "D:/AI/tela/models"
    t0 = time.time()
    with open(log, "w", encoding="utf-8", errors="replace") as lf:
        lf.write("[cmd] " + " ".join(cmd) + "\n")
        lf.flush()
        p = subprocess.run(cmd, cwd="D:/AI/tela", env=env, stdout=lf, stderr=subprocess.STDOUT)
    dt = time.time() - t0
    ok = p.returncode == 0 and os.path.exists(out) and os.path.getsize(out) > 200000 and probe_duration(out) > 3.0
    rec = {"id": eid, "shot": n, "status": "ok" if ok else "failed", "rc": p.returncode,
           "out": out, "bytes": os.path.getsize(out) if os.path.exists(out) else 0,
           "duration": probe_duration(out) if os.path.exists(out) else 0.0,
           "elapsed_s": round(dt, 1), "started": t0, "finished": time.time(), "log": log}
    print("[%s] %s s%d %s rc=%s %.1fs %.1fs %.2fMB" % (now(), eid, n, rec["status"], p.returncode, dt, rec["duration"], rec["bytes"] / 1e6), flush=True)
    return rec


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--eps", required=True, help="comma-separated episode ids")
    ap.add_argument("--out-dir", default="D:/AI/tela/out")
    ap.add_argument("--log-dir", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "logs"))
    ap.add_argument("--cutoff-min", type=float, default=50.0, help="do not start a new shot after this many minutes")
    ap.add_argument("--max-shots", type=int, default=0)
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--report", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "logs", "render-report.json"))
    args = ap.parse_args()
    eps = [e.strip() for e in args.eps.split(",") if e.strip()]
    for e in eps:
        if e not in ALL:
            raise SystemExit("unknown episode: " + e)
    os.makedirs(args.out_dir, exist_ok=True)
    os.makedirs(args.log_dir, exist_ok=True)
    report = {"started": time.time(), "started_at": now(), "eps": eps, "cutoff_min": args.cutoff_min, "shots": []}
    t0 = time.time()
    count = 0
    stop_reason = ""
    for eid in eps:
        for n in range(1, 8):
            elapsed_min = (time.time() - t0) / 60.0
            if elapsed_min >= args.cutoff_min:
                stop_reason = "cutoff %.1f min reached (limit %.1f)" % (elapsed_min, args.cutoff_min)
                break
            if args.max_shots and count >= args.max_shots:
                stop_reason = "max-shots reached"
                break
            rec = render_shot(eid, n, args.out_dir, args.log_dir, args.force)
            report["shots"].append(rec)
            count += 1
            if rec["status"] == "failed":
                rec["stopped_at"] = now()
                break
        if stop_reason or (report["shots"] and report["shots"][-1]["status"] == "failed"):
            break
    report["finished"] = time.time()
    report["finished_at"] = now()
    report["elapsed_s"] = round(time.time() - t0, 1)
    report["stop_reason"] = stop_reason or "all done"
    with open(args.report, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=1)
    print("REPORT", args.report, report["stop_reason"], "shots=%d" % len(report["shots"]), flush=True)
    if any(s["status"] == "failed" for s in report["shots"]):
        sys.exit(2)


if __name__ == "__main__":
    main()
