import pygame
import random
from Assets import farmland_image, wet_texture, plant_images, seed_types
from Sound import play_sound
from Functions import destroy_object
from Globals import win
from Config import Settings
from Classes.Object import Object
from Classes.Particle import Particle
from TooltipSystem import TooltipSystem
from Translator import t

farmland_sprite_cache = {}

FARMLAND_NEIGHBOR_BITS = (
	(0, 128, 1),    # Верх
	(128, 0, 2),    # Право
	(0, -128, 4),   # Низ
	(-128, 0, 8)    # Лево
)

class Farmland:

	def __init__(self, X, Y, world):

		self.x = X
		self.y = Y

		self.neigbords = []
		self.rect = pygame.Rect(self.x - 64, self.y - 64, 128, 128)
		self.border_color = (82, 39, 49)
		self.base_image = farmland_image
		self.image = self.base_image
		self.mask = 0
		self.image = self._get_masked_sprite()
		self.plant = None
		self.plant_growth_stage = 0
		self.grow_timer = 0
		self.watered = False
		self.update_neighbors(world)

	def update_neighbors(self, world):
		mask = 0
		for dx, dy, bit in FARMLAND_NEIGHBOR_BITS:
			nx, ny = self.x + dx, self.y + dy
			chunk = world.chunk_manager.get_chunk_at(nx, ny)
			# Проверяем, есть ли сосед и совпадает ли его тип
			if chunk is not None and (nx, ny) in chunk.farmlands:
				mask |= bit

		self.mask = mask
		self.image = self._get_masked_sprite()

	def _get_masked_sprite(self):
		if self.mask not in farmland_sprite_cache:
			surf = self.base_image.copy()
			# Если бита НЕТ (соседа нет или он другого типа) — рисуем линию 1px
			if not (self.mask & 1):  # Верх
				pygame.draw.line(surf, self.border_color, (0, 3), (128, 3), 8)
			if not (self.mask & 2):  # Право
				pygame.draw.line(surf, self.border_color, (124, 0), (124, 128), 8)
			if not (self.mask & 4):  # Низ
				pygame.draw.line(surf, self.border_color, (0, 123), (128, 123), 8)
			if not (self.mask & 8):  # Лево
				pygame.draw.line(surf, self.border_color, (3, 0), (3, 128), 8)
			farmland_sprite_cache[self.mask] = surf
		return farmland_sprite_cache[self.mask]

	def main(self, dt, game):

		world_rect = game.world_rect_to_screen(self.x - 64, self.y + 64, 128, 128)
		if pygame.Rect(world_rect).collidepoint((game.mouse_x, game.mouse_y)):
			game.tooltip.set(
				title="Farmland",
				subtitle=f"Plant {self.plant}",
				hint=t("[RMB] ") + t("Interact with the farmland"),
				priority=TooltipSystem.PRIORITY_OBJECT
			)
			if game.release_r:
				self.handle_click(game)
		win.blit(self.image, game.world_to_screen(self.x, self.y, 256, 256))
		if self.watered:
			win.blit(wet_texture, game.world_to_screen(self.x, self.y, 256, 256))
		if self.plant is not None:
			win.blit(plant_images[self.plant][self.plant_growth_stage], game.world_to_screen(self.x, self.y, 256, 256))
			if self.plant_growth_stage != 3:
				self.grow_timer -= dt
			if self.grow_timer <= 0:
				self.plant_growth_stage += 1
				self.grow_timer = random.randint(250, 350)
				if self.plant_growth_stage == 2 and not self.watered:
					self.plant_growth_stage = 3
		if Settings["Display"]["Display hitboxes"]:
			pygame.draw.rect(win, (0, 0, 0), world_rect, 3)
		
	def handle_click(self, game):

		slot = game.inventory.whole_inventory[game.inventory.changed_slot]
		if self.plant is None:
			if slot is not None and slot.name in seed_types:
				self.plant = seed_types[slot.name]
				game.inventory.reduce()
				self.grow_timer = random.randint(250, 350)
		elif self.plant_growth_stage == 1:
			if slot is not None and slot.name == "Water bucket":
				game.inventory.reduce()
				game.inventory.increate("Water bucket")
				self.watered = True
				play_sound("Watering plants ", 2)
		elif self.plant_growth_stage == 2:
			destroy_object(plant_images[self.plant][self.plant_growth_stage], self.x - 64, self.y + 64, game.world, Particle)
			for _ in range(random.randint(1, 3)):
				rand_x, rand_y = self.x - 64 + random.randint(-64, 64), self.y + 64 + random.randint(-64, 64)
				game.world.chunk_manager.get_chunk_at(rand_x, rand_y).items.append(Object(self.plant, rand_x, rand_y, f"Images/Items/{self.plant}.png", pickable=True))
			self.plant = None
			self.plant_growth_stage = 0
			self.watered = False
		elif self.plant_growth_stage == 3:
			destroy_object(plant_images[self.plant][self.plant_growth_stage], self.x - 64, self.y + 64, game.world, Particle)
			self.plant = None
			self.plant_growth_stage = 0

		if slot is not None and slot.name == "Stone shovel":
			play_sound("Dirt")
			del game.world.chunk_manager.get_chunk_at(self.x, self.y).farmlands[(self.x, self.y)]
			for dx, dy, _ in FARMLAND_NEIGHBOR_BITS:
				n_pos = (self.x + dx, self.y + dy)
				if n_pos in game.world.visible_farmlands:
					game.world.visible_farmlands[n_pos].update_neighbors(game.world)
	
	def __getstate__(self):
		
		state = self.__dict__.copy()
		del state["base_image"]
		del state["image"]
		rect = state["rect"]
		state["rect"] = (rect[0], rect[1], rect[2], rect[3])
		return state

	def __setstate__(self, state):
		
		self.__dict__.update(state)
		self.base_image = farmland_image
		self.image = self._get_masked_sprite()
		self.rect = pygame.Rect(state["rect"][0], state["rect"][1], state["rect"][2], state["rect"][3])

