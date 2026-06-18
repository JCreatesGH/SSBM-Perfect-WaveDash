# Perfect WaveDash for Slippi

[![CI](https://github.com/JCreatesGH/SSBM-Perfect-WaveDash/actions/workflows/ci.yml/badge.svg)](https://github.com/JCreatesGH/SSBM-Perfect-WaveDash/actions)
[![Python](https://img.shields.io/badge/python-3.8%2B-blue)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)

Press **D-pad ▶** for a frame-perfect wavedash to the **right**, **D-pad ◀** for a frame-perfect wavedash to the **left** — while your **joystick still controls all normal movement**. It runs alongside Slippi by feeding Dolphin a virtual controller, so the macros and your real stick coexist on the same port.

![screenshot](assets/screenshot.png)

> ⚠️ **Please read first.** Injecting scripted, single-button inputs is **against the rules for Slippi Ranked / Unranked online and for tournaments**, and it's unfair to opponents. This project is intended for **offline practice, training mode, TAS work, and accessibility** (players who physically can't hit frame-perfect inputs). Use it there — not in matchmaking.

## Instructions for use

1. **Install** the tool and its drivers:
   ```bash
   pip install -e ".[play]"
   ```
2. **Install Slippi** (the [Slippi Launcher](https://slippi.gg) + your Melee ISO).
3. **Plug your controller into the PC** so the OS sees it as a gamepad — a **Mayflash adapter in PC/"Joystick" mode** or any USB/Bluetooth pad works directly. (The official Nintendo adapter needs libusb; use a Mayflash-style adapter for this path.)
4. **Find your controller's button/axis numbers:**
   ```bash
   perfect-wavedash --calibrate
   ```
   Wiggle each stick and press each button; if your pad differs from the defaults, adjust `Mapping` in `src/perfect_wavedash/inputs_pygame.py`.
5. **Preview the macro** (no game needed) to confirm the timing:
   ```bash
   perfect-wavedash --simulate --character fox --direction right
   ```
6. **Play.** Launch it pointed at Slippi Dolphin and your ISO:
   ```bash
   perfect-wavedash --character fox --dolphin "/path/to/Slippi" --iso "/path/to/melee.iso"
   ```
   In game: **move with the joystick as normal**, tap **D-pad ▶ for a perfect wavedash right**, **D-pad ◀ for left**.
7. **If a wavedash mis-fires** (comes out as a jump or an aerial), nudge `--jumpsquat` by ±1; for more slide distance, lower `--angle` toward `17.1`.

## How it works

```
GC controller ──(pygame/SDL)──▶  WavedashEngine  ──(libmelee pipe)──▶  Slippi Dolphin (Melee)
                                 passthrough + macro
```

Your physical controller is read by this program (not directly by Dolphin). Every frame it's passed straight through to Dolphin's virtual "pipe" controller — **except** when you tap the D-pad, which fires a scripted, frame-counted wavedash that overrides output until the slide is done. Because the program drives the same virtual controller Dolphin reads, your joystick and the macros never conflict.

### What "frame-perfect" means here

A wavedash is a jump immediately cancelled by a diagonal air-dodge into the ground. The *perfect* version air-dodges on the **very first airborne frame** — exactly `jumpsquat` frames after the jump. The engine counts frames against the game's 60 FPS loop (via libmelee's `console.step()`), so the air-dodge always lands on that frame:

```
$ perfect-wavedash --simulate --character fox --direction right --angle 17.1
  frame  0  stick (0.500,0.500)  L 0.0  buttons X   <- JUMP
  frame  1  stick (0.500,0.500)  L 0.0  buttons -
  frame  2  stick (0.500,0.500)  L 0.0  buttons -
  frame  3  stick (0.978,0.353)  L 1.0  buttons L   <- AIR-DODGE (first airborne frame)
  frame  4  stick (0.978,0.353)  L 1.0  buttons L
```

The stick `(0.978, 0.353)` is **17.1° below horizontal** — the documented maximum-distance ("perfect") wavedash angle.

## Install

```bash
pip install -e ".[play]"     # core + melee (libmelee) + pygame
```

The wavedash logic itself has **no dependencies** — `melee` and `pygame` are only needed to drive the game.

## Setup (one time)

1. **Slippi Dolphin** — install the [Slippi Launcher](https://slippi.gg) and Melee ISO.
2. **Let libmelee create the pipe controller** — point this tool at your Slippi Dolphin with `--dolphin`. libmelee writes the controller config so Dolphin reads **port 1** from a named pipe (`STANDARD` controller). See the [libmelee docs](https://libmelee.readthedocs.io).
3. **Plug your controller into the PC** so the OS sees it as a gamepad:
   - A **Mayflash** GC adapter in **PC / "Joystick" mode**, or any USB/Bluetooth pad → works directly with `pygame`.
   - The **official Nintendo GC adapter** presents as a raw USB device (needs libusb / Dolphin's driver); use a Mayflash-style adapter or a native pad for the pygame path.
4. **Calibrate** your device's axis/button indices:
   ```bash
   perfect-wavedash --calibrate
   ```
   Wiggle each stick and press each button, note the indices, and adjust `Mapping` in `inputs_pygame.py` if your pad differs from the defaults.

## Play

```bash
# verify the macro frames first (no hardware needed):
perfect-wavedash --simulate --character fox --direction right

# then run it alongside Slippi:
perfect-wavedash --character fox --dolphin "/path/to/Slippi" --iso "/path/to/melee.iso"
```

Now: **joystick = move normally**, **D-pad right/left = perfect wavedash that way**.

## Tuning

| Flag | Meaning |
|------|---------|
| `--character` | sets jumpsquat from the built-in table (`--list-characters` prints it) |
| `--jumpsquat N` | override jumpsquat in frames (**authoritative** — use for any character) |
| `--angle` | air-dodge angle below horizontal. Default `30` is robust; `--angle 17.1` is the theoretical **max-distance** perfect wavedash |
| `--magnitude` | stick magnitude (0–1) |
| `--hold N` | frames to hold the air-dodge (default 2; raise it if it doesn't register) |

`perfect-wavedash --list-characters` prints the jumpsquat table; `--simulate --json` emits the exact frame sequence as JSON for tooling/verification.

**Jumpsquat** (frames before airborne) drives the timing. Confirmed values: Fox 3 · Captain Falcon 4 · Marth 4 · Falco 5. The built-in table covers common characters; verify any character at [meleeframedata.com](https://meleeframedata.com) and use `--jumpsquat` to be exact. If a wavedash comes out as a jump or an aerial, nudge `--jumpsquat` by ±1.

## Project layout

```
src/perfect_wavedash/
  controller_state.py   # one frame of output (libmelee 0..1 convention)   [pure]
  frames.py             # jumpsquat data + angle->stick math               [pure]
  wavedash.py           # the frame-by-frame wavedash sequence             [pure]
  engine.py             # passthrough + D-pad-triggered override           [pure]
  inputs_pygame.py      # read a physical controller (SDL)                 [I/O]
  output_libmelee.py    # write a frame to the Dolphin pipe                [I/O]
  app.py                # main loop, --simulate, --calibrate
tests/                  # 20 tests covering the pure core + CLI
```

The frame-perfection lives entirely in the **pure, fully-tested core**; the hardware/Slippi layer is thin I/O.

## Development

```bash
python -m pytest -q     # 20 tests, no game or hardware required
```

## License

MIT
