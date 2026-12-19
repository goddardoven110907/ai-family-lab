# -*- coding: utf-8 -*-
"""把 docs/camp-v07.json 合并进 docs/02-预置数据.json（camp 键 + meta.version 0.7）。可重复执行。"""
import json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT.parent / "docs" / "02-预置数据.json"
SRC = ROOT.parent / "docs" / "camp-v07.json"

def main():
    data = json.loads(DATA.read_text(encoding="utf-8"))
    camp = json.loads(SRC.read_text(encoding="utf-8"))
    data["camp"] = camp
    data["meta"]["version"] = "0.7"
    DATA.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("MERGED camp into", DATA, "days=", len(camp["days"]))

if __name__ == "__main__":
    main()
