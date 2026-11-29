import pygame
from Globals import win, textInfo
from Config import Settings, text_color

def draw_panel(
	x: int,
	y: int,
	lines: list,
	anchor: str = "topleft",
	align: str = "left",
	padding: int = 10,
	line_spacing: int = 4,
	bg_color: tuple = (20, 24, 34, 190),
	border_color: tuple = None,
	border_width: int = 2,
	border_radius: int = 6,
	min_width: int = 0
) -> pygame.Rect:
	"""
	Отрисовывает стилизованную полупрозрачную плашку с текстом.

	lines: список кортежей (текст, цвет, шрифт) или (текст, цвет) или просто строк.
	anchor: точка привязки координат (x, y) — "topleft", "topright", "bottomleft", "bottomright", "center".
	align: выравнивание строк внутри плашки — "left", "right", "center".
	Возвращает pygame.Rect отрисованной плашки.
	"""
	if not lines:
		return pygame.Rect(x, y, 0, 0)

	if border_color is None:
		border_color = Settings["Color"]["Menu color medium"]

	rendered_lines = []
	for item in lines:
		if isinstance(item, str):
			txt, col, font = item, text_color, textInfo
		elif len(item) == 2:
			txt, col = item
			font = textInfo
		else:
			txt, col, font = item

		rendered_lines.append(font.render(str(txt), True, col))

	max_text_w = max(surf.get_width() for surf in rendered_lines)
	total_text_h = sum(surf.get_height() for surf in rendered_lines) + line_spacing * (len(rendered_lines) - 1)

	box_w = max(min_width, max_text_w + padding * 2)
	box_h = total_text_h + padding * 2

	# Расчёт координат с учётом якоря (anchor)
	rect = pygame.Rect(0, 0, box_w, box_h)
	setattr(rect, anchor, (x, y))

	# Отрисовка фона и рамки
	bg_surface = pygame.Surface((box_w, box_h), pygame.SRCALPHA)
	pygame.draw.rect(bg_surface, bg_color, (0, 0, box_w, box_h), border_radius=border_radius)
	if border_width > 0:
		pygame.draw.rect(bg_surface, border_color, (0, 0, box_w, box_h), border_width, border_radius=border_radius)
	win.blit(bg_surface, rect.topleft)

	# Отрисовка текста
	current_y = rect.y + padding
	for surf in rendered_lines:
		if align == "right":
			text_x = rect.right - padding - surf.get_width()
		elif align == "center":
			text_x = rect.centerx - surf.get_width() // 2
		else:  # "left"
			text_x = rect.x + padding

		win.blit(surf, (text_x, current_y))
		current_y += surf.get_height() + line_spacing

	return rect

