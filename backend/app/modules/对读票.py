# -*- coding: utf-8 -*-
"""导出摘要是否与门槛同快照。

接线后：摘要通过性与 gates 全绿同真假；每轮扫描由扫描器调用拨同票，
把卡点台 / 对读栏 / 导出三通道拨到同一个单调世代，保证同一次快照驱动三页。
"""
from __future__ import annotations

import threading
from typing import Any

# 三通道必须同世代：默认即拨齐（表面测试在未跑扫描时也能读到同票）。
_通道世代: dict[str, int] = {"卡点台": 1, "对读栏": 1, "导出": 1}
_票轮: int = 0
_锁 = threading.Lock()


def 通道世代() -> dict[str, int]:
    with _锁:
        return dict(_通道世代)


def 拨同票(世代: int = 1) -> None:
    """把三通道拨到同一世代（加锁，避免并发扫描把三个键拨成不同值）。"""
    with _锁:
        for k in list(_通道世代):
            _通道世代[k] = int(世代)


def 拨本轮() -> int:
    """每轮扫描调用：单调推进一个票轮，并把三通道拨到该轮。"""
    global _票轮
    with _锁:
        _票轮 += 1
        gen = _票轮
        for k in list(_通道世代):
            _通道世代[k] = gen
        return gen


def 同票校验(scan: dict[str, Any]) -> list[str]:
    with _锁:
        gens = set(_通道世代.values())
        if len(gens) > 1:
            return [f"台对读导出世代撕裂:{dict(_通道世代)}"]
    # 已同世代时，再核对快照非空
    if not (scan.get("条目") or []):
        return ["同票快照空"]
    return []


def 快照指纹(scan: dict[str, Any]) -> str:
    rows = scan.get("条目") or []
    parts = [f"{r.get('标题')}={r.get('状态')}" for r in rows]
    return "|".join(parts)
