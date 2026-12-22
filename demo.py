"""Alpha Desk inputs → KoreaStock simulation → separate read-only audit."""
import argparse
from contextlib import closing
from pathlib import Path
import sqlite3
import tempfile
from app.utils.ticks import round_down_to_tick
from ks_manager import audit


def simulate(path, budget, target, slots, qty, elapsed, mismatch=False):
    if min(budget, target, qty) <= 0 or elapsed < 0 or slots not in (2, 5):
        raise ValueError("양의 금액과 수량, 0 이상 경과일, 집중 또는 분산을 선택하세요.")
    if max(budget, target, qty, elapsed) > 10**10:
        raise ValueError("데모 입력 범위를 초과했습니다.")
    prices = [19900, 20100, 20000, 20500, 20700, 20400, 20600]
    price = round_down_to_tick(prices[-1])
    reasons = []
    if qty * price > budget // slots:
        reasons.append("종목별 예산 초과")
    if elapsed < 20:
        reasons.append("손절 후 재진입 대기")
    approved = not reasons
    amount = qty * price if approved else 0
    with closing(sqlite3.connect(path)) as db:
        db.executescript("""
            CREATE TABLE plan(budget INTEGER, slots INTEGER, claimed INTEGER);
            CREATE TABLE quotes(seq INTEGER PRIMARY KEY, price INTEGER);
            CREATE TABLE decisions(qty INTEGER,price INTEGER,elapsed INTEGER,approved INTEGER);
        """)
        db.execute("INSERT INTO plan VALUES(?,?,?)", (budget, slots, amount + int(mismatch)))
        db.executemany("INSERT INTO quotes VALUES(?,?)", enumerate(prices))
        db.execute("INSERT INTO decisions VALUES(?,?,?,?)", (qty, price, elapsed, approved))
        db.commit()
    return {"gap": target - budget, "limit": budget // slots, "reasons": reasons,
            "approved": approved, "amount": amount}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="가상 단일 종목, 단일 주문 실험")
    for key, default in dict(budget=300000, target=360000, slots=5, qty=3, elapsed=20).items():
        parser.add_argument("--" + key, type=int, default=default)
    parser.add_argument("--mismatch", action="store_true", help="보고 금액에 1원 차이 주입")
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp, "demo.db")
        print("판단", simulate(path, **vars(parser.parse_args())))
        print("감사", audit(path))
