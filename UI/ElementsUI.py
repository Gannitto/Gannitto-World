import pygame
import time
import math
from typing import Callable, Any, Optional
from Translator import t
from Globals import path
from Config import Settings, menu_color_light, menu_color_medium, menu_color_dark, bigTextInfo, win
from Functions import vibrate
from InputSystem import input_system
from Sound import play_sound

def _lerp_color(c1, c2, t_val):
	t_val = max(0.0, min(1.0, t_val))
	return (
		int(c1[0] + (c2[0] - c1[0]) * t_val),
		int(c1[1] + (c2[1] - c1[1]) * t_val),
		int(c1[2] + (c2[2] - c1[2]) * t_val)
	)

text_cache = {}

class UIElement:
	"""Базовый класс для всех UI элементов"""
	def __init__(self, x: int, y: int, width: int, height: int, label: str=""):
		self.x = x
		self.y = y
		self.width = width
		self.height = height
		self.label = label
		if self.label in text_cache:
			self.label_surface = text_cache[self.label]
		else:
			self.label_surface = self.font.render(t(self.label), False, self.color).convert_alpha()
			text_cache[self.label] = self.label_surface
		if label == "":
			self.label_width = 0
		else:
			self.label_width = self.font.size(t(self.label))[0] + 10
		self.rect = pygame.Rect(x + self.label_width, y, width, height)
		self.is_focused = False
		self.last_time = pygame.time.get_ticks()
		self.shake_timer = 0.0

	def _get_dt(self) -> float:
		now = pygame.time.get_ticks()
		dt = min((now - self.last_time) / 1000.0, 0.1)
		self.last_time = now
		return dt

	def trigger_shake(self):
		if Settings["Display"].get("UI animations", True):
			self.shake_timer = 0.25

	def _get_shake_offset(self, dt: float) -> int:
		if self.shake_timer > 0:
			self.shake_timer = max(0.0, self.shake_timer - dt)
			return int(math.sin(self.shake_timer * 60) * 6 * (self.shake_timer / 0.25))
		return 0
	
	def handle_click(self, mouse_x: int, mouse_y: int, release: bool) -> bool:
		return self.rect.collidepoint(mouse_x, mouse_y) and release
	
	def draw(self, show_focus=False):
		pass

	def activate(self):
		cx, cy = self.rect.center
		self.handle_click(cx, cy, release=True)

	def draw_focus(self):
		if self.is_focused:
			focus_rect = self.rect.inflate(10, 10)
			pygame.draw.rect(win, menu_color_dark, focus_rect, 3, border_radius=5)


class ToggleButton(UIElement):

	"""Переключатель с плавной заливкой и пружинистым откликом"""

	def __init__(self, x: int, y: int, label: str, get_value: Callable, set_value: Callable, 
				 font=bigTextInfo, color=menu_color_medium):
		self.get_value = get_value
		self.set_value = set_value
		self.font = font
		self.color = color
		super().__init__(x, y, 71, 71, label)
		self.fill_progress = 1.0 if self.get_value() else 0.0
		self.pop_timer = 0.0
	
	def draw(self, show_focus=False):

		dt = self._get_dt()
		val = self.get_value()

		target_fill = 1.0 if val else 0.0
		if Settings["Display"]["UI animations"]:
			self.fill_progress += (target_fill - self.fill_progress) * min(1.0, 15.0 * dt)
			if self.pop_timer > 0:
				self.pop_timer = max(0.0, self.pop_timer - dt)
			elif self.fill_progress != 0 and val:
				self.fill_progress = 1.0
		else:
			self.fill_progress = target_fill
			self.pop_timer = 0.0

		scale_offset = 0
		if self.pop_timer > 0:
			scale_offset = int(math.sin((self.pop_timer / 0.2) * math.pi * 1.5) * -6)
		
		draw_rect = self.rect.inflate(scale_offset, scale_offset)

		win.blit(self.label_surface, (self.x, self.y + 10))
		
		if self.fill_progress > 0.02:
			fill_w = int((draw_rect.width - 10) * self.fill_progress)
			fill_h = int((draw_rect.height - 10) * self.fill_progress)
			fill_rect = pygame.Rect(0, 0, fill_w, fill_h)
			fill_rect.center = draw_rect.center
			pygame.draw.rect(win, self.color, fill_rect)
		card_surf = pygame.Surface((draw_rect[2], draw_rect[3]), pygame.SRCALPHA)
		pygame.draw.rect(card_surf, (20, 24, 34, 150), (0, 0, draw_rect[2] + 10, draw_rect[3] + 10), border_radius=5)
		win.blit(card_surf, draw_rect)

		pygame.draw.rect(win, self.color, draw_rect, 5, border_radius=5)
		
		sym_color = menu_color_light if self.fill_progress > 0.5 else self.color
		sym_surf = self.font.render("✓" if val else "x", True, sym_color)
		sym_rect = sym_surf.get_rect(center=draw_rect.center)
		win.blit(sym_surf, sym_rect)

		if show_focus:
			self.draw_focus()
	
	def handle_click(self, mouse_x: int, mouse_y: int, release: bool) -> bool:
		if super().handle_click(mouse_x, mouse_y, release):
			play_sound("Button click")
			vibrate()
			self.set_value(not self.get_value())
			if Settings["Display"].get("UI animations", True):
				self.pop_timer = 0.2
			return True
		return False


class InputField(UIElement):
	"""Поле ввода текста или числа с пульсацией при вводе и тряской при ошибке"""
	def __init__(self, x: int, y: int, label: str, get_value: Callable, set_value: Callable, font=bigTextInfo, color=menu_color_medium, width=None, unit="", can_write_text=False, max_len=3):
		self.get_value = get_value
		self.set_value = set_value
		self.font = font
		self.color = color
		self.is_active = False
		self.input_text = ""
		self.unit = unit
		self.can_write_text = can_write_text
		self.max_len = max_len
		self.width = (font.size("a" * max_len)[0] + 20) or width
		super().__init__(x, y, self.width, 71, label)
	
	def draw(self, show_focus=False):
		dt = self._get_dt()
		shake_x = self._get_shake_offset(dt)

		target_active = 1.0 if self.is_active else 0.0

		win.blit(self.label_surface, (self.x, self.y + 10))

		border_color = self.color
		if self.is_active and Settings["Display"]["UI animations"]:
			pulse = (math.sin(time.time() * 6.0) + 1.0) * 0.5
			border_color = _lerp_color(self.color, menu_color_dark, 0.3 + pulse * 0.7)
		elif self.is_active:
			border_color = menu_color_dark

		draw_rect = self.rect.move(shake_x, 0)
		card_surf = pygame.Surface((draw_rect[2], draw_rect[3]), pygame.SRCALPHA)
		pygame.draw.rect(card_surf, (20, 24, 34, 150), (0, 0, draw_rect[2] + 10, draw_rect[3] + 10), border_radius=5)
		pygame.draw.rect(card_surf, border_color, (0, 0, draw_rect[2], draw_rect[3]), 5, border_radius=5)
		win.blit(card_surf, draw_rect)
		
		if not self.is_active:
			val = str(self.get_value())
			if val in text_cache:
				text_surface = text_cache[val]
			else:
				text_surface = self.font.render(val, True, self.color).convert_alpha()
				text_cache[val] = text_surface
			win.blit(text_surface, (self.x + self.label_width + 10 + shake_x, self.y + 10))
		
		if self.unit != "":
			percent = self.font.render(self.unit, True, self.color)
			win.blit(percent, (self.x + self.label_width + self.width + 5 + shake_x, self.y + 10))
		if show_focus:
			self.draw_focus()
	
	def handle_click(self, mouse_x: int, mouse_y: int, release: bool) -> bool:
		if super().handle_click(mouse_x, mouse_y, release):
			play_sound("Button click")
			vibrate()
			self.is_active = not self.is_active
			if self.is_active:
				self.input_text = str(self.get_value())
				input_system.start_input(self.label + " Input Field", self.x + self.label_width + 10, self.y + 10, text_size=Settings["Display"]["Big font size"], only_numbers = not self.can_write_text, max_len=self.max_len, input_text=str(self.get_value()))
			else:
				input_system.stop_input()
				self.input_text = input_system.last_text
				if self.input_text:
					try:
						self.set_value(self.input_text if self.can_write_text else int(self.input_text))
					except ValueError:
						self.trigger_shake()
				self.input_text = ""
			return True
		return False
	
	def handle_keyboard(self, events):
		if not self.is_active:
			return False
		for event in events:
			if event.type == pygame.KEYDOWN and event.unicode and event.unicode.isprintable():
				if len(input_system.input_text) >= self.max_len:
					self.trigger_shake()
				elif not self.can_write_text and not event.unicode.isdigit():
					self.trigger_shake()

		input_system.handle_input(events)
		self.input_text = input_system.last_text
		if not input_system.inputting:
			self.is_active = False
			if self.input_text:
				try:
					self.set_value(self.input_text if self.can_write_text else int(self.input_text))
				except ValueError:
					self.trigger_shake()
			self.input_text = ""

	def update_text_pos(self):
		if not self.is_active:
			return
		input_system.text_y = self.y + 10


class DropdownList(UIElement):

	"""Выпадающий список с плавным раскрытием"""

	def __init__(self, x: int, y: int, label: str, get_value: Callable, set_value: Callable, font=bigTextInfo, color=menu_color_medium, width=None, unit="", can_write_text=False, max_len=3, options=()):

		self.get_value = get_value
		self.set_value = set_value
		self.font = font
		self.color = color
		self.is_active = False
		self.input_text = ""
		self.unit = unit
		self.can_write_text = can_write_text
		self.max_len = max_len
		self.width = (font.size("a" * max_len)[0] + 20) or width
		super().__init__(x, y, self.width, 71, label)
		self.right_rect = pygame.Rect(x + self.label_width + self.width - 5, y, 71, 71)
		self.options = options
		self.open_progress = 0.0
	
	def draw(self, show_focus=False):

		dt = self._get_dt()
		anim_enabled = Settings["Display"].get("UI animations", True)
		target_open = 1.0 if self.is_active else 0.0

		if anim_enabled:
			self.open_progress += (target_open - self.open_progress) * min(1.0, 16.0 * dt)
		else:
			self.open_progress = target_open

		win.blit(self.label_surface, (self.x, self.y + 10))

		if self.open_progress > 0.01:
			total_h = len(self.options) * 66 + 5
			cur_h = int(total_h * self.open_progress)
			list_w = self.width + self.label_width + 66
			clip_rect = pygame.Rect(self.x, self.y + 66, list_w, cur_h)
			
			old_clip = win.get_clip()
			win.set_clip(clip_rect)
			
			pygame.draw.rect(win, menu_color_light, clip_rect, border_radius=5)
			for num, option in enumerate(self.options):
				opt_y = self.y + 66 + num * 66
				pygame.draw.rect(win, self.color, (self.x, opt_y, list_w, 71), 5, border_radius=5)
				val = str(self.options[num])
				if val in text_cache:
					text_surface = text_cache[val]
				else:
					text_surface = self.font.render(val, True, self.color).convert_alpha()
					text_cache[val] = text_surface
				win.blit(text_surface, (self.x + 10, opt_y + 10))

			win.set_clip(old_clip)

		pygame.draw.rect(win, self.color, self.rect, 5, border_radius=5)
		pygame.draw.rect(win, self.color, self.right_rect, 5, border_radius=5)

		val = str(self.get_value())
		if val in text_cache:
			text_surface = text_cache[val]
		else:
			text_surface = self.font.render(val, True, self.color).convert_alpha()
			text_cache[val] = text_surface
		win.blit(text_surface, (self.x + self.label_width + 10, self.y + 10))

		arrow_char = " ^" if self.is_active else " V"
		val = str(self.get_value())
		if arrow_char in text_cache:
			text_surface = text_cache[arrow_char]
		else:
			text_surface = self.font.render(arrow_char, True, self.color).convert_alpha()
			text_cache[arrow_char] = text_surface
		win.blit(text_surface, (self.x + self.label_width + self.width + 5, self.y + 10))
		if self.unit != "":
			percent = self.font.render(self.unit, True, self.color)
			win.blit(percent, (self.x + self.label_width + self.width + 5, self.y + 10))
		if show_focus:
			self.draw_focus()

	def get_focus_rect(self):
		return self.rect.union(self.right_rect)

	def handle_click(self, mouse_x: int, mouse_y: int, release: bool) -> bool:

		if (self.rect.collidepoint(mouse_x, mouse_y) or self.right_rect.collidepoint(mouse_x, mouse_y)) and release:
			play_sound("Button click")
			self.is_active = not self.is_active
			vibrate()
			return True

		if self.is_active:
			for num, option in enumerate(self.options):
				if pygame.Rect(self.x, self.y + 66 + num * 66, self.width + self.label_width + 66, 71).collidepoint((mouse_x, mouse_y)):
					play_sound("Button click")
					self.set_value(self.options[num])
					vibrate()
					self.is_active = False
					return True

		return False
	def update_text_pos(self):
		if not self.is_active:
			return
		input_system.text_y = self.y + 10

class ColorInputField(UIElement):

	"""Поле ввода цвета с пульсацией активного канала"""

	def __init__(self, x: int, y: int, label: str, get_value: Callable, set_value: Callable, font=bigTextInfo, color=menu_color_medium, width=None):

		self.get_value = get_value
		self.set_value = set_value
		self.font = font
		self.color = color
		self.is_active = False
		self.input_text = ["", "", ""]
		self.active_input_num = 0
		self.width = (font.size("a" * 3)[0] + 20) or width
		super().__init__(x, y, self.width, 71, label)

		self.rects = (
		pygame.Rect(self.x + self.label_width, self.y, self.width, 71),
		pygame.Rect(self.x + self.label_width + self.width + 10, self.y, self.width, 71),
		pygame.Rect(self.x + self.label_width + self.width * 2 + 20, self.y, self.width, 71)
		)

	def draw(self, show_focus=False):

		dt = self._get_dt()
		anim_enabled = Settings["Display"].get("UI animations", True)
		shake_x = self._get_shake_offset(dt)
		win.blit(self.label_surface, (self.x, self.y + 10))

		for num, rect in enumerate(self.rects):
			is_cur = self.is_active and num == self.active_input_num
			draw_rect = rect.move(shake_x if is_cur else 0, 0)
			border_color = self.color
			if is_cur and anim_enabled:
				pulse = (math.sin(time.time() * 6.0) + 1.0) * 0.5
				border_color = _lerp_color(self.color, menu_color_dark, 0.3 + pulse * 0.7)
			elif is_cur:
				border_color = menu_color_dark

			draw_rect = rect.move(shake_x, 0) if is_cur else rect
			card_surf = pygame.Surface((draw_rect[2], draw_rect[3]), pygame.SRCALPHA)
			pygame.draw.rect(card_surf, (20, 24, 34, 150), (0, 0, draw_rect[2] + 10, draw_rect[3] + 10), border_radius=5)
			pygame.draw.rect(card_surf, border_color, (0, 0, draw_rect[2], draw_rect[3]), 5, border_radius=5)
			win.blit(card_surf, draw_rect)
			if not is_cur:
				val = str(self.get_value(num))
				if val in text_cache:
					text_surface = text_cache[val]
				else:
					text_surface = self.font.render(val, True, self.color).convert_alpha()
					text_cache[val] = text_surface
				win.blit(text_surface, (self.x + self.label_width + 10 + (self.width + 10) * num, self.y + 10))

		if show_focus:
			self.draw_focus()

	def handle_click(self, mouse_x: int, mouse_y: int, release: bool) -> bool:

		for num, rect in enumerate(self.rects):
			if rect.collidepoint(mouse_x, mouse_y) and release:
				play_sound("Button click")
				vibrate()
				self.is_active = not self.is_active
				self.active_input_num = num
				if self.is_active:
					self.input_text[self.active_input_num] = str(self.get_value(self.active_input_num))
					input_system.start_input(self.label + " Input Field", self.x + self.label_width + 10 + (self.width + 10) * self.active_input_num, self.y + 10, text_size=Settings["Display"]["Big font size"], only_numbers=True, max_len=3, input_text=str(self.get_value(self.active_input_num)))
				else:
					input_system.stop_input()
					self.input_text[self.active_input_num] = input_system.last_text
					if self.input_text[self.active_input_num]:
						try:
							self.set_value(int(self.input_text[self.active_input_num]), self.active_input_num)
						except ValueError:
							self.trigger_shake()
							return True
		return False

	def handle_keyboard(self, events):

		if not self.is_active:
			return False

		input_system.handle_input(events)
		for event in events:
			if event.type == pygame.KEYDOWN and event.unicode and event.unicode.isprintable():
				if len(input_system.input_text) >= 3 or not event.unicode.isdigit():
					self.trigger_shake()

		if not input_system.inputting:
			self.input_text[self.active_input_num] = input_system.last_text
			self.is_active = False
			if self.input_text[self.active_input_num]:
				try:
					self.set_value(int(self.input_text[self.active_input_num]), self.active_input_num)
				except ValueError:
					self.trigger_shake()
					self.input_text[self.active_input_num] = ""

	def update_text_pos(self):
		if not self.is_active:
			return
		input_system.text_y = self.y + 10


class Button(UIElement):
	"""Обычная кнопка"""
	def __init__(self, x: int, y: int, width: int, height: int, label: str, 
				 callback: Callable, font=bigTextInfo, color=menu_color_medium):
		super().__init__(x, y, width, height)
		self.label = label
		self.callback = callback
		self.font = font
		self.color = color
	
	def draw(self, show_focus=False):
		pygame.draw.rect(win, self.color, self.rect, 2, border_radius=5)
		text_rect = self.label_surface.get_rect(center=self.rect.center)
		win.blit(self.label_surface, text_rect)
		if show_focus:
			self.draw_focus()
	
	def handle_click(self, mouse_x: int, mouse_y: int, release: bool) -> bool:
		if super().handle_click(mouse_x, mouse_y, release):
			self.callback()
			return True
		return False

class TouchScrollerOld:
	def __init__(self, drag_threshold=15):
		self.is_touching = False
		self.is_dragging = False
		self.start_y = 0
		self.last_y = 0
		self.drag_threshold = drag_threshold  # Сколько пикселей нужно провести, чтобы считать это свайпом

	def handle_events(self, events, bias, max_bias):
		"""
		Обновляет смещение (bias) при свайпе.
		Возвращает новое значение bias.
		"""
		
		need_to_update = False

		for event in events:
			if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
				self.is_touching = True
				self.is_dragging = False
				self.start_y = event.pos[1]
				self.last_y = event.pos[1]

			elif event.type == pygame.MOUSEMOTION and self.is_touching:
				current_y = event.pos[1]
				dy = current_y - self.last_y

				# Проверяем, превышен ли порог, чтобы отличить свайп от обычного нажатия
				if not self.is_dragging and abs(current_y - self.start_y) > self.drag_threshold:
					self.is_dragging = True

				if self.is_dragging:
					bias += dy
					# Ограничиваем прокрутку границами (предполагается, что max_bias <= 0)
					bias = max(max_bias, min(0, bias))
					self.last_y = current_y
					need_to_update = True

			elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
				self.is_touching = False

		return bias, need_to_update

	def can_click(self):
		"""
		Возвращает True, если палец отпустили без свайпа (значит, это был клик).
		"""
		was_dragging = self.is_dragging
		self.is_dragging = False
		return not was_dragging

class TouchScroller:

	def __init__(self, drag_threshold=15):

		self.is_touching = False
		self.is_dragging = False
		self.start_y = 0
		self.last_y = 0
		self.drag_threshold = drag_threshold
		self.velocity = 0.0 # Скорость для инерции после отпускания пальца/мыши

	def handle_events(self, events, target_bias, max_bias):
		
		need_to_update = False
		for event in events:
			if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
				self.is_touching = True
				self.is_dragging = False
				self.start_y = event.pos[1]
				self.last_y = event.pos[1]
				self.velocity = 0.0
			elif event.type == pygame.MOUSEMOTION and self.is_touching:
				current_y = event.pos[1]
				dy = current_y - self.last_y
				if not self.is_dragging and abs(current_y - self.start_y) > self.drag_threshold:
					self.is_dragging = True
				if self.is_dragging:
					target_bias += dy
					target_bias = max(max_bias, min(0, target_bias))
					self.velocity = dy * 25.0 # Запоминаем импульс броска
					self.last_y = current_y
					need_to_update = True
			elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
				self.is_touching = False
		return target_bias, need_to_update

	def update_inertia(self, target_bias, max_bias, dt):

		"""Применяет затухающую инерцию свайпа"""

		if not self.is_touching and abs(self.velocity) > 1.0:
			target_bias += self.velocity * dt
			target_bias = max(max_bias, min(0, target_bias))
			self.velocity *= max(0.0, 1.0 - 8.0 * dt)
			return target_bias, True
		self.velocity = 0.0
		return target_bias, False

	def can_click(self):
		was_dragging = self.is_dragging
		self.is_dragging = False
		return not was_dragging

