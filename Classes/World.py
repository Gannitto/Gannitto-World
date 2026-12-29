import pygame
from itertools import product
from Chunks import ChunkManager
from Assets import biome_textures
from Config import Settings, menu_color_medium, win, Width, Height

class World:

	def __init__(self, game):
		
		from Classes.Object import Object
		self.game = game
		self.chunk_manager = ChunkManager(game, Object)
		self.current_cave = None

		self.visible_objects = []
		self.visible_items = []
		self.visible_walls = {}
		self.visible_farmlands = {}
		self.visible_floors = {}
		self.visible_ceilings = {}
		self.visible_caves = []

		self.mobs = []
		self.particles = []
		self.mechanisms = []
		self.projectiles = []
		self.backrooms_objects = []
		
	def update(self):

		chunks_to_get = self.chunk_manager.update_visible_chunks(self.game.player.x, self.game.player.y, self.game.multiplayer and self.game.multiplayer_role == "Client")
		if self.game.multiplayer and self.game.multiplayer_role == "Client":
			for chunk_key in chunks_to_get:
				self.game.net._send_packet({"type": "get_chunk", "player_id": self.game.net.player_id, "chunk_key": chunk_key}, self.game.net.host_address)
				self.chunk_manager.chunks_to_get.append(chunk_key)
		# Сборка объектов из загруженных чанков
		self.visible_objects.clear()
		self.visible_items.clear()
		self.visible_walls.clear()
		self.visible_farmlands.clear()
		self.visible_floors.clear()
		self.visible_ceilings.clear()
		self.visible_caves.clear()
		for chunk_key in self.chunk_manager.loaded_chunks:
			chunk = self.chunk_manager.chunks[chunk_key]
			self.visible_objects.extend(chunk.objects)
			self.visible_items.extend(chunk.items)
			self.visible_walls.update(chunk.walls)
			self.visible_farmlands.update(chunk.farmlands)
			self.visible_floors.update(chunk.floors)
			self.visible_ceilings.update(chunk.ceilings)
			self.visible_caves.extend(chunk.caves)

	def render_loaded_chunks(self):
		"""Отрисовка загруженных чанков с их биомами"""
		win_w, win_h = win.get_size()
		half_w = win_w // 2
		half_h = win_h // 2

		for chunk_key in self.chunk_manager.loaded_chunks:
			chunk = self.chunk_manager.chunks.get(chunk_key)
			if chunk and chunk.is_generated:
				bounds = chunk.get_world_bounds()
				
				# Учитываем смещение тайлов на 256px вниз и актуальный размер окна
				if (bounds["x2"] > self.game.player.x - half_w and 
					bounds["x1"] < self.game.player.x + half_w and
					bounds["y2"] > self.game.player.y - half_h - 256 and 
					bounds["y1"] - 256 < self.game.player.y + half_h):
					
					biome_texture = biome_textures.get(chunk.biome)
					if biome_texture:
						offset_x = bounds["x1"] - self.game.player.x + half_w
						offset_y = self.game.player.y - bounds["y1"] + half_h
						
						tiles_per_chunk = 2048 // 256
						for tile_x, tile_y in product(range(tiles_per_chunk), range(tiles_per_chunk)):
							tile_screen_x = offset_x + tile_x * 256
							tile_screen_y = offset_y - tile_y * 256
							if (-256 < tile_screen_x < win_w and 
								-256 < tile_screen_y < win_h):
								win.blit(biome_texture, (tile_screen_x, tile_screen_y))

					if Settings["Display"]["Display chunk boundaries"]:
						pygame.draw.rect(win, menu_color_medium, (bounds["x1"] - self.game.player.x + half_w, self.game.player.y - bounds["y2"] + half_h + 256, 2048, 2048), 5)
					if chunk.transition_image is not None:
						win.blit(chunk.transition_image, (bounds["x1"] - self.game.player.x + half_w, self.game.player.y - bounds["y2"] + half_h + 256))

