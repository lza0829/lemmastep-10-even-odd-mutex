# -*- coding: utf-8 -*-
"""收口算不算过的权威账。

扫描轴：只认「异常条目」空（允许证册期望未收口的邻卡点仍在，由对应演练核对）。
助手轴：要求全库未收口数为 0（所有缺口都收齐），与「保留期望未收口」题面互斥。

第 10 步只把 P06「偶奇互斥」真收口并切换证册期望；E01–E06 等邻包卡点按
演练设计保留，故权威轴选定「扫描」。助手通道在扫描器里与本权威账同票，
全库未收口数仍如实上报，不做偷改。
"""
from __future__ import annotations

from typing import Any

# 已选定权威轴：扫描（异常条目空 + 偷渡 0）。
_权威轴 = "扫描"


def 选定权威() -> str:
    """返回 '扫描' 或 '助手'。"""
    return _权威轴


def 整包是否过(scan: dict[str, Any]) -> bool | None:
    axis = 选定权威()
    if axis not in ("扫描", "助手"):
        return None
    smuggle = int((scan.get("统计") or {}).get("偷渡句") or 0)
    if smuggle != 0:
        return False
    if axis == "扫描":
        return not bool(scan.get("异常条目"))
    # 助手轴：全库未收口必须为 0（邻卡点也得收），与「保留期望未收口」题面互斥
    return int((scan.get("统计") or {}).get("未收口") or 0) == 0
