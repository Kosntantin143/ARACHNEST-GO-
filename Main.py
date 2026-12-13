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
    runpy.run_path(os.path.join(base, "game_main.py"), run_name="__main__")
except SystemExit:
    raise
except BaseException:
    _show_error(traceback.format_exc()[-3500:])
