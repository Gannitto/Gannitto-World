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

		# 1. Вырезаем вызов SSE2 в C/H файлах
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

		# 2. Добавляем src_c/alphablit.c в шаблон Setup.SDL2.in, из которого p4a генерит Setup
		for tpl in ['buildconfig/Setup.SDL2.in', 'Setup.in', 'Setup']:
			fpath = os.path.join(build_dir, tpl)
			if os.path.exists(fpath):
				with open(fpath, 'r', encoding='utf-8', errors='ignore') as f:
					setup_txt = f.read()
				if 'src_c/alphablit.c' not in setup_txt:
					setup_txt = setup_txt.replace(
						'src_c/surface.c',
						'src_c/surface.c src_c/alphablit.c'
					)
				with open(fpath, 'w', encoding='utf-8') as f:
					f.write(setup_txt)

		super().build_arch(arch)


recipe = PygameRecipe()


