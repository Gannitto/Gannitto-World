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

		for rel_path in ['src_c/simd_blitters.h', 'src_c/alphablit.c']:
			fpath = os.path.join(build_dir, rel_path)
			if os.path.exists(fpath):
				with open(fpath, 'r', encoding='utf-8', errors='ignore') as f:
					txt = f.read()
				txt = txt.replace('HAVE_IMMINTRIN_H', 'NO_IMMINTRIN_H')
				txt = txt.replace('__SSE2__', 'NO_SSE2')
				txt = txt.replace('pg_HasSSE2()', '0')
				# Делаем функции alphablit не-static, чтобы surface.so экспортировал их
				txt = txt.replace('static void\nalphablit_', 'void\nalphablit_')
				txt = txt.replace('static void alphablit_', 'void alphablit_')
				with open(fpath, 'w', encoding='utf-8') as f:
					f.write(txt)

		super().build_arch(arch)

recipe = PygameRecipe()

