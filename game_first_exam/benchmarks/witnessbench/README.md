# WitnessBench

Rule-discovery line puzzles from [fleet-ai/witnessbench](https://github.com/fleet-ai/witnessbench) (arXiv 2609.32208) behind the Game Exam adapter contract.

- **Engine**: `arcengine` 0.9.3 with the WitnessBench game modules; every episode is one game of five levels, played in order.
- **Action**: six enum actions — `ACTION1`-`ACTION4` move the path tip, `ACTION5` checks the level rule, `RESET` restarts the current level (completed levels are kept; the engine's own protocol admits RESET).
- **Observation**: the board as text, rendered the way the WitnessBench harness shows it (grid, legend, cell content, actions and budget). The level rules stay hidden; the agent discovers them by playing.
- **Scoring**: `won` (all five levels completed) is the primary binary; `levels_completed` and `steps` are retained context.

## Notes and deviations

- The pinned commit is `678d557a96cb0903151e9f0a783e53c438b77a81`; the packages are installed from the repository source at task-image build time, not committed here.
- The native per-level action budget (300 actions, the harness's `MAX_STEPS_PER_LEVEL`) is reported as `truncated`; `max_steps` (1500) mirrors 300 actions per level for five levels.
- The engine's action semantics (the Actions block) are reported from adapter-side bookkeeping: moves show use counts and no-op rates, CONFIRM shows rejected presses. No-op detection compares the harness's own `state_key`, which ignores the flagged cells the next action clears.
- The games are the paper's validation set (tw08/tw11/tw12/tw13 and fv01-fv04); each task's reference solution is an offline search that reuses the game's own rule check, so the solutions replay to a win.
