"""Generate the exact per-frame input sequence for a perfect wavedash."""
from __future__ import annotations
from typing import List
from .controller_state import ControllerState
from .frames import wavedash_stick, DEFAULT_ANGLE_DEG


def wavedash_sequence(
    direction: str,
    jumpsquat: int,
    angle_deg: float = DEFAULT_ANGLE_DEG,
    magnitude: float = 1.0,
    jump_button: str = "X",
    airdodge_button: str = "L",
    hold_airdodge_frames: int = 2,
) -> List[ControllerState]:
    """Frame-by-frame inputs for a perfect wavedash.

    Frame 0:                press jump (neutral stick).
    Frames 1 .. jumpsquat-1: grounded jumpsquat, neutral / no buttons.
    Frame jumpsquat:        first airborne frame -> air-dodge at the wavedash
                            angle. Holding it `hold_airdodge_frames` frames
                            guarantees the air-dodge registers.

    Air-dodging on the first airborne frame is what makes the wavedash *perfect*
    (no aerial drift, maximum slide for the given angle).
    """
    if jumpsquat < 1:
        raise ValueError("jumpsquat must be >= 1")
    if hold_airdodge_frames < 1:
        raise ValueError("hold_airdodge_frames must be >= 1")

    seq: List[ControllerState] = []
    # frame 0: tap jump
    seq.append(ControllerState(buttons={jump_button}))
    # frames 1..jumpsquat-1: grounded, neutral
    for _ in range(1, jumpsquat):
        seq.append(ControllerState.neutral())
    # frame jumpsquat (+ hold): air-dodge into the ground
    mx, my = wavedash_stick(direction, angle_deg, magnitude)
    for _ in range(hold_airdodge_frames):
        seq.append(ControllerState(main_x=mx, main_y=my, l_analog=1.0,
                                   buttons={airdodge_button}))
    return seq
