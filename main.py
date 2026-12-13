import os
import sys
import traceback


def _show_error(text):
    # Show the error on screen with a native Android dialog (via SDL2).
    try:
        import ctypes
        sdl = ctypes.CDLL("libSDL2.so")
        sdl.SDL_ShowSimpleMessageBox(
            16, b"Arachnest error", text.encode("utf-8", "replace"), None)
    except Exception:
        pass


try:
    import runpy
    try:
        base = os.path.dirname(os.path.abspath(__file__))
    except NameError:
        base = os.getcwd()
    sys.path.insert(0, base)
    src = os.path.join(base, "game_main.py")
    if os.path.exists(src):
        runpy.run_path(src, run_name="__main__")
    else:
        # On Android the .py files are packaged as compiled .pyc
        runpy.run_module("game_main", run_name="__main__", alter_sys=True)
except SystemExit:
    raise
except BaseException:
    msg = traceback.format_exc()[-3000:]
    try:
        msg += "\nFILES: " + ", ".join(sorted(os.listdir(base)))[:400]
    except Exception:
        pass
    _show_error(msg)
