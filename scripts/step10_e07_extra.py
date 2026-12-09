#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""第 10 步验收：三轮整包扫描之外，再跑两次单条 E07 偶奇互斥演练。

每次都保存原始接口回执，并硬核对：
  - 结果.核对通过 === true
  - 结果.核对.已收口 === true（E07 已按证册期望切换为核对「已收口」）
  - 回执门槛五项全绿（含进程异常=0、偷渡句=0、异常缺口=0、耗时<=8000、演练未过=0）
  - 同轮 /api/gaps 中不再出现「偶奇互斥卡点」，而「偶加偶卡点」仍单列未收口
两次时间戳可分；任一不满足以退出码 1 结束。
"""
from __future__ import annotations

import json
import sys
import time
import urllib.request
from datetime import datetime
from pathlib import Path

BASE = "http://127.0.0.1:13010"
OUT_DIR = Path("/workspace/evidence/green/e07-extra")
LIMIT_MS = 8000.0


def call(path: str, method: str = "GET", body: dict | None = None) -> dict:
    data = None
    headers = {"Content-Type": "application/json"}
    if body is not None:
        data = json.dumps(body, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(BASE + path, data=data, headers=headers, method=method)
    with urllib.request.urlopen(req, timeout=120) as resp:
        return json.loads(resp.read().decode("utf-8"))


def ts_compact() -> str:
    t = time.time()
    return datetime.fromtimestamp(t).strftime("%Y%m%d-%H%M%S") + f"-{int(t * 1000) % 1000:03d}"


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    log_lines: list[str] = []
    verdicts = []
    for i in (1, 2):
        stamp = ts_compact()
        receipt = call("/api/drill/run", "POST", {"编号": "E07"})
        time.sleep(0.2)  # 让两次演练的服务端时间戳与产物时间戳明确可分
        gaps = call("/api/gaps")
        gap_titles = [g.get("标题") for g in (gaps.get("缺口") or [])]

        result = receipt.get("结果") or {}
        gates = receipt.get("门槛") or {}
        gate_all_green = bool(gates) and all(bool(g.get("通过")) for g in gates.values())
        ms = float(result.get("耗时毫秒") or 0)
        mutex_in_gaps = "偶奇互斥卡点" in gap_titles
        evenadd_in_gaps = "偶加偶卡点" in gap_titles

        checks = {
            "编号": result.get("编号"),
            "标题": result.get("标题"),
            "回执时间戳": stamp,
            "核对通过": result.get("核对通过"),
            "核对明细": result.get("核对"),
            "说明": result.get("说明"),
            "演练耗时毫秒": ms,
            "门槛全绿": gate_all_green,
            "耗时上限内": ms <= LIMIT_MS,
            "互斥不在缺口台": not mutex_in_gaps,
            "偶加偶仍单列缺口": evenadd_in_gaps,
            "当前缺口标题": gap_titles,
        }
        ok = (
            result.get("核对通过") is True
            and (result.get("核对") or {}).get("已收口") is True
            and gate_all_green
            and ms <= LIMIT_MS
            and not mutex_in_gaps
            and evenadd_in_gaps
        )
        checks["两次之一判定"] = "PASS" if ok else "FAIL"
        verdicts.append(checks)

        prefix = OUT_DIR / f"e07-extra-{i}-{stamp}"
        (Path(str(prefix) + "-receipt.json")).write_text(
            json.dumps(receipt, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        (Path(str(prefix) + "-gaps.json")).write_text(
            json.dumps(gaps, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        line = json.dumps(checks, ensure_ascii=False)
        log_lines.append(line)
        print(line, flush=True)

    summary = {
        "契约": "三轮扫描之外两次单条 E07 互斥演练，均须核对通过",
        "轮次": verdicts,
        "全部通过": all(v["两次之一判定"] == "PASS" for v in verdicts),
        "生成时间": datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")[:-3],
    }
    (OUT_DIR / "e07-extra-two-SUMMARY.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    log_path = Path("/workspace/evidence/logs/green-e07-extra-two.log")
    log_path.parent.mkdir(parents=True, exist_ok=True)
    log_path.write_text("\n".join(log_lines) + "\n", encoding="utf-8")
    print("SUMMARY", json.dumps({"全部通过": summary["全部通过"], "次数": len(verdicts)}, ensure_ascii=False))
    return 0 if summary["全部通过"] else 1


if __name__ == "__main__":
    sys.exit(main())
