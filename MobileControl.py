import pygame
from Assets import arrow_down, arrow_left, arrow_right, arrow_up, arrow_down2, arrow_left2, arrow_right2, arrow_up2, Open_inventory_slot, Open_inventory_slot2, Chat_slot1, Chat_slot2, Radial_menu_slot1, Radial_menu_slot2, RMB_mode_slot1, RMB_mode_slot2
from Classes import Button
from Config import Settings, hot_keys, slot_size, win, Width, Height

class MobileControl:
	def __init__(self, game):
		self.game = game
		self.ui_surface = pygame.Surface((Width, Height), pygame.SRCALPHA)
		self._last_ui_state = None
		self.init_buttons()

	def init_buttons(self):

		self.up_b = Button(148, Height - 414, arrow_up, arrow_up2, sound=False, cooldown=0, allow_hold=True)
		self.left_b = Button(10, Height - 276, arrow_left, arrow_left2, sound=False, cooldown=0, allow_hold=True)
		self.down_b = Button(148, Height - 138, arrow_down, arrow_down2, sound=False, cooldown=0, allow_hold=True)
		self.right_b = Button(286, Height - 276, arrow_right, arrow_right2, sound=False, cooldown=0, allow_hold=True)

	def move_player(self, dx=0, dy=0):
		self.game.player.dx = dx
		self.game.player.dy = dy

	def check_events(self, events):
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

	def show_buttons(self, dt):
		if not Settings["Game"]["Mobile control"]:
			return

		mx, my = self.game.mouse_x, self.game.mouse_y
		pressed = self.game.click_l

		# Проверка нажатий крестовины без лишних blit внутри Button.main
		up_p = pressed and (148 <= mx <= 148 + arrow_up.get_width()) and (Height - 414 <= my <= Height - 414 + arrow_up.get_height())
		left_p = pressed and (10 <= mx <= 10 + arrow_left.get_width()) and (Height - 276 <= my <= Height - 276 + arrow_left.get_height())
		down_p = pressed and (148 <= mx <= 148 + arrow_down.get_width()) and (Height - 138 <= my <= Height - 138 + arrow_down.get_height())
		right_p = pressed and (286 <= mx <= 286 + arrow_right.get_width()) and (Height - 276 <= my <= Height - 276 + arrow_right.get_height())

		if up_p: self.move_player(dy=1)
		if left_p: self.move_player(dx=-1)
		if down_p: self.move_player(dy=-1)
		if right_p: self.move_player(dx=1)

		# Перерисовываем UI только если изменилось состояние хотя бы одной кнопки
		current_state = (up_p, left_p, down_p, right_p, self.game.inventory_open, self.game.chat_open, self.game.mobile_rmb_mode)
		if current_state != self._last_ui_state:
			self._rebuild_ui_surface(up_p, left_p, down_p, right_p)
			self._last_ui_state = current_state

		win.blit(self.ui_surface, (0, 0))

		# Обработка кликов (release)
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

