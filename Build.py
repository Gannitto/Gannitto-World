import pygame
from Assets import select_images, wall_types, door_types, floor_types, ceiling_types
from Functions import check_collision, win_fill
from Sound import play_sound
from Globals import path, Width, Height, win
from Classes import Object, Sign, Wall, Farmland, Wire, Lever, Motherboard, RandomBox, LightObject, Floor, Ceiling

objects_templates = {
	"Table": Object("Table", 0, 0, "Images/Objects/Table.png", (256, 256), is_solid=True, breakable=True, strength=100, drop_items=(("Table", 1, 1),), preferred_tool="Axe"),
	"Dark wood table": Object("Bark wood table", 0, 0, "Images/Objects/Dark wood table.png", (256, 256), is_solid=True, breakable=True, strength=100, drop_items=(("Dark wood table", 1, 1),), preferred_tool="Axe"),
	"Birch wood table": Object("Birch wood table", 0, 0, "Images/Objects/Birch wood table.png", (256, 256), is_solid=True, breakable=True, strength=100, drop_items=(("Birch wood table", 1, 1),), preferred_tool="Axe"),
	"Spruce wood table": Object("Spruce wood table", 0, 0, "Images/Objects/Spruce wood table.png", (256, 256), is_solid=True, breakable=True, strength=100, drop_items=(("Spruce wood table", 1, 1),), preferred_tool="Axe"),
	"Wall table": Object("Wall table", 0, 0, "Images/Objects/Wall table.png", (256, 256), special_flags=1, is_solid=True, breakable=True, strength=100, drop_items=(("Wall table", 1, 1),), preferred_tool="Axe"),
	"Furnace": Object("Furnace", 0, 0, "Images/Items/Furnace.png", (256, 256), special_flags=1, is_solid=True, breakable=True, strength=200, drop_items=(("Furnace", 1, 1),), preferred_tool="Pickaxe"),
	"Punch": Object("Punch", 0, 0, "Images/Objects/Punch 1.png", (256, 256), is_solid=True, breakable=True, strength=100, drop_items=(("Punch", 1, 1),), preferred_tool="Axe"),
	"Wooden sign": Sign("Wooden sign", 0, 0, "Images/Objects/Wooden sign.png", (128, 128), is_solid=True, breakable=True, strength=100, drop_items=(("Wooden sign", 1, 1),), preferred_tool="Axe"),
	"Dark wood sign": Sign("Dark wood sign", 0, 0, "Images/Objects/Dark wood sign.png", (128, 128), is_solid=True, breakable=True, strength=100, drop_items=(("Dark wood sign", 1, 1),), preferred_tool="Axe"),
	"Birch wood sign": Sign("Birch wood sign", 0, 0, "Images/Objects/Birch wood sign.png", (128, 128), is_solid=True, breakable=True, strength=100, drop_items=(("Birch wood sign", 1, 1),), preferred_tool="Axe"),
	"Spruce wood sign": Sign("Spruce wood sign", 0, 0, "Images/Objects/Spruce wood sign.png", (128, 128), is_solid=True, breakable=True, strength=100, drop_items=(("Spruce wood sign", 1, 1),), preferred_tool="Axe"),
	"Reed": Object("Reed", 0, 0, "Images/Objects/Reed.png", (256, 256), is_solid=True, breakable=True, strength=100, drop_items=(("Reed", 1, 1),)),
	"Cactus": Object("Cactus", 0, 0, "Images/Objects/Cactus.png", (256, 256), is_solid=True, breakable=True, strength=300, drop_items=(("Cactus", 1, 1),)),
	"Torch": LightObject("Torch", 0, 0, "Images/Objects/Torch.png", scale=(64, 64), breakable=True, strength=10, drop_items=(("Torch", 1, 1),)),
	# "Metal pillar": Object("Metal pillar", 0, 0, "Images/Objects/Metal pillar.png", (64, 64), is_solid=True, breakable_by_hammer=True),

}

for image in select_images.values():
	image.set_alpha(70)

def get_grid_position(player, mouse_x, mouse_y, w, h) -> tuple[int, int]:
	"""Вычисляет центральную позицию объекта на мировой сетке на основе координат мыши."""
	world_x = (player.x + mouse_x - Width // 2) // w * w + w // 2 
	world_y = (player.y - mouse_y + Height // 2) // h * h + h // 2
	return world_x, world_y

def draw_select_image(w, h, game, mouse_x, mouse_y):
	"""Отрисовка фантома строящегося объекта."""
	grid_x, grid_y = get_grid_position(game.player, mouse_x, mouse_y, w, h)
	screen_x, screen_y = game.world_to_screen(grid_x, grid_y, w, h)
	
	if (w, h) in select_images:
		win.blit(select_images[(w, h)], (screen_x, screen_y))
	else:
		win_fill(rect=(screen_x, screen_y, w, h))

def draw_select_image_arbitrarily(X, Y, w, h, world_to_screen, world_rect_to_screen):
	if (w, h) in select_images:
		win.blit(select_images[(w, h)], (world_to_screen(X, Y, w, h)))
	else:
		win_fill(rect=world_rect_to_screen(X, Y, w, h))

def try_spend_resources(inventory, slot, amount: int) -> bool:
	if inventory.whole_inventory[slot] is None or inventory.whole_inventory[slot].amount < amount:
		return False
	inventory.whole_inventory[slot].amount -= amount
	if inventory.whole_inventory[slot].amount <= 0:
		inventory.whole_inventory[slot] = None
	return True

def build(
	game,
	size: tuple[int, int],
	item_name: str,
	spawn_callback,
	check_player: bool = True,
	do_check_collision: bool = True
):
	"""
	Универсальная логика строительства.
	размеры size=(w, h)
	spawn_callback — функция вида f(grid_x, grid_y, build_rect), которая размещает объект в мире.
	"""

	item = game.inventory.whole_inventory[game.inventory.changed_slot]
	if item is None or item.name != item_name:
		return None

	w, h = size
	mouse_x, mouse_y = pygame.mouse.get_pos()
	grid_x, grid_y = get_grid_position(game.player, mouse_x, mouse_y, w, h)
	
	# Специфический отступ для стен/дверей и грядок из вашего старого кода
	if item_name in wall_types or item_name in door_types:
		build_rect = pygame.Rect(grid_x - 128, grid_y - 128, w, h)
	elif item_name == "Stone hoe":
		build_rect = pygame.Rect(grid_x - 128, grid_y, w, h)
	else:
		build_rect = pygame.Rect(grid_x - w // 2, grid_y - h // 2, w, h)

	# Проверка коллизий
	if do_check_collision and check_collision(build_rect, game, only_solid=False, check_player=check_player):
		return None

	# Попытка списать ресурс (инструмент Stone hoe не тратится)
	if item_name != "Stone hoe":
		if not try_spend_resources(game.inventory, game.inventory.changed_slot, 1):
			return None

	# Вызов кастомной логики создания конкретного класса
	created_instance = spawn_callback(grid_x, grid_y, build_rect)
	return created_instance
from collections import deque

def recalculate_ceilings_around(world, start_x: int, start_y: int, radius: int = 1024):
	"""Пересчитывает опору всех потолков в радиусе при сносе стены/столба."""
	affected = {}
	
	# 1. Собираем все плитки потолка в зоне поражения и сбрасываем им distance
	for dx in range(-radius, radius + 1, 128):
		for dy in range(-radius, radius + 1, 128):
			cx, cy = start_x + dx, start_y + dy
			chunk = world.chunk_manager.get_chunk_at(cx, cy)
			if chunk and (cx, cy) in chunk.ceilings:
				ceil = chunk.ceilings[(cx, cy)]
				ceil.distance = 999
				affected[(cx, cy)] = ceil

	# 2. Волновой алгоритм (BFS) от оставшихся опор
	queue = deque()
	for pos, ceil in affected.items():
		if ceil.has_direct_support(world):
			ceil.distance = 0
			queue.append(pos)

	while queue:
		cx, cy = queue.popleft()
		curr_dist = affected[(cx, cy)].distance
		for dx, dy, _ in ((0, 128, 1), (128, 0, 2), (0, -128, 4), (-128, 0, 8)):
			npos = (cx + dx, cy + dy)
			if npos in affected and affected[npos].distance > curr_dist + 1:
				affected[npos].distance = curr_dist + 1
				queue.append(npos)

	# 3. Удаляем плитки, оставшиеся без опоры (distance > 4)
	for pos, ceil in affected.items():
		if ceil.distance > 4: # MAX_SUPPORT_DISTANCE
			chunk = world.chunk_manager.get_chunk_at(*pos)
			chunk.ceilings.pop(pos, None)
			# Дропаем предмет обратно в мир
			chunk.items.append(Object(ceil.ceiling_type, pos[0], pos[1], f"Images/Items/{ceil.ceiling_type}.png", pickable=True))
		else:
			ceil.update_support_and_neighbors(world)

def check_build_objects(game, mouse_x, mouse_y):
	"""Проверяет все типы построек при клике."""

	if game.check_windows():
		return None
	item = game.inventory.whole_inventory[game.inventory.changed_slot]
	if not item:
		return None
		
	click = pygame.mouse.get_pressed()[2]
	name = item.name

	# --- 1. ОБЪЕКТЫ ---
	if name in objects_templates:
		obj_template = objects_templates[name]
		draw_select_image(obj_template.w, obj_template.h, game, mouse_x, mouse_y)
		if click:
			def spawn_obj(gx, gy, rect):
				new_object = obj_template.copy()
				new_object.x, new_object.y = gx, gy
				new_object.rect = rect
				chunk = game.world.chunk_manager.get_chunk_at(gx, gy)
				chunk.objects.append(new_object)
				if game.multiplayer:
					game.events.append({"event_type": "object_added", "object": new_object.__getstate__()})
				return new_object
			return build(game, (obj_template.w, obj_template.h), name, spawn_obj)

	# --- 2. СТЕНЫ И ДВЕРИ ---
	elif name in wall_types or name in door_types:
		wall_pos = (game.player.x + mouse_x - Width // 2) // 256 * 256 + 128, (game.player.y - mouse_y + Height // 2) // 256 * 256 + 128
		draw_select_image(256, 256, game, mouse_x, mouse_y)
		if click and wall_pos not in game.world.visible_walls:
			def spawn_wall(gx, gy, rect):
				is_door = name in door_types
				new_wall = Wall(game.world, name, wall_pos[0], wall_pos[1], is_door)
				game.world.chunk_manager.get_chunk_at(*wall_pos).walls[wall_pos] = new_wall
				
				# Обновление соседей
				for n_pos in ((wall_pos[0]-256, wall_pos[1]), (wall_pos[0]+256, wall_pos[1]), (wall_pos[0], wall_pos[1]-256), (wall_pos[0], wall_pos[1]+256)):
					if n_pos in game.world.visible_walls:
						game.world.visible_walls[n_pos].update_neighbors(game.world)
						
				if game.multiplayer:
					game.events.append({"event_type": "wall_added", "wall": new_wall.__getstate__()})
				return new_wall
			return build(game, (256, 256), name, spawn_wall, check_player=True)

	# --- 3. ГРЯДКИ ---
	elif name == "Stone hoe":
		farmland_pos = (game.player.x + mouse_x - Width // 2) // 128 * 128 + 128, (game.player.y - mouse_y + Height // 2) // 128 * 128
		draw_select_image(128, 128, game, mouse_x, mouse_y)
		if click and farmland_pos not in game.world.visible_farmlands:
			def spawn_farmland(gx, gy, rect):
				new_farm = Farmland(farmland_pos[0], farmland_pos[1], game.world)
				game.world.chunk_manager.get_chunk_at(*farmland_pos).farmlands[farmland_pos] = new_farm
				FARMLAND_NEIGHBOR_BITS = (
					(0, 128, 1),    # Верх
					(128, 0, 2),    # Право
					(0, -128, 4),   # Низ
					(-128, 0, 8)    # Лево
				)
				for dx, dy, _ in FARMLAND_NEIGHBOR_BITS:
					n_pos = (farmland_pos[0] + dx, farmland_pos[1] + dy)
					if n_pos in game.world.visible_farmlands:
						game.world.visible_farmlands[n_pos].update_neighbors(game.world)
				if game.multiplayer:
					game.events.append({"event_type": "farmland_added", "farmland_pos": farmland_pos})
				play_sound("Dirt")
				return new_farm
			return build(game, (128, 128), name, spawn_farmland, check_player=False)

	# --- 4. МЕХАНИЗМЫ ---
	elif name in ["Wire", "Lever", "Motherboard", "Random box"]:
		# Для механизмов можно выставить сетку 64x64
		draw_select_image(64, 64, game, mouse_x, mouse_y)
		if click:
			def spawn_mechanism(gx, gy, rect):
				# Проверяем, нет ли уже механизма в этой точке
				mechs = game.world.mechanisms if game.in_motherboard is None else game.in_motherboard.objects
				target_x = (game.player.x + mouse_x - Width // 2) // 64
				target_y = (game.player.y - mouse_y + Height // 2) // 64
				
				for mech in mechs:
					if mech and mech.x == target_x and mech.y == target_y:
						return None # Место занято
				
				if name == "Wire":
					new_mech = Wire(game.player, game.world, mouse_x, mouse_y, game.in_motherboard)
				elif name == "Lever":
					new_mech = Lever(game.player, game.world, mouse_x, mouse_y, None)
				elif name == "Motherboard":
					new_mech = Motherboard(game.player, game.world, mouse_x, mouse_y, None)
				elif name == "Random box":
					new_mech = RandomBox(game.player, game.world, mouse_x, mouse_y, game.in_motherboard)
				
				if game.in_motherboard is None:
					game.world.mechanisms.append(new_mech)
				else:
					idx = (mouse_x - Width // 2 - 300) // 19 + ((mouse_y + Width // 2 - 300) // 19 - 19) * 32
					if 0 <= idx < len(game.in_motherboard.objects):
						game.in_motherboard.objects[idx] = new_mech
				return new_mech
			return build(game, (64, 64), name, spawn_mechanism, check_player=False)

	# --- 5. ПОЛ ---
	elif name in floor_types and game.player.build_floor: # Словарь/список предметов-полов
		floor_pos = get_grid_position(game.player, mouse_x, mouse_y, 64, 64)
		draw_select_image(64, 64, game, mouse_x, mouse_y)
		
		if click and floor_pos not in game.world.visible_floors:
			def spawn_floor(gx, gy, rect):
				# Берём текстуру и цвет контура из конфига полов
				new_floor = Floor(game.world, name, floor_pos[0], floor_pos[1])
				game.world.chunk_manager.get_chunk_at(*floor_pos).floors[floor_pos] = new_floor
				
				# Обновляем 4 соседей (если они того же типа — уберут свой край)
				FLOOR_NEIGHBOR_BITS = (
					(0, 64, 1),    # Верх
					(64, 0, 2),    # Право
					(0, -64, 4),   # Низ
					(-64, 0, 8)    # Лево
				)
				for dx, dy, _ in FLOOR_NEIGHBOR_BITS:
					n_pos = (floor_pos[0] + dx, floor_pos[1] + dy)
					if n_pos in game.world.visible_floors:
						game.world.visible_floors[n_pos].update_neighbors(game.world)
				return new_floor
				
			# check_player=False, чтобы можно было класть пол под ногами
			# При этом check_collision внутри build() проверит, нет ли там дерева/камня/стены
			return build(game, (64, 64), name, spawn_floor, check_player=False)

	# --- 6. ПОТОЛКИ ---
	elif name in ceiling_types:
		ceil_pos = get_grid_position(game.player, mouse_x, mouse_y, 64, 64)
		draw_select_image(64, 64, game, mouse_x, mouse_y)

		if click and ceil_pos not in game.world.visible_ceilings:
			# Создаём тестовый экземпляр, чтобы проверить дистанцию до опоры
			temp_ceil = Ceiling(game.world, name, ceil_pos[0], ceil_pos[1])
			if temp_ceil.distance > 4:
				return None  # Слишком далеко от стены или столба

			def spawn_ceiling(gx, gy, rect):
				chunk = game.world.chunk_manager.get_chunk_at(*ceil_pos)
				chunk.ceilings[ceil_pos] = temp_ceil
				# Переводим мировые координаты в тайловые
				tile_x = int(gx // 64)
				tile_y = int(gy // 64) - 3
				# Вычисляем локальные координаты в тайлах внутри чанка
				local_x = tile_x - (chunk.x * 2048 // 64) 
				local_y = tile_y - (chunk.y * 2048 // 64)
				if (local_x, local_y) in chunk.shadow_map:
					chunk.shadow_map[(local_x, local_y)] += 10
				else:
					chunk.shadow_map[(local_x, local_y)] = 10

				for dx, dy in ((0, 64), (64, 0), (0, -64), (-64, 0)):
					n_pos = (ceil_pos[0] + dx, ceil_pos[1] + dy)
					if n_pos in game.world.visible_ceilings:
						game.world.visible_ceilings[n_pos].update_support_and_neighbors(game.world)
				return temp_ceil

			return build(game, (64, 64), name, spawn_ceiling, do_check_collision=False)

	return None

