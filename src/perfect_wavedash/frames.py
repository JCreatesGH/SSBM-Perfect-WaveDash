"""Melee frame data + stick-angle math for wavedashes.

JUMPSQUAT is the number of grounded frames after pressing jump before the
character becomes airborne. A *perfect* wavedash air-dodges on the very first
airborne frame, i.e. exactly `jumpsquat` frames after the jump press.

Values below are the commonly cited competitive figures (verify any character
against https://meleeframedata.com — the `--jumpsquat N` override is always
authoritative). Confirmed by search: Fox 3, Captain Falcon 4, Marth 4, Falco 5.
"""
from __future__ import annotations
import math
from typing import Dict

JUMPSQUAT: Dict[str, int] = {
    "fox": 3, "falco": 5, "marth": 4, "sheik": 3, "captain_falcon": 4,
    "jigglypuff": 5, "peach": 5, "pikachu": 3, "samus": 3, "ice_climbers": 3,
    "luigi": 4, "mario": 4, "dr_mario": 4, "ganondorf": 6, "yoshi": 5,
}

# The theoretical "perfect" (maximum-distance) wavedash angle is ~17.1 degrees
# below horizontal. 30 degrees is a robust default that is comfortably inside a
# stock controller's octagonal gate; lower it toward 17 for more distance.
DEFAULT_ANGLE_DEG = 30.0
PERFECT_ANGLE_DEG = 17.1


def jumpsquat_for(character: str) -> int:
    key = character.strip().lower().replace(" ", "_")
    if key not in JUMPSQUAT:
        raise KeyError(
            f"unknown character '{character}'. Known: {sorted(JUMPSQUAT)}. "
            f"Use an explicit jumpsquat override instead.")
    return JUMPSQUAT[key]


def wavedash_stick(direction: str, angle_deg: float = DEFAULT_ANGLE_DEG,
                   magnitude: float = 1.0) -> tuple[float, float]:
    """Return (main_x, main_y) in libmelee 0..1 convention for an air-dodge
    angled `angle_deg` below horizontal, toward `direction` ('left'|'right')."""
    if direction not in ("left", "right"):
        raise ValueError("direction must be 'left' or 'right'")
    magnitude = max(0.0, min(1.0, magnitude))
    rad = math.radians(angle_deg)
    sign = 1.0 if direction == "right" else -1.0
    raw_x = math.cos(rad) * magnitude * sign
    raw_y = -math.sin(rad) * magnitude          # downward component
    return (0.5 + 0.5 * raw_x, 0.5 + 0.5 * raw_y)
