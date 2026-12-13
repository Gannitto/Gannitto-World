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

		# 1. Отключаем x86 SSE2/AVX2 ветки в C/H файлах
		for rel_path in ['src_c/simd_blitters.h', 'src_c/alphablit.c', 'src_c/surface.c']:
			fpath = os.path.join(build_dir, rel_path)
			if os.path.exists(fpath):
				with open(fpath, 'r', encoding='utf-8', errors='ignore') as f:
					txt = f.read()
				txt = txt.replace('HAVE_IMMINTRIN_H', 'NO_IMMINTRIN_H')
				txt = txt.replace('__SSE2__', 'NO_SSE2')
				txt = txt.replace('pg_HasSSE2()', '0')
				txt = txt.replace('alphablit_alpha_sse2_argb_surf_alpha', 'alphablit_alpha_argb_surf_alpha')
				txt = txt.replace('alphablit_alpha_sse2_argb_noalpha', 'alphablit_alpha_argb_noalpha')
				with open(fpath, 'w', encoding='utf-8') as f:
					f.write(txt)

		# 2. Включаем alphablit.c напрямую в surface.c, чтобы он точно скомпилировался в surface.so
		surface_c = os.path.join(build_dir, 'src_c', 'surface.c')
		if os.path.exists(surface_c):
			with open(surface_c, 'r', encoding='utf-8', errors='ignore') as f:
				s_txt = f.read()
			if '#include "alphablit.c"' not in s_txt:
				s_txt += '\n#include "alphablit.c"\n'
				with open(surface_c, 'w', encoding='utf-8') as f:
					f.write(s_txt)

		super().build_arch(arch)


recipe = PygameRecipe()

