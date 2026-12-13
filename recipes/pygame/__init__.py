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
				txt = txt.replace('pg_HasSSE_NEON()', '0')
				with open(fpath, 'w', encoding='utf-8') as f:
					f.write(txt)

		# Добавляем заглушки для SSE2-символов прямо в конец alphablit.c,
		# чтобы линковщик и dlopen на телефоне гарантированно их нашли
		alphablit_c = os.path.join(build_dir, 'src_c', 'alphablit.c')
		if os.path.exists(alphablit_c):
			with open(alphablit_c, 'r', encoding='utf-8', errors='ignore') as f:
				code = f.read()
			stub = """
void alphablit_alpha_sse2_argb_surf_alpha(SDL_Surface *src, SDL_Rect *srcrect, SDL_Surface *dst, SDL_Rect *dstrect, SDL_Surface *alpha_surf) {}
void alphablit_alpha_sse2_argb_noalpha(SDL_Surface *src, SDL_Rect *srcrect, SDL_Surface *dst, SDL_Rect *dstrect) {}
"""
			if 'alphablit_alpha_sse2_argb_surf_alpha(' not in code:
				code += stub
				with open(alphablit_c, 'w', encoding='utf-8') as f:
					f.write(code)

		super().build_arch(arch)

recipe = PygameRecipe()

