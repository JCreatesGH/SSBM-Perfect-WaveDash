"""Read a physical controller via SDL/pygame and convert it to a ControllerState.

Use this when your controller (or a GC adapter in PC/"Joystick" mode, e.g. a
Mayflash adapter) shows up to the OS as a standard gamepad. The official
Nintendo adapter needs libusb and Dolphin's native driver instead — see the
README for that path.

Run `python -m perfect_wavedash.app --calibrate` to discover your axis/button
indices and fill in a Mapping for your device.
"""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import Dict, Optional
from .controller_state import ControllerState


@dataclass
class Mapping:
    """Indices for your specific gamepad (defaults suit many XInput pads)."""
    main_x_axis: int = 0
    main_y_axis: int = 1
    c_x_axis: int = 2
    c_y_axis: int = 3
    l_axis: int = 4
    r_axis: int = 5
    invert_main_y: bool = True      # SDL up is usually -1; Melee up is +1
    invert_c_y: bool = True
    buttons: Dict[str, int] = field(default_factory=lambda: {
        "A": 0, "B": 1, "X": 2, "Y": 3, "L": 4, "R": 5, "Z": 6, "START": 7})
    use_hat_for_dpad: bool = True
    hat_index: int = 0


def _axis_to_unit(value: float, invert: bool = False) -> float:
    """SDL axis -1..1 -> libmelee 0..1 (0.5 center)."""
    if invert:
        value = -value
    return max(0.0, min(1.0, 0.5 + 0.5 * value))


def _trigger_to_unit(value: float) -> float:
    """SDL trigger axis (-1 rest .. 1 pressed) -> 0..1."""
    return max(0.0, min(1.0, (value + 1.0) / 2.0))


def read_state(joystick, mapping: Mapping) -> ControllerState:
    """Convert a live pygame Joystick into a ControllerState."""
    def axis(i: int) -> float:
        return joystick.get_axis(i) if i < joystick.get_numaxes() else 0.0

    buttons = {name for name, idx in mapping.buttons.items()
               if idx < joystick.get_numbuttons() and joystick.get_button(idx)}

    state = ControllerState(
        main_x=_axis_to_unit(axis(mapping.main_x_axis)),
        main_y=_axis_to_unit(axis(mapping.main_y_axis), mapping.invert_main_y),
        c_x=_axis_to_unit(axis(mapping.c_x_axis)),
        c_y=_axis_to_unit(axis(mapping.c_y_axis), mapping.invert_c_y),
        l_analog=_trigger_to_unit(axis(mapping.l_axis)),
        r_analog=_trigger_to_unit(axis(mapping.r_axis)),
        buttons=buttons,
    )
    if mapping.use_hat_for_dpad and joystick.get_numhats() > mapping.hat_index:
        hx, hy = joystick.get_hat(mapping.hat_index)
        state.dpad_right = hx > 0
        state.dpad_left = hx < 0
        state.dpad_up = hy > 0
        state.dpad_down = hy < 0
    return state
