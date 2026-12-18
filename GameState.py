import pygame
from Config import Settings, statistics, Width, Height

class GameState:

	def __init__(self):

		self.difficulty = "norm"
		self.shadow_surface = pygame.Surface((Width, Height), pygame.SRCALPHA)
		self.shadow_surface.fill((0, 0, 0, 90))
		self.chat = []
		self.main_chat = []
		self.chat_tick = 0
		self.chat_open = False
		self.events = []
		self.mouse_x, self.mouse_y = pygame.mouse.get_pos()
		self.does_lighten = False
		self.in_motherboard = None

		self.item_settings_open = False
		self.craft_list_open = False
		self.inventory_open = False
		self.sign_input = None
		self.menu_open = False
		self.alt_pressed = False
		self.start_time = 0
		self.hold_left = False
		self.world_name = None
		self.current_biome = None
		self.night_playing = False
		self.release = False
		self.release_r = False
		self.use_item_pressed = False
		self.max_fps = Settings["Display"]["FPS"]
		self.statistics = statistics
		self.suggestion_index = 0
		self.visible_suggestions_start_index = 0
		self.max_suggestions_num = 15
		self.click_l = False
		self.click_r = False
		self.shadow_surface = pygame.Surface((Width, Height), pygame.SRCALPHA)
		self.mobile_rmb_mode = False

		self.multiplayer = False
		self.multiplayer_role = None
		self.net = None

		self.craft_list_offset = 0
		self.craft_list_max_offset = -1

	def check_windows(self):
		return any((self.item_settings_open, self.ron.window[0], not not self.in_motherboard, self.craft_list_open, self.inventory_open, not not self.sign_input))

	def close_sub_menus(self):
		
		if self.item_settings_open:
			self.item_settings_open = False
		elif self.ron.window[0]:
			self.ron.window[0] = False
		elif self.in_motherboard is not None:
			self.in_motherboard = None
		elif self.craft_list_open:
			self.craft_list_open = False
		elif self.inventory_open:
			self.inventory_open = False
		elif self.sign_input:
			self.sign_input = None
		else:
			return True
		return False

	def clear_world_data(self):
		
		self.world.chunk_manager.chunks = {}
		self.world.mobs = []
		self.effects.effects = []
		self.world.particles = []
		self.world.mechanisms = []
		self.world.projectiles = []
		self.chat = []
		self.main_chat = []
		self.chat_tick = 0
		self.inventory.whole_inventory = [None] * 30
		self.world.current_cave = None
		self.world_name = None
		self.inventory.changed_slot = 0

	def handle_chat_tab(self, current_text: str) -> str | None:
		suggestions = self.command_system.get_autocomplete(current_text)
		if not suggestions:
			return None
		
		# Защита от выхода за пределы списка
		idx = min(self.suggestion_index, len(suggestions) - 1)
		insert_text = suggestions[idx][2]
		self.suggestion_index = 0
		self.visible_suggestions_start_index = 0
		return insert_text

	def handle_chat_arrow_up(self, current_text) -> None:

		suggestions = self.command_system.get_autocomplete(current_text)
		if suggestions:
			self.suggestion_index -= 1
			if self.suggestion_index < 0:
				self.suggestion_index = len(suggestions) - 1
				if len(suggestions) > self.max_suggestions_num:
					self.visible_suggestions_start_index = len(suggestions) - self.max_suggestions_num
			if self.visible_suggestions_start_index > self.suggestion_index:
				self.visible_suggestions_start_index -= 1

	def handle_chat_arrow_down(self, current_text) -> None:

		suggestions = self.command_system.get_autocomplete(current_text)
		if suggestions:
			self.suggestion_index += 1
			if self.suggestion_index >= len(suggestions):
				self.suggestion_index = 0
				self.visible_suggestions_start_index = 0

			if self.visible_suggestions_start_index + self.max_suggestions_num <= self.suggestion_index:
				self.visible_suggestions_start_index += 1

	def open_chat(self, input_text=""):

		self.chat_open = True
		self.suggestion_index = 0
		chat_y = 40 if Settings["Game"]["Mobile control"] else Height - 40
		self.input_system.start_input("Chat", 20, chat_y, (255, 255, 255), input_text=input_text, tab_callback=self.handle_chat_tab, arrow_up_callback=self.handle_chat_arrow_up, arrow_down_callback=self.handle_chat_arrow_down)

