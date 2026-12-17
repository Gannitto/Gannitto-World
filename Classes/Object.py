import pygame
import random
import time
from Cache import load
from Assets import punch_images
from Functions import crack_surface, destroy_object, text
from Globals import path
from Config import Settings, win, Width, Height
from Classes.Particle import Particle

class Object:

	def __init__(self,
			  name: str,
			  object_x: int,
			  object_y: int,
			  image_path: str,
			  scale: tuple[int, int] = (64, 64),
			  image = None,
			  special_flags: str = None,
			  add_path=True,
			  is_solid=False,
			  rect=(),
			  pickable=False,
			  breakable=False,
			  strength=1,
			  breakable_by_hammer=False,
			  drop_items=(),
			  preferred_tool: str = None):

		"""
		Класс основного объекта игры. Такого, как например дерево.
		Аргументы:
		name - Имя объекта
		object_x - X объекта
		object_y - Y объекта
		image_path - Путь к изображению объекта
		scale - На сколько нужно изменить размер изображения объекта
		image - Изображение объекта
		special_flags - Специальные флаги объекта
		add_path - Добавлять ли путь до папки игры к путю до изображения
		rect - Хитбокс объекта
		pickable - Можно ли подобрать объект
		breakable - Можно ли сломать объект
		strength - Сколько нужно ударов чтобы сломать
		breakable_by_hammer - Можно ли моментально сломать объект молотом
		drop_items - Предметы, которые дропаются из объекта (название, мин количество, макс количество)
		preferred_tool - Инструмент для ломания
		"""

		self.name = name
		self.x = object_x
		self.y = object_y

		if image is None:
			if add_path:
				self.image = load(path + image_path, *scale)
			else:
				self.image = load(image_path, *scale)
		else:
			self.image = pygame.transform.scale(image, (scale[0], scale[1]))

		self.image_path = image_path
		self.w = self.image.get_width()
		self.h = self.image.get_height()
		self.special_flags = special_flags
		self.add_path = add_path
		self.scale = scale
		self.is_solid = is_solid
		self.pickable = pickable
		self.breakable = breakable
		self.max_strength = strength
		self.strength = strength
		self.breakable_by_hammer = breakable_by_hammer
		self.drop_items = drop_items
		self.preferred_tool = preferred_tool

		if rect == ():
			self.rect = pygame.Rect(self.x - self.w / 2, self.y - self.h / 2, self.w, self.h)
		else:
			self.rect = pygame.Rect(rect[0] + self.x, rect[1] + self.y, rect[2], rect[3])
	
	def main(self, game, dt):
		
		player = game.player

		if not game.check_windows() and player.hovered_object is None and self.get_hovered(game):
			player.hovered_object = self
			if self.breakable and pygame.mouse.get_pressed()[0]:

				player.breaking_object = self
				if not player.started_break and game.multiplayer:
					game.events.append({"event_type": "object_started_breaking", "x": self.x, "y": self.y, "name": self.name})
				player.started_break = True
				player.breaking_object_info = (self.x, self.y, self.name)
				if self.damage(game, dt * 100 * self.get_mining_speed(game)):
					pass

		if player.x - Width // 2 - self.w // 2 <= self.x <= player.x + Width // 2 + self.w // 2 and player.y - Height // 2 - self.h // 2 <= self.y <= player.y + Height // 2 + self.h // 2:
			win.blit(self.image, game.world_to_screen(self.x, self.y, self.w, self.h, player))
		if Settings["Display"]["Display hitboxes"]:
			pygame.draw.rect(win, (0, 0, 0), (*game.world_to_screen(self.rect[0] + self.w // 2, self.rect[1] + self.h // 2, self.rect[2], self.rect[3], player), self.rect[2], self.rect[3]), 3)

	def get_mining_speed(self, game) -> float:
		"""Вычисляет множитель скорости ломания объекта в зависимости от предмета в руке"""
		# Если у объекта не задан нужный инструмент, ломаем с базовой скоростью
		if not self.preferred_tool:
			return 1.0

		held_item = game.inventory.whole_inventory[game.inventory.changed_slot]

		# Есть ли предмет в руке и совпадает ли его тип с нужным
		if held_item is not None and getattr(held_item, "tool_type", None) == self.preferred_tool:
			return getattr(held_item, "mining_speed", 1.0) # Возвращаем множитель инструмента

		# Если в руке пусто или другой инструмент (например, кирка вместо топора)
		return 1.0

	def damage(self, game, damage_count):

		self.strength -= damage_count
		self.image = crack_surface(game.world, Particle, self, (self.max_strength - self.strength) // self.max_strength, 8)

		if self.strength < 1:

			destroy_object(self.image, self.x, self.y, game.world, Particle)
			if game.multiplayer:
				game.events.append({"event_type": "object_removed", "x": self.x, "y": self.y, "name": self.name})
			game.world.chunk_manager.get_chunk_at(self.x, self.y).objects.remove(self)
			
			game.statistics["Objects destroyed"] += 1
			for item_name, min_amount, max_amount in self.drop_items:
				for _ in range(random.randint(min_amount, max_amount)):
					rand_x, rand_y = self.x + random.randint(-self.w // 2, self.w // 2), self.y + random.randint(-self.h // 2, self.h // 2)
					game.world.chunk_manager.get_chunk_at(rand_x, rand_y).items.append(Object(item_name, rand_x, rand_y, f"Images/Items/{item_name}.png", pickable=True))
			return True
		return False

	def get_left_pressed(self, game):

		if game.click_l and self.x - game.player.x + Width // 2 - self.image.get_width() // 2 <= game.mouse_x <= self.x - game.player.x + Width // 2 + self.w // 2 and game.player.y - self.y + Height // 2 - self.h // 2 <= game.mouse_y <= game.player.y - self.y + Height // 2 + self.h // 2:
			return True
		else:
			return False

	def get_right_pressed(self, game):

		if game.click_r == 1 and self.x - game.player.x + Width // 2 - self.image.get_width() // 2 <= game.mouse_x <= self.x - game.player.x + Width // 2 + self.w // 2 and game.player.y - self.y + Height // 2 - self.h // 2 <= game.mouse_y <= game.player.y - self.y + Height // 2 + self.h // 2:
			return True
		else:
			return False

	def get_hovered(self, game):
		return pygame.Rect((*game.world_to_screen(self.rect[0] + self.w // 2, self.rect[1] + self.h // 2, self.rect[2], self.rect[3], game.player), self.rect[2], self.rect[3])).collidepoint(pygame.mouse.get_pos())

	def copy(self):
		return Object(self.name, self.x, self.y, self.image_path, self.scale, self.image, self.special_flags, self.add_path, self.is_solid, self.rect, self.is_solid, self.breakable, self.max_strength, self.breakable_by_hammer, self.drop_items, self.preferred_tool)
	
	def __getstate__(self):
		
		state = self.__dict__.copy()
		del state["image"]
		rect = state["rect"]
		state["rect"] = (rect[0], rect[1], rect[2], rect[3])
		return state

	def __setstate__(self, state):
		
		self.__dict__.update(state)
		if self.add_path:
			self.image = load(path + self.image_path, *self.scale)
		else:
			self.image = load(self.image_path, *self.scale)

		self.rect = pygame.Rect(state["rect"][0], state["rect"][1], state["rect"][2], state["rect"][3])
		
class Sign(Object):
	def __init__(self, name: str, object_x: int, object_y: int, image_path: str, scale: tuple[int, int] = (64, 64), image=None, special_flags: str = None, add_path=True, is_solid=False, rect=(), pickable=False, breakable=False, strength=1, breakable_by_hammer=False, drop_items=(), preferred_tool: str = None):
		super().__init__(name, object_x, object_y, image_path, scale, image, special_flags, add_path, is_solid, rect, pickable, breakable, strength, breakable_by_hammer, drop_items, preferred_tool)
		self.text = ""
		self.update_text_surface()

	def open_input_window(self, game):
		game.sign_input = self
		game.input_system.start_input(f"Sign {self.x} {self.y}", Width // 2 + 37, Height // 2 - 416, (0, 0, 0), 80, True, 64, input_text=self.text, max_line_len=14, max_lines=5, allow_new_lines=True)

	def main(self, game, dt):

		player = game.player

		if not game.check_windows() and player.hovered_object is None and self.get_hovered(game):
			player.hovered_object = self
			if self.breakable and pygame.mouse.get_pressed()[0]:

				player.breaking_object = self
				if not player.started_break and game.multiplayer:
					game.events.append({"event_type": "object_started_breaking", "x": self.x, "y": self.y, "name": self.name})
				player.started_break = True
				player.breaking_object_info = (self.x, self.y, self.name)
				if self.damage(game, dt * 100 * self.get_mining_speed(game)):
					pass

		if self.get_hovered(game) and pygame.mouse.get_pressed()[2]:
			self.open_input_window(game)

		if player.x - Width // 2 - self.w // 2 <= self.x <= player.x + Width // 2 + self.w // 2 and player.y - Height // 2 - self.h // 2 <= self.y <= player.y + Height // 2 + self.h // 2:
			win.blit(self.image, game.world_to_screen(self.x, self.y, self.w, self.h, player))
			if self.text:
				win.blit(self.text_image, game.world_to_screen(self.x, self.y, self.w, self.h, player))
		if Settings["Display"]["Display hitboxes"]:
			pygame.draw.rect(win, (0, 0, 0), (*game.world_to_screen(self.rect[0] + self.w // 2, self.rect[1] + self.h // 2, self.rect[2], self.rect[3], player), self.rect[2], self.rect[3]), 3)

	def update_text_surface(self):
		if not self.text:
			self.text_image = None
			return
		self.text_image = text(self.text, 69, 12, (0, 0, 0), 10, True, max_width=128, max_height=128, space_between_strings=2, return_surface=True)

	def copy(self):
		return Sign(self.name, self.x, self.y, self.image_path, self.scale, self.image, self.special_flags, self.add_path, self.is_solid, self.rect, self.is_solid, self.breakable, self.max_strength, self.breakable_by_hammer, self.drop_items, self.preferred_tool)

	def __getstate__(self):
		
		state = self.__dict__.copy()
		del state["image"]
		del state["text_image"]
		rect = state["rect"]
		state["rect"] = (rect[0], rect[1], rect[2], rect[3])
		return state

	def __setstate__(self, state):
		
		self.__dict__.update(state)
		if self.add_path:
			self.image = load(path + self.image_path, *self.scale)
		else:
			self.image = load(self.image_path, *self.scale)
		self.rect = pygame.Rect(state["rect"][0], state["rect"][1], state["rect"][2], state["rect"][3])
		self.update_text_surface()

class LightObject(Object):

	def __init__(self, name: str, object_x: int, object_y: int, image_path: str,
				 light_radius: int = 16, light_brightness: int = 15, falloff_type: str = "linear",
				 scale: tuple[int, int] = (64, 64), image=None, special_flags: str = None,
				 add_path=True, is_solid=False, rect=(), pickable=False,
				 breakable=True, strength=100, breakable_by_hammer=True, drop_items=(), preferred_tool: str = None):
		
		super().__init__(name, object_x, object_y, image_path, scale, image, special_flags,
						 add_path, is_solid, rect, pickable, breakable,
						 strength, breakable_by_hammer, drop_items, preferred_tool)
		
		self.light_radius = light_radius
		self.light_brightness = light_brightness
		self.falloff_type = falloff_type
		self._light_initialized = False # Флаг, чтобы не спамить пересчетом каждый кадр

	def main(self, game, dt):
		# Включаем свет при первом обновлении (сработает и при установке, и при загрузке чанка)
		if not self._light_initialized:
			game.world.chunk_manager.recalculate_lights_around(self.x, self.y, self.light_radius)
			self._light_initialized = True
			
		super().main(game, dt)

	def damage(self, game, damage_count):
		destroyed = super().damage(game, damage_count)
		if destroyed:
			# Объект уже удален из chunk.objects в super().damage(), поэтому надо пересчитать свет без него
			game.world.chunk_manager.recalculate_lights_around(self.x, self.y, self.light_radius)
		return destroyed

	def copy(self):
		return LightObject(self.name, self.x, self.y, self.image_path, self.light_radius,
						   self.light_brightness, self.falloff_type, self.scale, self.image,
						   self.special_flags, self.add_path, self.is_solid,
						   self.rect, self.pickable, self.breakable, self.max_strength,
						   self.breakable_by_hammer, self.drop_items, self.preferred_tool)
class Punch(Object):
	def __init__(self, name: str, object_x: int, object_y: int, image_path: str, scale: tuple[int, int] = (256, 256), image=None, special_flags: str = None, add_path=True, is_solid=False, rect=(), pickable=False, breakable=False, strength=1, breakable_by_hammer=False, drop_items=(), preferred_tool: str = None, occupancy=100):
		super().__init__(name, object_x, object_y, image_path, scale, image, special_flags, add_path, is_solid, rect, pickable, breakable, strength, breakable_by_hammer, drop_items, preferred_tool)
		self.max_occupancy = occupancy
		self.occupancy = 0
		self.images = punch_images

	def main(self, game, dt):

		player = game.player

		if not game.check_windows() and player.hovered_object is None and self.get_hovered(game):
			player.hovered_object = self
			if self.breakable and pygame.mouse.get_pressed()[0]:

				player.breaking_object = self
				if not player.started_break and game.multiplayer:
					game.events.append({"event_type": "object_started_breaking", "x": self.x, "y": self.y, "name": self.name})
				player.started_break = True
				player.breaking_object_info = (self.x, self.y, self.name)
				if self.damage(game, dt * 100 * self.get_mining_speed(game)):
					pass
			if pygame.mouse.get_pressed()[2] and game.inventory.whole_inventory[game.inventory.changed_slot] is not None and game.inventory.whole_inventory[game.inventory.changed_slot].plant:
				self.occupancy = min(self.max_occupancy, self.occupancy + 1)
				self.update_image()
				if self.occupancy >= self.max_occupancy:
					self.image = self.images[1]
				game.inventory.reduce()

		if player.x - Width // 2 - self.w // 2 <= self.x <= player.x + Width // 2 + self.w // 2 and player.y - Height // 2 - self.h // 2 <= self.y <= player.y + Height // 2 + self.h // 2:
			win.blit(self.image, game.world_to_screen(self.x, self.y, self.w, self.h, player))
		if Settings["Display"]["Display hitboxes"]:
			pygame.draw.rect(win, (0, 0, 0), (*game.world_to_screen(self.rect[0] + self.w // 2, self.rect[1] + self.h // 2, self.rect[2], self.rect[3], player), self.rect[2], self.rect[3]), 3)

	def update_image(self):
		self.image = self.images[int(min(self.occupancy, self.max_occupancy - 1) / self.max_occupancy * len(self.images))]

	def copy(self):
		return Punch(self.name, self.x, self.y, self.image_path, self.scale, self.image, self.special_flags, self.add_path, self.is_solid, self.rect, self.is_solid, self.breakable, self.max_strength, self.breakable_by_hammer, self.drop_items, self.preferred_tool)

	def __getstate__(self):
		
		state = self.__dict__.copy()
		del state["image"]
		del state["images"]
		rect = state["rect"]
		state["rect"] = (rect[0], rect[1], rect[2], rect[3])
		return state

	def __setstate__(self, state):
		
		self.__dict__.update(state)
		self.images = punch_images
		self.update_image()
		self.rect = pygame.Rect(state["rect"][0], state["rect"][1], state["rect"][2], state["rect"][3])

