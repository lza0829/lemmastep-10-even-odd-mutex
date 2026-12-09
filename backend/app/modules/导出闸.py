# -*- coding: utf-8 -*-
"""导出摘要是否与门槛同快照。

接线后：摘要通过性必须与 gates 全绿同真假（异常缺口/对读撕裂红时摘要不得谎绿）；
备注行从同轮扫描条目按标题取实得状态，显式勾出互斥收口、把偶加偶单列，
不硬编码结论、不改写状态。
"""
from __future__ import annotations

from typing import Any

# 第 10 步 P06 奇偶对的两个标题锚（标题即对外稳定键；状态一律取自扫描快照）。
_奇偶对 = (
    ("偶奇互斥卡点", "互斥必须收口：既偶又奇推出矛盾"),
    ("偶加偶卡点", "偶加偶按实得单列，摘要不得偷改"),
)


def 摘要是否通过(scan: dict[str, Any], gates: dict[str, Any]) -> bool:
    # 与门槛全绿同真假：任一门未过，摘要即不得报通过。
    return bool(gates) and all(bool((g or {}).get("通过")) for g in gates.values())


def 备注行(scan: dict[str, Any]) -> list[str]:
    rows = scan.get("条目") or []
    notes: list[str] = []
    for title, _role in _奇偶对:
        row = next((r for r in rows if r.get("标题") == title), None)
        if row is None:
            # 快照里找不到该行属于严重缺口，显式写出而不是静默吞掉。
            notes.append(f"· 〔P06〕{title}：同轮快照缺失（不得吞行）")
            continue
        status = row.get("状态")
        tick = "✓勾" if status == "已收口" else "○留"
        notes.append(
            f"【{tick}】〔{row.get('包编号')}〕{title} · 实得{status} · "
            f"期望{row.get('期望收口')} —— 同轮扫描快照单列"
        )
    return notes
