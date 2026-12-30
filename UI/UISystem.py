import pygame
import time
from UI.ElementsUI import DropdownList, ToggleButton, InputField, ColorInputField, Button, TouchScroller
from Config import Settings, statistics, menu_color_light, menu_color_medium, menu_color_dark, win, Width, Height

class UISystem:

	def __init__(self):

		self.load_elements()
		self.bias = 0
		self.max_bias = 0
		self.scroller = TouchScroller()
		self.indent_x = 10
		
		# Навигация: [колонка, индекс_в_колонке, под_индекс_внутри_элемента]
		self.nav_col = 1		  # 0 = левая панель (разделы), 1 = контент
		self.focused_index = 0
		self.sub_index = 0
		self.nav_columns = [[], []] # [список_кнопок_слева, список_элементов_справа]
		
		self.last_focus_time = 0
		self.focus_timeout = 5
		self.show_focus = False
		self.last_time = pygame.time.get_ticks()
		self.focus_rect = None
		self.target_bias = 0.0
		self._cards_cache = {}

	def load_page(self, menu, section, extra_buttons=None, default_col=1, set_positions=True):
		"""
		extra_buttons: список/словарь кнопок для навигации (например, menu.buttons.values() 
					   или кнопки главного меню).
		default_col: с какой колонки начинать (0 - левая панель, 1 - основной контент).
		"""
		self.indent_x = getattr(menu, "indent_x", 10)
		self.bias = 0.0
		self.target_bias = 0.0
		self.scroller.velocity = 0.0
		self.scroller.is_dragging = False
		self.scroller.is_touching = False
		
		if section in self.elements and set_positions:
			self.max_bias = self.set_positions(section)
			self.max_bias = -max(0, (50 + self.max_bias + 80) - Height)
			content_elements = self.elements[section]
		else:
			self.max_bias = 0
			content_elements = []

		left_col = list(extra_buttons) if extra_buttons else []
		self.nav_columns = [left_col, content_elements]

		# Если контент пустой (например, вкладки Help или Keys), фокус идёт на левую колонку
		if not content_elements and left_col:
			self.nav_col = 0
		elif not left_col:
			self.nav_col = 1
		else:
			self.nav_col = default_col

		self.focused_index = 0
		self.sub_index = 0
		self._sync_sub_index()
		self.show_focus = False
		self.focus_rect = None

	def _get_current_list(self):
		return self.nav_columns[self.nav_col]

	def _get_current_element(self):
		lst = self._get_current_list()
		if not lst or self.focused_index >= len(lst):
			return None
		return lst[self.focused_index]

	def _sync_sub_index(self):
		el = self._get_current_element()
		if el:
			max_sub = el.get_sub_count() - 1
			self.sub_index = max(0, min(self.sub_index, max_sub))
			el.sub_index = self.sub_index

	def _get_target_focus_rect(self, section):
		el = self._get_current_element()
		if not el:
			return None
		base_rect = el.get_focus_rect()
		return base_rect.inflate(10, 10)

	def load_elements(self):

		self.elements = {

			"Main menu": [],

			"Worlds menu": [],

			"Help": [],

			"Display": [
				
				InputField(
					400, 0, "Brightness",
					lambda: Settings["Display"]["Brightness"],
					lambda v: Settings["Display"].__setitem__("Brightness", v),
					unit="%"
				),
				InputField(
					400, 0, "Distance",
					lambda: Settings["Display"]["Distance"],
					lambda v: Settings["Display"].__setitem__("Distance", v),
					unit="%"
				),
				ToggleButton(
					400, 0, "Shadows",
					lambda: Settings["Display"]["Shadows"],
					lambda v: Settings["Display"].__setitem__("Shadows", v)
				),
				InputField(
					400, 0, "FPS",
					lambda: Settings["Display"]["FPS"],
					lambda v: Settings["Display"].__setitem__("FPS", v)
				),
				ToggleButton(
					400, 0, "Dim screen when turned off",
					lambda: Settings["Display"]["Dim screen when turned off"],
					lambda v: Settings["Display"].__setitem__("Dim screen when turned off", v)
				),
				ToggleButton(
					400, 0, "Show intro",
					lambda: Settings["Display"]["Show intro"],
					lambda v: Settings["Display"].__setitem__("Show intro", v)
				),
				InputField(
					400, 0, "View distance",
					lambda: Settings["Display"]["View distance"],
					lambda v: Settings["Display"].__setitem__("View distance", v)
				),
				InputField(
					400, 0, "World scaling",
					lambda: Settings["Display"]["World scaling"],
					lambda v: Settings["Display"].__setitem__("World scaling", v)
				),
				InputField(
					400, 0, "Screen width",
					lambda: Settings["Display"]["Screen width"],
					lambda v: Settings["Display"].__setitem__("Screen width", v),
					max_len=4
				),
				InputField(
					400, 0, "Screen height",
					lambda: Settings["Display"]["Screen height"],
					lambda v: Settings["Display"].__setitem__("Screen height", v),
					max_len=4
				)
			],

		"Interface": [
				InputField(
					400, 0, "UI scaling",
					lambda: Settings["Interface"]["UI scaling"],
					lambda v: Settings["Interface"].__setitem__("UI scaling", v)
				),
				InputField(
					400, 0, "Small font size",
					lambda: Settings["Interface"]["Small font size"],
					lambda v: Settings["Interface"].__setitem__("Small font size", v)
				),
				InputField(
					400, 0, "Big font size",
					lambda: Settings["Interface"]["Big font size"],
					lambda v: Settings["Interface"].__setitem__("Big font size", v)
				),
				InputField(
					400, 0, "Inventory transparency",
					lambda: Settings["Interface"]["Inventory transparency"],
					lambda v: Settings["Interface"].__setitem__("Inventory transparency", v),
					unit="%"
				),
				ToggleButton(
					400, 0, "Inventory slots animation",
					lambda: Settings["Interface"]["Inventory slots animation"],
					lambda v: Settings["Interface"].__setitem__("Inventory slots animation", v)
				),
				ToggleButton(
					400, 0, "UI animations",
					lambda: Settings["Interface"]["UI animations"],
					lambda v: Settings["Interface"].__setitem__("UI animations", v)
				),
				ToggleButton(
					400, 0, "Mouse click animation",
					lambda: Settings["Interface"]["Mouse click animation"],
					lambda v: Settings["Interface"].__setitem__("Mouse click animation", v)
				),
				ToggleButton(
					400, 0, "Description of the object on hover",
					lambda: Settings["Interface"]["Description of the object on hover"],
					lambda v: Settings["Interface"].__setitem__("Description of the object on hover", v)
				),
				InputField(
					400, 0, "Cursor blink rate",
					lambda: int(Settings["Interface"]["Cursor blink rate"] * 1000),
					lambda v: Settings["Interface"].__setitem__("Cursor blink rate", int(v) / 1000)
				)
			],

		"Languages":
			[
				DropdownList(
					400, 0, "Language",
					lambda: Settings["Languages"]["Language"],
					lambda v: Settings["Languages"].__setitem__("Language", v),
					max_len=8,
					options=("English", "Russian", "Kazakh")
				),
			],

		"User": [
				InputField(
					400, 0, "Nickname",
					lambda: Settings["User"]["Nickname"],
					lambda v: Settings["User"].__setitem__("Nickname", v),
					can_write_text=True, max_len=10
				)
			],

		"Debug": [

				ToggleButton(
					400, 0, "Developer mode",
					lambda: Settings["Debug"]["Developer mode"],
					lambda v: Settings["Debug"].__setitem__("Developer mode", v)
				),
				ToggleButton(
					400, 0, "Profiling",
					lambda: Settings["Debug"]["Profiling"],
					lambda v: Settings["Debug"].__setitem__("Profiling", v)
				),
				ToggleButton(
					400, 0, "Show hitboxes",
					lambda: Settings["Debug"]["Show hitboxes"],
					lambda v: Settings["Debug"].__setitem__("Show hitboxes", v)
				),
				ToggleButton(
					400, 0, "Show chunk boundaries",
					lambda: Settings["Debug"]["Show chunk boundaries"],
					lambda v: Settings["Debug"].__setitem__("Show chunk boundaries", v)
				),
			],

		"Sound": [
				InputField(
					400, 0, "Music volume",
					lambda: Settings["Sound"]["Music volume"],
					lambda v: Settings["Sound"].__setitem__("Music volume", min(v, 100)),
					unit="%"
				),
				InputField(
					400, 0, "Sound volume",
					lambda: Settings["Sound"]["Sound volume"],
					lambda v: Settings["Sound"].__setitem__("Sound volume", min(v, 100)),
					unit="%"
				)
			],

		"Statistics": [
				InputField(
					400, 0, "Visits to game",
					lambda: statistics["Visits to game"],
					lambda v: ...
				),
				InputField(
					400, 0, "Hours played",
					lambda: int(statistics["Hours played"]),
					lambda v: ...
				),
				InputField(
					400, 0, "Objects destroyed",
					lambda: statistics["Objects destroyed"],
					lambda v: ...
				)
			],

		"Keys": [],

		"Game": [
				ToggleButton(
					400, 0, "Automatically pick up items",
					lambda: Settings["Game"]["Automatically pick up items"],
					lambda v: Settings["Game"].__setitem__("Automatically pick up items", v)
				),
				ToggleButton(
					400, 0, "Mobile control",
					lambda: Settings["Game"]["Mobile control"],
					lambda v: (Settings["Game"].__setitem__("Mobile control", v), Settings["Display"].__setitem__("Screen width", (1280 if v else 0)), Settings["Display"].__setitem__("Screen height", (720 if v else 0)), Settings["Interface"].__setitem__("UI scaling", (2 if v else 1)), Settings["Interface"].__setitem__("Small font size", (40 if v else 20)), Settings["Interface"].__setitem__("Big font size", (50 if v else 40)), Settings["Interface"].__setitem__("Inventory slots animation", (not v)))
				),
				InputField(
					400, 0, "Mouse wheel sensitivity",
					lambda: Settings["Game"]["Mouse wheel sensitivity"],
					lambda v: Settings["Game"].__setitem__("Mouse wheel sensitivity", int(v))
				),
				ToggleButton(
					400, 0, "Swap mouse buttons",
					lambda: Settings["Game"]["Swap mouse buttons"],
					lambda v: Settings["Game"].__setitem__("Swap mouse buttons", v)
				),
			],

		"Color": [
				
				ColorInputField(
					400, 0, "Text color",
					lambda i: Settings["Color"]["Text color"][i],
					lambda v, i: Settings["Color"].__setitem__("Text color", tuple(list(Settings["Color"]["Text color"][:i]) + [min(v, 255)] + list(Settings["Color"]["Text color"][i + 1:])))
				),
				ColorInputField(
					400, 0, "Dark text color",
					lambda i: Settings["Color"]["Dark text color"][i],
					lambda v, i: Settings["Color"].__setitem__("Dark text color", tuple(list(Settings["Color"]["Dark text color"][:i]) + [min(v, 255)] + list(Settings["Color"]["Dark text color"][i + 1:])))
				),
				ColorInputField(
					400, 0, "Menu color light",
					lambda i: Settings["Color"]["Menu color light"][i],
					lambda v, i: Settings["Color"].__setitem__("Menu color light", tuple(list(Settings["Color"]["Menu color light"][:i]) + [min(v, 255)] + list(Settings["Color"]["Menu color light"][i + 1:])))
				),
				ColorInputField(
					400, 0, "Menu color medium",
					lambda i: Settings["Color"]["Menu color medium"][i],
					lambda v, i: Settings["Color"].__setitem__("Menu color medium", tuple(list(Settings["Color"]["Menu color medium"][:i]) + [min(v, 255)] + list(Settings["Color"]["Menu color medium"][i + 1:])))
				),
				ColorInputField(
					400, 0, "Menu color dingy",
					lambda i: Settings["Color"]["Menu color dingy"][i],
					lambda v, i: Settings["Color"].__setitem__("Menu color dingy", tuple(list(Settings["Color"]["Menu color dingy"][:i]) + [min(v, 255)] + list(Settings["Color"]["Menu color dingy"][i + 1:])))),
				ColorInputField(
					400, 0, "Menu color dark",
					lambda i: Settings["Color"]["Menu color dark"][i],
					lambda v, i: Settings["Color"].__setitem__("Menu color dark", tuple(list(Settings["Color"]["Menu color dark"][:i]) + [min(v, 255)] + list(Settings["Color"]["Menu color dark"][i + 1:])))),
				ColorInputField(
					400, 0, "Hint color",
					lambda i: Settings["Color"]["Hint color"][i],
					lambda v, i: Settings["Color"].__setitem__("Hint color", tuple(list(Settings["Color"]["Hint color"][:i]) + [min(v, 255)] + list(Settings["Color"]["Hint color"][i + 1:])))
				)
			],

		"Characters": [],

		"Pets": [],

		"World settings": [
				InputField(
					50, 60, "World name",
					lambda: Settings["Edit world"]["World name"],
					lambda v: Settings["Edit world"].__setitem__("World name", v),
					can_write_text=True, max_len=50
				),
				ToggleButton(
					50, 520, "God mode",
					lambda: Settings["Edit world"]["God mode"],
					lambda v: Settings["Edit world"].__setitem__("God mode", v)
				)
			],

		"Multiplayer settings menu": [
				ToggleButton(
					10, 0, "Connection via the internet",
					lambda: Settings["Multiplayer"]["Connection via the internet"],
					lambda v: Settings["Multiplayer"].__setitem__("Connection via the internet", v)
				),
				ToggleButton(
					10, 0, "Local area network connection",
					lambda: not Settings["Multiplayer"]["Connection via the internet"],
					lambda v: Settings["Multiplayer"].__setitem__("Connection via the internet", not v)
				),
				InputField(
					10, 0, "Port",
					lambda: Settings["Multiplayer"]["Port"],
					lambda v: Settings["Multiplayer"].__setitem__("Port", v),
					max_len=5
				),
				InputField(
					10, 0, "External port",
					lambda: Settings["Multiplayer"]["External port"],
					lambda v: Settings["Multiplayer"].__setitem__("External port", v),
					max_len=10
				),
				InputField(
					10, 0, "Host IP",
					lambda: Settings["Multiplayer"]["Host IP"],
					lambda v: Settings["Multiplayer"].__setitem__("Host IP", v),
					can_write_text=True, max_len=15
				),
				InputField(
					10, 0, "Host port",
					lambda: Settings["Multiplayer"]["Host port"],
					lambda v: Settings["Multiplayer"].__setitem__("Host port", v),
					max_len=10
				)
			]
		}

	def update_bias(self, y):
		self.target_bias = max(min(self.target_bias + y * Settings["Game"]["Mouse wheel sensitivity"], 0), self.max_bias)

	def set_positions(self, section, start_y=50):

		y = 0
		for element in self.elements[section]:
			y += 80
			element.x = self.indent_x
			element.y = start_y + self.bias + y
			
			element.rect.x = element.x + element.label_width
			element.rect.y = start_y + self.bias + y
			
			if hasattr(element, "right_rect"):
				element.right_rect.x = element.x + element.label_width + element.width - 5
				element.right_rect.y = start_y + self.bias + y
			
			if hasattr(element, "update_top_rect"):
				element.update_top_rect()
				
			if hasattr(element, "rects"):
				for num, rect in enumerate(element.rects):
					rect.x = element.x + element.label_width + (element.width + 10) * num
					rect.y = start_y + self.bias + y
					
			if hasattr(element, "handle_keyboard") and element.is_active:
				element.update_text_pos()
		return y
	
	def handle_events(self, events, mouse_x, mouse_y, release, section):
		current_elements = self.elements.get(section, [])
		
		# Проверка, не печатает ли пользователь сейчас
		is_typing = any(
			getattr(el, "is_active", False) and not isinstance(el, DropdownList) 
			for el in current_elements
		)

		for element in current_elements:
			if hasattr(element, "handle_keyboard"):
				element.handle_keyboard(events)

		self.target_bias, need_to_update = self.scroller.handle_events(events, self.target_bias, self.max_bias)
		if need_to_update and not Settings["Interface"]["UI animations"]:
			self.bias = self.target_bias
			self.set_positions(section)

		for event in events:
			if event.type == pygame.KEYDOWN and not is_typing:
				lst = self._get_current_list()
				el = self._get_current_element()

				# ВНИЗ (J / Down)
				if event.key in (pygame.K_DOWN, pygame.K_j) and lst:
					self.focused_index = (self.focused_index + 1) % len(lst)
					self._sync_sub_index()
					self._update_focus_flags(section)
					if self.nav_col == 1:
						self._ensure_visible(section)

				# ВВЕРХ (K / Up)
				elif event.key in (pygame.K_UP, pygame.K_k) and lst:
					self.focused_index = (self.focused_index - 1) % len(lst)
					self._sync_sub_index()
					self._update_focus_flags(section)
					if self.nav_col == 1:
						self._ensure_visible(section)

				# ВПРАВО (L / Right)
				elif event.key in (pygame.K_RIGHT, pygame.K_l):
					if self.nav_col == 0 and self.nav_columns[1]:
						self.nav_col = 1
						self.focused_index = min(self.focused_index, len(self.nav_columns[1]) - 1)
						self.sub_index = 0
						self._sync_sub_index()
						self._update_focus_flags(section)
						self._ensure_visible(section)
					elif el and self.sub_index < el.get_sub_count() - 1:
						self.sub_index += 1
						self._sync_sub_index()
						self._update_focus_flags(section)

				# ВЛЕВО (H / Left)
				elif event.key in (pygame.K_LEFT, pygame.K_h):
					if el and self.sub_index > 0:
						self.sub_index -= 1
						self._sync_sub_index()
						self._update_focus_flags(section)
					elif self.nav_col == 1 and self.nav_columns[0]:
						self.nav_col = 0
						self.focused_index = min(self.focused_index, len(self.nav_columns[0]) - 1)
						self.sub_index = 0
						self._sync_sub_index()
						self._update_focus_flags(section)

				# АКТИВАЦИЯ (Enter / Space)
				elif event.key in (pygame.K_RETURN, pygame.K_SPACE) and el:
					if hasattr(el, "rects"):
						el.activate(self.sub_index)
					else:
						el.activate()
					break

			if event.type == pygame.MOUSEBUTTONUP and event.button == 1:
				if self.scroller.can_click():
					for element in current_elements:
						element.handle_click(mouse_x, mouse_y, release)

	def _ensure_visible(self, section):
		"""Автоматически скроллит список, если выбранный элемент ушел за экран"""
		el = self.elements[section][self.focused_index]
		if el.y + el.height > Height - 40:
			self.target_bias -= (el.y + el.height) - (Height - 40)
		elif el.y < 120:
			self.target_bias += 120 - el.y
		self.target_bias = max(self.max_bias, min(0, self.target_bias))

	def _update_focus_flags(self, section):
		self.show_focus = True
		self.last_focus_time = time.time()
		elements = self.elements[section]
		for i, el in enumerate(elements):
			el.is_focused = (i == self.focused_index)

	def draw_card(self, rect, border_radius=0):
		
		card = (rect, border_radius)
		if card in self._cards_cache:
			card_surf = self._cards_cache[card]
		else:
			card_surf = pygame.Surface((rect[2], rect[3]), pygame.SRCALPHA).convert_alpha()
			pygame.draw.rect(card_surf, (20, 24, 34, 150), (0, 0, rect[2] + 10, rect[3] + 10), border_radius=border_radius)
			pygame.draw.rect(card_surf, menu_color_medium, (0, 0, rect[2], rect[3]), 5, border_radius=border_radius)
			self._cards_cache[card] = card_surf

		win.blit(card_surf, rect)

	def draw(self, section, show_settings_lines: bool = True, menu=None):
		now = pygame.time.get_ticks()
		dt = min((now - self.last_time) / 1000.0, 0.1)
		self.last_time = now

		anim_enabled = Settings["Interface"]["UI animations"]

		# Инерция от свайпа
		if anim_enabled:
			self.target_bias, _ = self.scroller.update_inertia(self.target_bias, self.max_bias, dt)
			if abs(self.target_bias - self.bias) > 0.1:
				self.bias += (self.target_bias - self.bias) * min(1.0, 15.0 * dt)
				self.set_positions(section)
			elif self.bias != self.target_bias:
				self.bias = self.target_bias
				self.set_positions(section)
		else:
			if self.bias != self.target_bias:
				self.bias = self.target_bias
				self.set_positions(section)
		
		if self.show_focus and (time.time() - self.last_focus_time >= self.focus_timeout):
			self.show_focus = False
			self.focus_rect = None

		for element in self.elements[section]:
			# Пропуск элементов, которые находятся вне экрана
			if element.y + element.height < 0 or element.y > Height:
				continue
			element.draw(show_focus=False)

		if show_settings_lines:
			self.show_scrollbar()
			result = self.show_settings_elements(menu, section)
			if result: return result

		if self.show_focus:
			target = self._get_target_focus_rect(section)
			if target:
				if self.focus_rect is None or not anim_enabled:
					self.focus_rect = [float(target.x), float(target.y), float(target.width), float(target.height)]
				else:
					speed = min(1.0, 18.0 * dt) # Скорость перелёта и трансформации
					self.focus_rect[0] += (target.x - self.focus_rect[0]) * speed
					self.focus_rect[1] += (target.y - self.focus_rect[1]) * speed
					self.focus_rect[2] += (target.width - self.focus_rect[2]) * speed
					self.focus_rect[3] += (target.height - self.focus_rect[3]) * speed

				draw_r = pygame.Rect(
					round(self.focus_rect[0]),
					round(self.focus_rect[1]),
					round(self.focus_rect[2]),
					round(self.focus_rect[3])
				)
				pygame.draw.rect(win, menu_color_light, draw_r, 3, border_radius=5)

	def show_settings_elements(self, menu, section):
		
		self.draw_card((0, 0, Width, 105))
		self.draw_card((0, 100, self.indent_x - 18, Height))

		for name, button in menu.buttons.items():
			button.on = name != section
			button.main()
			if button.is_released:
				button.is_released = False
				return getattr(menu, name)

	def show_scrollbar(self):

		visible_height = Height - 103
		content_height = visible_height + abs(self.max_bias)
		scrollbar_height = Height - 103

		bar_height = max(scrollbar_height * (visible_height / content_height), 20)
		max_scroll = content_height - visible_height
		scroll_rel = min(abs(self.bias) / max_scroll, 1.0) if max_scroll > 0 else 0
		bar_y = 103 + scroll_rel * (scrollbar_height - bar_height)
		
		pygame.draw.rect(win, menu_color_medium, (Width - 10, bar_y, 10, bar_height))

