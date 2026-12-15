import pygame
from Assets import arrow_down, arrow_left, arrow_right, arrow_up, arrow_down2, arrow_left2, arrow_right2, arrow_up2, Open_inventory_slot, Open_inventory_slot2
from Classes import Button
from Globals import Width, Height, win
from Config import Settings, hot_keys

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

		if not Settings["Game"]["Telephone control"]:
			return

		self.up_b.main(lambda: self.move_player(dy=1))
		self.left_b.main(lambda: self.move_player(dx=-1))
		self.down_b.main(lambda: self.move_player(dy=-1))
		self.right_b.main(lambda: self.move_player(dx=1))
		if self.game.inventory_open:
			win.blit(Open_inventory_slot2, (890, 10))
			if 890 <= self.game.mouse_x <= 954 and 10 <= self.game.mouse_y <= 74 and self.game.click_l:
				self.game.inventory_open = False
		else:
			win.blit(Open_inventory_slot, (810, 10))
			if 810 <= self.game.mouse_x <= 874 and 10 <= self.game.mouse_y <= 74 and self.game.click_l:
				self.game.inventory_open = True
	
