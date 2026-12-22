"""통화 최소단위 정수 변환.

시세는 시장 통화의 최소단위 정수로 다룬다(원=1, 센트=100). 금액에 float을
쓰지 않기 위한 규약이며, **이 모듈 밖에서는 100을 곱하거나 환율을 곱하지
않는다.** 곱하기가 흩어지는 순간 어디서 원화가 달러가 됐는지 추적할 수 없다.
"""
from __future__ import annotations

import math
from decimal import ROUND_FLOOR, ROUND_HALF_UP, Decimal


def _rate(usdkrw: float) -> Decimal:
    # NaN은 두 비교를 모두 통과한다 — ``not nan``도 ``nan <= 0``도 False다.
    # 그대로 두면 Decimal('NaN')이 되어 나중에 int() 변환에서 ValueError가 터지고,
    # 그 예외는 브로커 호출자들이 잡는 BrokerError 경계를 그냥 지나간다.
    if not usdkrw or not math.isfinite(usdkrw) or usdkrw <= 0:
        raise ValueError(f"환율이 유효하지 않습니다: {usdkrw!r}")
    return Decimal(str(usdkrw))


def to_minor(amount: str | int | float | Decimal, minor_units: int) -> int:
    """'227.35', 100 → 22735.

    통상 반올림(ROUND_HALF_UP)을 쓴다. 파이썬 기본인 은행가 반올림은 .5를
    짝수로 보내므로 호가가 한 틱 어긋날 수 있다.
    """
    scaled = Decimal(str(amount)) * minor_units
    return int(scaled.quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def from_minor(minor: int, minor_units: int) -> Decimal:
    """22735, 100 → Decimal('227.35')."""
    return Decimal(minor) / minor_units


def format_order_price(minor: int, minor_units: int) -> str:
    """주문 전문에 실을 가격 문자열. 100 → '227.35', 1 → '71800'."""
    if minor_units <= 1:
        return str(int(minor))
    digits = len(str(minor_units)) - 1
    return f"{from_minor(minor, minor_units):.{digits}f}"


def usd_cents_to_krw(cents: int, usdkrw: float) -> int:
    """센트 → 원. 계좌 금액은 전부 원화 정수라는 규약을 지키기 위한 변환."""
    return int((Decimal(cents) / 100) * _rate(usdkrw))


def krw_to_usd_cents(krw: int, usdkrw: float) -> int:
    """원 → 센트. **내림**한다 — 올리면 배정된 예산을 넘겨 주문하게 된다."""
    dollars = Decimal(krw) / _rate(usdkrw)
    return int((dollars * 100).quantize(Decimal("1"), rounding=ROUND_FLOOR))
