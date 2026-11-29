import pygame
from Assets import floor_images, floor_colors
from Globals import win

# (dx, dy, bit_weight) — шаг сетки 64 пикселя
FLOOR_NEIGHBOR_BITS = (
	(0, 64, 1),    # Верх
	(64, 0, 2),    # Право
	(0, -64, 4),   # Низ
	(-64, 0, 8)    # Лево
)

# Кэш готовых картинок: {(floor_type, mask): Surface}
floor_sprite_cache = {}

class Floor:
	def __init__(self, world, floor_type: str, X: int, Y: int):
		self.x = X
		self.y = Y
		self.floor_type = floor_type
		self.base_image = floor_images[floor_type]
		self.border_color = floor_colors[floor_type]
		self.mask = 0
		self.image = self.base_image
		self.update_neighbors(world)

	def update_neighbors(self, world):
		mask = 0
		for dx, dy, bit in FLOOR_NEIGHBOR_BITS:
			nx, ny = self.x + dx, self.y + dy
			chunk = world.chunk_manager.get_chunk_at(nx, ny)
			# Проверяем, есть ли сосед и совпадает ли его тип
			if chunk is not None and (nx, ny) in chunk.floors:
				if chunk.floors[(nx, ny)].floor_type == self.floor_type:
					mask |= bit

		self.mask = mask
		self.image = self._get_masked_sprite()

	def _get_masked_sprite(self):
		key = (self.floor_type, self.mask)
		if key not in floor_sprite_cache:
			surf = self.base_image.copy()
			# Если бита НЕТ (соседа нет или он другого типа) — рисуем линию 1px
			if not (self.mask & 1):  # Верх
				pygame.draw.line(surf, self.border_color, (0, 3), (64, 3), 8)
			if not (self.mask & 2):  # Право
				pygame.draw.line(surf, self.border_color, (60, 0), (60, 64), 8)
			if not (self.mask & 4):  # Низ
				pygame.draw.line(surf, self.border_color, (0, 60), (64, 60), 8)
			if not (self.mask & 8):  # Лево
				pygame.draw.line(surf, self.border_color, (3, 0), (3, 64), 8)
			floor_sprite_cache[key] = surf
		return floor_sprite_cache[key]

	def main(self, game):
		win.blit(self.image, game.world_to_screen(self.x, self.y, 64, 64))

	def __getstate__(self):
		
		state = self.__dict__.copy()
		del state["base_image"]
		del state["image"]
		return state

	def __setstate__(self, state):
		
		self.__dict__.update(state)
		self.base_image = floor_images[self.floor_type]
		self.image = self._get_masked_sprite()

