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
	scale *= Settings["Display"]["UI scaling"]

	# Рендер текста без сглаживания для сохранения четких пикселей
	text_surf_norm = _pixel_font.render(label, False, menu_color_medium)
	text_surf_hov = _pixel_font.render(label, False, menu_color_dark)

	text_w = text_surf_norm.get_width()
	base_w = text_w + 5
	base_h = 16

	# Светлая текстура
	surf1 = pygame.Surface((base_w, base_h))
	surf1.fill(menu_color_medium)  # Внешняя рамка 1px
	pygame.draw.rect(surf1, menu_color_light, (1, 1, base_w - 2, base_h - 2))  # Внутренний фон
	surf1.blit(text_surf_norm, (3, 2))

	# Тёмная текстура
	surf2 = pygame.Surface((base_w, base_h))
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

	def __init__(self, X: int=0, Y: int=0, image1: pygame.Surface=None, image2: pygame.Surface=None, surface=win, alignment=False, sound=True, cooldown=0.15, info=None, action=None, allow_hold=False, text=None, scale=None, name=None):

		"""
		Кнопка.
		Аргементы:
		x          Координата x, на которой появится кнопка
		y          Координата y, на которой появится кнопка
		image1     Изображение кнопки
		image2     Изображение кнопки, когда на неё навели
		surface    Плоскость, на которой появится кнопка
		alignment  Выравнивание кнопки по центру своих координат
		sound      Будет ли раздаваться звук при нажатии на кнопку, или нет
		cooldown   Задержка в секундах между срабатываниями (защита от спама)
		info       Текст всплывающей подсказки
		action     Функция, которая выполняется после нажатия
		allow_hold Разрешать ли зажатие
		text       Текст на кнопке
		scale      Масштаьирование
		name       Имя кнопки (можно указать для загрузки из Images/Buttons/)
		"""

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
		self.image2 = image2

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
		self.last_trigger_time = 0
	
	def main(self, action=None):

		"""Главная функция кнопки, которая её показывает и работает с её механикой"""

		if not self.on:
			self.image = self.image2
			self.draw()
			return

		mouse_x, mouse_y = pygame.mouse.get_pos()
		click = pygame.mouse.get_pressed()
		self.is_released = False
		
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

		self.hovered = self.alignment and (self.x - self.w / 2 < mouse_x < self.x + self.w / 2 and self.y - self.h / 2 < mouse_y < self.y + self.h / 2) or not self.alignment and (self.x < mouse_x < self.x + self.w and self.y < mouse_y < self.y + self.h)
		if self.hovered:

			self.image = self.image2
			self.hold += 1

		else:

			self.image = self.image1
			self.hold = 0
			if self.info_y > 0: self.info_back = True
		
		if self.get_pressed():
			if self.sound:
				play_sound("Button click")
			vibrate()
			self.is_released = True

			if self.action is not None:
				self.action()
			if action is not None:
				action()
		if not click[0]:
			self.is_pressed = False

		self.draw()
		
	def draw(self):

		if self.alignment:
			self.surface.blit(self.image, (self.x - self.w / 2, self.y - self.h / 2))
		else:
			self.surface.blit(self.image, (self.x, self.y))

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

