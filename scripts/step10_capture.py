# -*- coding: utf-8 -*-
"""按阶段（red/green）抓取同轮全套接口回执并落盘为证据。纯标准库。

产物：<dir>/<phase>/<phase>-<时间戳>-<名称>.json，导出另存 .txt 正文。
"""
from __future__ import annotations

import argparse
import json
import os
import time
import urllib.request
from pathlib import Path
from typing import Any

BASE_DEFAULT = "http://127.0.0.1:13010"


def call(base: str, path: str, method: str = "GET", body: dict | None = None, timeout: int = 120) -> dict[str, Any]:
    data = None
    headers = {"Content-Type": "application/json"}
    if body is not None:
        data = json.dumps(body, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(base + path, data=data, headers=headers, method=method)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        raw = resp.read().decode("utf-8")
        return json.loads(raw)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--phase", required=True, choices=["red", "green"])
    ap.add_argument("--base", default=os.environ.get("BASE", BASE_DEFAULT))
    ap.add_argument("--dir", default="/workspace/evidence")
    ap.add_argument("--with-run-all", action="store_true", help="同时抓 /api/drill/run-all")
    args = ap.parse_args()

    ts = time.strftime("%Y%m%d-%H%M%S")
    outdir = Path(args.dir) / args.phase
    outdir.mkdir(parents=True, exist_ok=True)
    saved: list[str] = []

    def save(name: str, obj: Any) -> Path:
        p = outdir / f"{args.phase}-{ts}-{name}.json"
        p.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf-8")
        saved.append(str(p))
        return p

    endpoints = [
        ("health", "GET", "/api/health", None),
        ("status", "GET", "/api/status", None),
        ("drills", "GET", "/api/drills", None),
        ("gaps", "GET", "/api/gaps", None),
        ("catalog", "GET", "/api/catalog", None),
        ("check", "POST", "/api/check/run", {}),
        ("drill-E07", "POST", "/api/drill/run", {"编号": "E07"}),
        ("export", "GET", "/api/export/summary", None),
    ]
    if args.with_run_all:
        endpoints.insert(6, ("drill-all", "POST", "/api/drill/run-all", {}))

    for name, method, path, body in endpoints:
        try:
            obj = call(args.base, path, method, body)
            p = save(name, obj)
            if name == "export" and isinstance(obj, dict) and obj.get("正文"):
                txt = outdir / f"{args.phase}-{ts}-export-summary.txt"
                txt.write_text(obj["正文"], encoding="utf-8")
                saved.append(str(txt))
            print(f"saved {name} -> {p}")
        except Exception as ex:  # noqa: BLE001
            save(name + "-ERROR", {"error": str(ex)})
            print(f"ERROR {name}: {ex}", flush=True)

    manifest = outdir / f"{args.phase}-{ts}-MANIFEST.json"
    manifest.write_text(
        json.dumps({"phase": args.phase, "ts": ts, "base": args.base, "files": saved}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(f"MANIFEST {manifest}")
    print(f"TS={ts}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
