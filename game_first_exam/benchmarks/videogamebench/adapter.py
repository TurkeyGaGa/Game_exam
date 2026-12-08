"""VideoGameBench (MS-DOS games in js-dos) behind the Game Exam adapter contract."""
import base64
import hashlib
import http.server
import io
import re
import socketserver
import tempfile
import threading
import time
import urllib.request
from pathlib import Path

import numpy as np
from PIL import Image
from contracts import Capabilities, Transition
from encoding import state_hash
from playwright.sync_api import sync_playwright

GAMES = {
    "incredible-machine": {
        "family": "puzzle",
        "checkpoints": [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 87],
        "url": "https://cdn.dos.zone/custom/dos/incredible-machine.jsdos",
        "boot": [("sleep", 10), ("press", "1"), ("sleep", 3), ("press", "Enter"),
                 ("sleep", 3), ("press", "Enter"), ("sleep", 3)],
    },
    "nfs": {
        "family": "racing",
        "repo": "need_for_speed",
        "checkpoints": [1, 2, 3, 4, 5, 6, 7, 8, 9],
        "url": "https://cdn.dos.zone/custom/dos/nfs.jsdos",
        "boot": [("sleep", 25), ("press", "Enter"), ("sleep", 3), ("press", "Enter"),
                 ("sleep", 1), ("press", "ArrowUp"), ("sleep", 1), ("press", "ArrowUp"),
                 ("sleep", 1), ("press", "ArrowUp"), ("sleep", 3), ("press", "Enter"),
                 ("sleep", 3), ("press", "Enter")],
    },
    "oregon-trail": {
        "family": "strategy",
        "url": "https://cdn.dos.zone/original/2X/5/53e616496b4da1d95136e235ad90c9cc3f3f760d.jsdos",
        "boot": [("sleep", 12), ("press", "Enter")],
    },
    "warcraft2": {
        "family": "strategy",
        "url": "https://cdn.dos.zone/custom/dos/war2.jsdos",
        "boot": [("sleep", 12), ("press", "Enter")],
    },
    "age-of-empires": {
        "family": "strategy",
        "url": "https://cdn.dos.zone/custom/dos/aoe-nic.jsdos",
        "boot": [("sleep", 12), ("press", "Enter")],
    },
    "x-com": {
        "family": "strategy",
        "url": "https://cdn.dos.zone/original/2X/3/373503784811ac8505dc2fcc3e241fc60493171a.jsdos",
        "boot": [("sleep", 12), ("press", "Enter")],
    },
    "prince": {
        "family": "platformer",
        "url": "https://cdn.dos.zone/custom/crafted/princeofpersiaorigin.jsdos",
        "boot": [("sleep", 12), ("press", "Enter")],
    },
}

COMMIT = "faab53179cb4babdd102f35cb83c24a5f2c29d05"
JSDOS = ("js-dos.js", "js-dos.css", "emulators/emulators.js",
         "emulators/wdosbox.js", "emulators/wdosbox.wasm",
         "emulators/wdosbox-x.js", "emulators/wdosbox-x.wasm",
         "emulators/wlibzip.js", "emulators/wlibzip.wasm")
JSDOS_BASE = "https://unpkg.com/js-dos@8.3.14/dist/"
_CACHE = None
_VENDOR = None
_BUNDLE = None
RAWPATH = "https://raw.githubusercontent.com/alexzhang13/videogamebench/{commit}/configs/{game}/checkpoints/{n}.png"
ACTION_PATTERN = (r"^(click( (left|right|shift|ctrl|alt)(\+(shift|ctrl|alt))*)?"
                  r"|move [0-9]{1,3},[0-9]{1,3}|drag [0-9]{1,3},[0-9]{1,3}"
                  r"|scroll_(up|down) [0-9]{1,4}|write [\x20-\x7e]{1,64}"
                  r"|press_key [A-Za-z0-9+]+|hold_key [A-Za-z0-9+]+(,[0-9]+(\.[0-9]+)?)?"
                  r"|wait [0-9]+(\.[0-9]+)?)$")
PAGE = """<!DOCTYPE html><html><head><meta charset="utf-8">
<link rel="stylesheet" href="vendor/js-dos/js-dos.css">
<script src="vendor/js-dos/js-dos.js"></script></head>
<body style="margin:0;background:#000"><div id="dos" style="width:640px;height:400px"></div>
<script>window.__dos = Dos(document.getElementById("dos"), {url: "game.jsdos", autoStart: true,
  pathPrefix: "vendor/js-dos/emulators/"});</script></body></html>"""
THRESHOLD = 10
WINDOW = 0.4
SIZE = (606, 372)


def ahash(image):
    small = image.convert("L").resize((8, 8), Image.LANCZOS)
    pixels = list(small.getdata())
    mean = sum(pixels) / len(pixels)
    bits = 0
    for i, p in enumerate(pixels):
        if p > mean:
            bits |= 1 << i
    return bits


def trim(image):
    gray = image.convert("L")
    w, h = gray.size
    px = gray.load()
    limit = int(min(w, h) * 0.15)

    def dark(seq, n):
        return sum(seq) / n < 4

    top = 0
    while top < limit and dark([px[x, top] for x in range(0, w, 4)], w / 4):
        top += 1
    bot = h
    while h - bot < limit and dark([px[x, bot - 1] for x in range(0, w, 4)], w / 4):
        bot -= 1
    left = 0
    while left < limit and dark([px[left, y] for y in range(top, bot, 4)], (bot - top) / 4):
        left += 1
    right = w
    while w - right < limit and dark([px[right - 1, y] for y in range(top, bot, 4)], (bot - top) / 4):
        right -= 1
    if right <= left or bot <= top:
        return image
    return image.crop((left, top, right, bot))


def digest(image):
    return ahash(trim(image.convert("RGB")).resize(SIZE, Image.LANCZOS))


def _bundle(game, url):
    global _BUNDLE
    if _BUNDLE is None:
        _BUNDLE = Path(tempfile.mkdtemp(prefix="vgb-bundles-"))
    path = _BUNDLE / f"{game}.jsdos"
    if not path.exists():
        with urllib.request.urlopen(url, timeout=300) as r:
            path.write_bytes(r.read())
    return path


def _jsdos(name):
    global _VENDOR
    if _VENDOR is None:
        _VENDOR = Path(tempfile.mkdtemp(prefix="vgb-jsdos-"))
    path = _VENDOR / name
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        with urllib.request.urlopen(JSDOS_BASE + name, timeout=60) as r:
            path.write_bytes(r.read())
    return path.read_bytes()


def _key(name):
    key = name.split("+")[-1]
    if key.startswith("Key") and len(key) == 4:
        return key[3:].lower()
    if key.startswith("Digit"):
        return key[5:]
    return {"SPACE": "Space", "ESC": "Escape", "ENTER": "Enter"}.get(key.upper(), key)


class Adapter:
    def __init__(self, instance, assets=None):
        self.instance = instance
        self.game = GAMES[instance["game_id"]]
        self.steps = 0
        self.checkpoint = 0
        self.won = False
        self.dir = Path(assets or ".")
        self.checkpoints = [digest(Image.open(p)) for p in self._checkpoint_files()]
        self.total = self.instance.get("checkpoints", len(self.checkpoints))
        self.server = self._serve(assets)
        self.env = None
        self.driver = sync_playwright().start()
        self.browser = self.driver.chromium.launch(
            headless=True, args=["--disable-web-security", "--autoplay-policy=no-user-gesture-required",
                                 "--mute-audio", "--no-sandbox", "--disable-dev-shm-usage"])
        self.page = self.browser.new_page(viewport={"width": 640, "height": 400})
        self.env = self.browser
        self.page.goto(f"http://127.0.0.1:{self.server.server_address[1]}/index.html",
                       wait_until="domcontentloaded", timeout=60000)
        self._wait_canvas()
        self.page.mouse.click(320, 200)
        for kind, value in self.game["boot"]:
            if kind == "sleep":
                time.sleep(value)
            else:
                self.page.keyboard.press(_key(value))
        self._paused(True)
        self.obs = self._shot()

    def spec(self):
        return {"adapter_version": "1.0.0",
                "capabilities": Capabilities(images=True, action_mode="text", native_truncation=False).to_dict(),
                "action_schema": {"type": "string", "pattern": ACTION_PATTERN, "max_length": 80},
                "observation": "native 640x400 RGB frame of the running DOS game, PNG transport only",
                "actions": "one keyboard/mouse action per step; the game is paused while the agent thinks"}

    def observe(self):
        return {"image_png_base64": self._png()}

    def step(self, action):
        before = self.checkpoint
        self._paused(False)
        self._act(action)
        time.sleep(WINDOW)
        self._paused(True)
        self.steps += 1
        self.obs = self._shot()
        image = Image.open(io.BytesIO(self.obs))
        current = digest(image)
        while self.checkpoint < len(self.checkpoints):
            if (current ^ self.checkpoints[self.checkpoint]).bit_count() <= THRESHOLD:
                self.checkpoint += 1
                if self.checkpoint == self.total:
                    self.won = True
            else:
                break
        return Transition(float(self.checkpoint - before), self.won, False)

    def success(self):
        return self.won

    def metrics(self):
        return {"progress": self.checkpoint / self.total if self.total else 0.0,
                "checkpoints": self.checkpoint, "total_checkpoints": self.total,
                "won": int(self.won), "steps": self.steps}

    def fingerprint(self):
        return state_hash({"game": self.instance["game_id"], "checkpoint": self.checkpoint, "steps": self.steps})

    def frame(self):
        return np.asarray(Image.open(io.BytesIO(self.obs)).convert("RGB"))

    def close(self):
        self.browser.close()
        self.driver.stop()
        self.server.shutdown()

    def _checkpoint_files(self):
        global _CACHE
        local = sorted(self.dir.glob("checkpoints/*.png"), key=lambda p: int(p.stem))
        if local:
            return local
        if _CACHE is None:
            _CACHE = Path(tempfile.mkdtemp(prefix="vgb-checkpoints-"))
        for n in self.game.get("checkpoints", []):
            path = _CACHE / f"{n}.png"
            if path.exists():
                continue
            url = RAWPATH.format(commit=COMMIT, game=self.game.get("repo", self.instance["game_id"]), n=n)
            try:
                with urllib.request.urlopen(url, timeout=20) as r:
                    path.write_bytes(r.read())
            except Exception:
                pass
        return sorted(_CACHE.glob("*.png"), key=lambda p: int(p.stem))

    def _serve(self, assets):
        page_dir = Path(tempfile.mkdtemp(prefix="vgb-page-"))
        bundle = page_dir / "game.jsdos"
        source = self.dir / "game.jsdos"
        if source.is_file():
            bundle.write_bytes(source.read_bytes())
        else:
            bundle.write_bytes(_bundle(self.instance["game_id"], self.game["url"]).read_bytes())
        vendor = page_dir / "vendor/js-dos"
        origin = self.dir / "vendor/js-dos"
        for name in JSDOS:
            target = vendor / name
            target.parent.mkdir(parents=True, exist_ok=True)
            if (origin / name).is_file():
                target.write_bytes((origin / name).read_bytes())
            else:
                target.write_bytes(_jsdos(name))
        (page_dir / "index.html").write_text(PAGE)
        handler = lambda *a, **k: http.server.SimpleHTTPRequestHandler(*a, directory=str(page_dir), **k)
        server = socketserver.ThreadingTCPServer(("127.0.0.1", 0), handler)
        server.daemon_threads = True
        threading.Thread(target=server.serve_forever, daemon=True).start()
        return server

    def _wait_canvas(self):
        for _ in range(90):
            if self.page.evaluate("""() => {function w(r){let c=0;for(const e of r.querySelectorAll('*')){if(e.tagName==='CANVAS')c++;if(e.shadowRoot)c+=w(e.shadowRoot);}return c;}return w(document);}"""):
                return
            time.sleep(1)
        raise TimeoutError("js-dos canvas did not appear")

    def _canvas_box(self):
        return self.page.evaluate("""() => {function f(r){for(const e of r.querySelectorAll('*')){
            if(e.tagName==='CANVAS'){const b=e.getBoundingClientRect();
              return {x:b.x,y:b.y,width:b.width,height:b.height};}
            if(e.shadowRoot){const v=f(e.shadowRoot);if(v)return v;}}return null;}return f(document);}""")

    def _paused(self, paused):
        self.page.evaluate("(p) => window.__dos.setPaused(p)", paused)
        time.sleep(0.2)

    def _shot(self):
        for _ in range(30):
            box = self._canvas_box()
            if box and box["width"] > 100 and box["height"] > 100:
                raw = Image.open(io.BytesIO(self.page.screenshot(type="png", clip=box))).convert("RGB")
                buffer = io.BytesIO()
                raw.resize((640, 400), Image.LANCZOS).save(buffer, format="PNG")
                return buffer.getvalue()
            time.sleep(1)
        raise TimeoutError("game canvas has no size")

    def _png(self):
        return base64.b64encode(self.obs).decode()

    def _act(self, action):
        kind, _, value = action.partition(" ")
        if kind == "wait":
            time.sleep(float(value))
        elif kind == "press_key":
            keys = value.split(",")
            for key in keys[:-1]:
                self.page.keyboard.down(_key(key))
            self.page.keyboard.press(_key(keys[-1]))
            for key in keys[:-1]:
                self.page.keyboard.up(_key(key))
        elif kind == "hold_key":
            key, _, seconds = value.partition(",")
            self.page.keyboard.down(_key(key))
            time.sleep(float(seconds or 0.5))
            self.page.keyboard.up(_key(key))
        elif kind == "move":
            x, y = map(int, value.split(","))
            self.page.mouse.move(x, y)
        elif kind == "click":
            self.page.mouse.click(320, 200)
        elif kind == "drag":
            x, y = map(int, value.split(","))
            self.page.mouse.move(320, 200)
            self.page.mouse.down()
            self.page.mouse.move(x, y, steps=8)
            self.page.mouse.up()
        elif kind == "scroll_up":
            self.page.mouse.wheel(0, -int(value))
        elif kind == "scroll_down":
            self.page.mouse.wheel(0, int(value))
        elif kind == "write":
            for char in value:
                self.page.keyboard.press(_key(char))
                time.sleep(0.05)
        else:
            raise ValueError(f"unknown action {action!r}")
