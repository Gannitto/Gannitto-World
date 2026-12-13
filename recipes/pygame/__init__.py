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

		# 1. Вырезаем вызов SSE2 в alphablit.c и simd_blitters.h прямо перед компиляцией
		for rel_path in ['src_c/simd_blitters.h', 'src_c/alphablit.c', 'Setup']:
			fpath = os.path.join(build_dir, rel_path)
			if os.path.exists(fpath):
				with open(fpath, 'r', encoding='utf-8', errors='ignore') as f:
					txt = f.read()
				txt = txt.replace('HAVE_IMMINTRIN_H', 'NO_IMMINTRIN_H')
				txt = txt.replace('__SSE2__', 'NO_SSE2')
				txt = txt.replace('pg_HasSSE2()', '0')
				txt = txt.replace('src_c/simd_blitters_sse2.c', '')
				txt = txt.replace('-msse2', '')
				with open(fpath, 'w', encoding='utf-8') as f:
					f.write(txt)

		# 2. На случай если макрос пришел из заголовков config/pyconfig:
		# заменяем все функции alphablit_*_sse2_* в alphablit.c на обычные C-версии
		alphablit_c = os.path.join(src_c, 'alphablit.c')
		if os.path.exists(alphablit_c):
			with open(alphablit_c, 'r', encoding='utf-8', errors='ignore') as f:
				code = f.read()
			code = code.replace('alphablit_alpha_sse2_argb_surf_alpha', 'alphablit_alpha_argb_surf_alpha')
			code = code.replace('alphablit_alpha_sse2_argb_noalpha', 'alphablit_alpha_argb_noalpha')
			with open(alphablit_c, 'w', encoding='utf-8') as f:
				f.write(code)

		super().build_arch(arch)


recipe = PygameRecipe()

