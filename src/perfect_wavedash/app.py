"""Main entry point. Wires: physical controller -> WavedashEngine -> Slippi
Dolphin (libmelee pipe). Also provides a hardware-free `--simulate` mode that
prints the exact frame-by-frame wavedash inputs so you can verify the timing.

  python -m perfect_wavedash.app --simulate --character fox --direction right
  python -m perfect_wavedash.app --calibrate
  python -m perfect_wavedash.app --character fox --dolphin "/path/Slippi" --iso melee.iso
"""
from __future__ import annotations
import argparse
import json
import sys
from .engine import WavedashEngine, EngineConfig
from .frames import JUMPSQUAT, jumpsquat_for, DEFAULT_ANGLE_DEG, PERFECT_ANGLE_DEG
from .wavedash import wavedash_sequence
from .controller_state import ControllerState


def _format_frame(i: int, s: ControllerState) -> str:
    btns = "+".join(sorted(s.buttons)) or "-"
    stick = f"({s.main_x:.3f},{s.main_y:.3f})"
    note = ""
    if s.pressed("L"):
        note = "  <- AIR-DODGE (first airborne frame)"
    elif s.pressed("X") or s.pressed("Y"):
        note = "  <- JUMP"
    return f"  frame {i:>2}  stick {stick}  L {s.l_analog:.1f}  buttons {btns}{note}"


def cmd_list_characters(args) -> int:
    for name in sorted(JUMPSQUAT):
        print(f"  {name:<16} jumpsquat {JUMPSQUAT[name]}")
    return 0


def cmd_simulate(args) -> int:
    js = args.jumpsquat or jumpsquat_for(args.character)
    seq = wavedash_sequence(args.direction, js, args.angle, args.magnitude,
                            hold_airdodge_frames=args.hold)
    if args.json:
        print(json.dumps({
            "character": args.character, "jumpsquat": js, "direction": args.direction,
            "angle_deg": args.angle, "airdodge_frame": js,
            "frames": [{"frame": i, **s.to_dict()} for i, s in enumerate(seq)],
        }, indent=2))
        return 0
    print(f"Perfect wavedash  |  {args.character} (jumpsquat {js})  |  "
          f"{args.direction}  |  angle {args.angle} deg\n")
    for i, s in enumerate(seq):
        print(_format_frame(i, s))
    print(f"\n  {len(seq)} frames total. Air-dodge lands on frame {js} "
          f"(the first airborne frame) -> frame-perfect.")
    return 0


def cmd_calibrate(args) -> int:  # pragma: no cover - needs hardware
    import pygame
    pygame.init(); pygame.joystick.init()
    if pygame.joystick.get_count() == 0:
        print("No controller detected."); return 1
    js = pygame.joystick.Joystick(0); js.init()
    print(f"Using: {js.get_name()}  axes={js.get_numaxes()} "
          f"buttons={js.get_numbuttons()} hats={js.get_numhats()}")
    print("Move sticks / press buttons. Ctrl-C to quit.")
    try:
        while True:
            pygame.event.pump()
            axes = [round(js.get_axis(i), 2) for i in range(js.get_numaxes())]
            pressed = [i for i in range(js.get_numbuttons()) if js.get_button(i)]
            hats = [js.get_hat(i) for i in range(js.get_numhats())]
            print(f"axes={axes} buttons={pressed} hats={hats}      ", end="\r")
            pygame.time.wait(50)
    except KeyboardInterrupt:
        print(); return 0


def cmd_run(args) -> int:  # pragma: no cover - needs hardware + Slippi
    import pygame
    import melee
    from .inputs_pygame import Mapping, read_state
    from .output_libmelee import apply_state

    js = args.jumpsquat or jumpsquat_for(args.character)
    engine = WavedashEngine(EngineConfig(jumpsquat=js, angle_deg=args.angle,
                                         magnitude=args.magnitude,
                                         hold_airdodge_frames=args.hold))

    pygame.init(); pygame.joystick.init()
    if pygame.joystick.get_count() == 0:
        print("No physical controller detected (see --calibrate)."); return 1
    pad = pygame.joystick.Joystick(0); pad.init()
    mapping = Mapping()

    console = melee.Console(path=args.dolphin, slippi_address="127.0.0.1")
    controller = melee.Controller(console=console, port=args.port,
                                  type=melee.ControllerType.STANDARD)
    console.run(iso_path=args.iso)
    if not console.connect():
        print("Failed to connect to Slippi Dolphin."); return 1
    controller.connect()
    print("Connected. D-pad right/left = perfect wavedash; joystick = normal movement.")

    while True:
        gamestate = console.step()
        if gamestate is None:
            break
        pygame.event.pump()
        physical = read_state(pad, mapping)
        out = engine.step(physical)
        apply_state(controller, out, melee)
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="perfect-wavedash",
        description="Frame-perfect D-pad wavedash macros for Slippi Melee.")
    p.add_argument("--character", default="fox", help="character name (for jumpsquat)")
    p.add_argument("--jumpsquat", type=int, default=None,
                   help="override jumpsquat frames (authoritative)")
    p.add_argument("--direction", choices=["left", "right"], default="right",
                   help="(simulate only) which wavedash to print")
    p.add_argument("--angle", type=float, default=DEFAULT_ANGLE_DEG,
                   help=f"air-dodge angle below horizontal (perfect ~= {PERFECT_ANGLE_DEG})")
    p.add_argument("--magnitude", type=float, default=1.0)
    p.add_argument("--hold", type=int, default=2,
                   help="frames to hold the air-dodge (>=1; guarantees it registers)")
    p.add_argument("--port", type=int, default=1)
    p.add_argument("--dolphin", default=None, help="path to Slippi Dolphin")
    p.add_argument("--iso", default=None, help="path to the Melee ISO")
    p.add_argument("--simulate", action="store_true", help="print frames, no hardware")
    p.add_argument("--json", action="store_true", help="(with --simulate) emit JSON")
    p.add_argument("--list-characters", action="store_true", help="print the jumpsquat table and exit")
    p.add_argument("--calibrate", action="store_true", help="discover controller indices")
    return p


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    if args.list_characters:
        return cmd_list_characters(args)
    if args.simulate:
        return cmd_simulate(args)
    if args.calibrate:
        return cmd_calibrate(args)
    return cmd_run(args)


if __name__ == "__main__":
    sys.exit(main())
