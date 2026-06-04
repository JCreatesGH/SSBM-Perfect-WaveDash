from perfect_wavedash import wavedash_sequence


def test_sequence_length_and_timing_for_fox():
    seq = wavedash_sequence("right", jumpsquat=3, hold_airdodge_frames=2)
    assert len(seq) == 5                       # 3 jumpsquat frames + 2 hold
    # frame 0: jump pressed, neutral stick
    assert seq[0].pressed("X")
    assert seq[0].main_x == 0.5 and seq[0].main_y == 0.5
    # frames 1,2: grounded jumpsquat, nothing pressed
    assert seq[1].buttons == set() and seq[2].buttons == set()
    # frame 3 (= jumpsquat, first airborne frame): air-dodge
    assert seq[3].pressed("L") and seq[3].l_analog == 1.0
    assert seq[3].main_x > 0.5 and seq[3].main_y < 0.5
    # frame 4: still holding the air-dodge
    assert seq[4].pressed("L")


def test_airdodge_lands_exactly_on_first_airborne_frame():
    for js in (3, 4, 5, 6):
        seq = wavedash_sequence("right", jumpsquat=js, hold_airdodge_frames=1)
        # the air-dodge (L) must be the frame at index == jumpsquat
        assert seq[js].pressed("L")
        assert all(not s.pressed("L") for s in seq[:js])


def test_left_direction():
    seq = wavedash_sequence("left", jumpsquat=4)
    assert seq[4].main_x < 0.5      # leftward air-dodge


def test_validation():
    import pytest
    with pytest.raises(ValueError):
        wavedash_sequence("right", jumpsquat=0)
    with pytest.raises(ValueError):
        wavedash_sequence("up", jumpsquat=3)
