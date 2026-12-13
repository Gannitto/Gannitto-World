from pythonforandroid.recipes.pygame import Pygame2Recipe as BasePygameRecipe
import os


class PygameRecipe(BasePygameRecipe):
	version = '2.6.1'
	url = "".join([
		"https://",
		"https://github.com",
		"pygame/pygame/archive/refs/tags/{version}.tar.gz",
	])
	patches = []

	def build_arch(self, arch):
		build_dir = self.get_build_dir(arch.arch)
		src_c = os.path.join(build_dir, 'src_c')

		# 1. Отключаем x86 SSE2/AVX2 ветки в C/H файлах
		for rel_path in ['src_c/simd_blitters.h', 'src_c/alphablit.c']:
			fpath = os.path.join(build_dir, rel_path)
			if os.path.exists(fpath):
				with open(fpath, 'r', encoding='utf-8', errors='ignore') as f:
					txt = f.read()
				txt = txt.replace('HAVE_IMMINTRIN_H', 'NO_IMMINTRIN_H')
				txt = txt.replace('__SSE2__', 'NO_SSE2')
				txt = txt.replace('pg_HasSSE2()', '0')
				with open(fpath, 'w', encoding='utf-8') as f:
					f.write(txt)

		# 2. Добавляем src_c/alphablit.c в сборку модуля surface в Setup
		setup_file = os.path.join(build_dir, 'Setup')
		if os.path.exists(setup_file):
			with open(setup_file, 'r', encoding='utf-8', errors='ignore') as f:
				setup_txt = f.read()
			if 'src_c/alphablit.c' not in setup_txt:
				setup_txt = setup_txt.replace(
					'src_c/surface.c',
					'src_c/surface.c src_c/alphablit.c'
				)
			setup_txt = setup_txt.replace('src_c/simd_blitters_sse2.c', '')
			setup_txt = setup_txt.replace('-msse2', '')
			with open(setup_file, 'w', encoding='utf-8') as f:
				f.write(setup_txt)

		super().build_arch(arch)


recipe = PygameRecipe()

