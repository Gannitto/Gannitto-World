import pygame
from Globals import win, textInfo, bigTextInfo
from Config import Settings, text_color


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
		if not Settings["Display"]["Description of the object on hover"]:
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
		"""Отрисовывает самую приоритетную подсказку в правом верхнем углу"""
		if self.current_tooltip is None or not Settings["Display"]["Description of the object on hover"]:
			return

		Width, _ = pygame.display.get_surface().get_size()
		lines = []

		# Формируем список строк для рендера: (текст, шрифт, цвет)
		lines.append((self.current_tooltip["title"], textInfo, self.current_tooltip["color"]))

		if self.current_tooltip["subtitle"]:
			lines.append((self.current_tooltip["subtitle"], textInfo, (200, 200, 200)))

		if self.current_tooltip["hint"]:
			lines.append((self.current_tooltip["hint"], textInfo, (150, 220, 150)))

		# Вычисляем размеры подложки (фона) под самый длинный текст
		padding = 10
		line_spacing = 4
		rendered_lines = [font.render(txt, True, col) for txt, font, col in lines]

		max_width = max(surf.get_width() for surf in rendered_lines)
		total_height = sum(surf.get_height() for surf in rendered_lines) + line_spacing * (len(rendered_lines) - 1)

		box_w = max_width + padding * 2
		box_h = total_height + padding * 2
		box_x = Width - box_w - 10
		box_y = 10

		# Полупрозрачная темная подложка, чтобы текст читался на любом биоме и фоне
		bg_surface = pygame.Surface((box_w, box_h), pygame.SRCALPHA)
		pygame.draw.rect(bg_surface, (20, 24, 34, 190), (0, 0, box_w, box_h), border_radius=6)
		pygame.draw.rect(bg_surface, Settings["Color"]["Menu color medium"], (0, 0, box_w, box_h), 2, border_radius=6)
		win.blit(bg_surface, (box_x, box_y))

		# Отрисовка текста внутри плашки
		current_y = box_y + padding
		for surf in rendered_lines:
			# Выравнивание по правому краю внутри плашки (или замените на box_x + padding для левого)
			text_x = box_x + box_w - padding - surf.get_width()
			win.blit(surf, (text_x, current_y))
			current_y += surf.get_height() + line_spacing

