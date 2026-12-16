from random import setstate

import pygame
import sys
from Assets import tile_types
from Functions import create_throw_particle, win_darken
from Globals import win, Width, Height
from Config import Settings, hot_keys
from Classes import Object, Particle

class InputHandler:
	def __init__(self, game, save, music_channel):
		self.game = game
		self.save = save
		self.music_channel = music_channel

	def handle_events(self, events):

		for event in events:
			
			if event.type == pygame.QUIT:
				if self.game.multiplayer:
					self.game.net.disconnect()
				self.save()
				sys.exit()

			elif event.type == pygame.MOUSEBUTTONUP:
				if event.button == 1:
					self.game.release = True
				elif event.button == 3:
					self.game.release_r = True
			
			elif event.type == pygame.MOUSEWHEEL and not any((self.game.item_settings_open, self.game.ron.window[0], self.game.in_motherboard)):
				if self.game.craft_list_open:
					self.game.craft_list_offset = max((min(self.game.craft_list_offset + event.y * Settings["Game"]["Mouse wheel sensitivity"], 0)), self.game.craft_list_max_offset)
				else:
					self.game.inventory.changed_slot -= event.y
					if self.game.inventory.changed_slot > 9: self.game.inventory.changed_slot = 0
					if self.game.inventory.changed_slot < 0: self.game.inventory.changed_slot = 9

			elif event.type == pygame.KEYUP:
				if self.game.input_system.inputting:
					if self.game.sign_input and event.key == hot_keys["Close"]:
						self.game.input_system.stop_input()

					if self.game.chat_open and event.key == hot_keys["Close"]:
						self.game.chat_open = False
						self.game.input_system.stop_input()
						continue
				else:
					if event.key == hot_keys["Show keys"]:
						self.game.alt_pressed = not self.game.alt_pressed
					if event.key == hot_keys["Use item"]:
						self.game.use_item_pressed = True
					if event.key == hot_keys["Change build mode"]:
						if self.game.inventory.whole_inventory[self.game.inventory.changed_slot] is not None and self.game.inventory.whole_inventory[self.game.inventory.changed_slot].name in tile_types:
							self.game.player.build_floor = not self.game.player.build_floor
					if event.key == hot_keys["TAB menu"]:
						result = self.game.tab_menu.tab_menu()
						if result:
							return result
		
					if event.key == hot_keys["Set Ron home"]:
						self.game.ron.home = [self.game.player.x, self.game.player.y]
					if event.key == hot_keys["Menu"]:
						self.game.menu_open = not self.game.menu_open
					if event.key == hot_keys["Open chat"]:
						self.game.chat_open = True
						self.game.suggestion_index = 0
						chat_y = 40 if Settings["Game"]["Telephone control"] else Height - 40
						self.game.input_system.start_input("Chat", 20, chat_y, (255, 255, 255), tab_callback=self.game.handle_chat_tab, arrow_up_callback=self.game.handle_chat_arrow_up, arrow_down_callback=self.game.handle_chat_arrow_down)
					if event.key == hot_keys["Execute command"]:
						self.game.chat_open = True
						self.game.suggestion_index = 0
						chat_y = 40 if Settings["Game"]["Telephone control"] else Height - 40
						self.game.input_system.start_input("Chat", 20, chat_y, (255, 255, 255), input_text="/", tab_callback=self.game.handle_chat_tab, arrow_up_callback=self.game.handle_chat_arrow_up, arrow_down_callback=self.game.handle_chat_arrow_down)

					if event.key == hot_keys["Close"]:
						if self.game.close_sub_menus():
							self.music_channel.stop()
							self.save()
							self.game.clear_world_data()
							if self.game.multiplayer:
								self.game.net.disconnect()
							win_darken(win)
							self.game.does_lighten = False
							return self.game.main_menu.main_menu

					if event.key in (hot_keys["Slot 1"], hot_keys["Slot 2"], hot_keys["Slot 3"], hot_keys["Slot 4"], hot_keys["Slot 5"], hot_keys["Slot 6"], hot_keys["Slot 7"], hot_keys["Slot 8"], hot_keys["Slot 9"], hot_keys["Slot 0"]):
						last_changed_slot = self.game.inventory.changed_slot
						self.game.inventory.changed_slot = int(event.unicode) - 1 + 10 * (event.key == hot_keys["Slot 0"])

					if event.key == hot_keys["Help"]:
						self.music_channel.stop()
						self.save()
						self.game.clear_world_data()
						self.game.does_lighten = False
						return self.game.settings_menu.Help

					if event.key == hot_keys["Inventory"]:
						self.game.inventory_open = not self.game.inventory_open
						if not self.game.inventory_open:
							if self.game.inventory.craft_items_list != [None] * 7:
								for item_index, item in enumerate(self.game.inventory.craft_items_list):
									if item is not None:
										self.game.inventory.increate(item, self.game.inventory.craft_amounts_list[item_index])
							self.game.inventory.craft_items_list = [None] * 7
							self.game.inventory.craft_amounts_list = [None] * 7
							self.game.inventory.craft_images_list = [None] * 7

					if event.key == hot_keys["Throw away the item"] and self.game.inventory.whole_inventory[self.game.inventory.changed_slot] is not None:
						
						if self.game.Backrooms.InBackrooms:
							self.game.world.backrooms_objects.append(Object(self.game.inventory.whole_inventory[self.game.inventory.changed_slot].name, self.game.player.x, self.game.player.y, "Images/Items/" + self.game.inventory.whole_inventory[self.game.inventory.changed_slot].name + ".png", special_flags="Item"))
						else:
							self.game.world.particles.append(create_throw_particle(Object, Particle, self.game, self.game.inventory.whole_inventory[self.game.inventory.changed_slot].image, self.game.inventory.whole_inventory[self.game.inventory.changed_slot].name))
						
						self.game.inventory.reduce(self.game.inventory.changed_slot)

		keys = pygame.key.get_pressed()
		
		if not self.game.input_system.inputting:
			if keys[hot_keys["Move left"]]: self.game.player.dx = -1
			if keys[hot_keys["Move right"]]: self.game.player.dx = 1
			if keys[hot_keys["Move down"]]: self.game.player.dy = -1
			if keys[hot_keys["Move up"]]: self.game.player.dy = 1

