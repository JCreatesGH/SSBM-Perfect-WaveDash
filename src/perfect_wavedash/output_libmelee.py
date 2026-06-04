"""Apply a ControllerState to a libmelee virtual controller (the Dolphin pipe).

libmelee holds buttons across frames unless released, so every frame we
release everything and re-apply the exact desired state. That makes each
ControllerState an absolute, self-contained frame — which is what the engine
produces.
"""
from __future__ import annotations
from .controller_state import ControllerState

# Map our button names to melee.Button enum names (resolved lazily so the pure
# core never imports libmelee).
_BUTTON_ENUM = {
    "A": "BUTTON_A", "B": "BUTTON_B", "X": "BUTTON_X", "Y": "BUTTON_Y",
    "Z": "BUTTON_Z", "L": "BUTTON_L", "R": "BUTTON_R", "START": "BUTTON_START",
}


def apply_state(controller, state: ControllerState, melee_module) -> None:
    """Write `state` to a libmelee Controller for the current frame, then flush."""
    Button = melee_module.Button
    controller.release_all()
    controller.tilt_analog(Button.BUTTON_MAIN, state.main_x, state.main_y)
    controller.tilt_analog(Button.BUTTON_C, state.c_x, state.c_y)
    if state.l_analog > 0:
        controller.press_shoulder(Button.BUTTON_L, state.l_analog)
    if state.r_analog > 0:
        controller.press_shoulder(Button.BUTTON_R, state.r_analog)
    for name in state.buttons:
        enum_name = _BUTTON_ENUM.get(name)
        if enum_name:
            controller.press_button(getattr(Button, enum_name))
    controller.flush()
