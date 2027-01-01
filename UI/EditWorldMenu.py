import pygame
import random
import sys
import os
import Saver
from Translator import t
from Assets import load
from Functions import win_darken, win_lighten, win_fill, draw_key
from Globals import path, saves_path, clock
from Config import hot_keys, menu_color_dark, menu_color_light, menu_color_medium, textInfo, bigTextInfo, win, Width, Height
from Classes import Button
from UI.UISystem import UISystem
from UI.AnimatedTileBackground import AnimatedTileBackground

ui_system = UISystem()

class EditWorldMenu():
	
	def __init__(self, game, Settings):
		self.game = game
		self.Settings = Settings
		self.bg = AnimatedTileBackground(speed_x=15.0, speed_y=10.0, tile_image=load(path + "Images/Biomes/Forest.png", 128))
		self.init_buttons()

	def init_buttons(self):

		self.buttons = {
				"easy": Button(50, 200, text="Easy"),
				"norm": Button(50, 270, text="Norm"),
				"hard": Button(50, 340, text="Hard"),
				"skull": Button(50, 410, load(path + "Images/Buttons/Skull.png", 132, 64), load(path + "Images/Buttons/Skull 2.png", 132, 64))
		}

		self.copy_world_button = Button(50, 600, text=t("Copy world"))
		self.delete_world_button = Button(50, 670, text=t("Delete world"))
		self.yes_button = Button(Width // 2 - 150, Height // 2, alignment=True, text=t("Yes"))
		self.no_button = Button(Width // 2 + 150, Height // 2, alignment=True, text=t("No"))

	def edit_world_menu(self):

		create_world = False
		release = False
		self.game.does_lighten = False
		next_screen = None

		try:
			self.game.difficulty, self.game.player.god_mode = Saver.load_objects(saves_path + "Worlds/" + self.game.world_name + "/Settings.save")
		except:
			self.game.difficulty = "norm"
			self.game.player.god_mode = False
			create_world = True
		self.Settings["Edit world"]["World name"] = self.game.world_name
		self.Settings["Edit world"]["God mode"] = self.game.player.god_mode

		input_text = ""
		world_name_input = False
		seed_input = False

		if create_world:
			self.game.world.chunk_manager.generator.seed = random.randint(0, 2**31 - 1)
			self.game.world.chunk_manager.update_seed()

		ui_system.load_page(self, section="World settings", extra_buttons=self.buttons.values(), default_col=0, set_positions=False)

		while True:
			
			mouse_x, mouse_y = pygame.mouse.get_pos()
			click = pygame.mouse.get_pressed()
			keys = pygame.key.get_pressed()
			release = False
			events = pygame.event.get()
			self.game.mobile_control.handle_events(events)

			for event in events:

				if event.type == pygame.QUIT:
					if not create_world:
						if self.game.world_name != self.Settings["Edit world"]["World name"]:
							os.rename(saves_path + "Worlds/" + self.game.world_name, path + "Worlds/" + self.Settings["Edit world"]["World name"])
						self.game.world_name = self.Settings["Edit world"]["World name"]
						self.game.player.god_mode = self.Settings["Edit world"]["God mode"]
						Saver.save_objects(saves_path + "Worlds/" + self.game.world_name + "/Settings.save", [self.game.difficulty, self.game.player.god_mode])
					win_darken(win)
					sys.exit()
					
				elif event.type == pygame.MOUSEBUTTONUP:
					if event.button == 1:
						release = True

				elif event.type == pygame.KEYDOWN and (world_name_input or seed_input):
					if event.key == pygame.K_RETURN or len(input_text) == 50:
						if seed_input:
							if input_text != "":
								self.game.world.chunk_manager.generator.seed = int(input_text)
								self.game.world.chunk_manager.update_seed()
							seed_input = False
						input_text = ""
					elif event.key == pygame.K_BACKSPACE:
						input_text = input_text[:-1]
					elif not seed_input or event.unicode in "0123456789":
						input_text += event.unicode
				
				if event.type == pygame.KEYUP:
					
					if event.key == hot_keys["Close"] and not create_world:
						if self.game.world_name != self.Settings["Edit world"]["World name"]:
							os.rename(saves_path + "Worlds/" + self.game.world_name, path + "Worlds/" + self.Settings["Edit world"]["World name"])
						self.game.world_name = self.Settings["Edit world"]["World name"]
						self.game.player.god_mode = self.Settings["Edit world"]["God mode"]
						Saver.save_objects(saves_path + "Worlds/" + self.game.world_name + "/Settings.save", [self.game.difficulty, self.game.player.god_mode])
						next_screen = self.game.worlds_menu.worlds_menu
					
					if event.key == hot_keys["Show keys"]:
						self.game.alt_pressed = not self.game.alt_pressed
			
			self.bg.draw(win)
			win.blit(bigTextInfo.render("x", True, menu_color_medium), (Width - 50, 15))
			
			if Width - 50 < mouse_x < Width - 20 and 15 < mouse_y < 45:
				
				win.blit(bigTextInfo.render("x", True, menu_color_dark), (Width - 50, 15))
				
				if pygame.mouse.get_pressed()[0]:
					
					if not create_world:
						os.rename(saves_path + "Worlds/" + self.game.world_name, saves_path + "Worlds/" + self.Settings["Edit world"]["World name"])
						self.game.world_name = self.Settings["Edit world"]["World name"]
						self.game.player.god_mode = self.Settings["Edit world"]["God mode"]
						Saver.save_objects(saves_path + "Worlds/" + self.game.world_name + "/Settings.save", [self.game.difficulty, self.game.player.god_mode])
					next_screen = self.game.worlds_menu.worlds_menu

			win.blit(bigTextInfo.render(t("Game difficulty:"), True, menu_color_medium), (50, 150))
			
			for name, button in self.buttons.items():
				button.on = self.game.difficulty != name
				button.main()
				if button.is_released:
					self.game.difficulty = name

			win.blit(load(path + "Images/Modes/" + self.game.difficulty + ".png", 548, 274), (232, 200))
			
			ui_system.handle_events(events, mouse_x, mouse_y, release, "World settings")
			ui_system.draw("World settings", show_settings_lines=False)

			if create_world:
				
			
				if bigTextInfo.size(t("World seed"))[0] + 100 <= mouse_x <= bigTextInfo.size(t("World seed"))[0] + 900 and 590 <= mouse_y <= 661 and release:
					seed_input = True
				win.blit(bigTextInfo.render(t("World seed"), True, menu_color_medium), (50, 600))
				pygame.draw.rect(win, menu_color_medium, (bigTextInfo.size(t("World seed"))[0] + 100, 590, 800, 71), 5)
				if seed_input:
					win.blit(bigTextInfo.render(input_text, True, menu_color_medium), (bigTextInfo.size(t("World seed"))[0] + 120, 600))
				else:
					win.blit(bigTextInfo.render(str(self.game.world.chunk_manager.generator.seed), True, menu_color_medium), (bigTextInfo.size(t("World seed"))[0] + 120, 600))
				win.blit(bigTextInfo.render(t("Create world"), True, menu_color_medium), (Width - bigTextInfo.size(t("Create world"))[0] - 50, 150))
				
				if Width - bigTextInfo.size(t("Create world"))[0] - 50 < mouse_x < Width - 50 and 150 < mouse_y < 180:
					
					win.blit(bigTextInfo.render(t("Create world"), True, menu_color_dark), (Width - bigTextInfo.size(t("Create world"))[0] - 50, 150))
					if release:
						self.game.world_name = self.Settings["Edit world"]["World name"]
						self.game.player.god_mode = self.Settings["Edit world"]["God mode"]
						next_screen = self.game.game_loop
			else:
				
				self.delete_world_button.main()

				if self.delete_world_button.is_released:
					
					win_fill()
					a = win.copy()
				
					while True:
						events = pygame.event.get()
						self.game.mobile_control.handle_events(events)
						for event in events:
							if event.type == pygame.QUIT:
								win_darken(win)
								sys.exit()
							
						mouse_x, mouse_y = pygame.mouse.get_pos()
						click = pygame.mouse.get_pressed()
						keys = pygame.key.get_pressed()
					
						win.blit(a, (0, 0))
						
						ui_system.draw_card((Width // 2 - 300, Height // 2 - 150, 600, 300), 5)
					
						win.blit(textInfo.render(t("Are you sure want to delete this world?"), True, menu_color_medium), ((Width - textInfo.size(t("Are you sure want to delete this world?"))[0]) // 2, Height // 2 - 100))

						self.yes_button.main()
						if self.yes_button.is_released:   # Удалить выбранный мир
							import shutil
							shutil.rmtree(saves_path + "Worlds/" + self.game.world_name)
							del shutil
							win_darken(win)
							self.game.does_lighten = False
							next_screen = self.game.worlds_menu.worlds_menu
						
						self.no_button.main()
						if self.no_button.is_released or keys[hot_keys["Close"]]:
							break
					
						win_fill(alpha=100 - self.Settings["Display"]["Brightness"])   # Если в настройках установлена яркость ниже 100, то экран становится темнее
					
						pygame.display.update()
						clock.tick(self.game.max_fps)
						
				self.copy_world_button.main()

				if self.copy_world_button.is_released:
					import shutil
					dir_name = saves_path + "Worlds/" + self.game.world_name + t(" - copy")
					world_num = 1
					while os.path.isdir(dir_name):
						world_num += 1
						dir_name = saves_path + "Worlds/" + self.game.world_name + t(" - copy") + " (" + str(world_num) + ")"
					shutil.copytree(saves_path + "Worlds/" + self.game.world_name, dir_name)
					del shutil
					next_screen = self.game.game_loop if create_world else self.game.worlds_menu.worlds_menu
							
			if self.game.alt_pressed:
				draw_key("ESC", Width - 50, 55)
				
			win_fill(alpha=100 - self.Settings["Display"]["Brightness"])   # Если в настройках установлена яркость ниже 100, то экран становится темнее
			
			if not create_world:
				Saver.save_objects(saves_path + "Worlds/" + self.game.world_name + "/Settings.save", [self.game.difficulty, self.game.player.god_mode])

			if next_screen is not None:
				win_darken(win)
				self.game.does_lighten = False
				return next_screen

			if not self.game.does_lighten:
				win_lighten(win)
				self.game.does_lighten = True
			
			pygame.display.update()
			clock.tick(self.game.max_fps)

