import json

from perfect_wavedash.app import main
from perfect_wavedash import ControllerState


def test_to_dict_round_values_and_sorts_buttons():
    s = ControllerState(main_x=0.97777, main_y=0.3531, l_analog=1.0, buttons={"L", "A"})
    d = s.to_dict()
    assert d["main"] == [0.9778, 0.3531]
    assert d["l"] == 1.0
    assert d["buttons"] == ["A", "L"]


def test_simulate_human_output(capsys):
    rc = main(["--simulate", "--character", "fox", "--direction", "right"])
    out = capsys.readouterr().out
    assert rc == 0
    assert "AIR-DODGE" in out and "frame  3" in out      # fox jumpsquat 3


def test_simulate_json_output(capsys):
    rc = main(["--simulate", "--character", "fox", "--json"])
    data = json.loads(capsys.readouterr().out)
    assert rc == 0
    assert data["jumpsquat"] == 3 and data["airdodge_frame"] == 3
    assert len(data["frames"]) == 5                        # js 3 + hold 2
    assert data["frames"][3]["buttons"] == ["L"]           # air-dodge frame


def test_hold_flag_changes_sequence_length(capsys):
    data = json.loads(_run_json(["--simulate", "--character", "fox", "--json", "--hold", "4"]))
    assert len(data["frames"]) == 7                        # js 3 + hold 4
    capsys.readouterr()


def _run_json(argv):
    import io
    import contextlib
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        main(argv)
    return buf.getvalue()


def test_list_characters(capsys):
    rc = main(["--list-characters"])
    out = capsys.readouterr().out
    assert rc == 0
    assert "fox" in out and "jumpsquat 3" in out
    assert "ganondorf" in out and "jumpsquat 6" in out


def test_jumpsquat_override_in_simulate(capsys):
    data = json.loads(_run_json(["--simulate", "--character", "fox", "--jumpsquat", "6", "--json"]))
    assert data["jumpsquat"] == 6 and data["airdodge_frame"] == 6
    capsys.readouterr()
