# -*- coding: utf-8 -*-
"""第 10 步「偶奇互斥」同轮三页互证核查器（纯标准库）。

同一轮内依次取：
  1. POST /api/drill/run {E07}   —— 接口演练回执（演练步页所用）
  2. GET  /api/drills            —— 演练步列表
  3. POST /api/check/run         —— 收口灯门槛 + 对读栏条目（同一扫描快照）
  4. GET  /api/gaps              —— 卡点台
  5. GET  /api/export/summary    —— 导出摘要

核对：互斥已收口且三通道同世代、门槛全绿与导出同真假、偶加偶按实得单列、
P05 序关系阶已收口基例不被串改、耗时 ≤8s、进程异常/偷渡为 0、双通道同轮一致。

退出码：0 全部通过；1 有核查失败；2 连不上服务。
"""
from __future__ import annotations

import argparse
import json
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

BASE_DEFAULT = "http://127.0.0.1:13010"
MUTEX_TITLE = "偶奇互斥卡点"
EVEN_ADD_TITLE = "偶加偶卡点"
P05_BASE_SEALED = {"序自反", "序后继", "零为下界"}
TIME_LIMIT_MS = 8000.0


def call(base: str, path: str, method: str = "GET", body: dict | None = None, timeout: int = 60) -> dict[str, Any]:
    data = None
    headers = {"Content-Type": "application/json"}
    if body is not None:
        data = json.dumps(body, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(base + path, data=data, headers=headers, method=method)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


class Report:
    def __init__(self) -> None:
        self.checks: list[dict[str, Any]] = []

    def add(self, name: str, ok: bool, detail: str = "") -> bool:
        self.checks.append({"核查": name, "通过": bool(ok), "明细": detail})
        flag = "PASS" if ok else "FAIL"
        print(f"[{flag}] {name}" + (f" — {detail}" if detail else ""), flush=True)
        return bool(ok)

    @property
    def all_ok(self) -> bool:
        return all(c["通过"] for c in self.checks)


def row_by_title(rows: list[dict[str, Any]], title: str) -> dict[str, Any] | None:
    return next((r for r in rows if r.get("标题") == title), None)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default=__import__("os").environ.get("BASE", BASE_DEFAULT))
    ap.add_argument("--out", default="", help="把完整核查 JSON 写到该路径")
    ap.add_argument("--evenadd-status", default="未收口", help="偶加偶本轮实得状态（按题面只收互斥，偶加偶保留卡点）")
    args = ap.parse_args()

    rep = Report()
    payload: dict[str, Any] = {"base": args.base, "时间": time.strftime("%Y-%m-%d %H:%M:%S")}

    try:
        health = call(args.base, "/api/health")
        rep.add("服务健康", health.get("状态") == "正常", json.dumps(health, ensure_ascii=False))
    except Exception as ex:  # noqa: BLE001
        print(f"[FATAL] 连不上 {args.base}: {ex}", flush=True)
        return 2

    # 1) 演练步：E07 单条互斥演练回执
    try:
        e07 = call(args.base, "/api/drill/run", "POST", {"编号": "E07"})
        payload["e07回执"] = e07
        r = e07.get("结果") or {}
        rep.add(
            "E07演练回执编号",
            r.get("编号") == "E07",
            f"{r.get('编号')} {r.get('标题')} 核对通过={r.get('核对通过')} 说明={r.get('说明')}",
        )
        rep.add("E07互斥演练核对通过", bool(r.get("核对通过")), json.dumps(r.get("核对"), ensure_ascii=False))
        rep.add("E07回执进程异常为0", int(r.get("进程异常") or 0) == 0, f"进程异常={r.get('进程异常')}")
    except urllib.error.HTTPError as ex:
        e07 = {"error": f"HTTP {ex.code}: {ex.read().decode('utf-8', 'ignore')[:300]}"}
        payload["e07回执"] = e07
        rep.add("E07演练回执", False, json.dumps(e07, ensure_ascii=False))
        r = {}
    except Exception as ex:  # noqa: BLE001
        e07 = {"error": str(ex)}
        payload["e07回执"] = e07
        rep.add("E07演练回执", False, str(ex))
        r = {}

    # 2) 演练步列表
    try:
        drills = call(args.base, "/api/drills")
        payload["演练列表"] = drills
        ids = [d.get("编号") for d in drills.get("演练") or []]
        e07meta = next((d for d in drills.get("演练") or [] if d.get("编号") == "E07"), None)
        rep.add("演练步列表含E07", "E07" in ids and e07meta is not None, f"演练编号={ids}；E07标题={e07meta and e07meta.get('标题')}")
    except Exception as ex:  # noqa: BLE001
        rep.add("演练步列表含E07", False, str(ex))

    # 3) 收口灯 + 对读栏同源扫描
    try:
        check = call(args.base, "/api/check/run", "POST", {})
        payload["check"] = check
        scan = check.get("扫描") or {}
        gates = check.get("门槛") or {}
        chans = check.get("对读通道") or {}
        payload["扫描摘要"] = {k: scan.get(k) for k in ("耗时毫秒", "统计", "异常条目", "邻包违规", "助手")}
    except Exception as ex:  # noqa: BLE001
        rep.add("check/run", False, str(ex))
        check, scan, gates, chans = {}, {}, {}, {}

    if check:
        rep.add("对读三通道同世代", len(set(chans.values())) == 1 and len(chans) == 3, json.dumps(chans, ensure_ascii=False))
        bad_gates = {k: g for k, g in gates.items() if not g.get("通过")}
        rep.add("收口灯全部门闩通过", not bad_gates, "未过=" + json.dumps(bad_gates, ensure_ascii=False))
        gf = gates.get("进程异常") or {}
        rep.add("进程异常门实际为0", int(gf.get("实际", -1)) == 0, json.dumps(gf, ensure_ascii=False))
        sm = gates.get("偷渡句") or {}
        rep.add("偷渡句统计归零", int(sm.get("实际", -1)) == 0 and int((scan.get("统计") or {}).get("偷渡句") or 0) == 0,
                json.dumps(sm, ensure_ascii=False))
        tm = gates.get("收口耗时") or {}
        ms = float(tm.get("实际毫秒", scan.get("耗时毫秒") or 1e9))
        rep.add(f"单次扫描耗时≤{int(TIME_LIMIT_MS)}ms", ms <= TIME_LIMIT_MS, f"实际 {ms} ms")
        ag = gates.get("异常缺口") or {}
        rep.add("异常缺口门为0", bool(ag.get("通过")) and int(ag.get("实际", -1)) == 0, json.dumps(ag, ensure_ascii=False))
        rep.add("扫描异常条目为空", not (scan.get("异常条目") or []), json.dumps(scan.get("异常条目"), ensure_ascii=False))
        rep.add("邻包违规为空", not (scan.get("邻包违规") or []), json.dumps(scan.get("邻包违规"), ensure_ascii=False))

        rows = scan.get("条目") or []
        mutex_row = row_by_title(rows, MUTEX_TITLE)
        payload["mutex_row"] = mutex_row
        rep.add(
            "对读栏：互斥标题实得已收口",
            bool(mutex_row) and mutex_row.get("状态") == "已收口",
            json.dumps(mutex_row, ensure_ascii=False),
        )
        rep.add(
            "对读栏：互斥期望已切为是",
            bool(mutex_row) and str(mutex_row.get("期望收口", "")).startswith("是"),
            json.dumps(mutex_row, ensure_ascii=False),
        )
        ea_row = row_by_title(rows, EVEN_ADD_TITLE)
        payload["evenadd_row"] = ea_row
        rep.add(
            f"对读栏：偶加偶单列且实得={args.evenadd_status}",
            bool(ea_row) and ea_row.get("状态") == args.evenadd_status,
            json.dumps(ea_row, ensure_ascii=False),
        )
        p05 = [r for r in rows if r.get("包编号") == "P05"]
        p05_sealed = {r.get("标题") for r in p05 if r.get("状态") == "已收口"}
        p05_base_ok = P05_BASE_SEALED.issubset(p05_sealed)
        rep.add(
            "邻包P05序关系阶基例已收口集合未被串改",
            p05_base_ok,
            f"P05已收口={sorted(p05_sealed)}；期望基例={sorted(P05_BASE_SEALED)}",
        )
        zero = row_by_title(rows, "零为偶")
        one = row_by_title(rows, "一为奇")
        rep.add("基例零为偶保持已收口", bool(zero) and zero.get("状态") == "已收口", json.dumps(zero, ensure_ascii=False))
        rep.add("基例一为奇保持已收口", bool(one) and one.get("状态") == "已收口", json.dumps(one, ensure_ascii=False))

        # 双通道同轮一致：E07 回执的核对结论必须与同轮对读行一致
        receipt_checks = (r.get("核对") or {}) if isinstance(r, dict) else {}
        dual_ok = bool(r.get("核对通过")) and mutex_row and mutex_row.get("状态") == "已收口"
        if "已收口" in receipt_checks:
            dual_ok = dual_ok and receipt_checks.get("已收口") is True
        rep.add(
            "双通道同轮一致（E07回执 ↔ 演练步 ↔ 对读栏互斥行）",
            dual_ok,
            f"回执核对={json.dumps(receipt_checks, ensure_ascii=False)}；对读状态={mutex_row and mutex_row.get('状态')}",
        )

    # 4) 卡点台
    try:
        gaps = call(args.base, "/api/gaps")
        gap_rows = gaps.get("缺口") or []
        payload["卡点台"] = gap_rows
        gap_titles = {g.get("标题") for g in gap_rows}
        rep.add("卡点台：互斥已下卡（不再挂）", MUTEX_TITLE not in gap_titles, f"卡点台标题={sorted(t for t in gap_titles if t)}")
        rep.add("卡点台：偶加偶仍按实得单列悬挂", EVEN_ADD_TITLE in gap_titles, f"含偶加偶={EVEN_ADD_TITLE in gap_titles}")
    except Exception as ex:  # noqa: BLE001
        rep.add("卡点台", False, str(ex))

    # 5) 导出摘要
    try:
        exp = call(args.base, "/api/export/summary")
        payload["export"] = {k: exp.get(k) for k in ("标题", "整包通过", "门槛全绿", "快照指纹", "正文")}
        text = exp.get("正文") or ""
        lines = [ln.get("内容", "") for ln in exp.get("行") or []]
        payload["export_lines"] = lines
        rep.add("导出：整包通过与门槛全绿同真", bool(exp.get("整包通过")) is True and bool(exp.get("门槛全绿")) is True,
                f"整包通过={exp.get('整包通过')} 门槛全绿={exp.get('门槛全绿')}")
        rep.add("导出正文勾到互斥标题", MUTEX_TITLE in text, "")
        stamp = next((ln for ln in lines if str(ln).startswith("时间")), "")
        rep.add("导出时间戳存在", bool(stamp), stamp)
        # 条目对读行格式：- 〔P06〕标题 · 状态 · 期望…（排除快照指纹长行）
        entry_lines = [ln for ln in lines if str(ln).startswith("- 〔")]
        mutex_line = next((ln for ln in entry_lines if MUTEX_TITLE in ln), "")
        rep.add("导出互斥行显示已收口", bool(mutex_line) and "已收口" in mutex_line and "未收口" not in mutex_line, mutex_line)
        ea_line = next((ln for ln in entry_lines if EVEN_ADD_TITLE in ln), "")
        ea_row = payload.get("evenadd_row") or {}
        rep.add(
            "导出偶加偶独立成行且状态与扫描一致（未被摘要偷改）",
            bool(ea_line) and bool(ea_row.get("状态")) and ea_row.get("状态") in ea_line,
            f"导出行={ea_line}；扫描实得={ea_row.get('状态')}",
        )
        rep.add("导出条目行数与扫描条目一致", len(entry_lines) == len((payload.get("check") or {}).get("扫描", {}).get("条目") or []),
                f"导出条目行={len(entry_lines)} 扫描条目={len((payload.get('check') or {}).get('扫描', {}).get('条目') or [])}")
    except Exception as ex:  # noqa: BLE001
        rep.add("导出摘要", False, str(ex))

    # /api/status 班况
    try:
        st = call(args.base, "/api/status")
        payload["status"] = st
        rep.add("班况：进程异常计数为0", int(st.get("进程异常") or 0) == 0, json.dumps(st, ensure_ascii=False))
        rep.add("班况：偷渡句为0", int(st.get("偷渡句") or 0) == 0, json.dumps(st, ensure_ascii=False))
    except Exception as ex:  # noqa: BLE001
        rep.add("班况", False, str(ex))

    verdict = {
        "时间": payload["时间"],
        "base": args.base,
        "全部通过": rep.all_ok,
        "通过数": sum(1 for c in rep.checks if c["通过"]),
        "核查数": len(rep.checks),
        "核查": rep.checks,
        "载荷": payload,
    }
    if args.out:
        Path(args.out).write_text(json.dumps(verdict, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"\n[OUT] 核查 JSON 已写 {args.out}", flush=True)
    print(f"\nSUMMARY {verdict['通过数']}/{verdict['核查数']} 通过 → {'GREEN' if rep.all_ok else 'RED'}", flush=True)
    return 0 if rep.all_ok else 1


if __name__ == "__main__":
    sys.exit(main())
