from app.utils.ticks import round_down_to_tick, round_up_to_tick, tick_size


def test_tick_bands():
    assert tick_size(1_999) == 1
    assert tick_size(2_000) == 5
    assert tick_size(4_995) == 5
    assert tick_size(5_000) == 10
    assert tick_size(19_990) == 10
    assert tick_size(20_000) == 50
    assert tick_size(49_950) == 50
    assert tick_size(50_000) == 100
    assert tick_size(199_900) == 100
    assert tick_size(200_000) == 500
    assert tick_size(499_500) == 500
    assert tick_size(500_000) == 1_000


def test_round_down():
    assert round_down_to_tick(54_321) == 54_300
    assert round_down_to_tick(71_850) == 71_800
    assert round_down_to_tick(54_300) == 54_300
    assert round_down_to_tick(203_700) == 203_500


def test_round_up():
    assert round_up_to_tick(54_321) == 54_400
    assert round_up_to_tick(54_300) == 54_300
