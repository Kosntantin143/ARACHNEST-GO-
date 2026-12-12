import re
from os.path import join

from pythonforandroid.recipe import CompiledComponentsPythonRecipe
from pythonforandroid.toolchain import current_directory


class _SafeDict(dict):
    """Unknown {placeholders} in the Setup template become empty strings."""

    def __missing__(self, key):
        return ""


class Pygame2Recipe(CompiledComponentsPythonRecipe):
    """
    SDL2-based pygame 2.6.1 for Android (custom recipe).
    Works with Python 3.14 (old built-in recipe uses pygame 2.1.0 which does not).
    """

    version = '2.6.1'
    url = 'https://github.com/pygame/pygame/archive/{version}.tar.gz'

    site_packages_name = 'pygame'
    name = 'pygame'

    depends = ['sdl2', 'sdl2_image', 'sdl2_mixer', 'sdl2_ttf', 'setuptools', 'jpeg', 'png']
    hostpython_prerequisites = ['cython>=3.0,<3.1']
    call_hostpython_via_targetpython = False  # Due to setuptools
    install_in_hostpython = False

    def prebuild_arch(self, arch):
        super().prebuild_arch(arch)
        with current_directory(self.get_build_dir(arch.arch)):
            setup_template = open(join("buildconfig", "Setup.Android.SDL2.in")).read()
            env = self.get_recipe_env(arch)
            env['ANDROID_ROOT'] = join(self.ctx.ndk.sysroot, 'usr')

            png = self.get_recipe('png', self.ctx)
            png_lib_dir = join(png.get_build_dir(arch.arch), '.libs')
            png_inc_dir = png.get_build_dir(arch)

            jpeg = self.get_recipe('jpeg', self.ctx)
            jpeg_inc_dir = jpeg_lib_dir = jpeg.get_build_dir(arch.arch)

            sdl_mixer_includes = ""
            sdl2_mixer_recipe = self.get_recipe('sdl2_mixer', self.ctx)
            for include_dir in sdl2_mixer_recipe.get_include_dirs(arch):
                sdl_mixer_includes += f"-I{include_dir} "

            sdl2_image_includes = ""
            sdl2_image_recipe = self.get_recipe('sdl2_image', self.ctx)
            for include_dir in sdl2_image_recipe.get_include_dirs(arch):
                sdl2_image_includes += f"-I{include_dir} "

            setup_file = setup_template.format_map(_SafeDict(
                sdl_includes=(
                    " -I" + join(self.ctx.bootstrap.build_dir, 'jni', 'SDL', 'include') +
                    " -L" + join(self.ctx.bootstrap.build_dir, "libs", str(arch)) +
                    " -L" + png_lib_dir + " -L" + jpeg_lib_dir + " -L" + arch.ndk_lib_dir_versioned),
                sdl_ttf_includes="-I" + join(self.ctx.bootstrap.build_dir, 'jni', 'SDL2_ttf'),
                sdl_image_includes=sdl2_image_includes,
                sdl_mixer_includes=sdl_mixer_includes,
                jpeg_includes="-I" + jpeg_inc_dir,
                png_includes="-I" + png_inc_dir,
                freetype_includes=""
            ))

            # Fix 1: the "surface" module needs the SIMD sources, otherwise the
            # app crashes on the phone ("cannot locate symbol alphablit_...").
            lines = []
            for line in setup_file.splitlines():
                if line.startswith("surface ") and "simd_blitters_sse2.c" not in line:
                    line = line.replace(
                        "surface ",
                        "surface src_c/simd_blitters_sse2.c src_c/simd_blitters_avx2.c ",
                        1)
                lines.append(line)
            setup_file = "\n".join(lines) + "\n"

            # Fix 2: empty "#define PG_ENABLE_ARM_NEON" -> "#define PG_ENABLE_ARM_NEON 1"
            setup_file = re.sub(
                r"(?m)^([ \t]*#[ \t]*define[ \t]+PG_ENABLE_ARM_NEON)[ \t]*$",
                r"\1 1",
                setup_file)

            open("Setup", "w").write(setup_file)

    def get_recipe_env(self, arch):
        env = super().get_recipe_env(arch)
        env['USE_SDL2'] = '1'
        env["PYGAME_CROSS_COMPILE"] = "TRUE"
        env["PYGAME_ANDROID"] = "TRUE"
        return env


recipe = Pygame2Recipe()
