"""KRX 호가가격단위 (2023-01-25 개편 기준, 코스피/코스닥 공통).

지정가 주문 가격은 반드시 호가단위에 맞아야 한다.
"""
from __future__ import annotations

# (미만 상한, 호가단위) — 상한 이상이면 다음 구간
_BANDS: list[tuple[int, int]] = [
    (2_000, 1),
    (5_000, 5),
    (20_000, 10),
    (50_000, 50),
    (200_000, 100),
    (500_000, 500),
]
_TOP_TICK = 1_000  # 50만원 이상


def tick_size(price: int) -> int:
    for upper, tick in _BANDS:
        if price < upper:
            return tick
    return _TOP_TICK


def round_down_to_tick(price: int) -> int:
    t = tick_size(price)
    return (int(price) // t) * t


def round_up_to_tick(price: int) -> int:
    t = tick_size(price)
    return -(-int(price) // t) * t
