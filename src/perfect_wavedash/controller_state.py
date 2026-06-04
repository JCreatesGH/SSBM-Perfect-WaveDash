"""A single frame of controller output, in libmelee's coordinate convention.

Analog sticks use 0.0..1.0 with 0.5 = center (x: 0=left,1=right ; y: 0=down,1=up).
Triggers use 0.0..1.0. Buttons are a set of names: A B X Y Z L R START.
The D-pad is tracked as booleans (used only as the macro trigger; the D-pad does
nothing in standard Melee gameplay).
"""
from __future__ import annotations
from dataclasses import dataclass, field, replace
from typing import Set

BUTTONS = {"A", "B", "X", "Y", "Z", "L", "R", "START"}


@dataclass
class ControllerState:
    main_x: float = 0.5
    main_y: float = 0.5
    c_x: float = 0.5
    c_y: float = 0.5
    l_analog: float = 0.0
    r_analog: float = 0.0
    buttons: Set[str] = field(default_factory=set)
    dpad_up: bool = False
    dpad_down: bool = False
    dpad_left: bool = False
    dpad_right: bool = False

    @classmethod
    def neutral(cls) -> "ControllerState":
        return cls()

    def pressed(self, button: str) -> bool:
        return button in self.buttons

    def with_buttons(self, *names: str) -> "ControllerState":
        return replace(self, buttons=set(names))

    def copy(self) -> "ControllerState":
        return replace(self, buttons=set(self.buttons))
