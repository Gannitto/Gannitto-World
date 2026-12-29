import pygame
from UI.Panel import draw_panel
from Config import Settings, text_color, textInfo, bigTextInfo, win, slot_size

class TooltipSystem:
	# Константы приоритетов: чем выше число, тем важнее подсказка
	PRIORITY_PLAYER = 10
	PRIORITY_OBJECT = 20
	PRIORITY_ITEM = 30
	PRIORITY_NPC = 40
	PRIORITY_UI = 50

	def __init__(self, game):
		self.game = game
		self.current_tooltip = None
		self.current_priority = -1

	def reset(self):
		"""Вызывается в самом начале каждого кадра"""
		self.current_tooltip = None
		self.current_priority = -1

	def set(self, title: str, subtitle: str = None, hint: str = None, priority: int = 10, color=None):
		"""
		Регистрирует подсказку на текущий кадр.
		title     основной заголовок (название объекта/предмета)
		subtitle  доп. информация (например "Прочность: 80%" или "Для посадки цветов")
		hint      подсказка по управлению (например: "[ЛКМ] Подобрать")
		priority  приоритет отображения
		"""
		if not Settings["Interface"]["Description of the object on hover"]:
			return

		if priority >= self.current_priority:
			self.current_priority = priority
			self.current_tooltip = {
				"title": title,
				"subtitle": subtitle,
				"hint": hint,
				"color": color if color is not None else text_color
			}

	def draw(self):
		if self.current_tooltip is None or not Settings["Interface"]["Description of the object on hover"]:
			return

		Width, _ = pygame.display.get_surface().get_size()
		lines = [(self.current_tooltip["title"], self.current_tooltip["color"])]

		if self.current_tooltip["subtitle"]:
			lines.append((self.current_tooltip["subtitle"], (200, 200, 200)))

		if self.current_tooltip["hint"]:
			lines.append((self.current_tooltip["hint"], Settings["Color"]["Hint color"]))

		draw_panel(
			x=Width - 10,
			y=10 if self.game.player.god_mode else 20 + slot_size // 2,
			lines=lines,
			anchor="topright",
			align="right"
		)
