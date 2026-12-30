# -*- coding: utf-8 -*-
"""校验 14 天 AI 成长营数据（docs/02-预置数据.json 里的 camp，或直接校验 docs/camp-v07.json）"""
import json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DEFAULT_DATA = ROOT.parent / "docs" / "02-预置数据.json"
CAMP_SRC = ROOT.parent / "docs" / "camp-v07.json"

def validate(camp):
    errs = []
    def need(cond, msg):
        if not cond:
            errs.append(msg)
    need(camp.get("version") == "0.8", "camp.version must be 0.8")
    days = camp.get("days") or []
    need(len(days) == 14, f"need 14 days, got {len(days)}")
    need([d.get("day") for d in days] == list(range(1, 15)), "day numbers must be 1..14 in order")
    judge_opts = camp.get("judgeOptions") or ["该用", "不该用", "先核实"]
    ids = set()
    def check_q(q, where, opts_required=None, is_judge=False):
        qid = q.get("id")
        need(bool(qid), f"{where}: missing id")
        need(qid not in ids, f"{where}: duplicate id {qid}")
        ids.add(qid)
        prompt_key = "scene" if is_judge else "q"
        need(bool(q.get(prompt_key)), f"{where}: missing {prompt_key}")
        opts = q.get("options") or []
        need(len(opts) >= 2 and all(isinstance(o, str) and o.strip() for o in opts), f"{where}: bad options")
        if opts_required:
            need(opts == opts_required, f"{where}: judge options must be {opts_required}")
        ans = q.get("answer")
        need(isinstance(ans, int) and 0 <= ans < len(opts), f"{where}: bad answer index {ans!r}")
        need(bool(q.get("why")), f"{where}: missing why")
        need(bool(q.get("hint")), f"{where}: missing hint")

    for d in days:
        n = d.get("day")
        w = f"day{n}"
        need(bool(d.get("title")), f"{w}: missing title")
        need(d.get("minutes") == 30, f"{w}: minutes must be 30")
        story = d.get("story") or {}
        need(isinstance(story.get("lines"), list) and len(story["lines"]) >= 2, f"{w}: story.lines >= 2")
        need(all(isinstance(x, str) and x.strip() for x in story.get("lines", [])), f"{w}: blank story line")
        lab = d.get("lab") or {}
        extra = lab.get("extraQuestions") or []
        if n == 14:
            need(len(d.get("challenge") or []) == 10, f"{w}: challenge must have 10 questions")
            for i, q in enumerate(d.get("challenge") or []):
                check_q(q, f"{w} challenge[{i}]")
            se = d.get("selfEval") or []
            need(len(se) == 4, f"{w}: selfEval must have 4 items")
            for i, q in enumerate(se):
                need(bool(q.get("q")) and len(q.get("options") or []) >= 2, f"{w} selfEval[{i}] incomplete")
        else:
            need(len(extra) >= 2, f"{w}: need >=2 extraQuestions, got {len(extra)}")
            for i, q in enumerate(extra):
                check_q(q, f"{w} extraQuestions[{i}]")
        need("ref" in lab, f"{w}: lab.ref key required (may be null)")
        use = d.get("useTask") or {}
        need(bool(use.get("title")) and bool(use.get("script")) and bool(use.get("fallback")) and bool(use.get("doneLabel")), f"{w}: useTask incomplete")
        need(isinstance(use.get("steps"), list) and len(use["steps"]) >= 2, f"{w}: useTask.steps >= 2")
        judge = d.get("judge") or []
        need(len(judge) >= 2, f"{w}: need >=2 judge cards, got {len(judge)}")
        for i, q in enumerate(judge):
            check_q(q, f"{w} judge[{i}]", judge_opts, is_judge=True)
        need(bool(d.get("parentCard")), f"{w}: missing parentCard")
    return errs

def main():
    arg = sys.argv[1] if len(sys.argv) > 1 else None
    if arg and arg.endswith("camp-v07.json"):
        camp = json.loads(Path(arg).read_text(encoding="utf-8"))
    else:
        data = json.loads(Path(arg or DEFAULT_DATA).read_text(encoding="utf-8"))
        camp = data.get("camp")
        if camp is None:
            print("FAIL: no camp key in data"); sys.exit(1)
    errs = validate(camp)
    if errs:
        print("CAMP VALIDATE FAIL", len(errs))
        for e in errs:
            print(" -", e)
        sys.exit(1)
    qn = sum(len(d["lab"].get("extraQuestions") or []) + len(d.get("judge") or []) + len(d.get("challenge") or []) for d in camp["days"])
    print(f"CAMP VALIDATE OK: days={len(camp['days'])} questions={qn} tests={sum(1 for d in camp['days'] if d.get('challenge'))}")

if __name__ == "__main__":
    main()
