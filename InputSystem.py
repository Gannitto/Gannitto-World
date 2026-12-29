import pygame
import time
from ClipboardManager import paste
import re
from Config import Settings, menu_color_medium, win
from Functions import text

# Работа с Android для мобильной версии игры

try:
	from jnius import autoclass, PythonJavaClass, java_method, cast
	PythonActivity = autoclass("org.kivy.android.PythonActivity")
	Context = autoclass("android.content.Context")
	InputMethodManager = autoclass("android.view.inputmethod.InputMethodManager")
	EditText = autoclass("android.widget.EditText")
	ViewGroupLayoutParams = autoclass("android.view.ViewGroup$LayoutParams")
	TextWatcher = autoclass("android.text.TextWatcher")
	JavaString = autoclass("java.lang.String")

	ANDROID = True
	_dummy_edit_text = None
	_text_watcher = None

	def _make_char_seq(text_str):
		return cast("java.lang.CharSequence", JavaString(text_str))

	class Runnable(PythonJavaClass):
		__javainterfaces__ = ["java/lang/Runnable"]

		def __init__(self, func):
			super().__init__()
			self.func = func

		@java_method("()V")
		def run(self):
			self.func()

	class DummyTextWatcher(PythonJavaClass):
		__javainterfaces__ = ["android/text/TextWatcher"]

		def __init__(self, on_backspace_callback):
			super().__init__()
			self.on_backspace = on_backspace_callback
			self.ignore_change = False

		@java_method("(Ljava/lang/CharSequence;III)V")
		def beforeTextChanged(self, s, start, count, after):
			pass

		@java_method("(Ljava/lang/CharSequence;III)V")
		def onTextChanged(self, s, start, before, count):
			if self.ignore_change:
				return
			# Если символов стало меньше (before > count) — HeliBoard стёрла символ через deleteSurroundingText
			if before > count:
				diff = before - count
				for _ in range(diff):
					self.on_backspace()

		@java_method("(Landroid/text/Editable;)V")
		def afterTextChanged(self, s):
			if self.ignore_change:
				return
			# Если буфер опустел меньше чем до 5 символов, молча пополняем его
			if s.length() < 5:
				self.ignore_change = True
				try:
					s.replace(0, s.length(), _make_char_seq("aaaaaaaaaa"))
					if _dummy_edit_text is not None:
						_dummy_edit_text.setSelection(10)
				except Exception as e:
					print("Watcher buffer refill error:", e)
				finally:
					self.ignore_change = False

	def _on_android_backspace():
		event = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_BACKSPACE, mod=0, unicode="")
		pygame.event.post(event)

	def reset_android_ime_buffer():
		"""Оставлено для совместимости, теперь буфером управляет DummyTextWatcher"""
		pass

	def toggle_android_keyboard(show: bool):
		if not ANDROID:
			return
		def _toggle():
			global _dummy_edit_text, _text_watcher
			try:
				activity = PythonActivity.mActivity
				imm = activity.getSystemService(Context.INPUT_METHOD_SERVICE)
				decor_view = activity.getWindow().getDecorView()

				if show:
					if _dummy_edit_text is None:
						_dummy_edit_text = EditText(activity)
						_dummy_edit_text.setAlpha(0.0)
						params = ViewGroupLayoutParams(1, 1)
						activity.addContentView(_dummy_edit_text, params)

						_text_watcher = DummyTextWatcher(_on_android_backspace)
						_dummy_edit_text.addTextChangedListener(_text_watcher)

					if _text_watcher is not None:
						_text_watcher.ignore_change = True

					_dummy_edit_text.setText(_make_char_seq("aaaaaaaaaa"))
					_dummy_edit_text.setSelection(10)

					if _text_watcher is not None:
						_text_watcher.ignore_change = False

					_dummy_edit_text.setFocusable(True)
					_dummy_edit_text.setFocusableInTouchMode(True)
					_dummy_edit_text.requestFocus()
					imm.showSoftInput(_dummy_edit_text, InputMethodManager.SHOW_FORCED)
				else:
					if _dummy_edit_text is not None:
						imm.hideSoftInputFromWindow(_dummy_edit_text.getWindowToken(), 0)
						_dummy_edit_text.clearFocus()
					else:
						imm.hideSoftInputFromWindow(decor_view.getWindowToken(), 0)

					from Globals import enable_immersive_mode
					enable_immersive_mode()
			except Exception as e:
				print("Keyboard toggle error:", e)

		PythonActivity.mActivity.runOnUiThread(Runnable(_toggle))

except Exception as e:
	print("Android init error:", e)
	ANDROID = False

pygame.key.set_repeat(500, 50) 

class InputSystem:
	def __init__(self):
		self.input_text = ""
		self.stop_input()
		
	def start_input(self,
				 input_name,
				 text_x=0,
				 text_y=0,
				 text_color_=menu_color_medium,
				 text_size=Settings["Display"]["Small font size"],
				 text_alignment=False,
				 text_letter_spacing=10,
				 text_surface=win,
				 text_max_width=0,
				 text_max_height=0,
				 text_space_between_strings=10,
				 only_numbers=False,
				 max_len=-1,
				 max_line_len=-1,
				 max_lines=-1,
				 input_text="",
				 allow_new_lines=False,
				 tab_callback=None,
				 arrow_up_callback=None,
				 arrow_down_callback=None
				 ):

		self.input_text = ""
		self.inputting = True
		self.input_name = input_name
		self.cursor_position = 0
		self.preferred_col = None
		self.cursor_timer = time.time()
		self.show_cursor = False
		self.text_x = text_x
		self.text_y = text_y
		self.text_color = text_color_
		self.text_size = text_size
		self.text_alignment = text_alignment
		self.text_letter_spacing = text_letter_spacing
		self.text_surface = text_surface
		self.text_max_width = text_max_width
		self.text_max_height = text_max_height
		self.text_space_between_strings = text_space_between_strings
		self.only_numbers = only_numbers
		self.max_len = max_len
		self.max_line_len = max_line_len
		self.max_lines = max_lines
		self.allow_new_lines = allow_new_lines
		self.tab_callback = tab_callback
		self.arrow_up_callback = arrow_up_callback
		self.arrow_down_callback = arrow_down_callback

		pygame.key.start_text_input()
		if ANDROID:
			toggle_android_keyboard(True)
		pygame.key.set_text_input_rect(pygame.Rect(text_x, text_y, max(text_max_width, 200), max(text_max_height, 50)))

		# Прогоняем начальный текст через общую логику ограничений
		if input_text:
			self._insert_text(input_text)

	def stop_input(self):

		self.last_text = self.input_text
		self.input_text = ""
		self.inputting = False
		self.input_name = None
		self.cursor_position = 0
		self.preferred_col = None
		self.cursor_timer = 0
		self.show_cursor = False
		self.text_x = 0
		self.text_y = 0
		self.text_color = menu_color_medium
		self.text_size = 20
		self.text_alignment = False
		self.text_letter_spacing = 10
		self.text_surface = win
		self.text_max_width = 0
		self.text_max_height = 0
		self.text_space_between_strings = 10
		self.only_numbers = False
		self.max_len = -1
		self.max_line_len = -1
		self.max_lines = -1
		self.allow_new_lines = False
		self.tab_callback = None
		self.arrow_up_callback = None
		self.arrow_down_callback = None

		try:
			pygame.key.stop_text_input()
		except Exception:
			pass

		if ANDROID:
			toggle_android_keyboard(False)

	def _insert_text(self, new_text):
		"""Единый метод для безопасной вставки текста с учетом всех лимитов и автопереносов"""
		if not new_text:
			return

		self.preferred_col = None

		if self.only_numbers:
			new_text = re.sub(r"\D", "", new_text)

		# Если переносы запрещены, убираем их из вставляемого текста
		if not self.allow_new_lines:
			new_text = new_text.replace("\r", "").replace("\n", "")
		else:
			new_text = new_text.replace("\r\n", "\n").replace("\r", "\n")

		for char in new_text:
			# Проверка на общую максимальную длину
			if self.max_len != -1 and len(self.input_text) >= self.max_len:
				break

			# Определяем длину текущей строки до курсора
			last_nl = self.input_text.rfind("\n", 0, self.cursor_position)
			current_line_start = 0 if last_nl == -1 else last_nl + 1
			current_line_len = self.cursor_position - current_line_start

			if char == "\n":
				if not self.allow_new_lines:
					continue
				# Проверяем лимит количества строк
				if self.max_lines != -1 and self.input_text.count("\n") + 1 >= self.max_lines:
					continue
				
				self.input_text = self.input_text[:self.cursor_position] + "\n" + self.input_text[self.cursor_position:]
				self.cursor_position += 1
			else:
				# Если текущая строка достигла max_line_len, пробуем сделать автоперенос
				if self.max_line_len != -1 and current_line_len >= self.max_line_len:
					if self.allow_new_lines:
						# Если достигнут лимит строк, дальше печатать нельзя
						if self.max_lines != -1 and self.input_text.count("\n") + 1 >= self.max_lines:
							break
						# Проверяем, хватит ли общей длины и на перенос, и на сам символ
						if self.max_len != -1 and len(self.input_text) + 2 > self.max_len:
							break

						self.input_text = self.input_text[:self.cursor_position] + "\n" + self.input_text[self.cursor_position:]
						self.cursor_position += 1
					else:
						# Если переносы запрещены, просто не даем писать длиннее max_line_len
						break

				self.input_text = self.input_text[:self.cursor_position] + char + self.input_text[self.cursor_position:]
				self.cursor_position += 1

	def _find_word_start(self):
		"""Ищет индекс начала слова слева от курсора (для Ctrl+Left и Ctrl+Backspace)"""
		if self.cursor_position == 0:
			return 0
		
		left_text = self.input_text[:self.cursor_position]
		stripped = left_text.rstrip()
		if not stripped:
			return 0
		matches = list(re.finditer(r"\s\S", stripped))
		if matches:
			return matches[-1].start() + 1
		return 0

	def _find_word_end(self):
		"""Ищет индекс конца слова справа от курсора (для Ctrl+Right и Ctrl+Delete)"""
		if self.cursor_position >= len(self.input_text):
			return len(self.input_text)
			
		right_text = self.input_text[self.cursor_position:]
		stripped = right_text.lstrip()
		if not stripped:
			return len(self.input_text)
			
		match = re.search(r"\s", stripped)
		if match:
			spaces_skipped = len(right_text) - len(stripped)
			return self.cursor_position + spaces_skipped + match.start()
		return len(self.input_text)

	def _get_current_line_bounds(self):
		"""Возвращает индексы начала и конца текущей строки"""
		line_start = self.input_text.rfind("\n", 0, self.cursor_position) + 1
		line_end = self.input_text.find("\n", self.cursor_position)
		if line_end == -1:
			line_end = len(self.input_text)
		return line_start, line_end

	def _move_vertical(self, direction):
		"""Перемещает курсор вверх (-1) или вниз (1) по строкам"""
		line_start, line_end = self._get_current_line_bounds()
		current_col = self.cursor_position - line_start

		if self.preferred_col is None:
			self.preferred_col = current_col

		if direction == -1:  # Вверх
			if line_start == 0:
				# Если первая (или единственная) строка — идём в начало
				self.cursor_position = 0
				self.preferred_col = None
			else:
				prev_line_end = line_start - 1
				prev_line_start = self.input_text.rfind("\n", 0, prev_line_end) + 1
				prev_line_len = prev_line_end - prev_line_start
				self.cursor_position = prev_line_start + min(self.preferred_col, prev_line_len)

		elif direction == 1:  # Вниз
			if line_end == len(self.input_text):
				# Если последняя (или единственная) строка — идём в конец
				self.cursor_position = len(self.input_text)
				self.preferred_col = None
			else:
				next_line_start = line_end + 1
				next_line_end = self.input_text.find("\n", next_line_start)
				if next_line_end == -1:
					next_line_end = len(self.input_text)
				next_line_len = next_line_end - next_line_start
				self.cursor_position = next_line_start + min(self.preferred_col, next_line_len)

		self.show_cursor = True

	def handle_input(self, events):

		if not self.inputting:
			return

		current_time = time.time() * 1000

		for event in events:
			if event.type == pygame.KEYDOWN:
				self.holding_key = event.key
				self.key_timer = current_time + 500
				self.trigger_key_action(event.key)

				if event.key == pygame.K_AC_BACK:
					self.stop_input()
					return

			elif event.type == pygame.KEYUP:
				if hasattr(self, "holding_key") and event.key == self.holding_key:
					self.holding_key = None

			elif event.type == pygame.TEXTINPUT:
				if not (pygame.key.get_mods() & pygame.KMOD_CTRL):
					self._insert_text(event.text)

		if hasattr(self, "holding_key") and self.holding_key is not None:
			keys_pressed = pygame.key.get_pressed()
			if keys_pressed[self.holding_key]:
				if current_time >= self.key_timer:
					self.trigger_key_action(self.holding_key)
					self.key_timer = current_time + 25
			else:
				self.holding_key = None

		if time.time() - self.cursor_timer >= Settings["Game"]["Cursor blink rate"]:
			self.cursor_timer = time.time()
			self.show_cursor = not self.show_cursor

		self.draw_input_text()
	
	def draw_input_text(self):
		result_text = self.input_text
		if self.show_cursor:
			cursor_symbol = "|"
		else:
			cursor_symbol = " "
		result_text = result_text[:self.cursor_position] + cursor_symbol + result_text[self.cursor_position:]
		text(result_text, self.text_x, self.text_y, self.text_color, self.text_size, self.text_alignment, self.text_letter_spacing, self.text_surface, self.text_max_width, self.text_max_height, False, self.text_space_between_strings)

	def trigger_key_action(self, key):
		"""Вспомогательный метод для выполнения действия клавиши"""
		ctrl_pressed = pygame.key.get_mods() & pygame.KMOD_CTRL

		# Сбрасываем запомненный столбец при любом действии, кроме стрелок вверх/вниз
		if key not in (pygame.K_UP, pygame.K_DOWN):
			self.preferred_col = None

		if key == pygame.K_RETURN:
			if self.allow_new_lines:
				self._insert_text("\n")
			else:
				self.stop_input()
			
		elif key == pygame.K_BACKSPACE:
			if self.cursor_position > 0:
				if ctrl_pressed:
					start_pos = self._find_word_start()
					self.input_text = self.input_text[:start_pos] + self.input_text[self.cursor_position:]
					self.cursor_position = start_pos
				else:
					self.input_text = self.input_text[:self.cursor_position - 1] + self.input_text[self.cursor_position:]
					self.cursor_position -= 1
			
			# Буфер Android не должен быть пустым, чтобы работало стирание текста
			if ANDROID and _dummy_edit_text is not None:
				reset_android_ime_buffer()
	
		elif key == pygame.K_DELETE:
			if self.cursor_position < len(self.input_text):
				if ctrl_pressed:
					end_pos = self._find_word_end()
					self.input_text = self.input_text[:self.cursor_position] + self.input_text[end_pos:]
				else:
					self.input_text = self.input_text[:self.cursor_position] + self.input_text[self.cursor_position + 1:]
				
		elif key == pygame.K_LEFT:
			if ctrl_pressed:
				self.cursor_position = self._find_word_start()
			else:
				self.cursor_position = max(0, self.cursor_position - 1)
			self.show_cursor = True
			
		elif key == pygame.K_RIGHT:
			if ctrl_pressed:
				self.cursor_position = self._find_word_end()
			else:
				self.cursor_position = min(len(self.input_text), self.cursor_position + 1)
			self.show_cursor = True

		elif key == pygame.K_UP:
			if self.arrow_up_callback:
				self.arrow_up_callback(self.input_text)
			else:
				self._move_vertical(-1)

		elif key == pygame.K_DOWN:
			if self.arrow_down_callback:
				self.arrow_down_callback(self.input_text)
			else:
				self._move_vertical(1)

		elif key == pygame.K_HOME:
			if ctrl_pressed:
				self.cursor_position = 0
			else:
				line_start, _ = self._get_current_line_bounds()
				self.cursor_position = line_start
				self.show_cursor = True

		elif key == pygame.K_END:
			if ctrl_pressed:
				self.cursor_position = len(self.input_text)
			else:
				_, line_end = self._get_current_line_bounds()
				self.cursor_position = line_end
				self.show_cursor = True
		elif key == pygame.K_TAB:
			if self.tab_callback:
				new_text = self.tab_callback(self.input_text)
				if new_text is not None:
					self.input_text = new_text
					self.cursor_position = len(self.input_text)
					self.show_cursor = True

		elif key == pygame.K_v and ctrl_pressed:
			clipboard_text = paste()
			if clipboard_text:
				self._insert_text(clipboard_text)

input_system = InputSystem()

