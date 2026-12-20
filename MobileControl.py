import pygame
from Assets import arrow_down, arrow_left, arrow_right, arrow_up, arrow_down2, arrow_left2, arrow_right2, arrow_up2, Open_inventory_slot, Open_inventory_slot2, Chat_slot1, Chat_slot2, Radial_menu_slot1, Radial_menu_slot2, RMB_mode_slot1, RMB_mode_slot2
from Classes import Button
from Config import Settings, hot_keys, slot_size, win, Width, Height

class MobileControl:
	def __init__(self, game):
		self.game = game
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

	def show_buttons(self, dt):

		if not Settings["Game"]["Mobile control"]:
			return

		self.up_b.main(lambda: self.move_player(dy=1))
		self.left_b.main(lambda: self.move_player(dx=-1))
		self.down_b.main(lambda: self.move_player(dy=-1))
		self.right_b.main(lambda: self.move_player(dx=1))

		win.blit(Open_inventory_slot2 if self.game.inventory_open else Open_inventory_slot, (10 + 10 * (slot_size + 16), 10))
		if 10 + 10 * (slot_size + 16) <= self.game.mouse_x <= 10 + 11 * (slot_size + 16) and 10 <= self.game.mouse_y <= 10 + slot_size and self.game.release:
			self.game.inventory_open = not self.game.inventory_open

		if Width - slot_size - 10 <= self.game.mouse_x <= Width - 10 and Height - slot_size - 10 <= self.game.mouse_y <= Height - 10 and self.game.release:
			win.blit(Radial_menu_slot2, (Width - slot_size - 10, Height - slot_size - 10))
			result = self.game.radial_menu.radial_menu()
			if result:
				return result
		else:
			win.blit(Radial_menu_slot1, (Width - slot_size - 10, Height - slot_size - 10))

		win.blit(Chat_slot2 if self.game.chat_open else Chat_slot1, (Width - slot_size - 10, Height - slot_size * 2 - 26))
		if Width - slot_size - 10 <= self.game.mouse_x <= Width - 10 and Height - slot_size * 2 - 26 <= self.game.mouse_y <= Height - slot_size - 26 and self.game.release:
			self.game.open_chat()
	
		win.blit(RMB_mode_slot2 if self.game.mobile_rmb_mode else RMB_mode_slot1, (Width - slot_size - 10, Height - (slot_size + 16) * 3 - 10))
		if Width - slot_size - 10 <= self.game.mouse_x <= Width - 10 and Height - (slot_size + 16) * 3 - 10 <= self.game.mouse_y <= Height - (slot_size + 16) * 2 - 10 and self.game.release:
			self.game.mobile_rmb_mode = not self.game.mobile_rmb_mode
