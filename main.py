import os
import sys
import traceback
import faulthandler

try:
    BASE = os.path.dirname(os.path.abspath(__file__))
except NameError:
    BASE = os.getcwd()
LOG = os.path.join(BASE, "arachnest_log.txt")


def _show(text):
    # Native Android dialog via SDL2 (works even if pygame fails to import).
    try:
        import ctypes
        sdl = ctypes.CDLL("libSDL2.so")
        sdl.SDL_ShowSimpleMessageBox(
            16, b"Arachnest log", text.encode("utf-8", "replace"), None)
    except Exception:
        pass


class _Tee:
    def __init__(self, a, b):
        self.a, self.b = a, b

    def write(self, s):
        for f in (self.a, self.b):
            try:
                f.write(s)
                f.flush()
            except Exception:
                pass
        return len(s)

    def flush(self):
        pass

    def isatty(self):
        return False


# 1) Show the log of the previous run (if the game crashed, it is here)
try:
    if os.path.exists(LOG):
        with open(LOG, "r", errors="replace") as f:
            prev = f.read()
        if prev.strip():
            _show("PREVIOUS RUN:\n" + prev[-2800:])
except Exception:
    pass

# 2) Log everything of this run into the file (incl. hard crashes)
logf = open(LOG, "w", buffering=1)
sys.stdout = _Tee(logf, sys.stdout)
sys.stderr = _Tee(logf, sys.stderr)
try:
    faulthandler.enable(file=logf, all_threads=True)
except Exception:
    pass
print("launcher: start")

import time
T0 = time.time()

# Extra diagnostics: what does pygame do before the game stops?
try:
    import pygame
    print("pygame", pygame.version.ver, "SDL", pygame.get_sdl_version())
    _n = [0]
    _ev = pygame.event.get

    def _evlog(*a, **k):
        r = _ev(*a, **k)
        for e in r:
            if _n[0] < 40:
                _n[0] += 1
                print("EV %.1fs" % (time.time() - T0),
                      pygame.event.event_name(e.type)[:28], str(e.dict)[:70])
        return r
    pygame.event.get = _evlog

    _q = pygame.quit

    def _quitlog():
        print("pygame.quit() called from:")
        traceback.print_stack(limit=5)
        return _q()
    pygame.quit = _quitlog

    _sm = pygame.display.set_mode

    def _smlog(*a, **k):
        print("set_mode", a, k)
        try:
            r = _sm(*a, **k)
            print("  -> ok", r.get_size())
            return r
        except Exception as ex:
            print("  -> FAIL", repr(ex))
            raise
    pygame.display.set_mode = _smlog
except Exception:
    traceback.print_exc()

# 2b) On Android the game file is a compiled .pyc (binary). The game reads its own
#     file as text to make a signature -> make that tolerant instead of crashing.
import builtins
_real_open = builtins.open


def _tolerant_open(file, mode="r", *a, **k):
    try:
        if isinstance(file, str) and file.endswith(".pyc") and "b" not in mode:
            k.setdefault("errors", "replace")
    except Exception:
        pass
    return _real_open(file, mode, *a, **k)


builtins.open = _tolerant_open

# 3) Run the game (try the possible file names; the first one that has main())
CANDIDATES = ["game_main", "ARACHNEST_GO_26N"]
try:
    import runpy
    sys.path.insert(0, BASE)
    print("launcher: files in app dir:", ", ".join(sorted(os.listdir(BASE)))[:300])
    started = False
    for name in CANDIDATES:
        try:
            res = runpy.run_module(name, run_name="__main__")
        except ImportError as ex:
            print("launcher: module", name, "not found:", repr(ex)[:100])
            continue
        el = time.time() - T0
        has_main = callable(res.get("main"))
        print("launcher: %s executed, t=%.1fs, names=%d, has main=%s"
              % (name, el, len(res), has_main))
        if not has_main:
            continue  # empty or wrong file, try the next name
        started = True
        if el < 3:
            print("launcher: main() did not start by itself, calling it now")
            res["main"]()
            print("launcher: main() finished after %.1fs" % (time.time() - T0))
        break
    if not started:
        print("launcher: NO GAME FOUND (all candidates empty or missing)")
        _show("NO GAME FOUND.\n" + open(LOG, errors="replace").read()[-2500:])
except SystemExit as e:
    print("launcher: game called exit, code =", e.code)
    raise
except BaseException:
    traceback.print_exc()
    _show(traceback.format_exc()[-3000:])
