import pygame
from Config import Settings, text_color, textInfo, win

_panel_cache = {}
_MAX_CACHE_SIZE = 64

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
	if not lines:
		return pygame.Rect(x, y, 0, 0)

	if border_color is None:
		border_color = tuple(Settings["Color"]["Menu color medium"])

	# Формируем хэшируемый ключ из содержимого и параметров стиля
	normalized_lines = []
	for item in lines:
		if isinstance(item, str):
			normalized_lines.append((item, tuple(text_color), textInfo))
		elif len(item) == 2:
			normalized_lines.append((str(item[0]), tuple(item[1]), textInfo))
		else:
			normalized_lines.append((str(item[0]), tuple(item[1]), item[2]))

	cache_key = (
		tuple(normalized_lines),
		align,
		padding,
		line_spacing,
		tuple(bg_color),
		border_color,
		border_width,
		border_radius,
		min_width
	)

	panel_surface = _panel_cache.get(cache_key)

	if panel_surface is None:
		rendered_lines = [font.render(txt, True, col) for txt, col, font in normalized_lines]

		max_text_w = max(surf.get_width() for surf in rendered_lines)
		total_text_h = sum(surf.get_height() for surf in rendered_lines) + line_spacing * (len(rendered_lines) - 1)

		box_w = max(min_width, max_text_w + padding * 2)
		box_h = total_text_h + padding * 2

		panel_surface = pygame.Surface((box_w, box_h), pygame.SRCALPHA)
		pygame.draw.rect(panel_surface, bg_color, (0, 0, box_w, box_h), border_radius=border_radius)
		if border_width > 0:
			pygame.draw.rect(panel_surface, border_color, (0, 0, box_w, box_h), border_width, border_radius=border_radius)

		current_y = padding
		for surf in rendered_lines:
			if align == "right":
				text_x = box_w - padding - surf.get_width()
			elif align == "center":
				text_x = (box_w - surf.get_width()) // 2
			else:
				text_x = padding

			panel_surface.blit(surf, (text_x, current_y))
			current_y += surf.get_height() + line_spacing

		if len(_panel_cache) >= _MAX_CACHE_SIZE:
			_panel_cache.clear()
		_panel_cache[cache_key] = panel_surface

	rect = panel_surface.get_rect()
	setattr(rect, anchor, (x, y))
	win.blit(panel_surface, rect.topleft)

	return rect

