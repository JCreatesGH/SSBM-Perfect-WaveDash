"""The merge engine: pass the physical controller through untouched, except a
rising edge on D-pad right/left fires a frame-perfect wavedash that fully
overrides output until the macro completes.
"""
from __future__ import annotations
from dataclasses import dataclass
from typing import List, Optional
from .controller_state import ControllerState
from .wavedash import wavedash_sequence
from .frames import DEFAULT_ANGLE_DEG


@dataclass
class EngineConfig:
    jumpsquat: int
    angle_deg: float = DEFAULT_ANGLE_DEG
    magnitude: float = 1.0
    jump_button: str = "X"
    airdodge_button: str = "L"
    hold_airdodge_frames: int = 2


class WavedashEngine:
    """Feed one physical frame in via `step`, get one output frame out.

    While idle, output == input. On a D-pad right/left *press* (rising edge),
    the engine plays the wavedash sequence over the next frames, overriding the
    player's input. A held D-pad will not re-trigger — it must be released and
    pressed again.
    """

    def __init__(self, config: EngineConfig) -> None:
        self.config = config
        self._queue: List[ControllerState] = []
        self._prev_right = False
        self._prev_left = False

    @property
    def active(self) -> bool:
        return bool(self._queue)

    def _build(self, direction: str) -> List[ControllerState]:
        c = self.config
        return wavedash_sequence(
            direction, c.jumpsquat, c.angle_deg, c.magnitude,
            c.jump_button, c.airdodge_button, c.hold_airdodge_frames)

    def step(self, physical: ControllerState) -> ControllerState:
        right_edge = physical.dpad_right and not self._prev_right
        left_edge = physical.dpad_left and not self._prev_left
        self._prev_right = physical.dpad_right
        self._prev_left = physical.dpad_left

        # Only accept a new trigger when no macro is running.
        if not self.active:
            if right_edge:
                self._queue = self._build("right")
            elif left_edge:
                self._queue = self._build("left")

        if self.active:
            return self._queue.pop(0)
        return physical
