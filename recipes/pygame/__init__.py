from pythonforandroid.recipe import CompiledComponentsPythonRecipe
from pythonforandroid.toolchain import shprint
import sh
import os


class PygameRecipe(CompiledComponentsPythonRecipe):
	version = '2.6.1'
	url = 'https://github.com{version}.tar.gz'
	depends = ['sdl2', 'sdl2_image', 'sdl2_mixer', 'sdl2_ttf', 'jpeg', 'png']
	call_hostpython_via_targetpython = False
	install_in_hostpython = False

	def prebuild_arch(self, arch):
		super().prebuild_arch(arch)
		build_dir = self.get_build_dir(arch.arch)
		# Отключаем SSE2/AVX в конфигураторе pygame, чтобы не тянуть x86 функции на ARM64
		config_unix = os.path.join(build_dir, 'buildconfig', 'config_unix.py')
		if os.path.exists(config_unix):
			with open(config_unix, 'r', encoding='utf-8') as f:
				code = f.read()
			code = code.replace("'-msse2'", "''").replace('"-msse2"', '""')
			code = code.replace('avx2 = True', 'avx2 = False').replace('sse2 = True', 'sse2 = False')
			with open(config_unix, 'w', encoding='utf-8') as f:
				f.write(code)

		setup_in = os.path.join(build_dir, 'buildconfig', 'Setup.SDL2.in')
		if os.path.exists(setup_in):
			with open(setup_in, 'r', encoding='utf-8') as f:
				setup_txt = f.read()
			# Убираем компиляцию x86 SSE2 файлов alphablit/simd
			lines = [
				line for line in setup_txt.splitlines()
				if 'sse2' not in line.lower() and 'avx2' not in line.lower() and 'neon' not in line.lower()
			]
			with open(setup_in, 'w', encoding='utf-8') as f:
				f.write('\n'.join(lines) + '\n')

	def get_recipe_env(self, arch):
		env = super().get_recipe_env(arch)
		env['SDL'] = '2'
		env['PYGAME_EXTRA_FLAGS'] = '-D__NO_SSE2__ -DPG_NO_SSE2'
		# Указываем пути к заголовкам и библиотекам SDL2 из bootstrap
		sdl_include = os.path.join(
			self.ctx.bootstrap.build_dir, 'jni', 'SDL', 'include'
		)
		sdl_image_include = os.path.join(
			self.ctx.bootstrap.build_dir, 'jni', 'SDL2_image'
		)
		sdl_mixer_include = os.path.join(
			self.ctx.bootstrap.build_dir, 'jni', 'SDL2_mixer'
		)
		sdl_ttf_include = os.path.join(
			self.ctx.bootstrap.build_dir, 'jni', 'SDL2_ttf'
		)
		env['CFLAGS'] += (
			f' -I{sdl_include} -I{sdl_image_include}'
			f' -I{sdl_mixer_include} -I{sdl_ttf_include}'
			f' -D__NO_SSE2__ -DPG_NO_SSE2'
		)
		return env


recipe = PygameRecipe()

