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

	def prebuild_arch(self, arch):
		super().prebuild_arch(arch)
		build_dir = self.get_build_dir(arch.arch)

		# 1. Отключаем SSE2 в simd_blitters.h, чтобы alphablit.c не ссылался на x86 функции
		simd_header = os.path.join(build_dir, 'src_c', 'simd_blitters.h')
		if os.path.exists(simd_header):
			with open(simd_header, 'r', encoding='utf-8') as f:
				content = f.read()
			content = content.replace('HAVE_IMMINTRIN_H', 'DISABLED_HAVE_IMMINTRIN_H')
			content = content.replace('__SSE2__', 'DISABLED_SSE2')
			with open(simd_header, 'w', encoding='utf-8') as f:
				f.write(content)

		# 2. Убираем simd_blitters_sse2.c и флаги -msse2 из сгенерированного Setup
		setup_file = os.path.join(build_dir, 'Setup')
		if os.path.exists(setup_file):
			with open(setup_file, 'r', encoding='utf-8') as f:
				setup_txt = f.read()
			setup_txt = setup_txt.replace('src_c/simd_blitters_sse2.c', '')
			setup_txt = setup_txt.replace('-msse2', '')
			with open(setup_file, 'w', encoding='utf-8') as f:
				f.write(setup_txt)


recipe = PygameRecipe()


