from Assets import Heart
from Translator import t
from TooltipSystem import TooltipSystem
from Config import win, Width, Height, slot_size

class BarRenderer:

	def __init__(self, game):
		self.game = game

	def show_health_bar(self, game):
		if self.game.player.god_mode:
			return
		for heart_x in range(self.game.player.HP // 10):
			win.blit(Heart, (Width - 50 - heart_x * (slot_size // 2 + 8), 10))
		if Width - 10 - self.game.player.HP // 10 * 40 < game.mouse_x < Width - 10 and 40 < game.mouse_y < 104:
			self.game.tooltip.set(t("Health bar"), priority=TooltipSystem.PRIORITY_UI)

