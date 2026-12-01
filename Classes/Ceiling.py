import pygame
from collections import deque
from Assets import tile_images, tile_colors
from Functions import create_ceiling_particle, destroy_object
from Globals import win
from Classes.Object import Object
from Classes.Particle import Particle

TILE_SIZE = 64
MAX_SUPPORT_DISTANCE = 4  # Максимальный отступ от опоры (в плитках)

CEILING_NEIGHBOR_BITS = (
	(0, TILE_SIZE, 1),    # Верх
	(TILE_SIZE, 0, 2),    # Право
	(0, -TILE_SIZE, 4),   # Низ
	(-TILE_SIZE, 0, 8)    # Лево
)

ceiling_sprite_cache = {}

def update_ceilings_collapse(game, start_positions):
	visited = set()
	queue = deque()

	# 1. Собираем весь связанный кластер потолков вокруг сломанной стены
	for pos in start_positions:
		chunk = game.world.chunk_manager.get_chunk_at(*pos)
		if chunk and pos in chunk.ceilings and pos not in visited:
			visited.add(pos)
			queue.append(pos)

	while queue:
		cx, cy = queue.popleft()
		for dx, dy, _ in CEILING_NEIGHBOR_BITS:
			nx, ny = cx + dx, cy + dy
			if (nx, ny) not in visited:
				chunk = game.world.chunk_manager.get_chunk_at(nx, ny)
				if chunk and (nx, ny) in chunk.ceilings:
					visited.add((nx, ny))
					queue.append((nx, ny))

	# 2. Сбрасываем дистанции и ищем прямые опоры в найденном кластере
	bfs_queue = deque()
	for pos in visited:
		chunk = game.world.chunk_manager.get_chunk_at(*pos)
		ceiling = chunk.ceilings[pos]
		if ceiling.has_direct_support(game.world):
			ceiling.distance = 0
			bfs_queue.append(pos)
		else:
			ceiling.distance = MAX_SUPPORT_DISTANCE + 1

	# 3. Распространяем дистанцию от опор (алгоритм BFS)
	while bfs_queue:
		cx, cy = bfs_queue.popleft()
		curr_dist = game.world.chunk_manager.get_chunk_at(cx, cy).ceilings[(cx, cy)].distance
		for dx, dy, _ in CEILING_NEIGHBOR_BITS:
			nx, ny = cx + dx, cy + dy
			if (nx, ny) in visited:
				n_ceiling = game.world.chunk_manager.get_chunk_at(nx, ny).ceilings[(nx, ny)]
				if n_ceiling.distance > curr_dist + 1:
					n_ceiling.distance = curr_dist + 1
					bfs_queue.append((nx, ny))

	# 4. Обрушиваем потолки, у которых distance > MAX_SUPPORT_DISTANCE
	collapsed = []
	for pos in visited:
		chunk = game.world.chunk_manager.get_chunk_at(*pos)
		ceiling = chunk.ceilings[pos]
		if ceiling.distance > MAX_SUPPORT_DISTANCE:
			# Эффект разрушения и выпадение предмета
			destroy_object(ceiling.image, ceiling.x, ceiling.y, game.world, Particle)
			game.world.particles.append(create_ceiling_particle(Object, Particle, game, ceiling))
			# chunk.items.append(Object(
			# 	ceiling.ceiling_type, 
			# 	ceiling.x, 
			# 	ceiling.y, 
			# 	f"Images/Items/{ceiling.ceiling_type}.png", 
			# 	pickable=True
			# ))
			
			# Убираем тень с карты освещения (как при работе долотом)
			tile_x = int(pos[0] // TILE_SIZE)
			tile_y = int(pos[1] // TILE_SIZE) - 3
			local_x = tile_x - (chunk.x * 2048 // TILE_SIZE)
			local_y = tile_y - (chunk.y * 2048 // TILE_SIZE)
			if (local_x, local_y) in chunk.shadow_map:
				chunk.shadow_map[(local_x, local_y)] += 6
				if chunk.shadow_map[(local_x, local_y)] >= 16:
					del chunk.shadow_map[(local_x, local_y)]

			del chunk.ceilings[pos]
			collapsed.append(pos)

	# 5. Обновляем границы (маски) у оставшихся соседних потолков
	for pos in visited:
		if pos not in collapsed:
			chunk = game.world.chunk_manager.get_chunk_at(*pos)
			if chunk and pos in chunk.ceilings:
				chunk.ceilings[pos].update_support_and_neighbors(game.world)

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
		if not game.player.under_ceiling:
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

