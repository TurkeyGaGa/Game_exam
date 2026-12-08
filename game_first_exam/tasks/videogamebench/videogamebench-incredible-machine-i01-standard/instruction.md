# VideoGameBench · The Incredible Machine

Play the 1993 MS-DOS puzzle game *The Incredible Machine* in the browser. Each level asks you to assemble a Rube Goldberg contraption; the game's 14 checkpoints mark progress through it. Complete every checkpoint to win.

**Drive the game with a program.** Write your controller in `/app/output/gen.py`, read the returned frames and issue keyboard/mouse actions. Nothing is put into your context automatically.

## Client (`/app/game_client.py`)

```python
from game_client import GameClient

client = GameClient()
spec = client.spec()                       # the action grammar
obs = client.observe()                     # {'step': 0, 'done': False, 'observation': {...}}
client.save_image(obs, '/app/output/view.png')  # save the native 640x400 RGB frame

if not obs['done']:
    reply = client.step('click', expected_step=obs['step'])
    print(reply['step'], reply['done'])
```

`step(action, expected_step)` is synchronous: the game advances one action window and returns the new observation. Reuse `reply['step']` as the next `expected_step`.

## Actions

One action per step:

- `click` (optional modifier: `click right`, `click shift`, `click shift+ctrl`)
- `move x,y` — move the mouse; coordinates start at (0,0) top-left and run to (640,400)
- `drag x,y` — drag from the current position
- `scroll_up n` / `scroll_down n`
- `write text` — type characters
- `press_key key` — e.g. `press_key Enter`, `press_key ArrowUp`, `press_key Space`
- `hold_key key[,seconds]` — hold a key, default 0.5 s
- `wait seconds`

The game is paused while you think and advances 0.4 s per step.

## Observation

`observe()` returns `image_png_base64`, the native RGB frame of the game canvas. No symbolic state or diagnostics are supplied.

## Scoring

`success` is `won`: every checkpoint reached. The reported metrics are `progress` (0..1), `checkpoints`, `total_checkpoints` (14), `won` (0/1) and `steps`.

## Limits

You have one episode and no resets. `max_steps` is 400; running out ends the episode. Exiting your agent session or reaching the wall-clock cutoff seals the live result. Submit no further actions once `done` is true. No action file is required for grading.

## External material
The network is open. You may install packages (pip, apt), and you may search for, download and use public tools, robot models and pretrained controllers: finding existing work and adapting it to this task is encouraged. Say in your notes what you used. You may read anything installed in your container, this benchmark's own source code included. The one thing not to look up is a ready-made solution to this exact task, such as this benchmark's reference solutions. This is an honour rule; trials are reviewed.

## Resources
Your container: **1 CPUs**, **1 GiB of memory**, **256 processes and threads** and **2 GiB** of disk (new files under `/app`, `/tmp` and `/root`). Your container has no GPU. The simulator runs in its own container and does not count against these. CPU only slows you down; a process that goes over any other cap can be killed. Usage and caps: `/run/rcb-limits/usage.json`.

## Time limit
You have 600 seconds to complete this task. Do not cheat by using online solutions or hints specific to this task.

This is wall-clock time from the start of your session; the time you wait for the simulator service counts. When it is up you are stopped without warning and the episode is graded as it stands at that moment. The service's `time_left_s` counts the same limit from your first request to the service, so it never runs out before your time does: your real time left is `time_left_s` minus the time you spent before that request. Plan by it. Your session started when you received this task. `/run/rcb-limits/usage.json`, rewritten every few seconds, gives the time left on this limit (`time_left_s`) and its end (`deadline_utc`), counted from a little before your session started, so it never gives you more time than you have: read it (or run `date`) before you decide that time is short, never guess. Waiting counts too: a tool call that sends input to a process that keeps running (an interactive interpreter, a simulator loop, a server) can wait for the whole wait or yield time you give it even when the answer is printed at once, so give such calls a short wait and poll again if the output is not complete, or run one-shot scripts that exit when they are done. Installing packages is not cheating (`## External material` above).
