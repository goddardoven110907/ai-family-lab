# -*- coding: utf-8 -*-
"""release_v07.py LAN 硬闸测试（2026-12-30 小迪派单第 4 条）。

原则：临时目录当 LAN 沙箱（--lan-dir），全程不传默认值；结束断言
真实 LAN 目录不变、受跟踪 zip 恢复为跑前字节（try/finally 写回，
不留脏的受跟踪产物——zip 条目内嵌源文件 mtime，重跑脚本会按当前
mtime 重建，内容相同但时间戳可能漂移）。
覆盖：
  1. 不传 flag → exit 0 且 LAN 目录完全不变（输出含 LAN SKIP）；
  2. 只传 --sync-lan / 只传 --lan-authorized / 授权串空白 → exit 非 0 且 LAN 不变；
  3. 授权同步、目标已存在 → 目标更新为源内容，生成新时间戳备份（内容=旧目标），旧备份保留；
  4. 连续两次授权同步 → 两个不同时间戳备份，各自内容正确；
  5. （加测）无旧目标授权同步 → 输出注明无旧文件可备份，目标被创建；
  6. 失败路径（B1，小迪复核 2026-12-30）：import release_v07 注入坏字节/
     os.replace 失败/建临时文件失败 → rc=3、目标字节仍是旧值、无临时文件残留、旧备份完好。
运行：D:/Python311/python.exe test_release_gate.py   （EXIT=0 全过）
"""
import hashlib
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path

PY = sys.executable
ROOT = Path(__file__).resolve().parent          # mvp/
SCRIPT = ROOT / "release_v07.py"
REAL_LAN = Path("D:/SH-Phonics/dist/ai-family-lab")
ZIP = ROOT / "dist" / "ai-family-lab-v07-offline.zip"
SRC_INDEX = (ROOT / "dist" / "index.html").read_bytes()
AUTH = "持有人 2026-12-30 08:35 批准：B3 保留锁版并加发布硬闸（小迪派单转述原话）"
OLD_BAK = "index.html.bak_20261219_before_v07"

FAILS = []


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def snapshot(d: Path):
    if not d.exists():
        return None
    return {str(f.relative_to(d)): (f.stat().st_size, sha(f.read_bytes()))
            for f in sorted(d.rglob("*")) if f.is_file()}


def check(name: str, cond: bool, detail: str = "") -> None:
    print(("PASS " if cond else "FAIL ") + name + ("" if cond else "  | " + detail))
    if not cond:
        FAILS.append(name)


def run(args, lan_dir: Path):
    return subprocess.run([PY, str(SCRIPT), "--lan-dir", str(lan_dir)] + args,
                          capture_output=True, text=True, encoding="utf-8", errors="replace")


def stamp_of(name: str) -> str:
    m = re.search(r"\.bak_(\d{8}-\d{6})", name)
    return m.group(1) if m else name


def cases(td: Path) -> None:
    lan = td / "lan"
    lan.mkdir()
    old_content = b"OLD-LAN-CONTENT-BEFORE-GATE"
    (lan / "index.html").write_bytes(old_content)
    (lan / OLD_BAK).write_bytes(b"OLD-HISTORY-BAK")
    before = snapshot(lan)

    # 1. 不传 flag：LAN 目录完全不变
    r = run([], lan)
    check("1a no-flags exit 0", r.returncode == 0, f"rc={r.returncode} err={r.stderr[-300:]}")
    check("1b no-flags LAN unchanged", snapshot(lan) == before, str(snapshot(lan)))
    check("1c no-flags prints LAN SKIP", "LAN SKIP" in r.stdout, r.stdout[-300:])

    # 2. 缺授权：非 0 且 LAN 不变
    r = run(["--sync-lan"], lan)
    check("2a sync-lan-only rc!=0", r.returncode != 0, f"rc={r.returncode}")
    check("2b sync-lan-only LAN unchanged", snapshot(lan) == before)
    check("2c sync-lan-only prints reason", "GATE REJECT" in r.stdout, r.stdout[-300:])

    r = run(["--lan-authorized", AUTH], lan)
    check("2d auth-only rc!=0", r.returncode != 0, f"rc={r.returncode}")
    check("2e auth-only LAN unchanged", snapshot(lan) == before)

    r = run(["--sync-lan", "--lan-authorized", "   "], lan)
    check("2f blank-auth rc!=0", r.returncode != 0, f"rc={r.returncode}")
    check("2g blank-auth LAN unchanged", snapshot(lan) == before)

    # 3. 授权同步、目标已存在
    r = run(["--sync-lan", "--lan-authorized", AUTH], lan)
    check("3a authorized sync exit 0", r.returncode == 0, f"rc={r.returncode} err={r.stderr[-300:]}")
    check("3b target updated to src", (lan / "index.html").read_bytes() == SRC_INDEX)
    baks = sorted(f.name for f in lan.iterdir() if ".bak_" in f.name and f.name != OLD_BAK)
    check("3c one new timestamped backup", len(baks) == 1, str(baks))
    check("3d old backup preserved", (lan / OLD_BAK).read_bytes() == b"OLD-HISTORY-BAK")
    if baks:
        check("3e new backup content = old target", (lan / baks[0]).read_bytes() == old_content)
    check("3f output contains auth string", AUTH in r.stdout, r.stdout[-300:])
    check("3g output contains backup path", bool(baks) and baks[0] in r.stdout, r.stdout[-300:])
    check("3h no temp leftover after success", not list(lan.glob("index.html.tmp_*")), str(list(lan.iterdir())))

    # 4. 连续两次授权同步：两个不同时间戳备份（sleep 保证跨秒）
    time.sleep(1.15)
    (lan / "index.html").write_bytes(b"INTERMEDIATE-CONTENT")
    r = run(["--sync-lan", "--lan-authorized", AUTH], lan)
    check("4a second sync exit 0", r.returncode == 0, f"rc={r.returncode}")
    baks2 = sorted(f.name for f in lan.iterdir() if ".bak_" in f.name and f.name != OLD_BAK)
    check("4b two new backups", len(baks2) == 2, str(baks2))
    if len(baks2) == 2:
        check("4c backup#1 = case-3 backup, content=old target", (lan / baks2[0]).read_bytes() == old_content)
        check("4d backup#2 content = intermediate", (lan / baks2[1]).read_bytes() == b"INTERMEDIATE-CONTENT")
        check("4e timestamps differ", stamp_of(baks2[0]) != stamp_of(baks2[1]), str(baks2))
    check("4f target still = src", (lan / "index.html").read_bytes() == SRC_INDEX)
    check("4g old backup still preserved", (lan / OLD_BAK).read_bytes() == b"OLD-HISTORY-BAK")

    # 5. 无旧目标
    lan2 = td / "lan-empty"
    r = run(["--sync-lan", "--lan-authorized", AUTH], lan2)
    check("5a empty-target sync exit 0", r.returncode == 0, f"rc={r.returncode} err={r.stderr[-300:]}")
    check("5b target created = src", (lan2 / "index.html").read_bytes() == SRC_INDEX)
    check("5c prints no-old-file note", "无旧文件可备份" in r.stdout, r.stdout[-300:])
    check("5d no backup made", not [f for f in lan2.iterdir() if ".bak_" in f.name])


def failure_cases() -> None:
    """B1 失败路径：import release_v07 注入故障，断言「失败不改目标、无临时残留」。"""
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    import release_v07 as rl
    old = b"OLD-LAN-TARGET-MUST-SURVIVE"
    with tempfile.TemporaryDirectory(prefix="release_gate_fail_") as td:
        lan = Path(td) / "lan"
        lan.mkdir()
        dst = lan / "index.html"
        dst.write_bytes(old)
        (lan / OLD_BAK).write_bytes(b"OLD-HISTORY-BAK")

        # F1 坏字节：临时文件字节校验不过 → rc 3、目标不变、无临时残留
        orig_v = rl._temp_verify_ok
        rl._temp_verify_ok = lambda t, s: False
        try:
            rc = rl.sync_lan(lan, AUTH)
        finally:
            rl._temp_verify_ok = orig_v
        check("F1a bad-bytes rc=3", rc == 3, f"rc={rc}")
        check("F1b bad-bytes target unchanged", dst.read_bytes() == old)
        check("F1c bad-bytes no temp leftover", not list(lan.glob("index.html.tmp_*")), str(list(lan.iterdir())))
        check("F1d bad-bytes old bak intact", (lan / OLD_BAK).read_bytes() == b"OLD-HISTORY-BAK")

        # F2 os.replace 失败 → rc 3、目标不变、无临时残留
        orig_r = rl.os.replace

        def raiser(a, b):
            raise OSError("injected replace failure")

        rl.os.replace = raiser
        try:
            rc = rl.sync_lan(lan, AUTH)
        finally:
            rl.os.replace = orig_r
        check("F2a replace-OSError rc=3", rc == 3, f"rc={rc}")
        check("F2b replace-OSError target unchanged", dst.read_bytes() == old)
        check("F2c replace-OSError no temp leftover", not list(lan.glob("index.html.tmp_*")))

        # F3 建临时文件失败 → rc 3、目标不变、无临时残留
        orig_m = rl.tempfile.mkstemp

        def raiser_m(*a, **k):
            raise OSError("injected mkstemp failure")

        rl.tempfile.mkstemp = raiser_m
        try:
            rc = rl.sync_lan(lan, AUTH)
        finally:
            rl.tempfile.mkstemp = orig_m
        check("F3a mkstemp-OSError rc=3", rc == 3, f"rc={rc}")
        check("F3b mkstemp-OSError target unchanged", dst.read_bytes() == old)
        check("F3c mkstemp-OSError no temp leftover", not list(lan.glob("index.html.tmp_*")))


def main() -> int:
    zip_bytes_before = ZIP.read_bytes()
    zip_before = sha(zip_bytes_before)
    real_before = snapshot(REAL_LAN)
    try:
        with tempfile.TemporaryDirectory(prefix="release_gate_") as td:
            cases(Path(td))
            failure_cases()
        check("6a real LAN untouched", snapshot(REAL_LAN) == real_before)
    finally:
        ZIP.write_bytes(zip_bytes_before)   # 恢复受跟踪 zip，不留脏产物
    check("6b tracked zip restored byte-identical", sha(ZIP.read_bytes()) == zip_before)
    print("RELEASE GATE TESTS", "OK" if not FAILS else f"FAILURES={len(FAILS)}")
    return 0 if not FAILS else 1


if __name__ == "__main__":
    sys.exit(main())