# VideoGameBench

MS-DOS games run in the browser by [VideoGameBench](https://github.com/alexzhang13/videogamebench) (arXiv 2505.18134) behind the Game Exam adapter contract.

- **Engine**: js-dos 8.3.14 (DOSBox in WebAssembly) inside Chromium via Playwright. The js-dos runtime, its emulators and each game's `.jsdos` bundle are served from the task's sim container, so the page, the emulators and the bundle share an origin. `pathPrefix` points at the local emulator directory.
- **Action**: one keyboard/mouse action per step (`click`, `move x,y`, `drag x,y`, `scroll_up/down n`, `write text`, `press_key key`, `hold_key key[,s]`, `wait s`). The game is paused while the agent thinks and advances 0.4 s per step.
- **Observation**: the native game canvas as a PNG; no overlays or symbolic state.
- **Scoring**: the upstream checkpoint images. Reaching checkpoint *k* adds 1 to `checkpoints`; reaching all of them wins (`won`), and `progress = checkpoints / total_checkpoints`. Images are compared by 64-bit average hash (Hamming distance <= 10) after trimming letterbox borders and resizing to 606x372.

## Notes and deviations

- Frozen games: The Incredible Machine (puzzle, 14 checkpoints) and The Need for Speed (racing, 9 checkpoints). Games excluded because this repository already covers them: Doom/Doom II and Quake (ViZDoom and GameDojo use the same engines). Civilization is not frozen because the upstream `.jsdos` link (`br.cdn.dos.zone/published/...`) is not a readable zip bundle; js-dos reports `Broken bundle`.
- The upstream benchmark runs the game in real time while the model thinks. This integration is action-stepped: the adapter pauses the emulator between steps (`Dos.setPaused`) so thinking time does not advance the game. This is the VideoGameBench "Lite" behaviour.
- Game packs are downloaded at task-image build time from cdn.dos.zone and are not committed. The games remain the property of their owners; the pack URLs are the ones the benchmark itself uses.
- The js-dos runtime and emulators are unpacked at image build time from the `js-dos@8.3.14` npm tarball, so play does not depend on a CDN.
- Checkpoint screenshots are downloaded from the pinned upstream commit at image build time, not committed here.
