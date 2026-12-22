import pytest
from demo import simulate
from ks_manager import audit


@pytest.mark.parametrize("slots,qty,days,approved", [
    (5, 3, 20, False), (2, 3, 20, True), (2, 3, 19, False), (5, 2, 20, True)])
def test_flow(tmp_path, slots, qty, days, approved):
    path = tmp_path / "experiment.db"
    result = simulate(path, 300000, 360000, slots, qty, days)
    assert result["approved"] == approved
    original = path.read_bytes()
    report = audit(path)
    assert not report["issues"] and report["spent"] == result["amount"]
    assert original == path.read_bytes()


def test_reconciliation(tmp_path):
    path = tmp_path / "experiment.db"
    simulate(path, 300000, 360000, 5, 2, 20, mismatch=True)
    assert audit(path)["issues"] == ["보고 금액과 승인 합계 불일치"]


def test_bad_quantity(tmp_path):
    with pytest.raises(ValueError):
        simulate(tmp_path / "x", 300000, 360000, 5, -1, 20)
