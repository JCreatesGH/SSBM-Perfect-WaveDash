from perfect_wavedash import WavedashEngine, EngineConfig, ControllerState


def cfg(js=3):
    return EngineConfig(jumpsquat=js, hold_airdodge_frames=2)


def dpad(right=False, left=False, main_x=0.5):
    return ControllerState(main_x=main_x, dpad_right=right, dpad_left=left)


def run_macro(eng, trigger):
    """Trigger then step with neutral D-pad until the macro finishes; return all
    emitted output frames (including the trigger frame)."""
    out = [eng.step(trigger)]
    while eng.active:
        out.append(eng.step(dpad()))
    return out


def test_idle_is_passthrough():
    eng = WavedashEngine(cfg())
    phys = dpad(main_x=0.8)            # player moving right with the joystick
    out = eng.step(phys)
    assert out is phys                 # untouched


def test_dpad_right_triggers_full_sequence():
    eng = WavedashEngine(cfg(js=3))
    frames = run_macro(eng, dpad(right=True))
    assert len(frames) == 5            # jumpsquat(3) + hold(2)
    assert frames[0].pressed("X")      # frame 0 = jump
    assert frames[3].pressed("L")      # air-dodge on first airborne frame
    assert frames[3].main_x > 0.5      # rightward
    assert not eng.active
    # afterwards passthrough resumes
    p = dpad(main_x=0.2)
    assert eng.step(p) is p


def test_dpad_left_triggers_left_wavedash():
    eng = WavedashEngine(cfg(js=4))
    frames = run_macro(eng, dpad(left=True))
    assert frames[0].pressed("X")
    assert frames[4].pressed("L")      # air-dodge at index == jumpsquat
    assert frames[4].main_x < 0.5      # leftward


def test_held_dpad_does_not_retrigger():
    eng = WavedashEngine(cfg(js=3))
    eng.step(dpad(right=True))                 # trigger
    for _ in range(6):                         # keep holding right
        eng.step(dpad(right=True))
    assert not eng.active
    out = eng.step(dpad(right=True))           # still held -> no rising edge
    assert not eng.active and not out.pressed("X")


def test_no_trigger_while_active():
    eng = WavedashEngine(cfg(js=5))
    eng.step(dpad(right=True))
    eng.step(dpad(left=True))                  # ignored mid-macro
    assert eng.active
