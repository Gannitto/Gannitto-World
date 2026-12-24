import pygame
from Assets import arrow_down, arrow_left, arrow_right, arrow_up, arrow_down2, arrow_left2, arrow_right2, arrow_up2, Open_inventory_slot, Open_inventory_slot2, Chat_slot1, Chat_slot2, Radial_menu_slot1, Radial_menu_slot2, RMB_mode_slot1, RMB_mode_slot2
from Classes import Button
from Config import Settings, hot_keys, slot_size, win, Width, Height

class MobileControl:
	def __init__(self, game):
		self.game = game
		self._last_ui_state = None
		self.init_buttons()
		# 1. Компактная поверхность только под крестовину (420x420 вместо всего экрана!)
		self.dpad_rect = pygame.Rect(10, Height - 414, 286 + arrow_right.get_width() - 10, 414)
		self.dpad_surface = pygame.Surface(self.dpad_rect.size, pygame.SRCALPHA)
		self._last_dpad_state = None

		# 2. Компактная поверхность только под 3 правые кнопки
		right_w = slot_size + 20
		right_h = (slot_size + 16) * 3 + 10
		self.right_rect = pygame.Rect(Width - right_w, Height - right_h, right_w, right_h)
		self.right_surface = pygame.Surface(self.right_rect.size, pygame.SRCALPHA)
		self._last_right_state = None

	def init_buttons(self):

		self.up_b = Button(148, Height - 414, arrow_up, arrow_up2, sound=False, cooldown=0, allow_hold=True)
		self.left_b = Button(10, Height - 276, arrow_left, arrow_left2, sound=False, cooldown=0, allow_hold=True)
		self.down_b = Button(148, Height - 138, arrow_down, arrow_down2, sound=False, cooldown=0, allow_hold=True)
		self.right_b = Button(286, Height - 276, arrow_right, arrow_right2, sound=False, cooldown=0, allow_hold=True)

	def move_player(self, dx=0, dy=0):
		self.game.player.dx = dx
		self.game.player.dy = dy

	def handle_events(self, events):
		for event in events:
			if event.type in (pygame.KEYDOWN, pygame.KEYUP) and event.key == pygame.K_AC_BACK:
				event.key = hot_keys["Close"]

	def _rebuild_ui_surface(self, up_p, left_p, down_p, right_p):
		self.ui_surface.fill((0, 0, 0, 0))
		
		# Крестовина
		self.ui_surface.blit(arrow_up2 if up_p else arrow_up, (148, Height - 414))
		self.ui_surface.blit(arrow_left2 if left_p else arrow_left, (10, Height - 276))
		self.ui_surface.blit(arrow_down2 if down_p else arrow_down, (148, Height - 138))
		self.ui_surface.blit(arrow_right2 if right_p else arrow_right, (286, Height - 276))

		# Кнопки меню/чата/ПКМ
		self.ui_surface.blit(Open_inventory_slot2 if self.game.inventory_open else Open_inventory_slot, (10 + 10 * (slot_size + 16), 10))
		self.ui_surface.blit(Radial_menu_slot1, (Width - slot_size - 10, Height - slot_size - 10))
		self.ui_surface.blit(Chat_slot2 if self.game.chat_open else Chat_slot1, (Width - slot_size - 10, Height - slot_size * 2 - 26))
		self.ui_surface.blit(RMB_mode_slot2 if self.game.mobile_rmb_mode else RMB_mode_slot1, (Width - slot_size - 10, Height - (slot_size + 16) * 3 - 10))

	def _rebuild_dpad(self, up_p, left_p, down_p, right_p):
		self.dpad_surface.fill((0, 0, 0, 0))
		# Координаты локальные внутри dpad_surface (смещение -10 по X, -(Height - 414) по Y)
		ox, oy = self.dpad_rect.x, self.dpad_rect.y
		self.dpad_surface.blit(arrow_up2 if up_p else arrow_up, (148 - ox, Height - 414 - oy))
		self.dpad_surface.blit(arrow_left2 if left_p else arrow_left, (10 - ox, Height - 276 - oy))
		self.dpad_surface.blit(arrow_down2 if down_p else arrow_down, (148 - ox, Height - 138 - oy))
		self.dpad_surface.blit(arrow_right2 if right_p else arrow_right, (286 - ox, Height - 276 - oy))

	def _rebuild_right(self):
		self.right_surface.fill((0, 0, 0, 0))
		ox, oy = self.right_rect.x, self.right_rect.y
		self.right_surface.blit(Radial_menu_slot1, (Width - slot_size - 10 - ox, Height - slot_size - 10 - oy))
		self.right_surface.blit(Chat_slot2 if self.game.chat_open else Chat_slot1, (Width - slot_size - 10 - ox, Height - slot_size * 2 - 26 - oy))
		self.right_surface.blit(RMB_mode_slot2 if self.game.mobile_rmb_mode else RMB_mode_slot1, (Width - slot_size - 10 - ox, Height - (slot_size + 16) * 3 - 10 - oy))

	def show_buttons(self, dt):
		if not Settings["Game"]["Mobile control"]:
			return

		mx, my = self.game.mouse_x, self.game.mouse_y
		pressed = self.game.click_l

		up_p = pressed and (148 <= mx <= 148 + arrow_up.get_width()) and (Height - 414 <= my <= Height - 414 + arrow_up.get_height())
		left_p = pressed and (10 <= mx <= 10 + arrow_left.get_width()) and (Height - 276 <= my <= Height - 276 + arrow_left.get_height())
		down_p = pressed and (148 <= mx <= 148 + arrow_down.get_width()) and (Height - 138 <= my <= Height - 138 + arrow_down.get_height())
		right_p = pressed and (286 <= mx <= 286 + arrow_right.get_width()) and (Height - 276 <= my <= Height - 276 + arrow_right.get_height())

		if up_p: self.move_player(dy=1)
		if left_p: self.move_player(dx=-1)
		if down_p: self.move_player(dy=-1)
		if right_p: self.move_player(dx=1)

		# Обновляем и рисуем только маленький прямоугольник крестовины
		dpad_state = (up_p, left_p, down_p, right_p)
		if dpad_state != self._last_dpad_state:
			self._rebuild_dpad(*dpad_state)
			self._last_dpad_state = dpad_state
		win.blit(self.dpad_surface, self.dpad_rect.topleft)

		# Обновляем и рисуем только правую полоску кнопок
		right_state = (self.game.chat_open, self.game.mobile_rmb_mode)
		if right_state != self._last_right_state:
			self._rebuild_right()
			self._last_right_state = right_state
		win.blit(self.right_surface, self.right_rect.topleft)

		# Кнопка инвентаря (один маленький спрайт)
		win.blit(Open_inventory_slot2 if self.game.inventory_open else Open_inventory_slot, (10 + 10 * (slot_size + 16), 10))

		# Обработка кликов
		if self.game.release:
			if 10 + 10 * (slot_size + 16) <= mx <= 10 + 11 * (slot_size + 16) and 10 <= my <= 10 + slot_size:
				self.game.inventory_open = not self.game.inventory_open
			elif Width - slot_size - 10 <= mx <= Width - 10:
				if Height - slot_size - 10 <= my <= Height - 10:
					result = self.game.radial_menu.radial_menu()
					if result:
						return result
				elif Height - slot_size * 2 - 26 <= my <= Height - slot_size - 26:
					self.game.open_chat()
				elif Height - (slot_size + 16) * 3 - 10 <= my <= Height - (slot_size + 16) * 2 - 10:
					self.game.mobile_rmb_mode = not self.game.mobile_rmb_mode

