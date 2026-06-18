"""Perfect WaveDash for Slippi — frame-perfect wavedash macros on the D-pad,
joystick passthrough for everything else.

The package separates a pure, fully-tested core (controller state, frame data,
wavedash sequence, merge engine) from the hardware/Slippi I/O layer.
"""
from .controller_state import ControllerState
from .frames import JUMPSQUAT, jumpsquat_for, wavedash_stick
from .wavedash import wavedash_sequence
from .engine import WavedashEngine, EngineConfig

__all__ = [
    "ControllerState", "JUMPSQUAT", "jumpsquat_for", "wavedash_stick",
    "wavedash_sequence", "WavedashEngine", "EngineConfig",
]
__version__ = "1.1.0"
