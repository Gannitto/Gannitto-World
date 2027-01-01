import pygame
import sys
import os
from Translator import t
from Assets import load
from Functions import win_darken, win_lighten, text, draw_key, animate_click, win_fill
from Globals import clock, path, saves_path
from Config import Settings, hot_keys, menu_color_medium, menu_color_light, menu_color_dark, bigTextInfo, win, Width, Height, textInfo
from Classes import Button
from UI.UISystem import UISystem
from UI.AnimatedTileBackground import AnimatedTileBackground

ui_system = UISystem()

class WorldsMenu():

	def __init__(self, game, input_system):
		self.game = game
		self.input_system = input_system
		self.bg = AnimatedTileBackground(speed_x=15.0, speed_y=10.0, tile_image=load(path + "Images/Biomes/Forest.png", 128))
		self.init_buttons()

	def init_buttons(self):

		self.create_new_world_button = Button(Width // 2, 150, alignment=True, text=t("Create world"))
		self.connect_to_host_button = Button(Width // 2, 150, alignment=True, text=t("Connect to host"))
		self.single_player_button = Button(Width // 4, 50, alignment=True, text=t("Single player"))
		self.multiplayer_button = Button(Width * 3 // 4, 50, alignment=True, text=t("Multiplayer"))
		self.back_button = Button(-20, -20, name="Back", scale=128)

	def update_folders(self):
		self.inside_folders = []	
		for dirs, folder, files in os.walk(saves_path + "Worlds/"):
			self.inside_folders = folder
			break

		self.inside_folders.sort()
	
	def worlds_menu(self):

		release = False
		bias = 0
		next_screen = None
		self.update_folders()
		if len(self.inside_folders) == 0:
			return self.world_name_input

		self.menu_buttons = (self.create_new_world_button, self.connect_to_host_button, self.single_player_button, self.multiplayer_button)
		ui_system.load_page(self, section="Worlds menu", extra_buttons=self.menu_buttons, default_col=0)

		while True:

			mouse_x, mouse_y = pygame.mouse.get_pos()
			click = pygame.mouse.get_pressed()
			release = False
			dt = clock.tick(self.game.max_fps) / 1000.0
			events = pygame.event.get()
			self.game.mobile_control.handle_events(events)
			for event in events:

				if event.type == pygame.QUIT:
					win_darken(win)
					sys.exit()

				elif event.type == pygame.MOUSEBUTTONUP:
					if event.button == 1:
						release = True
				elif event.type == pygame.MOUSEWHEEL:
					bias = (min(bias + event.y * Settings["Game"]["Mouse wheel sensitivity"], 0))

				if event.type == pygame.KEYUP:
					if event.key == hot_keys["Show keys"]:
						self.game.alt_pressed = not self.game.alt_pressed
					if event.key == hot_keys["Close"]:
						next_screen = self.game.main_menu.main_menu

			self.bg.draw(win)

			if self.create_new_world_button.is_released:
				self.input_system.stop_input()
				self.create_new_world_button.is_released = False
				next_screen = self.world_name_input
		
			
			if self.back_button.is_released:
				self.input_system.stop_input()
				next_screen = self.game.main_menu.main_menu

			for temp_y, name_of_world in enumerate(self.inside_folders):

				text_y = 200 + bias + temp_y * 50

				win.blit(bigTextInfo.render(name_of_world, True, menu_color_medium), (50, text_y))

				if 50 + bigTextInfo.size(name_of_world)[0] <= mouse_x <= 82 + bigTextInfo.size(name_of_world)[0] and text_y <= mouse_y <= text_y + 32:
					win.blit(load(path + "Images/Buttons/Edit 2.png", 32), (50 + bigTextInfo.size(name_of_world)[0], text_y))
					if release:
						self.game.world_name = name_of_world
						next_screen = self.game.edit_world_menu.edit_world_menu

				if 50 <= mouse_x <= 50 + bigTextInfo.size(name_of_world)[0] and text_y <= mouse_y <= text_y + bigTextInfo.size(name_of_world)[1]:

					win.blit(bigTextInfo.render(name_of_world, True, menu_color_dark), (50, text_y))
					
					win.blit(load(path + "Images/Buttons/Edit.png", 32), (50 + bigTextInfo.size(name_of_world)[0], text_y))
					
					if release:
						if self.game.multiplayer:
							self.game.world_name = name_of_world
							self.game.multiplayer_role = "Host"
							next_screen = self.game.multiplayer_settings_menu.multiplayer_settings_menu
						else:
							self.game.world_name = name_of_world
							next_screen = self.game.game_loop
			
			ui_system.draw_card((0, 0, Width, 100))
			pygame.draw.line(win, menu_color_medium, (Width // 2, 0), (Width // 2, 99), 5)
			self.back_button.main()
			if self.game.multiplayer:
				self.single_player_button.on = True
				self.single_player_button.main()
				self.multiplayer_button.on = False
				self.multiplayer_button.main()
				if self.single_player_button.is_released:
					self.game.multiplayer = False
				self.connect_to_host_button.main()
				if self.connect_to_host_button.is_released:
					self.game.multiplayer_role = "Client"
					next_screen = self.game.multiplayer_settings_menu.multiplayer_settings_menu
			else:
				self.single_player_button.on = False
				self.single_player_button.main()
				self.multiplayer_button.on = True
				self.multiplayer_button.main()
				if self.multiplayer_button.is_released:
					self.game.multiplayer = True
				self.create_new_world_button.main()
			
			ui_system.handle_events(events, mouse_x, mouse_y, release, section="Worlds menu")
			ui_system.draw(section="Worlds menu", show_settings_lines=False)

			self.input_system.handle_input(events)
			if self.game.alt_pressed: draw_key("ESC", 44, 108)
			
			animate_click(dt, mouse_x, mouse_y)

			win_fill(alpha=100 - Settings["Display"]["Brightness"])   # Если в настройках установлена яркость ниже 100, то экран становится темнее
			if not self.game.does_lighten:
				win_lighten(win)
				self.game.does_lighten = True
			if next_screen is not None:
				win_darken(win)
				self.game.does_lighten = False
				return next_screen

			pygame.display.update()

	def world_name_input(self):

		self.update_folders()
		next_screen = None
		self.input_system.start_input("World name", Width // 2, Height // 2 + 20, text_alignment=True)

		while True:

			mouse_x, mouse_y = pygame.mouse.get_pos()
			click = pygame.mouse.get_pressed()
			release = False
			dt = clock.tick(self.game.max_fps) / 1000.0
			events = pygame.event.get()
			self.game.mobile_control.handle_events(events)
			for event in events:

				if event.type == pygame.QUIT:
					win_darken(win)
					sys.exit()

				elif event.type == pygame.MOUSEBUTTONUP:
					if event.button == 1:
						release = True
				elif event.type == pygame.MOUSEWHEEL:
					bias = (min(bias + event.y * Settings["Game"]["Mouse wheel sensitivity"], 0))

				if event.type == pygame.KEYUP:
					if event.key == hot_keys["Show keys"]:
						self.game.alt_pressed = not self.game.alt_pressed
					if event.key == hot_keys["Close"]:
						self.input_system.stop_input()
						next_screen = self.game.main_menu.main_menu if len(self.inside_folders) == 0 else self.worlds_menu

			self.bg.draw(win)

			rect_w = max(textInfo.size(self.input_system.input_text)[0] + 100, 800)
			ui_system.draw_card((Width // 2 - rect_w // 2, Height // 2 - 200, rect_w, 400))

			text(t("Enter world name:"), Width // 2, Height // 2 - 40, menu_color_medium, alignment=True, size=Settings["Interface"]["Big font size"])
			if not self.input_system.inputting and next_screen is None:
				self.game.world_name = self.input_system.last_text
				if not self.game.world_name:
					world_name = t("New world")
					num = 0
					while world_name in self.inside_folders:
						num += 1
						world_name = t("New world") + " " + str(num)
					self.game.world_name = world_name
				next_screen = self.game.edit_world_menu.edit_world_menu

			self.input_system.handle_input(events)
			if self.game.alt_pressed: draw_key("ESC", 44, 108)
			
			animate_click(dt, mouse_x, mouse_y)

			win_fill(alpha=100 - Settings["Display"]["Brightness"])   # Если в настройках установлена яркость ниже 100, то экран становится темнее
			if next_screen is not None:
				win_darken(win)
				self.game.does_lighten = False
				return next_screen

			if not self.game.does_lighten:
				win_lighten(win)
				self.game.does_lighten = True
			
			pygame.display.update()

