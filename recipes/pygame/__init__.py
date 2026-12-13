from pythonforandroid.recipes.pygame import Pygame2Recipe as BasePygameRecipe
import os


class PygameRecipe(BasePygameRecipe):
	version = '2.6.1'
	url = "https://" + "https://github.com" + "pygame/pygame/archive/refs/tags/{version}.tar.gz"
	patches = []

	def prebuild_arch(self, arch):
		super().prebuild_arch(arch)
		build_dir = self.get_build_dir(arch.arch)
		src_c = os.path.join(build_dir, 'src_c')

		# Проходим по всем C/H файлам в src_c и отключаем компиляцию SSE2-веток
		if os.path.exists(src_c):
			for fname in os.listdir(src_c):
				if fname.endswith(('.c', '.h')) and 'sse2' not in fname:
					fpath = os.path.join(src_c, fname)
					with open(fpath, 'r', encoding='utf-8', errors='ignore') as f:
						txt = f.read()
					if 'alphablit_alpha_sse2' in txt or 'HAVE_IMMINTRIN_H' in txt:
						txt = txt.replace('HAVE_IMMINTRIN_H', 'NO_IMMINTRIN_H')
						txt = txt.replace('__SSE2__', 'NO_SSE2')
						txt = txt.replace('pg_HasSSE2()', '0')
						with open(fpath, 'w', encoding='utf-8') as f:
							f.write(txt)


recipe = PygameRecipe()

