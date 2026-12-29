import pygame
import math
import sys
import time
from Translator import t
from Assets import (Craft_list_slot1, Craft_list_slot2, Game_menu_slot1, Game_menu_slot2,
					Menu_slot1, Menu_slot2, Multiplayer_slot1, Multiplayer_slot2,
					Build_mode_slot1, Build_mode_slot2, Close_slot1, Close_slot2,
					Reference_slot1, Reference_slot2)
from Functions import text, win_darken, animate_click, win_fill
from Globals import clock
from Config import Settings, hot_keys, slot_size, win, Width, Height

class RadialMenu:
	def __init__(self, game, music_channel):
		self.game = game
		self.music_channel = music_channel
		
		# Имя в анимациях, Текст, Иконка1, Иконка2, Действие
		self.buttons_config = [
			("Craft list slot", "Craft list", Craft_list_slot1, Craft_list_slot2, self._action_craft),
			("Game menu slot", "Game menu", Game_menu_slot1, Game_menu_slot2, self._action_game_menu),
			("Menu slot", "Extra info menu", Menu_slot1, Menu_slot2, self._action_menu),
			("Multiplayer slot", "Multiplayer menu", Multiplayer_slot1, Multiplayer_slot2, self._action_multiplayer),
			("Build mode slot", "Change build mode", Build_mode_slot1, Build_mode_slot2, self._action_build_mode),
			("Close slot", "Close", Close_slot1, Close_slot2, self._action_close),
			("Reference slot", "Reference", Reference_slot1, Reference_slot2, self._action_reference)
		]

	# Блок функций-действий для кнопок
	def _action_craft(self):
		self.game.inventory_open = True
		self.game.craft_list_open = True
		return "close_menu"

	def _action_game_menu(self):
		self.game.save(False)
		if self.game.multiplayer:
			self.game.net.disconnect()
		win_darken(win)
		self.game.does_lighten = False
		return self.game.main_menu.main_menu

	def _action_menu(self):
		self.game.menu_open = not self.game.menu_open
		return "close_menu"
	
	def _action_multiplayer(self):
		return "close_menu"

	def _action_build_mode(self):
		self.game.player.build_floor = not self.game.player.build_floor
		return "close_menu"

	def _action_close(self):
		return "close_menu"

	def _action_reference(self):
		self.music_channel.stop()
		self.game.clear_world_data()
		self.game.statistics[1] += (time.time() - self.game.start_time) / 3600
		self.game.save()
		self.game.does_lighten = False
		return self.game.settings_menu.help

	def radial_menu(self):
		radius = 0		   # Расстояние от центра экрана
		display_speed = 7  # Скорость изменения радиуса
		is_opening = True  # Флаг фазы открытия
		is_closing = False # Флаг фазы закрытия
		win_copy = win.copy()

		while True:
			mouse_x, mouse_y = pygame.mouse.get_pos()
			click = pygame.mouse.get_pressed()
			release = False
			dt = clock.tick(self.game.max_fps) / 1000.0

			for event in pygame.event.get():
				if event.type == pygame.QUIT:
					self.game.save()
					sys.exit()
				if event.type == pygame.MOUSEBUTTONUP:
					release = True
				if event.type == pygame.KEYUP and event.key in (hot_keys["Close"], hot_keys["TAB menu"]):
					is_closing = True
					display_speed = 7

			# Логика анимации раскрытия / закрытия меню
			if is_closing:
				display_speed += 4
				radius -= display_speed * dt * 50
				if display_speed > 45:
					break
			else:
				if radius < 200:
					display_speed += 4
					radius += display_speed * dt * 50
				elif radius < 270 and is_opening:
					display_speed -= 5
					radius += display_speed * dt * 50
				elif 270 < radius < 300:
					radius -= (display_speed // 3) * dt * 50
					is_opening = False

			win.blit(win_copy, (0, 0))

			center_x, center_y = Width // 2, Height // 2
			total_buttons = len(self.buttons_config)
			start_angle = -math.pi / 2 

			# Общий цикл для отрисовки и обработки кнопок
			for idx, (slot_name, text_key, img1, img2, action) in enumerate(self.buttons_config):

				angle = start_angle + (2 * math.pi * idx) / total_buttons
				
				# Координаты центра текущей кнопки
				btn_x = center_x + math.cos(angle) * radius
				btn_y = center_y + math.sin(angle) * radius
				# Проверка наведения мыши
				is_hovered = (btn_x - slot_size // 2 < mouse_x < btn_x + slot_size // 2) and (btn_y - slot_size // 2 < mouse_y < btn_y + slot_size // 2)

				# Управление состояниями анимации слота
				anim_data = self.game.inventory.special_slot_animations.get(slot_name, [False, 0, 10])
				
				if is_hovered:
					if anim_data[0]: # Если уже наведены
						if anim_data[1] < dt * 150:
							anim_data[1] += dt * 30
							anim_data[2] = abs(anim_data[2] - dt * 90)
					else:
						anim_data = [True, 0, 10]
					
					if release:
						result = action()
						if result == "close_menu":
							is_closing = True
							display_speed = 7
						elif result is not None:
							return result # Возвращаем метод переключения меню (например, main_menu)
				else:
					if anim_data[0]:
						anim_data[0] = False
						anim_data[1] = 0
					elif anim_data[1] < dt * 250:
						anim_data[1] += dt * 30

				# Сохраняем обновленные данные анимации обратно в объект игры
				self.game.inventory.special_slot_animations[slot_name] = anim_data

				# Отрисовка иконки кнопки
				if anim_data[0] and Settings["Interface"]["Inventory slots animation"]:
					size = max(1, int(slot_size - anim_data[2])) # Защита от нулевого/отрицательного размера scale
					try:
						scaled_img = pygame.transform.scale(img2, (size, size))
						win.blit(scaled_img, (btn_x - size // 2, btn_y - size // 2))
					except pygame.error:
						win.blit(img2, (btn_x - slot_size // 2, btn_y - slot_size // 2))
				else:
					win.blit(img1, (btn_x - slot_size // 2, btn_y - slot_size // 2))

				# Отрисовка подписи к кнопке
				text(t(text_key), btn_x, btn_y + slot_size // 2 + 8, alignment=True)

			pygame.display.update()
			animate_click(dt, self.game.mouse_x, self.game.mouse_y)
			win_fill(alpha=100 - Settings["Display"]["Brightness"])

