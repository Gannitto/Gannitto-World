import pygame
import sys
from Assets import load
from Translator import t
from Functions import win_lighten, win_darken, draw_key, animate_click, win_fill
from UI.UISystem import UISystem
from UI.AnimatedTileBackground import AnimatedTileBackground
from Globals import path, clock
from Config import Settings, hot_keys, menu_color_medium, menu_color_light, textInfo, bigTextInfo, win, Width, Height
from Classes import Button

ui_system = UISystem()

class CharactersMenu():

	def __init__(self, game):
		self.game = game
		self.bg = AnimatedTileBackground(speed_x=15.0, speed_y=10.0, tile_image=load(path + "Images/Biomes/Forest.png", 128))
		self.init_buttons()

	def init_buttons(self):

		self.back_button = Button(-20, -20, name="Back", scale=128)
		self.buttons = {}
		self.sections = ("Characters", "Pets")
		for num, button in enumerate(self.sections):
			self.buttons[button] = Button(10, 117 + 75 * num, text=button)
		
		max_button_width = 0
		for button in self.buttons:
			if self.buttons[button].w > max_button_width:
				max_button_width = self.buttons[button].w

		self.indent_x = max_button_width + 48

	def Characters(self):

		page = 1
		next_screen = None
		ui_system.load_page(self, "Characters", extra_buttons=list(self.buttons.values()))
		
		class Character():

			def __init__(self, name: str, info: str, images_list: list):
				self.name = name
				self.info = info
				self.images_list = images_list
				self.image_num = 0
		
		characters_list = [
			Character("Hiro", "123", [
				self.game.player.animations["Down"][0],
				self.game.player.animations["Down-left"][0],
				self.game.player.animations["Left"][0],
				self.game.player.animations["Up-left"][0],
				self.game.player.animations["Up"][0],
				self.game.player.animations["Up-right"][0],
				self.game.player.animations["Right"][0],
				self.game.player.animations["Down-right"][0],
			])
		]

		changed_character = characters_list[0]
		changed_character_num = 0

		while True:

			mouse_x, mouse_y = pygame.mouse.get_pos()
			dt = clock.tick(self.game.max_fps) / 1000.0
			release = False
			events = pygame.event.get()
			self.game.mobile_control.handle_events(events)

			for event in events:
				if event.type == pygame.QUIT:
					self.game.save()
					sys.exit()
				elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
					release = True
				if event.type == pygame.KEYUP:
					if event.key == hot_keys["Show keys"]:
						self.game.alt_pressed = not self.game.alt_pressed
					if event.key == hot_keys["Close"]:
						next_screen = self.game.main_menu.main_menu
					if event.key == pygame.K_1:
						changed_character_num = 0
					if event.key == pygame.K_2:
						changed_character_num = 1
					if event.key == pygame.K_LEFT and page > 1:
						page -= 1
					if event.key == pygame.K_RIGHT and page < 3:
						page += 1

			self.bg.draw(win)
			ui_system.handle_events(events, self.game.mouse_x, self.game.mouse_y, release, "Characters")
			result = ui_system.draw("Characters", menu=self)
			if result: return result
			
			ui_system.draw_card((316 + changed_character_num * 300, 210, 256, 256))
			ui_system.draw_card((316, 476, 256, Height - 604))
			ui_system.draw_card(((Width - 415) // 2 + 230, 476, 256, Height - 604))
			ui_system.draw_card((Width - 266, 476, 256, Height - 604))

			win.blit(textInfo.render(t("Name") + ":", True, menu_color_medium), (335, 120))
			win.blit(bigTextInfo.render(changed_character.name, True, menu_color_medium), (335, 140))
			pygame.draw.line(win, menu_color_medium, (325 + len(changed_character.name) * 30, 100), (325 + len(changed_character.name) * 30, 198), 8)
			win.blit(textInfo.render(t("Info") + ":", True, menu_color_medium), (Width - len(changed_character.info) * 30 - 28, 120))
			win.blit(bigTextInfo.render(changed_character.info, True, menu_color_medium), (Width - len(changed_character.info) * 30 - 28, 140))
			self.back_button.main()
			
			if self.back_button.is_released:
				next_screen = self.game.main_menu.main_menu
			
			for index, character in enumerate(characters_list):
				
				character.image_num += 1
				if character.image_num == 40:
					character.image_num = 0
				if index // 3 == page - 1:
					win.blit(character.images_list[character.image_num // 5], (316, 216))
					
			if self.game.alt_pressed:
				
				draw_key("ESC", 44, 108)
				draw_key("<-", 425, Height - 168)
				draw_key("->", Width - 74, Height - 168)

			animate_click(dt, mouse_x, mouse_y)

			win_fill(alpha=100 - Settings["Display"]["Brightness"])

			if next_screen is not None:
				win_darken(win)
				self.game.does_lighten = False
				return next_screen
			if not self.game.does_lighten:
				win_lighten(win)
				self.game.does_lighten = True

			pygame.display.update()
	
	def Pets(self):

		next_screen = None
		ui_system.load_page(self, "Pets", extra_buttons=list(self.buttons.values()))

		while True:
			
			mouse_x, mouse_y = pygame.mouse.get_pos()
			dt = clock.tick(self.game.max_fps) / 1000.0
			release = False

			events = pygame.event.get()
			self.game.mobile_control.handle_events(events)

			for event in events:
				if event.type == pygame.QUIT:
					self.game.save()
					sys.exit()
				elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
					release = True
				if event.type == pygame.KEYUP:
					if event.key == hot_keys["Close"]:
						next_screen = self.game.main_menu.main_menu

			self.bg.draw(win)

			ui_system.handle_events(events, self.game.mouse_x, self.game.mouse_y, release, "Pets")
			result = ui_system.draw("Pets", menu=self)
			if result: return result

			self.back_button.main()

			if self.back_button.is_released:
				next_screen = self.game.main_menu.main_menu

			animate_click(dt, mouse_x, mouse_y)

			win_fill(alpha=100 - Settings["Display"]["Brightness"])

			if next_screen is not None:
				win_darken(win)
				self.game.does_lighten = False
				return next_screen
			if not self.game.does_lighten:
				win_lighten(win)
				self.game.does_lighten = True
			
			pygame.display.update()

