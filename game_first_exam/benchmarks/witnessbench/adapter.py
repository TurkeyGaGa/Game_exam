"""WitnessBench rule-discovery puzzles behind the Game Exam adapter contract."""
import numpy as np
from contracts import Capabilities, Transition
from encoding import state_hash
from PIL import Image, ImageDraw
from witness_agent.actions import ActionSemantics, MoveSemantics
from witness_agent.board import board_block
from witness_agent.view import board_view, state_key
from witness_env import make_game
from witness_env.client import LocalGameClient

ACTIONS = ("ACTION1", "ACTION2", "ACTION3", "ACTION4", "ACTION5", "RESET")
_IDS = {"RESET": 0, "ACTION1": 1, "ACTION2": 2, "ACTION3": 3, "ACTION4": 4, "ACTION5": 5}
LEVEL_BUDGET = 300


class Adapter:
    def __init__(self, instance, assets=None):
        self.instance = instance
        self.game = make_game(instance["game_id"])
        self.client = LocalGameClient(self.game)
        self.env = self.client
        self.state = self.client.reset()
        self.view = board_view(self.state.truth)
        self.key = state_key(self.view)
        self.steps = 0
        self.level_steps = 0
        self.acts = 0
        self.confirms = 0
        self.uses = {i: 0 for i in (1, 2, 3, 4)}
        self.noops = {i: 0 for i in (1, 2, 3, 4)}

    def spec(self):
        return {"adapter_version": "1.0.0",
                "capabilities": Capabilities(images=False, action_mode="enum", native_truncation=True).to_dict(),
                "action_schema": {"type": "string", "enum": list(ACTIONS), "max_length": 8},
                "observation": "the board as text, rendered the way the WitnessBench harness shows it; the level rules stay hidden",
                "actions": "ACTION1-ACTION4 move the path tip, ACTION5 checks the level rule, RESET restarts the current level (completed levels are kept)"}

    def observe(self):
        return {"board": self._board(), "progress": f"{self.state.levels_completed}/{self.state.win_levels} levels",
                "won": self.state.won}

    def step(self, action):
        previous = self.state.levels_completed
        pre = self.key
        # The engine full-resets when RESET is the first action after a level change; the harness
        # never sends such a RESET. Keep completed levels: count it without touching the engine.
        if action == "RESET" and self.acts == 0:
            self.steps += 1
            self.level_steps += 1
            return Transition(0.0, bool(self.state.won), self.level_steps >= LEVEL_BUDGET)
        self.state = self.client.step(_IDS[action])
        self.steps += 1
        self.view = board_view(self.state.truth)
        self.key = state_key(self.view)
        if self.state.levels_completed != previous:
            self.level_steps, self.confirms, self.acts = 0, 0, 0
            self.uses = {i: 0 for i in self.uses}
            self.noops = {i: 0 for i in self.noops}
        else:
            self.level_steps += 1
            if action == "RESET":
                self.acts = 0
            else:
                self.acts += 1
                if action == "ACTION5":
                    self.confirms += 1
                else:
                    aid = _IDS[action]
                    self.uses[aid] += 1
                    if self.key == pre:
                        self.noops[aid] += 1
        terminated = bool(self.state.won)
        return Transition(float(max(0, self.state.levels_completed - previous)), terminated,
                         not terminated and self.level_steps >= LEVEL_BUDGET)

    def success(self):
        return bool(self.state.won)

    def metrics(self):
        return {"levels_completed": self.state.levels_completed, "win_levels": self.state.win_levels,
                "won": int(self.state.won), "steps": self.steps}

    def fingerprint(self):
        return state_hash({"state": self.key, "level": self.state.levels_completed})

    def frame(self):
        canvas = Image.new("RGB", (720, 720), (245, 246, 248))
        draw = ImageDraw.Draw(canvas)
        draw.multiline_text((16, 16), self._board(), fill=(30, 30, 30), spacing=4)
        return np.asarray(canvas)

    def close(self):
        pass

    def _semantics(self):
        moves = []
        for i in (1, 2, 3, 4):
            times = self.uses[i]
            moves.append(MoveSemantics(action=i, status="observed" if times else "untested", direction=None,
                                       times=times, noop_rate=self.noops[i] / times if times else None,
                                       inverse=None))
        return ActionSemantics(moves=tuple(moves), confirm_presses=self.confirms)

    def _board(self):
        return board_block(self.view, level=self.state.levels_completed, level_total=self.state.win_levels,
                           semantics=self._semantics(), movement="",
                           budget=f"Budget: actions on this level {self.level_steps} of {LEVEL_BUDGET}")
