import math
from perfect_wavedash import wavedash_stick, jumpsquat_for
from perfect_wavedash.frames import PERFECT_ANGLE_DEG


def test_jumpsquat_lookup():
    assert jumpsquat_for("Fox") == 3
    assert jumpsquat_for("captain falcon") == 4
    assert jumpsquat_for("FALCO") == 5
    try:
        jumpsquat_for("nobody")
        assert False
    except KeyError:
        pass


def test_wavedash_stick_right_is_down_and_right():
    x, y = wavedash_stick("right", 30.0)
    assert x > 0.5         # rightward
    assert y < 0.5         # downward (air-dodge into ground)


def test_wavedash_stick_left_mirrors_x():
    xr, yr = wavedash_stick("right", 30.0)
    xl, yl = wavedash_stick("left", 30.0)
    assert math.isclose(xl, 1.0 - xr, abs_tol=1e-9)
    assert math.isclose(yl, yr, abs_tol=1e-9)


def test_perfect_angle_coordinate():
    # 17.1 degrees below horizontal, magnitude 1 -> approx (0.978, 0.353)
    x, y = wavedash_stick("right", PERFECT_ANGLE_DEG)
    assert math.isclose(x, 0.5 + 0.5 * math.cos(math.radians(17.1)), abs_tol=1e-6)
    assert math.isclose(y, 0.5 - 0.5 * math.sin(math.radians(17.1)), abs_tol=1e-6)


def test_magnitude_is_clamped():
    x, y = wavedash_stick("right", 0.0, magnitude=5.0)   # clamped to 1.0
    assert math.isclose(x, 1.0, abs_tol=1e-9)
