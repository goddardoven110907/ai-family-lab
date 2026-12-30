# -*- coding: utf-8 -*-
"""重建 v0.8 离线 zip 并打印 sha256 与校验结果；LAN 同步带硬闸。

LAN 硬闸（2026-12-30 加，持有人 B3 决定＋小迪派单）：
- 默认发布流程不碰 LAN，只打印 zip/dist/single 校验。
- 只有同时给出 --sync-lan 和 --lan-authorized "<授权依据>"（非空，写清
  谁批准/日期/原话）才执行同步；缺任一、只给了其中一个、或授权串为空白
  → 不碰 LAN，退出码 2，打印原因。
- 真正同步且目标已存在时：先新建带时间戳备份 index.html.bak_YYYYMMDD-HHMMSS
  （重名加 -1/-2 序号），备份字节校验一致后才覆盖。
- 覆盖目标为原子写：在 dst 同目录写唯一临时文件，字节校验通过才 os.replace；
  任何失败（OSError/校验不一致/替换失败）→ 删临时文件、目标不变、
  退出码 3（不抛 traceback）。历史备份（含 .bak_20261219_before_v07）不删不改；
  无旧目标时输出注明无旧文件可备份。
- LAN 目标目录用 --lan-dir 参数化（默认 D:/SH-Phonics/dist/ai-family-lab）。

退出码：0=成功；2=闸门拒绝（要求同步但授权不全/空白）；3=备份或同步失败。
"""
import argparse
import hashlib
import os
import shutil
import sys
import tempfile
import zipfile
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
dist = ROOT / "dist"
out = dist / "ai-family-lab-v08-offline.zip"
DEFAULT_LAN_DIR = "D:/SH-Phonics/dist/ai-family-lab"


def build_zip() -> None:
    files = [dist / "index.html", dist / "family-print-pack-A4.pdf"] + sorted((dist / "v06" / "web").glob("*"))
    files = [f for f in files if f.is_file()]
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for f in files:
            z.write(f, f.relative_to(dist).as_posix())
    z = zipfile.ZipFile(out)
    print("ZIP OK", out.name, out.stat().st_size, "files", len(z.namelist()),
          "sha256", hashlib.sha256(out.read_bytes()).hexdigest())
    print("zip index == dist/index.html:", z.read("index.html") == (dist / "index.html").read_bytes())


def unique_backup_path(dst: Path) -> Path:
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    base = dst.parent / (dst.name + ".bak_" + stamp)
    cand, seq = base, 0
    while cand.exists():
        seq += 1
        cand = dst.parent / (dst.name + ".bak_" + stamp + "-" + str(seq))
    return cand


def _temp_verify_ok(tmp: Path, src_bytes: bytes) -> bool:
    """临时文件字节校验（独立函数，便于测试注入坏字节）。"""
    return tmp.read_bytes() == src_bytes


def _atomic_write_to(src: Path, dst: Path) -> int:
    """把 src 原子覆盖到 dst：同目录唯一临时文件→字节校验→os.replace。
    任何失败（OSError/校验不一致/替换失败）→ 删临时文件、dst 不变、返回 3。"""
    src_bytes = src.read_bytes()
    tmp = None
    try:
        fd, tmpname = tempfile.mkstemp(prefix=dst.name + ".tmp_", dir=str(dst.parent))
        tmp = Path(tmpname)
        with os.fdopen(fd, "wb") as f:
            f.write(src_bytes)
            f.flush()
            os.fsync(f.fileno())
        if not _temp_verify_ok(tmp, src_bytes):
            print("LAN FAIL temp byte mismatch, dst unchanged:", tmp)
            return 3
        os.replace(tmp, dst)
        tmp = None
    except OSError as e:
        print("LAN FAIL atomic write:", e, "| dst unchanged")
        return 3
    finally:
        if tmp is not None:
            try:
                if tmp.exists():
                    tmp.unlink()
            except OSError as e:
                print("LAN WARN temp cleanup failed:", tmp, e)
    return 0


def sync_lan(lan_dir: Path, auth: str) -> int:
    src = dist / "index.html"
    dst = lan_dir / "index.html"
    lan_dir.mkdir(parents=True, exist_ok=True)
    print("LAN AUTH", auth)
    if dst.exists():
        bak = unique_backup_path(dst)
        try:
            shutil.copy2(dst, bak)
            if bak.read_bytes() != dst.read_bytes():
                print("LAN FAIL backup byte mismatch:", bak)
                return 3
        except OSError as e:
            print("LAN FAIL backup:", e)
            return 3
        print("LAN BACKUP", bak)
    else:
        print("LAN BACKUP none (无旧文件可备份)")
    rc = _atomic_write_to(src, dst)
    if rc:
        return rc
    ok = dst.read_bytes() == src.read_bytes()
    print("LAN SYNC", dst.stat().st_size, "sha256",
          hashlib.sha256(dst.read_bytes()).hexdigest(), "match", ok)
    return 0 if ok else 3


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(
        description="重建 v0.8 离线 zip；LAN 同步需 --sync-lan ＋ --lan-authorized 双闸")
    ap.add_argument("--sync-lan", action="store_true",
                    help="请求同步 LAN（须与非空 --lan-authorized 同时给出）")
    ap.add_argument("--lan-authorized", metavar="授权依据",
                    help="授权依据（非空：谁批准/日期/原话）")
    ap.add_argument("--lan-dir", default=DEFAULT_LAN_DIR,
                    help="LAN 目标目录（默认 %(default)s）")
    args = ap.parse_args(argv)

    lan_dir = Path(args.lan_dir)
    auth = (args.lan_authorized or "").strip()
    if args.sync_lan and args.lan_authorized is None:
        print("LAN GATE REJECT: 给了 --sync-lan 但缺 --lan-authorized → 不碰 LAN", lan_dir)
        return 2
    if args.lan_authorized is not None and not args.sync_lan:
        print("LAN GATE REJECT: 给了 --lan-authorized 但缺 --sync-lan → 不碰 LAN", lan_dir)
        return 2
    if args.sync_lan and not auth:
        print("LAN GATE REJECT: --lan-authorized 为空白 → 不碰 LAN", lan_dir)
        return 2

    build_zip()
    if args.sync_lan:
        rc = sync_lan(lan_dir, auth)
        if rc:
            return rc
    else:
        print("LAN SKIP 默认发布不碰 LAN（同步请加 --sync-lan --lan-authorized \"<授权依据>\"）→", lan_dir)
    single = ROOT / "dist-single" / "index.html"
    print("SINGLE", single.stat().st_size, "sha256", hashlib.sha256(single.read_bytes()).hexdigest())
    src = dist / "index.html"
    print("DIST", src.stat().st_size, "sha256", hashlib.sha256(src.read_bytes()).hexdigest())
    return 0


if __name__ == "__main__":
    sys.exit(main())