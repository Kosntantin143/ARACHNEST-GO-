import builtins
import os
import runpy
import sys
import time
import traceback

BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE)

_real_open = builtins.open


def _tolerant_open(file, mode="r", *a, **k):
    # On Android the game is a .pyc, and it reads its own file as text.
    if isinstance(file, str) and file.endswith(".pyc") and "b" not in mode:
        k.setdefault("errors", "replace")
    return _real_open(file, mode, *a, **k)


builtins.open = _tolerant_open


def _show(text):
    try:
        import ctypes
        sdl = ctypes.CDLL("libSDL2.so")
        sdl.SDL_ShowSimpleMessageBox(
            16, b"Arachnest Go", text.encode("utf-8", "replace"), None)
    except Exception:
        pass


try:
    start = time.time()
    res = runpy.run_module("ARACHNEST_GO_26N", run_name="__main__")
    if time.time() - start < 3 and callable(res.get("main")):
        res["main"]()
except Exception:
    traceback.print_exc()
    _show(traceback.format_exc()[-2000:])
