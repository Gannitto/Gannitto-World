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
		# Сначала запускаем генерацию Setup в базовом рецепте, но если Setup уже есть —
		# добавляем в него src_c/simd_blitters_sse2.c (который на ARM64 использует sse2neon.h)
		build_dir = self.get_build_dir(arch.arch)
		for fname in ['Setup', 'Setup.in', 'buildconfig/Setup.SDL2.in']:
			fpath = os.path.join(build_dir, fname)
			if os.path.exists(fpath):
				with open(fpath, 'r', encoding='utf-8', errors='ignore') as f:
					txt = f.read()
				if 'src_c/simd_blitters_sse2.c' not in txt:
					txt = txt.replace('src_c/alphablit.c', 'src_c/alphablit.c src_c/simd_blitters_sse2.c')
					with open(fpath, 'w', encoding='utf-8') as f:
						f.write(txt)
		super().build_arch(arch)

recipe = PygameRecipe()


