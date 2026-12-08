# videogamebench-incredible-machine-i01-standard

| | |
|---|---|
| Benchmark | VideoGameBench |
| Mode | standard (`game-standard/2.2`) |
| Twin | — (none: VideoGameBench has no privileged mode, PROTOCOL §2) |
| Simulator / robot | `videogamebench` / `game-agent` |
| Family / instance | `puzzle` / seed 0 |
| Oracle | `partial` — solution/solve.sh plays a short fixed action sequence; it does not solve the game. |
| Agent time budget | 600 s; tokens: protocol default (docs/protocol/running.md "Official runs") |
| Base image | `docker.io/library/python:3.12.10-slim-bookworm@sha256:fd95fa221297a88e1cf49c55ec1828edd7c5a428187e67b5d1805692d11588db` |

## Task
Play The Incredible Machine (MS-DOS) in js-dos from the native game canvas.

- **Task**: reach all 14 checkpoints of the frozen game instance.
- **Observation**: native RGB canvas frame, PNG transport only.
- **Action**: one keyboard/mouse action per step, text grammar.
- **Scoring**: `progress` (checkpoints / 14); `won` is the primary success flag.
- **Reference solution**: `solution/solve.sh` submits a short fixed sequence; it demonstrates interaction, not a win.

See `game_first_exam/benchmarks/videogamebench/README.md` for engine, packaging and deviation notes.

## Difficulty
Normal tier, seed 0. The game is paused while the agent thinks (the benchmark's Lite behaviour).

## Reference solution
See `solution/`.

## Verification
See `tests/grade.py`.

## Resources
Caps per container (PROTOCOL §6).

| Container | CPUs | Memory | Processes | GPU memory | Disk |
|---|---|---|---|---|---|
| `main` (the agent's) | 1 | 1 GiB | 256 | no GPU | 2 GiB |
| `sim` | 1 | 1 GiB | 128 | no GPU | — |
| verifier (as `main`) | 1 | 1 GiB | no cap | no GPU | 2 GiB |

- GPU: not needed.
