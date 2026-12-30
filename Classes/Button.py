import pygame
from Sound import play_sound
from Functions import vibrate
from Cache import load
from Config import menu_color_medium, menu_color_light, textInfo, bigTextInfo, win
import pygame
from Config import path, menu_color_light, menu_color_medium, menu_color_dingy, menu_color_dark, Settings

_pixel_font = pygame.font.Font(path + "GannittoWorld-Regular.ttf", 10)

def create_button_textures(label: str, scale: int = 4):
	"""
	Генерирует две текстуры кнопки (обычную и при наведении) по пиксельной сетке.
	scale: множитель увеличения (по умолчанию берется из UI scaling * 3 или 4).
	"""

	# Рендер текста без сглаживания для сохранения четких пикселей
	text_surf_norm = _pixel_font.render(label, False, menu_color_medium)
	text_surf_hov = _pixel_font.render(label, False, menu_color_dark)

	text_w = text_surf_norm.get_width()
	base_w = text_w + 5
	base_h = 16

	# Светлая текстура
	surf1 = pygame.Surface((base_w, base_h)).convert()
	surf1.fill(menu_color_medium)  # Внешняя рамка 1px
	pygame.draw.rect(surf1, menu_color_light, (1, 1, base_w - 2, base_h - 2))  # Внутренний фон
	surf1.blit(text_surf_norm, (3, 2))

	# Тёмная текстура
	surf2 = pygame.Surface((base_w, base_h)).convert()
	surf2.fill(menu_color_dark)
	pygame.draw.rect(surf2, menu_color_dingy, (1, 1, base_w - 2, base_h - 2))
	surf2.blit(text_surf_hov, (3, 2))
	
	line_y = 13
	pygame.draw.line(surf2, menu_color_dark, (3, line_y), (3 + text_w - 2, line_y), 1)

	# Масштабирование
	final_size = (base_w * scale, base_h * scale)
	return (
		pygame.transform.scale(surf1, final_size),
		pygame.transform.scale(surf2, final_size)
	)

class Button:

	def __init__(self, X: int=0, Y: int=0, image1: pygame.Surface=None, image2: pygame.Surface=None, surface=win, alignment=False, sound=True, cooldown=0.15, info=None, action=None, allow_hold=False, text=None, scale=None, name=None, hover_shift_x: int=10):

		if text is not None:
			image1, image2 = create_button_textures(text, scale or 4)
		elif name is not None:
			image1 = load(f"{path}Images/Buttons/{name}.png", scale)
			image2 = load(f"{path}Images/Buttons/{name} 2.png", scale)
		elif image1 is None or image2 is None:
			raise ValueError("Необходимо передать либо image1 и image2, либо параметр text")
		
		self.w = image1.get_width()
		self.h = image2.get_height()

		self.x = X
		self.y = Y

		self.image = image1
		self.image1 = image1
		# Делается копия image2, чтобы безопасно менять её прозрачность
		self.image2 = image2.copy()

		self.surface = surface
		self.alignment = alignment

		self.sound = sound
		self.cooldown = cooldown

		self.info = info
		self.hold = 0
		self.info_y = 0
		self.info_speed = 3
		self.info_forward = True
		self.info_back = False

		self.action = action
		self.allow_hold = allow_hold
		self.on = True
		
		self.hovered = False
		self.is_pressed = False
		self.is_released = False
		self.is_activated = False
		self.last_trigger_time = 0
		self.sub_index = 0

		# Параметры анимации
		self.hover_progress = 0.0
		self.press_progress = 0.0
		self.hover_shift_x = hover_shift_x
		self.last_time = pygame.time.get_ticks()
		self.click_anim_timer = 0.0

	def get_sub_count(self) -> int:
		return 1

	def get_focus_rect(self) -> pygame.Rect:
		if self.alignment:
			return pygame.Rect(self.x - self.w / 2, self.y - self.h / 2, self.w, self.h)
		return pygame.Rect(self.x, self.y, self.w, self.h)

	def activate(self):
		if not self.on:
			return
		if self.sound:
			play_sound("Button click")
		vibrate()
		self.is_released = True
		self.is_activated = True
		self.click_anim_timer = 0.18
		if self.action is not None:
			self.action()

	def main(self, action=None, dt: float=None):

		"""Главная функция кнопки"""

		now = pygame.time.get_ticks()
		if dt is None:
			dt = (now - self.last_time) / 1000.0
		self.last_time = now
		dt = min(dt, 0.1) # Защита от скачков при лагах
		if self.click_anim_timer > 0:
			self.click_anim_timer = max(0.0, self.click_anim_timer - dt)

		if not self.on:
			self.image = self.image2
			self.image2.set_alpha(255)
			self.draw()
			return

		mouse_x, mouse_y = pygame.mouse.get_pos()
		click = pygame.mouse.get_pressed()

		self.is_released = False
		# Если кнопка была активирована, то на 1 тик она становится нажатой, чтобы выполнилось дейтсвие в условии button.is_released
		if self.is_activated:
			self.is_activated = False
			self.is_released = True
		
		# Логика всплывающей подсказки (без изменений)
		if self.info_back:
			if self.info_y <= 0:
				self.info_back = False
				self.info_y = 0
				self.info_speed = 3
				self.info_forward = True
			else:
				self.info_speed += 2
				self.info_y -= self.info_speed
		elif self.hold > 20:
			if self.info_y < 60:
				self.info_speed += 7
				self.info_y += self.info_speed
			elif self.info_y < 100 and self.info_forward:
				self.info_speed -= 4
				self.info_y += self.info_speed
			elif 100 < self.info_y < 130:
				self.info_y -= self.info_speed // 4
				self.info_forward = False

		if self.info is not None and self.info_y != 0:
			if self.alignment:
				pygame.draw.rect(self.surface, menu_color_medium, (self.x - textInfo.size(self.info)[0] // 2 - 5, self.y - self.h / 2 - self.info_y - 5, textInfo.size(self.info)[0] + 10, 28))
				self.surface.blit(textInfo.render(self.info, True, menu_color_medium, menu_color_light), (self.x - textInfo.size(self.info)[0] // 2, self.y - self.h / 2 - self.info_y))
			else:
				pygame.draw.rect(self.surface, menu_color_medium, (self.x - self.w // 2 - textInfo.size(self.info)[0] // 2 - 5, self.y - self.h / 2 - self.info_y - 5, textInfo.size(self.info)[0] + 10, 28))
				self.surface.blit(textInfo.render(self.info, True, menu_color_medium, menu_color_light), (self.x - self.w // 2 - textInfo.size(self.info)[0] // 2, self.y - self.info_y))

		# Проверка наведения
		if self.alignment:
			self.hovered = (self.x - self.w / 2 < mouse_x < self.x + self.w / 2 and self.y - self.h / 2 < mouse_y < self.y + self.h / 2)
		else:
			self.hovered = (self.x < mouse_x < self.x + self.w and self.y < mouse_y < self.y + self.h)

		if self.hovered:
			self.hold += 1
		else:
			self.hold = 0
			if self.info_y > 0:
				self.info_back = True
		
		if self.get_pressed():
			if self.sound:
				play_sound("Button click")
			vibrate()
			self.is_released = True
			self.click_anim_timer = 0.18

			if self.action is not None:
				self.action()
			if action is not None:
				action()
		if not click[0]:
			self.is_pressed = False

		# Обновление анимаций

		is_animating_click = self.click_anim_timer > 0
		target_hover = 1.0 if (self.hovered or is_animating_click) else 0.0
		target_press = 1.0 if ((self.hovered and click[0]) or self.click_anim_timer > 0.09) else 0.0

		if Settings["Interface"]["UI animations"]:
			speed = 14.0
			self.hover_progress += (target_hover - self.hover_progress) * min(1.0, speed * dt)
			self.press_progress += (target_press - self.press_progress) * min(1.0, 22.0 * dt)
		else:
			self.hover_progress = target_hover
			self.press_progress = target_press

		self.draw()
		
	def draw(self):

		# Выезд при наведении + вдавливание вниз-вправо при зажатии
		ui_scale = Settings["Interface"]["UI scaling"]
		shift_x = round(self.hover_shift_x * self.hover_progress + 2 * ui_scale * self.press_progress)
		shift_y = round(2 * ui_scale * self.press_progress)

		draw_x = (self.x - self.w / 2 if self.alignment else self.x) + shift_x
		draw_y = (self.y - self.h / 2 if self.alignment else self.y) + shift_y

		if not self.on:
			self.surface.blit(self.image2, (draw_x, draw_y))
			return

		self.surface.blit(self.image1, (draw_x, draw_y))

		# Поверх плавно проявляем активную текстуру
		if self.hover_progress > 0.01:
			alpha = int(255 * self.hover_progress)
			self.image2.set_alpha(alpha)
			self.surface.blit(self.image2, (draw_x, draw_y))

	def get_pressed(self) -> bool:

		"""Проверяет, нажата ли кнопка"""
		click = pygame.mouse.get_pressed()
		current_time = pygame.time.get_ticks()
		if self.hovered and click[0]:
			self.is_pressed = True
			if self.allow_hold:
				return True
		else:
			if not click[0]:
				if self.is_pressed and self.hovered:
					if current_time - self.last_trigger_time > self.cooldown * 1000:
						self.last_trigger_time = current_time
						return True
		return False

