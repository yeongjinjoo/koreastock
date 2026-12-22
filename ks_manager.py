"""Independent, read-only reconciliation of the demo ledger. No trading imports."""
from contextlib import closing
import sqlite3


def audit(path):
    with closing(sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)) as db:
        db.execute("PRAGMA query_only=ON")
        budget, slots, claimed = db.execute("SELECT * FROM plan").fetchone()
        orders = db.execute("SELECT qty, price, elapsed, approved FROM decisions").fetchall()
        first = db.execute("SELECT price FROM quotes ORDER BY seq LIMIT 1").fetchone()[0]
        last = db.execute("SELECT price FROM quotes ORDER BY seq DESC LIMIT 1").fetchone()[0]
        spent = 0
        issues = []
        for n, (qty, price, days, passed) in enumerate(orders, 1):
            if passed:
                spent += qty * price
                if qty <= 0 or price <= 0 or spent * slots > budget or days < 20:
                    issues.append(f"{n}번 승인 내역과 규칙 불일치")
        if spent != claimed:
            issues.append("보고 금액과 승인 합계 불일치")
        return {"spent": spent, "issues": issues, "movement_pct": round(100 * (last-first) / first, 2)}
