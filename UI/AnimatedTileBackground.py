import pygame
import time
from Config import menu_color_light, menu_color_medium, menu_color_dingy, Width, Height

class AnimatedTileBackground:
	"""Бесшовный анимированный пиксельный фон с кэшированием"""

	def __init__(self, tile_size: int = 64, speed_x: float = 18.0, speed_y: float = 12.0, tile_image: pygame.Surface = None):
		self.tile_size = tile_size
		self.speed_x = speed_x
		self.speed_y = speed_y
		self.custom_tile = tile_image
		
		self._cached_surface = None
		self._cached_size = (0, 0)
		self._cached_colors = None

	def _create_procedural_tile(self) -> pygame.Surface:
		"""Генерирует процедурный пиксельный тайл (кирпичики / сетка чертежа) в цветах темы"""
		s = self.tile_size
		surf = pygame.Surface((s, s))
		surf.fill(menu_color_light)

		# Пиксельный шаг (имитация крупного пикселя 4x4)
		px = max(2, s // 16)

		# Subtle-узор: перекрестия и пиксельные точки в углах
		pygame.draw.rect(surf, menu_color_medium, (0, 0, s, px))
		pygame.draw.rect(surf, menu_color_medium, (0, 0, px, s))

		# Декоративные пиксельные вкрапления внутри тайла
		mid = s // 2
		pygame.draw.rect(surf, menu_color_medium, (mid - px, mid, px * 3, px))
		pygame.draw.rect(surf, menu_color_medium, (mid, mid - px, px, px * 3))
		pygame.draw.rect(surf, menu_color_dingy, (px * 3, px * 3, px, px))
		pygame.draw.rect(surf, menu_color_dingy, (mid + px * 3, mid + px * 3, px, px))

		return surf

	def _rebuild_cache(self, w: int, h: int):

		tile = self.custom_tile if self.custom_tile is not None else self._create_procedural_tile()
		tile.set_alpha(60)
		ts = tile.get_width()
		self.tile_size = ts

		# Делаем поверхность с запасом на 1 тайл по ширине и высоте для бесшовного сдвига
		cols = (w // ts) + 3
		rows = (h // ts) + 3
		self._cached_surface = pygame.Surface((cols * ts, rows * ts)).convert()

		for gx in range(cols):
			for gy in range(rows):
				self._cached_surface.blit(tile, (gx * ts, gy * ts))

		self._cached_size = (w, h)
		self._cached_colors = (tuple(menu_color_light), tuple(menu_color_medium), tuple(menu_color_dingy))

	def draw(self, surface: pygame.Surface):
		w, h = surface.get_size()
		current_colors = (tuple(menu_color_light), tuple(menu_color_medium), tuple(menu_color_dingy))

		# Перестраиваем кэш только если изменилось разрешение или пользователь поменял цвета в настройках
		if self._cached_surface is None or self._cached_size != (w, h) or self._cached_colors != current_colors:
			self._rebuild_cache(w, h)

		now = time.time()
		offset_x = int((now * self.speed_x) % self.tile_size) - self.tile_size
		offset_y = int((now * self.speed_y) % self.tile_size) - self.tile_size

		surface.blit(self._cached_surface, (offset_x, offset_y))

