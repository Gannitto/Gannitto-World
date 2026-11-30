import pygame
from Assets import tile_images, tile_colors
from Globals import win

TILE_SIZE = 64
MAX_SUPPORT_DISTANCE = 4  # Максимальный отступ от опоры (в плитках)

CEILING_NEIGHBOR_BITS = (
	(0, TILE_SIZE, 1),    # Верх
	(TILE_SIZE, 0, 2),    # Право
	(0, -TILE_SIZE, 4),   # Низ
	(-TILE_SIZE, 0, 8)    # Лево
)

ceiling_sprite_cache = {}

class Ceiling:
	def __init__(self, world, ceiling_type: str, X: int, Y: int):
		self.x = X
		self.y = Y
		self.ceiling_type = ceiling_type
		self.base_image = tile_images[ceiling_type]
		self.border_color = tile_colors[ceiling_type]
		self.mask = 0
		self.distance = MAX_SUPPORT_DISTANCE + 1  # По умолчанию без опоры
		self.image = self.base_image
		self.update_support_and_neighbors(world)

	def has_direct_support(self, world) -> bool:
		"""Проверяет, есть ли прямо под этой плиткой стена или укрепление."""
		# 1. Проверяем стены (стены у вас имеют сетку 256x256 с центром +128)
		wall_x = (self.x // 256) * 256 + 128
		wall_y = (self.y // 256) * 256 + 128
		chunk = world.chunk_manager.get_chunk_at(wall_x, wall_y)
		if chunk and (wall_x, wall_y) in chunk.walls:
			return True

		# 2. Проверяем укрепления / столбы (объекты с флагом is_support)
		if chunk:
			for obj in chunk.objects:
				if getattr(obj, "is_support", False):
					if abs(obj.x - self.x) < TILE_SIZE and abs(obj.y - self.y) < TILE_SIZE:
						return True
		return False

	def calculate_distance(self, world) -> int:
		"""Вычисляет расстояние до ближайшей опоры."""
		if self.has_direct_support(world):
			return 0

		min_neighbor_dist = MAX_SUPPORT_DISTANCE + 1
		for dx, dy, _ in CEILING_NEIGHBOR_BITS:
			nx, ny = self.x + dx, self.y + dy
			chunk = world.chunk_manager.get_chunk_at(nx, ny)
			if chunk and (nx, ny) in chunk.ceilings:
				neighbor_dist = chunk.ceilings[(nx, ny)].distance
				if neighbor_dist < min_neighbor_dist:
					min_neighbor_dist = neighbor_dist

		return min_neighbor_dist + 1

	def update_support_and_neighbors(self, world):
		self.distance = self.calculate_distance(world)
		mask = 0
		for dx, dy, bit in CEILING_NEIGHBOR_BITS:
			nx, ny = self.x + dx, self.y + dy
			chunk = world.chunk_manager.get_chunk_at(nx, ny)
			if chunk and (nx, ny) in chunk.ceilings:
				if chunk.ceilings[(nx, ny)].ceiling_type == self.ceiling_type:
					mask |= bit

		self.mask = mask
		self.image = self._get_masked_sprite()

	def _get_masked_sprite(self):
		key = (self.ceiling_type, self.mask)
		if key not in ceiling_sprite_cache:
			surf = self.base_image.copy().convert_alpha()
			if not (self.mask & 1):  # Верх
				pygame.draw.line(surf, self.border_color, (0, 3), (TILE_SIZE, 3), 6)
			if not (self.mask & 2):  # Право
				pygame.draw.line(surf, self.border_color, (TILE_SIZE - 4, 0), (TILE_SIZE - 4, TILE_SIZE), 6)
			if not (self.mask & 4):  # Низ
				pygame.draw.line(surf, self.border_color, (0, TILE_SIZE - 4), (TILE_SIZE, TILE_SIZE - 4), 6)
			if not (self.mask & 8):  # Лево
				pygame.draw.line(surf, self.border_color, (3, 0), (3, TILE_SIZE), 6)
			ceiling_sprite_cache[key] = surf
		return ceiling_sprite_cache[key]

	def main(self, game):
		# Если игрок рядом или под потолком — делаем крышу полупрозрачной
		is_player_under = abs(game.player.x - self.x) < TILE_SIZE * 5 and abs(game.player.y - self.y) < TILE_SIZE * 5
		if is_player_under:
			temp_img = self.image.copy()
			temp_img.set_alpha(80)
			win.blit(temp_img, game.world_to_screen(self.x, self.y, TILE_SIZE, TILE_SIZE))
		else:
			win.blit(self.image, game.world_to_screen(self.x, self.y, TILE_SIZE, TILE_SIZE))

	def __getstate__(self):
		state = self.__dict__.copy()
		del state["base_image"]
		del state["image"]
		return state

	def __setstate__(self, state):
		self.__dict__.update(state)
		self.base_image = tile_images[self.ceiling_type]
		self.image = self._get_masked_sprite()

