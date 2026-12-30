from random import setstate
import pygame
import sys
from Assets import load, Screensaver2
from Translator import t
from Functions import win_lighten, win_darken, win_fill, get_build_number, text, animate_click
from Globals import path, clock
from Config import Settings, hot_keys, menu_color_dark, menu_color_light, menu_color_medium, win, Width, Height
from Classes import Button
from UI.UISystem import UISystem

ui_system = UISystem()

win_w, win_h = win.get_size()
img_w, img_h = Screensaver2.get_size()

# Масштабируем так, чтобы перекрыть и ширину, и высоту без искажения пропорций
scale = max(win_w / img_w, win_h / img_h)
bg_w, bg_h = int(img_w * scale), int(img_h * scale)
scaled_bg = pygame.transform.scale(Screensaver2, (bg_w, bg_h))

# Центрируем, чтобы обрезка шла равномерно по краям
bg_x = (win_w - bg_w) // 2
bg_y = (win_h - bg_h) // 2

class MainMenu():

	def __init__(self, game):
		self.game = game
		self.init_buttons()

	def init_buttons(self):

		self.play_button = Button(Width / 2, Height / 2 - 150, alignment=True, info="Подсказка: вы можете нажать enter, чтобы сразу начать игру.", text=t("Button name Play"), scale=8)
		self.settings_button = Button(Width / 2, Height / 2, alignment=True, text=t("Button name Settings"), scale=8)
		self.characters_button = Button(Width / 2, Height / 2 + 150, alignment=True, text=t("Button name Character selection"), scale=8)
		self.more_button = Button(Width - 140, Height - 80, name="More", scale=64)
		self.discord_button = Button(Width - 70, Height - 80, load(path + "Images/Discord icon.png", 64), load(path + "Images/Discord icon 2.png", 64))

		self.menu_buttons = (self.play_button, self.settings_button, self.characters_button, self.more_button, self.discord_button)
		ui_system.load_page(self, section="Main menu", extra_buttons=self.menu_buttons, default_col=0)

	def main_menu(self):

		build_num = get_build_number()
		if build_num:
			version = f"ª Gannitto World Version Beta 1.0 (Build {str(build_num)})"
		else:
			version = "ª Gannitto World Version Beta 1.0"
		more_menu_open = False
		next_screen = None

		while True:
			
			mouse_x, mouse_y = pygame.mouse.get_pos()
			click = pygame.mouse.get_pressed()
			release = False
			dt = clock.tick(self.game.max_fps) / 1000.0
			
			events = pygame.event.get()
			self.game.mobile_control.handle_events(events)

			for event in events:

				if event.type == pygame.QUIT:
					self.game.save()
					sys.exit()
				elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
					release = True
				elif event.type == pygame.KEYUP:
					if event.key == hot_keys["Close"]:
						more_menu_open = False
			win.blit(scaled_bg, (0, 0))

			if not more_menu_open:
				self.play_button.main()
				if self.play_button.is_released:
					next_screen = self.game.worlds_menu.worlds_menu
				self.settings_button.main()
				if self.settings_button.is_released:
					next_screen = self.game.settings_menu.Help
				self.characters_button.main()
				if self.characters_button.is_released:
					next_screen = self.game.characters_menu.Characters
			
			text(version, 5, Height - 30, (255, 255, 255))
			self.discord_button.main()

			if self.discord_button.is_released:
				win_fill()
				if click[0]:
					import webbrowser
					webbrowser.open("https://discord.com/invite/aQNgcCQkHc")
					del webbrowser
					break
				
			ui_system.handle_events(events, mouse_x, mouse_y, release, section="Main menu")
			ui_system.draw(section="Main menu", show_settings_lines=False)
			
			self.more_button.main()
			if self.more_button.is_released:
				more_menu_open = not more_menu_open

			if more_menu_open:
				
				ui_system.draw_card((100, 100, Width - 200, Height - 200), border_radius=5)
				
				win.blit(load(path + "Images/Telegram logo.png", 100), (200, Height // 2 + 50))
				text("Telegram\n@Gannitto", 250, Height // 2 + 180, menu_color_medium, alignment=True)
				
				win.blit(load(path + "Images/Discord icon.png", 128), (Width // 2 - 64, Height // 2))
				text("Discord\nGannitto#0694", Width // 2, Height // 2 + 180, menu_color_medium, alignment=True)
				
				win.blit(load(path + "Images/Gmail logo.png", 100, 100), (Width - 300, Height // 2 + 50))
				text("Gmail", Width - 250, Height // 2 + 180, menu_color_medium, alignment=True)
				text("danilaserezhin@gmail.com", Width - 250, Height // 2 + 200, menu_color_medium, 16, True)
				
				win.blit(load(path + "Images/Rickrolling QR-code.png"), (Width // 2 - 100, Height // 2 - 200))
				text(t("You can get other information from this QR code"), Width // 2, Height // 2 + 10, menu_color_medium, alignment=True)

			animate_click(dt, mouse_x, mouse_y)

			win_fill(alpha=100 - Settings["Display"]["Brightness"])   # Если в настройках установлена яркость ниже 100, то экран становится темнее
			if Settings["Debug"]["Developer mode"]: # Временно
				text("FPS: " + str(int(clock.get_fps())), 10, 10, (255, 255, 255))

			if next_screen is not None:
				win_darken(win)
				self.game.does_lighten = False
				return next_screen
			if not self.game.does_lighten:
				win_lighten(win)
				self.game.does_lighten = True

			pygame.display.update()

