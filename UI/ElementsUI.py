import pygame
import time
from typing import Callable, Any, Optional
from Translator import t
from Globals import path
from Config import Settings, menu_color_medium, menu_color_dark, bigTextInfo, win
from Functions import vibrate
from InputSystem import input_system
from Sound import play_sound

class UIElement:
	"""Базовый класс для всех UI элементов"""
	def __init__(self, x: int, y: int, width: int, height: int, label: str=""):
		self.x = x
		self.y = y
		self.width = width
		self.height = height
		self.label = label
		if label == "":
			self.label_width = 0
		else:
			self.label_width = self.font.size(t(self.label))[0] + 10
		self.rect = pygame.Rect(x + self.label_width, y, width, height)
	
	def handle_click(self, mouse_x: int, mouse_y: int, release: bool) -> bool:
		"""Обрабатывает клик по элементу. Возвращает True если клик был внутри"""
		return self.rect.collidepoint(mouse_x, mouse_y) and release
	
	def draw(self, surface: pygame.Surface, show_focus=False):
		"""Отрисовывает элемент"""
		pass

	def activate(self):
		"""Симулирует клик по центру элемента при нажатии Enter/Space"""
		cx, cy = self.rect.center
		self.handle_click(cx, cy, release=True)

	def draw_focus(self):
		"""Рисует рамку выделения вокруг активного элемента"""
		if self.is_focused:
			# Рисуем подсветку чуть шире основного прямоугольника
			focus_rect = self.rect.inflate(10, 10)
			pygame.draw.rect(win, menu_color_dark, focus_rect, 3)

class ToggleButton(UIElement):
	"""Переключатель (вкл/выкл)"""
	def __init__(self, x: int, y: int, label: str, get_value: Callable, set_value: Callable, 
				 font=bigTextInfo, color=menu_color_medium):
		self.get_value = get_value
		self.set_value = set_value
		self.font = font
		self.color = color
		super().__init__(x, y, 71, 71, label)
	
	def draw(self, show_focus=False):

		text_surface = self.font.render(t(self.label), True, self.color)
		win.blit(text_surface, (self.x, self.y + 10))
		
		# Отрисовка рамки
		pygame.draw.rect(win, self.color, self.rect, 5)
		
		# Отрисовка значения (✓ или x)
		value = "✓" if self.get_value() else "x"
		text_surface = self.font.render(value, True, self.color)
		win.blit(text_surface, (self.x + self.label_width + 25, self.y + 10))
		if show_focus:
			self.draw_focus()
	
	def handle_click(self, mouse_x: int, mouse_y: int, release: bool) -> bool:
		if super().handle_click(mouse_x, mouse_y, release):
			play_sound("Button click")
			vibrate()
			self.set_value(not self.get_value())
			return True
		return False

class InputField(UIElement):
	"""Поле ввода текста или числа"""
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

		text_surface = self.font.render(t(self.label), True, self.color)
		win.blit(text_surface, (self.x, self.y + 10))

		# Отрисовка рамки
		pygame.draw.rect(win, self.color, self.rect, 5)
		
		# Отрисовка значения или вводимого текста
		if not self.is_active:
			text_surface = self.font.render(str(self.get_value()), True, self.color)
			win.blit(text_surface, (self.x + self.label_width + 10, self.y + 10))
		
		# Отрисовка знака для некоторых полей
		if self.unit != "":
			percent = self.font.render(self.unit, True, self.color)
			win.blit(percent, (self.x + self.label_width + self.width + 5, self.y + 10))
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
						self.set_value(self.input_text)
					except ValueError:
						pass
				self.input_text = ""
			return True
		return False
	
	def handle_keyboard(self, events):
		if not self.is_active:
			return False
		input_system.handle_input(events)
		self.input_text = input_system.last_text
		if not input_system.inputting:
			self.is_active = False
			if self.input_text:
				try:
					self.set_value(self.input_text if self.can_write_text else int(self.input_text))
				except ValueError:
					pass
			self.input_text = ""

	def update_text_pos(self):
		if not self.is_active:
			return
		input_system.text_y = self.y + 10

class DropdownList(UIElement):
	"""Поле ввода текста или числа"""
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
	
	def draw(self, show_focus=False):

		text_surface = self.font.render(t(self.label), True, self.color)
		win.blit(text_surface, (self.x, self.y + 10))

		# Отрисовка рамки
		pygame.draw.rect(win, self.color, self.rect, 5)
		pygame.draw.rect(win, self.color, self.right_rect, 5)
		
		# Отрисовка значения или вводимого текста
		if self.is_active:
			for num, option in enumerate(self.options):
				pygame.draw.rect(win, self.color, (self.x, self.y + 66 + num * 66, self.width + self.label_width + 66, 71), 5)
				text_surface = self.font.render(str(self.options[num]), True, self.color)
				win.blit(text_surface, (self.x + 10, self.y + 76 + num * 66))

		text_surface = self.font.render(str(self.get_value()), True, self.color)
		win.blit(text_surface, (self.x + self.label_width + 10, self.y + 10))

		text_surface = self.font.render(" V", True, self.color)
		win.blit(text_surface, (self.x + self.label_width + self.width + 5, self.y + 10))
		
		# Отрисовка знака для некоторых полей
		if self.unit != "":
			percent = self.font.render(self.unit, True, self.color)
			win.blit(percent, (self.x + self.label_width + self.width + 5, self.y + 10))
		if show_focus:
			self.draw_focus()
	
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
					break

		return False
	
	def update_text_pos(self):
		if not self.is_active:
			return
		input_system.text_y = self.y + 10

class ColorInputField(UIElement):
	"""Поле ввода цвета"""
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

		text_surface = self.font.render(t(self.label), True, self.color)
		win.blit(text_surface, (self.x, self.y + 10))

		# Отрисовка рамки
		for num, rect in enumerate(self.rects):
			pygame.draw.rect(win, self.color, rect, 5)
		
			# Отрисовка значения или вводимого текста
			if not self.is_active or num != self.active_input_num:
				text_surface = self.font.render(str(self.get_value(num)), True, self.color)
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
					input_system.start_input(self.label + " Input Field", self.x + self.label_width + 10 + (self.width + 10) * self.active_input_num, self.y + 10, text_size=Settings["Display"]["Big font size"], only_numbers=False, max_len=3, input_text=str(self.get_value(self.active_input_num)))
				else:
					input_system.stop_input()
					self.input_text[self.active_input_num] = input_system.last_text
					if self.input_text[self.active_input_num]:
						try:
							self.set_value(self.input_text[self.active_input_num], self.active_input_num)
						except ValueError:
							pass
				return True
		return False
	
	def handle_keyboard(self, events):
		if not self.is_active:
			return False
		input_system.handle_input(events)
		self.input_text[self.active_input_num] = input_system.last_text
		if not input_system.inputting:
			self.is_active = False
			if self.input_text[self.active_input_num]:
				try:
					self.set_value(int(self.input_text[self.active_input_num]), self.active_input_num)
				except ValueError:
					pass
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
		pygame.draw.rect(win, self.color, self.rect, 2)
		text_surface = self.font.render(t(self.label), True, self.color)
		text_rect = text_surface.get_rect(center=self.rect.center)
		win.blit(text_surface, text_rect)
		if show_focus:
			self.draw_focus()
	
	def handle_click(self, mouse_x: int, mouse_y: int, release: bool) -> bool:
		if super().handle_click(mouse_x, mouse_y, release):
			self.callback()
			return True
		return False
import pygame

class TouchScroller:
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

