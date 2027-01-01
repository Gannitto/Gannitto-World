import pygame
import sys
import os
from Multiplayer import NetworkManager
from Assets import load
from Functions import win_darken, win_lighten, win_fill, draw_key, animate_click
from Globals import path, saves_path, clock
from Config import Settings, hot_keys, menu_color_dark, menu_color_light, menu_color_medium, textInfo, bigTextInfo, win, Width, Height
from Classes import Button, Peer
from UI.UISystem import UISystem
from UI.AnimatedTileBackground import AnimatedTileBackground

ui_system = UISystem()

class MultiplayerSettingsMenu():

	def __init__(self, game):

		self.game = game
		self.bg = AnimatedTileBackground(speed_x=15.0, speed_y=10.0, tile_image=load(path + "Images/Biomes/Forest.png", 128))
		self.init_buttons()

	def init_buttons(self):

		self.back_button = Button(-20, -20, name="Back", scale=128)
		self.host_button = Button(Width // 4, 50, alignment=True, text="Хост (в твой мир заходят игроки)")
		self.client_button = Button(Width * 3 // 4, 50, alignment=True, text="Клиент (ты заходишь в мир хоста)")
		self.start_game_button = Button(Width - 10 - bigTextInfo.size("Начать игру")[0], 150, alignment=True, text="Начать игру")

	def multiplayer_settings_menu(self):

		create_world = False
		release = False
		next_screen = None
		ui_system.load_page(self, "Multiplayer settings menu")

		while True:
			
			mouse_x, mouse_y = pygame.mouse.get_pos()
			click = pygame.mouse.get_pressed()
			keys = pygame.key.get_pressed()
			release = False
			events = pygame.event.get()
			self.game.mobile_control.handle_events(events)
			dt = clock.tick(self.game.max_fps) / 1000.0

			for event in events:

				if event.type == pygame.QUIT:
					win_darken(win)
					sys.exit()
					
				elif event.type == pygame.MOUSEBUTTONUP:
					if event.button == 1:
						release = True
				
				if event.type == pygame.KEYUP:
					
					if event.key == hot_keys["Show keys"]:
						self.game.alt_pressed = not self.game.alt_pressed
					if event.key == hot_keys["Close"]:
						next_screen = self.game.worlds_menu.worlds_menu
			
			self.bg.draw(win)

			ui_system.draw_card((0, 0, Width, 100))
			pygame.draw.line(win, menu_color_medium, (Width // 2, 0), (Width // 2, 99), 5)
			ui_system.handle_events(events, mouse_x, mouse_y, release, "Multiplayer settings menu")
			ui_system.draw("Multiplayer settings menu",show_settings_lines=False)
			self.back_button.main()
			if self.back_button.is_released:
				next_screen = self.game.worlds_menu.worlds_menu

			if self.game.multiplayer_role == "Client":
				self.host_button.on = True
				self.host_button.main()
				self.client_button.on = False
				self.client_button.main()
				if self.host_button.is_released:
					self.game.multiplayer_role = "Host"
			else:
				self.host_button.on = False
				self.host_button.main()
				self.client_button.on = True
				self.client_button.main()
				if self.client_button.is_released:
					self.game.multiplayer_role = "Client"
			self.start_game_button.main()

			if self.start_game_button.is_released:
				self.game.net = NetworkManager(Peer, self.game.command_system.chat_message, Settings["Display"]["View distance"])
				if self.game.multiplayer_role == "Host":
					if Settings["Multiplayer"]["Connection via the internet"]:
						self.game.net.start_host(Settings["Multiplayer"]["Port"], Settings["Multiplayer"]["External port"])
					else:
						self.game.net.start_local_host(Settings["Multiplayer"]["Port"])
				else:
					if not os.path.exists(saves_path + "Cache/Multiplayer"):
						os.mkdir(saves_path + "Cache/Multiplayer")
					self.game.world.chunk_manager.save_directory = saves_path + "Cache/Multiplayer/"
					if Settings["Multiplayer"]["Connection via the internet"]:
						self.game.net.connect_to_host(Settings["Multiplayer"]["Host IP"], Settings["Multiplayer"]["Host port"])
					else:
						self.game.net.connect_to_local_host(Settings["Multiplayer"]["Host IP"], Settings["Multiplayer"]["Port"])
					# connecting = True
					# while connecting:
					#	mouse_x, mouse_y = pygame.mouse.get_pos()
					#	events = pygame.event.get()
					#	self.game.mobile_control.handle_events(events)
					#	for event in events:
					#		if event.type == pygame.QUIT:
					#			win_darken(win)
					#			sys.exit()
					#	self.bg.draw(win)
					#	for event in self.game.net.server_events["Game"]:
					#		if event["event_type"] == "world_info":
					#			connecting = False
					#	animate_click(dt, mouse_x, mouse_y)
					#	pygame.display.update()
					#	clock.tick(self.game.max_fps)
				next_screen = self.game.game_loop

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

