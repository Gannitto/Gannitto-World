import pygame
import sys
from Translator import translator, t
import Saver
from Assets import load, arrow_down, arrow_left, arrow_right, arrow_up, Inventory_slot, Changed_inventory_slot
from Functions import text, win_darken, win_lighten, languages, draw_key, animate_click, win_fill
from UI.UISystem import UISystem
from UI.AnimatedTileBackground import AnimatedTileBackground
from Globals import path, saves_path, default_settings, default_hot_keys, clock
from Config import menu_color_light, menu_color_medium, menu_color_dark, textInfo, bigTextInfo, win, Width, Height
from Classes import Button

ui_system = UISystem()

class SettingsMenu():

	def __init__(self, game, music_channel, set_sound_volume, Settings, hot_keys):

		self.game = game
		self.game.does_lighten = False
		self.page = 1
		self.init_buttons()
		self.music_channel = music_channel
		self.set_sound_volume = set_sound_volume
		self.Settings = Settings
		self.hot_keys = hot_keys
		self.bg = AnimatedTileBackground(speed_x=15.0, speed_y=10.0, tile_image=load(path + "Images/Biomes/Forest.png", 128))

	def page_back(self):
		self.page = max(1, self.page - 1)
	def next_page(self):
		self.page += 1

	def init_buttons(self):

		self.back_button = Button(-20, -20, name="Back", scale=128)
		
		self.buttons = {}
		self.sections = ("Help", "Display", "Interface", "Languages", "User", "Debug", "Sound", "Statistics", "Keys", "Game", "Color")
		for num, button in enumerate(self.sections):
			self.buttons[button] = Button(10, 117 + 75 * num, text=t("Button name " + button))

		max_button_width = 0
		for button in self.buttons:
			if self.buttons[button].w > max_button_width:
				max_button_width = self.buttons[button].w

		self.indent_x = max_button_width + 48
		
		self.page_back_button = Button(361, Height - 138, action=self.page_back, name="Back", scale=128)
		self.page_next_button = Button(Width - 138, Height - 138, action=self.next_page, name="Back", scale=128)
		self.reset_settings_button = Button(Width - 30 - bigTextInfo.size(t("Reset settings"))[0], 10, text=t("Reset settings"))

	def show_reset_settings(self):
		self.reset_settings_button.main()
		if self.reset_settings_button.is_released:
			self.Settings = default_settings
		if self.Settings["Debug"]["Developer mode"]: # Временно
			text("FPS: " + str(int(clock.get_fps())), 10, 10, (255, 255, 255))

	def Help(self):
		
		next_screen = None
		ui_system.load_page(self, "Help", extra_buttons=list(self.buttons.values()))

		while True:

			self.game.mouse_x, self.game.mouse_y = pygame.mouse.get_pos()
			release = False
			events = pygame.event.get()
			self.game.mobile_control.handle_events(events)
			dt = clock.tick(self.game.max_fps) / 1000.0

			for event in events:
				if event.type == pygame.QUIT:
					Saver.save_objects(saves_path + "Settings/Settings.save", self.Settings)
					self.game.save()
					sys.exit()
				elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
					release = True
				if event.type == pygame.KEYUP:
					if event.key == self.hot_keys["Show keys"]:
						self.game.alt_pressed = not self.game.alt_pressed

					if event.key == self.hot_keys["Close"]:
						Saver.save_objects(saves_path + "Settings/Settings.save", self.Settings)
						next_screen = self.game.main_menu.main_menu

			self.bg.draw(win)

			result = ui_system.draw("Help", menu=self)
			if result:
				return result
			ui_system.handle_events(events, self.game.mouse_x, self.game.mouse_y, release, "Display")

			self.back_button.main()
			self.show_reset_settings()
			
			self.page_back_button.main()
			self.page_next_button.main()
			self.page = min(self.page, 2)

			if self.page == 1:
				
				win.blit(bigTextInfo.render(t("Start game"), True, menu_color_medium), (self.indent_x, 123))
				win.blit(textInfo.render(t(" * To move, you can use the arrows or A, S, W and D"), True, menu_color_medium), (self.indent_x, 209)) # между строками 86 пикселей
				win.blit(arrow_up, (459, 239))
				win.blit(arrow_left, (self.indent_x, 313))
				win.blit(arrow_down, (459, 313))
				win.blit(arrow_right, (533, 313))
				pygame.draw.rect(win, menu_color_medium, (701, 239, 64, 64), 6)
				pygame.draw.rect(win, menu_color_medium, (627, 313, 64, 64), 6)
				pygame.draw.rect(win, menu_color_medium, (701, 313, 64, 64), 6)
				pygame.draw.rect(win, menu_color_medium, (775, 313, 64, 64), 6)
				win.blit(bigTextInfo.render("W", True, menu_color_medium), (710, 247))
				win.blit(bigTextInfo.render("A", True, menu_color_medium), (640, 321))
				win.blit(bigTextInfo.render("S", True, menu_color_medium), (716, 321))
				win.blit(bigTextInfo.render("D", True, menu_color_medium), (790, 321))
				win.blit(textInfo.render(t("  Also, you can put an item on the ground by pressing E, and to get it, just click"), True, menu_color_medium), (self.indent_x, 381)) # между строками 30 пикселей
				win.blit(textInfo.render(t("on it!"), True, menu_color_medium), (self.indent_x, 411))
				win.blit(textInfo.render(languages(" * Если вы хотите узнать свой координаты, или что-нибудь ещё, нажмите F2", " * If you want to know you coordinate, or anything more, press F2", "* Координаттарды немесе басқа кез келген нәрсені білгіңіз келсе, F2 пернесін басыңыз"), True, menu_color_medium), (self.indent_x, 441))
				win.blit(textInfo.render(languages("для открытия меню.", "to open the menu", "мәзірді ашу үшін"), True, menu_color_medium), (self.indent_x, 471))
				win.blit(textInfo.render(languages(" * При нажатии на I откроется весь инвентарь, чтобы его закрыть, нажмите", " * Clicking on I will open the entire inventory, to close it, click again.", "* Мен түймешігін бассаңыз, бүкіл тізімді ашамын, оны жабу үшін қайтадан басыңыз"), True, menu_color_medium), (self.indent_x, 501))
				win.blit(textInfo.render(languages("ещё раз", None, None), True, menu_color_medium), (self.indent_x, 531))
				win.blit(textInfo.render(languages(" * В верхнем правом углу есть пункт, в котором можно узнать информацию", " * In the upper right corner there is an item where you can find out", " * Жоғарғы оң жақ бұрышта ақпаратты табуға болатын элемент бар"), True, menu_color_medium), (self.indent_x, 561))
				win.blit(textInfo.render(languages("об объекте, на который вы навели.", "information about the object you hovered over", "меңзерді апарған нысан туралы."), True, menu_color_medium), (self.indent_x, 591))
				
			elif self.page == 2:
				
				win.blit(bigTextInfo.render(languages("Крафт", "Craft", "Қолөнер"), True, menu_color_medium), (self.indent_x, 123))
				win.blit(textInfo.render(languages("   Наверняка, тебе было интересно, что это за слоты под инвентарём. Это", "    Forsnre, you were interesting about the cells under the inventory. This is", "Әлбетте, сіз бұл слоттардың түгендеу астында не бар екенін сұрадыңыз. Бұл"), True, menu_color_medium), (self.indent_x, 209))
				win.blit(textInfo.render(languages("система крафта", "crafting system", "Қолөнер жүйесі"), True, menu_color_medium), (self.indent_x, 239))
				win.blit(Changed_inventory_slot, (self.indent_x, 269))
				win.blit(Changed_inventory_slot, (465, 269))
				win.blit(Inventory_slot, (545, 269))
				win.blit(textInfo.render(languages("   На первый взгляд, всё как-то уныло, но на самом деле, крафтить весело!", "  At first glance, everything is somehow dull, but in fact, crafting is fun!", "Бір қарағанда, бәрі қандай да бір түсініксіз, бірақ шын мәнінде қолөнер қызықты!"), True, menu_color_medium), (self.indent_x, 359))
				win.blit(textInfo.render(languages("Первый слот обозначает объект, который нужен для крафта, например стол.", "The first slot denotes an object that is needed for crafting, such as a table.", "Бірінші ұяшық кесте сияқты өңдеуге қажет нысанды білдіреді"), True, menu_color_medium), (self.indent_x, 389))
				win.blit(textInfo.render(languages("Второй слот - инструмент, который тебе нужен, например молоток. Дальше", "The second slot is the tool you need, like a hammer. Еhen there are 7 slots", "Екінші ұяшық - балға сияқты сізге қажет құрал. Әрі қарай"), True, menu_color_medium), (self.indent_x, 419))
				win.blit(textInfo.render(languages("идут 7 слотов для предметов. Если положить предмет в первый, то", "for items. If you put an item in the first one, then the second one is", "7 элемент ұясы бар. Егер объектіні біріншіге қойсақ, онда"), True, menu_color_medium), (self.indent_x, 449))
				win.blit(textInfo.render(languages("разблокируется второй, потом третий, и так далее.", "unlocked, then the third, and so on.", "екіншісі құлыптан босатылады, содан кейін үшінші және т.б."), True, menu_color_medium), (self.indent_x, 479))
				win.blit(Changed_inventory_slot, (self.indent_x, 509))
				win.blit(load(path + "Images/Items/Furnace.png", 64), (self.indent_x, 509))
				win.blit(Changed_inventory_slot, (465, 509))
				win.blit(Inventory_slot, (545, 509))
				win.blit(load(path + "Images/Items/Clay.png", 64), (545, 509))
				win.blit(Inventory_slot, (625, 509))
				win.blit(Changed_inventory_slot, (1185, 509))
				win.blit(load(path + "Images/Items/Brick.png", 64), (1185, 509))
				win.blit(textInfo.render(languages("   Если положить определённую комбинацию предметов, то можно будет", "	 If you put a certain combination of items, then you can", "Егер сіз элементтердің белгілі бір комбинациясын қойсаңыз, онда сіз жасай аласыз"), True, menu_color_medium), (self.indent_x, 599))
				win.blit(textInfo.render(languages("получить что-либо. Например, если поставить печь и положить глину в ячейки", "get something. For example, if you put a furnace and put clay in the cells of", "бірдеңе алу. Мысалы, пешті қойып, ұяшықтарға балшық салсаңыз"), True, menu_color_medium), (self.indent_x, 629))
				win.blit(textInfo.render(languages("крафта, то можно будет получить кирпич, а чтобы его получить, нажми.", "crafting, you can get a brick, and to get it, click.", "қолөнер, сіз кірпіш алуға болады, және оны алу үшін басыңыз."), True, menu_color_medium), (self.indent_x, 659))
			

			if self.game.alt_pressed:
				
				draw_key("ESC", 44, 108)
				draw_key("<-", 425, Height - 168)
				draw_key("->", Width - 74, Height - 168)

			animate_click(dt, self.game.mouse_x, self.game.mouse_y)

			win_fill(alpha=100 - self.Settings["Display"]["Brightness"])	# Если в настройках установлена яркость ниже 100, то экран становится темнее
			if next_screen is not None:
				win_darken(win)
				self.game.does_lighten = False
				return next_screen

			if not self.game.does_lighten:
				win_lighten(win)
				self.game.does_lighten = True

			pygame.display.update()

	def Display(self):

		next_screen = None
		ui_system.load_page(self, "Display", extra_buttons=list(self.buttons.values()))

		if self.Settings["Debug"]["Profiling"]:
			import cProfile
			import pstats
			import time
			profiler = cProfile.Profile()
			prof_state = "wait"  # Стадии: "wait" -> "running" -> "done"
			prof_timer = time.time()

		while True:
			
			if self.Settings["Debug"]["Profiling"]:

				now = time.time()

				# 1. Ждем 5 секунд, пока всё прогрузится
				if prof_state == "wait" and now - prof_timer >= 5.0:
					print("################### Профайлинг начат. Ждём 10 сек")
					profiler.enable()
					prof_state = "running"
					prof_timer = now

				# 2. Записываем 10 секунд и сохраняем отчет
				elif prof_state == "running" and now - prof_timer >= 10.0:
					print("################### Профайлинг завершён")
					profiler.disable()
					prof_state = "done"
					with open(path + "profile_report.txt", "w", encoding="utf-8") as f:
						stats = pstats.Stats(profiler, stream=f)
						stats.sort_stats("tottime")
						stats.print_stats(50)

			click = pygame.mouse.get_pressed()
			self.game.mouse_x, self.game.mouse_y = pygame.mouse.get_pos()
			release = False
			events = pygame.event.get()
			self.game.mobile_control.handle_events(events)
			dt = clock.tick(self.game.max_fps) / 1000.0
			
			for event in events:
				if event.type == pygame.QUIT:
					Saver.save_objects(saves_path + "Settings/Settings.save", self.Settings)
					self.game.save()
					sys.exit()
				
				elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
					release = True
				
				elif event.type == pygame.KEYUP:
					if event.key == self.hot_keys["Show keys"]:
						self.game.alt_pressed = not self.game.alt_pressed
					if event.key == self.hot_keys["Close"]:
						Saver.save_objects(saves_path + "Settings/Settings.save", self.Settings)
						next_screen = self.game.main_menu.main_menu
				elif event.type == pygame.MOUSEWHEEL:
					ui_system.update_bias(event.y)
					ui_system.set_positions("Display")
			
			# Очистка экрана
			self.bg.draw(win)
			
			# Обработка UI
			result = ui_system.draw("Display", menu=self)
			if result:
				return result 
			ui_system.handle_events(events, self.game.mouse_x, self.game.mouse_y, release, "Display")

			self.back_button.main()
			self.show_reset_settings()
			
			if self.back_button.is_released:
				Saver.save_objects(saves_path + "Settings/Settings.save", self.Settings)
				next_screen = self.game.main_menu.main_menu

			if self.game.alt_pressed:
				draw_key("ESC", 44, 108)

			# Анимация и эффекты
			animate_click(dt, self.game.mouse_x, self.game.mouse_y)
			win_fill(alpha=100 - self.Settings["Display"]["Brightness"])
			if next_screen is not None:
				win_darken(win)
				self.game.does_lighten = False
				return next_screen

			pygame.display.update()

	def Interface(self):

		next_screen = None
		ui_system.load_page(self, "Interface", extra_buttons=list(self.buttons.values()))


		while True:

			click = pygame.mouse.get_pressed()
			self.game.mouse_x, self.game.mouse_y = pygame.mouse.get_pos()
			release = False
			events = pygame.event.get()
			self.game.mobile_control.handle_events(events)
			dt = clock.tick(self.game.max_fps) / 1000.0
			
			for event in events:
				if event.type == pygame.QUIT:
					Saver.save_objects(saves_path + "Settings/Settings.save", self.Settings)
					self.game.save()
					sys.exit()
				
				elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
					release = True
				
				elif event.type == pygame.KEYUP:
					if event.key == self.hot_keys["Show keys"]:
						self.game.alt_pressed = not self.game.alt_pressed
					if event.key == self.hot_keys["Close"]:
						Saver.save_objects(saves_path + "Settings/Settings.save", self.Settings)
						next_screen = self.game.main_menu.main_menu
				elif event.type == pygame.MOUSEWHEEL:
					ui_system.update_bias(event.y)
					ui_system.set_positions("Interface")
			
			# Очистка экрана
			self.bg.draw(win)
			
			# Обработка UI
			result = ui_system.draw("Interface", menu=self)
			if result:
				return result 
			ui_system.handle_events(events, self.game.mouse_x, self.game.mouse_y, release, "Interface")

			self.back_button.main()
			self.show_reset_settings()
			
			if self.back_button.is_released:
				Saver.save_objects(saves_path + "Settings/Settings.save", self.Settings)
				next_screen = self.game.main_menu.main_menu

			if self.game.alt_pressed:
				draw_key("ESC", 44, 108)

			# Анимация и эффекты
			animate_click(dt, self.game.mouse_x, self.game.mouse_y)
			win_fill(alpha=100 - self.Settings["Display"]["Brightness"])
			if next_screen is not None:
				win_darken(win)
				self.game.does_lighten = False
				return next_screen

			pygame.display.update()
	def Languages(self):

		next_screen = None
		ui_system.load_page(self, "Languages", extra_buttons=list(self.buttons.values()))

		while True:
			
			click = pygame.mouse.get_pressed()
			self.game.mouse_x, self.game.mouse_y = pygame.mouse.get_pos()
			release = False
			events = pygame.event.get()
			self.game.mobile_control.handle_events(events)
			dt = clock.tick(self.game.max_fps) / 1000.0
			
			for event in events:
				if event.type == pygame.QUIT:
					Saver.save_objects(saves_path + "Settings/Settings.save", self.Settings)
					self.game.save()
					sys.exit()
				
				elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
					release = True
				
				elif event.type == pygame.KEYUP:
					if event.key == self.hot_keys["Show keys"]:
						self.game.alt_pressed = not self.game.alt_pressed
					if event.key == self.hot_keys["Close"]:
						Saver.save_objects(saves_path + "Settings/Settings.save", self.Settings)
						next_screen = self.game.main_menu.main_menu
				elif event.type == pygame.MOUSEWHEEL:
					ui_system.update_bias(event.y)
					ui_system.set_positions("Languages")
			
			# Очистка экрана
			self.bg.draw(win)
			
			# Обработка UI
			result = ui_system.draw("Languages", menu=self)
			if result:
				return result 
			ui_system.handle_events(events, self.game.mouse_x, self.game.mouse_y, release, "Languages")

			self.back_button.main()
			self.show_reset_settings()
			
			if self.back_button.is_released:
				Saver.save_objects(saves_path + "Settings/Settings.save", self.Settings)
				next_screen = self.game.main_menu.main_menu

			if self.game.alt_pressed:
				draw_key("ESC", 44, 108)

			# Анимация и эффекты
			animate_click(dt, self.game.mouse_x, self.game.mouse_y)
			win_fill(alpha=100 - self.Settings["Display"]["Brightness"])

			if next_screen is not None:
				win_darken(win)
				self.game.does_lighten = False
				return next_screen

			pygame.display.update()

	def User(self):

		next_screen = None
		ui_system.load_page(self, "User", extra_buttons=list(self.buttons.values()))

		while True:
			
			click = pygame.mouse.get_pressed()
			self.game.mouse_x, self.game.mouse_y = pygame.mouse.get_pos()
			release = False
			dt = clock.tick(self.game.max_fps) / 1000.0
			
			events = pygame.event.get()
			self.game.mobile_control.handle_events(events)
			
			for event in events:
				if event.type == pygame.QUIT:
					Saver.save_objects(saves_path + "Settings/Settings.save", self.Settings)
					self.game.save()
					sys.exit()
				
				elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
					release = True
				
				elif event.type == pygame.KEYUP:
					if event.key == self.hot_keys["Show keys"]:
						self.game.alt_pressed = not self.game.alt_pressed
					if event.key == self.hot_keys["Close"]:
						Saver.save_objects(saves_path + "Settings/Settings.save", self.Settings)
						next_screen = self.game.main_menu.main_menu
				elif event.type == pygame.MOUSEWHEEL:
					ui_system.update_bias(event.y)
					ui_system.set_positions("User")
			
			# Очистка экрана
			self.bg.draw(win)
			
			# Обработка UI
			result = ui_system.draw("User", menu=self)
			if result:
				return result 
			ui_system.handle_events(events, self.game.mouse_x, self.game.mouse_y, release, "User")
			
			self.back_button.main()
			self.show_reset_settings()
			
			if self.back_button.is_released:
				Saver.save_objects(saves_path + "Settings/Settings.save", self.Settings)
				next_screen = self.game.main_menu.main_menu

			if self.game.alt_pressed:
				draw_key("ESC", 44, 108)

			# Анимация и эффекты
			animate_click(dt, self.game.mouse_x, self.game.mouse_y)
			win_fill(alpha=100 - self.Settings["Display"]["Brightness"])

			if next_screen is not None:
				win_darken(win)
				self.game.does_lighten = False
				return next_screen

			pygame.display.update()

	def Debug(self):

		next_screen = None
		ui_system.load_page(self, "Debug", extra_buttons=list(self.buttons.values()))

		while True:
			
			click = pygame.mouse.get_pressed()
			self.game.mouse_x, self.game.mouse_y = pygame.mouse.get_pos()
			release = False
			dt = clock.tick(self.game.max_fps) / 1000.0
			
			events = pygame.event.get()
			self.game.mobile_control.handle_events(events)
			
			for event in events:
				if event.type == pygame.QUIT:
					Saver.save_objects(saves_path + "Settings/Settings.save", self.Settings)
					self.game.save()
					sys.exit()
				
				elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
					release = True
				
				elif event.type == pygame.KEYUP:
					if event.key == self.hot_keys["Show keys"]:
						self.game.alt_pressed = not self.game.alt_pressed
					if event.key == self.hot_keys["Close"]:
						Saver.save_objects(saves_path + "Settings/Settings.save", self.Settings)
						next_screen = self.game.main_menu.main_menu
				elif event.type == pygame.MOUSEWHEEL:
					ui_system.update_bias(event.y)
					ui_system.set_positions("Debug")
			
			# Очистка экрана
			self.bg.draw(win)
			
			# Обработка UI
			result = ui_system.draw("Debug", menu=self)
			if result:
				return result 
			ui_system.handle_events(events, self.game.mouse_x, self.game.mouse_y, release, "Debug")
			
			self.back_button.main()
			self.show_reset_settings()
			
			if self.back_button.is_released:
				Saver.save_objects(saves_path + "Settings/Settings.save", self.Settings)
				next_screen = self.game.main_menu.main_menu

			if self.game.alt_pressed:
				draw_key("ESC", 44, 108)

			# Анимация и эффекты
			animate_click(dt, self.game.mouse_x, self.game.mouse_y)
			win_fill(alpha=100 - self.Settings["Display"]["Brightness"])

			if next_screen is not None:
				win_darken(win)
				self.game.does_lighten = False
				return next_screen

			pygame.display.update()
	def Sound(self):

		next_screen = None
		ui_system.load_page(self, "Sound", extra_buttons=list(self.buttons.values()))

		while True:
			
			click = pygame.mouse.get_pressed()
			self.game.mouse_x, self.game.mouse_y = pygame.mouse.get_pos()
			release = False
			dt = clock.tick(self.game.max_fps) / 1000.0
			
			events = pygame.event.get()
			self.game.mobile_control.handle_events(events)
			
			for event in events:
				if event.type == pygame.QUIT:
					Saver.save_objects(saves_path + "Settings/Settings.save", self.Settings)
					self.game.save()
					sys.exit()
				
				elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
					release = True
				
				elif event.type == pygame.KEYUP:
					if event.key == self.hot_keys["Show keys"]:
						self.game.alt_pressed = not self.game.alt_pressed
					if event.key == self.hot_keys["Close"]:
						Saver.save_objects(saves_path + "Settings/Settings.save", self.Settings)
						next_screen = self.game.main_menu.main_menu
					if event.key == pygame.K_RETURN:

						self.music_channel.set_volume(self.Settings["Sound"]["Music volume"], self.Settings["Sound"]["Music volume"] / 100)
						self.set_sound_volume(self.Settings["Sound"]["Sound volume"] / 100)

				elif event.type == pygame.MOUSEWHEEL:
					ui_system.update_bias(event.y)
					ui_system.set_positions("Sound")
			
			# Очистка экрана
			self.bg.draw(win)
			
			# Обработка UI
			result = ui_system.draw("Sound", menu=self)
			if result:
				return result 
			ui_system.handle_events(events, self.game.mouse_x, self.game.mouse_y, release, "Sound")
			
			self.back_button.main()
			self.show_reset_settings()
			
			if self.back_button.is_released:
				Saver.save_objects(saves_path + "Settings/Settings.save", self.Settings)
				next_screen = self.game.main_menu.main_menu

			if self.game.alt_pressed:
				draw_key("ESC", 44, 108)
				
			# Анимация и эффекты
			animate_click(dt, self.game.mouse_x, self.game.mouse_y)
			win_fill(alpha=100 - self.Settings["Display"]["Brightness"])
			if next_screen is not None:
				win_darken(win)
				self.game.does_lighten = False
				return next_screen

			pygame.display.update()

	def Statistics(self):

		next_screen = None
		ui_system.load_page(self, "Statistics", extra_buttons=list(self.buttons.values()))

		while True:
			
			click = pygame.mouse.get_pressed()
			self.game.mouse_x, self.game.mouse_y = pygame.mouse.get_pos()
			release = False
			dt = clock.tick(self.game.max_fps) / 1000.0
			
			events = pygame.event.get()
			self.game.mobile_control.handle_events(events)
			
			for event in events:
				if event.type == pygame.QUIT:
					Saver.save_objects(saves_path + "Settings/Settings.save", self.Settings)
					self.game.save()
					sys.exit()
				
				elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
					release = True
				
				elif event.type == pygame.KEYUP:
					if event.key == self.hot_keys["Show keys"]:
						self.game.alt_pressed = not self.game.alt_pressed
					if event.key == self.hot_keys["Close"]:
						Saver.save_objects(saves_path + "Settings/Settings.save", self.Settings)
						next_screen = self.game.main_menu.main_menu
				elif event.type == pygame.MOUSEWHEEL:
					ui_system.update_bias(event.y)
					ui_system.set_positions("Statistics")
			
			# Очистка экрана
			self.bg.draw(win)
			
			# Обработка UI
			result = ui_system.draw("Statistics", menu=self)
			if result:
				return result 
			ui_system.handle_events(events, self.game.mouse_x, self.game.mouse_y, release, "Sound")
			
			self.back_button.main()
			self.show_reset_settings()
			
			if self.back_button.is_released:
				Saver.save_objects(saves_path + "Settings/Settings.save", self.Settings)
				next_screen = self.game.main_menu.main_menu

			if self.game.alt_pressed:
				draw_key("ESC", 44, 108)

			# Анимация и эффекты
			animate_click(dt, self.game.mouse_x, self.game.mouse_y)
			win_fill(alpha=100 - self.Settings["Display"]["Brightness"])
			if next_screen is not None:
				win_darken(win)
				self.game.does_lighten = False
				return next_screen

			pygame.display.update()

	def Keys(self):

		next_screen = None
		ui_system.load_page(self, "Keys", extra_buttons=list(self.buttons.values()))

		changed_key = ""
		looked_key = None
		key_values = ({
				"esc": pygame.K_ESCAPE,
				"f1": pygame.K_F1,
				"f2": pygame.K_F2,
				"f3": pygame.K_F3,
				"f4": pygame.K_F4,
				"f4": pygame.K_F5,
				"f5": pygame.K_F5,
				"f6": pygame.K_F6,
				"f7": pygame.K_F7,
				"f8": pygame.K_F8,
				"f9": pygame.K_F9,
				"f10": pygame.K_F10,
				"f11": pygame.K_F11,
				"f12": pygame.K_F12,
				"prt sc": pygame.K_PRINTSCREEN,
				"off": pygame.K_o,
				"delete": pygame.K_DELETE
			},
			{
				"`": pygame.K_BACKQUOTE,
				"1": pygame.K_1,
				"2": pygame.K_2,
				"3": pygame.K_3,
				"4": pygame.K_4,
				"5": pygame.K_5,
				"6": pygame.K_6,
				"7": pygame.K_7,
				"8": pygame.K_8,
				"9": pygame.K_9,
				"0": pygame.K_0,
				"-": pygame.K_MINUS,
				"=": pygame.K_EQUALS,
				"← backspace": pygame.K_BACKSPACE,
				"home": pygame.K_HOME
			},
			{
				"tab ↹": pygame.K_TAB,
				"Q": pygame.K_q,
				"W": pygame.K_w,
				"E": pygame.K_e,
				"R": pygame.K_r,
				"T": pygame.K_t,
				"Y": pygame.K_y,
				"U": pygame.K_u,
				"I": pygame.K_i,
				"O": pygame.K_o,
				"P": pygame.K_p,
				"[": pygame.K_LEFTBRACKET,
				"]": pygame.K_RIGHTBRACKET,
				"\\": pygame.K_BACKSLASH,
				"pg up": pygame.K_PAGEUP,
			},
			{
				"caps lock": pygame.K_CAPSLOCK,
				"A": pygame.K_a,
				"S": pygame.K_s,
				"D": pygame.K_d,
				"F": pygame.K_f,
				"G": pygame.K_g,
				"H": pygame.K_h,
				"J": pygame.K_j,
				"K": pygame.K_k,
				"L": pygame.K_l,
				";": pygame.K_SEMICOLON,
				"'": pygame.K_QUOTE,
				"↵ enter": pygame.K_RETURN,
				"pg dn": pygame.K_PAGEDOWN
			},
			{
				"shift ↑": pygame.K_LSHIFT,
				"Z": pygame.K_z,
				"X": pygame.K_x,
				"C": pygame.K_c,
				"V": pygame.K_v,
				"B": pygame.K_b,
				"N": pygame.K_n,
				"M": pygame.K_m,
				",": pygame.K_COMMA,
				".": pygame.K_PERIOD,
				"/": pygame.K_SLASH,
				"↑ shift": pygame.K_RSHIFT,
				"↑": pygame.K_UP,
				"end": pygame.K_END
			},
			{
				"ctrl": pygame.K_LCTRL,
				"fn": pygame.K_o,
				"super": pygame.K_LSUPER,
				"alt": pygame.K_LALT,
				" ": pygame.K_SPACE,
				"alt ": pygame.K_RALT,
				"ctrl ": pygame.K_RCTRL,
				"←": pygame.K_LEFT,
				"↓": pygame.K_DOWN,
				"→": pygame.K_RIGHT
			}
			)
		key_values_combined = {}
		for key in key_values:
			key_values_combined.update(key)

		key_sizes = (
			(40,) * 16,
			(40,) * 13 + (90,) + (40,),
			(60,) + (40,) * 12 + (70,) + (40,),
			(70,) + (40,) * 11 + (110,) + (40,),
			(90,) + (40,) * 10 + (90,) + (40,) * 2,
			(40,) * 4 + (340,) + (40,) * 50
			)
		check_keys = lambda key: key_values_combined[key] in self.hot_keys.values() # Эта lambda-функция выясняет, является ли данная клавиша одной из горячих клавиш игры
		check_blocked_keys = lambda key: key in ("prt sc", "super", "off")

		while True:

			changed_key = ""
			click = pygame.mouse.get_pressed()
			self.game.mouse_x, self.game.mouse_y = pygame.mouse.get_pos()
			release = False
			dt = clock.tick(self.game.max_fps) / 1000.0
			
			events = pygame.event.get()
			self.game.mobile_control.handle_events(events)

			for event in events:

				if event.type == pygame.QUIT:
					Saver.save_objects(saves_path + "Settings/Settings.save", self.Settings)
					Saver.save_objects(saves_path + "Settings/Hot keys.save", self.hot_keys)
					self.game.save()
					sys.exit()
				if event.type == pygame.MOUSEBUTTONUP and event.button == 1:
					release = True
				if event.type == pygame.KEYUP:
					if event.key == self.hot_keys["Show keys"]:
						self.game.alt_pressed = not self.game.alt_pressed
					if event.key == self.hot_keys["Close"]:
						if looked_key is not None:
							looked_key = None
						else:
							Saver.save_objects(saves_path + "Settings/Settings.save", self.Settings)
							Saver.save_objects(saves_path + "Settings/Hot keys.save", self.hot_keys)
							next_screen = self.game.main_menu.main_menu

			self.back_button.main()
			if self.back_button.is_released:
				if looked_key is not None:
					looked_key = None
				else:
					Saver.save_objects(saves_path + "Settings/Settings.save", self.Settings)
					Saver.save_objects(saves_path + "Settings/Hot keys.save", self.hot_keys)
					next_screen = self.game.main_menu.main_menu
				
			self.bg.draw(win)

			result = ui_system.draw("Keys", menu=self)
			if result:
				return result 
			ui_system.handle_events(events, self.game.mouse_x, self.game.mouse_y, release, "Keys")
			
			self.back_button.main()
			self.show_reset_settings()
			
			if self.back_button.is_released:
				Saver.save_objects(saves_path + "Settings/Settings.save", self.Settings)
				next_screen = self.game.main_menu.main_menu

			littleTextInfo = pygame.font.Font(path + "GannittoWorld-Regular.ttf", 8)
			key_color = menu_color_medium
			X = self.indent_x
			Y = 123
			close_key = ""

			for line_num, line in enumerate(key_values):
				for key_x, key in enumerate(line):
					key_size = key_sizes[line_num][key_x]
					key_rect = pygame.Rect(X, Y, key_size, 40)
					key_color = menu_color_medium
					if check_keys(key): key_color = menu_color_dark
					if key == looked_key: key_color = menu_color_medium
					if check_blocked_keys(key): key_color = (255, 255, 255)
					if key_values_combined[key] == self.hot_keys["Close"]: close_key = key
					if key_rect.collidepoint((self.game.mouse_x, self.game.mouse_y)): changed_key = key
					
					pygame.draw.rect(win, key_color, (X, Y, key_size, 40), 6 if changed_key == key else 3)
					win.blit(littleTextInfo.render(key, True, key_color), (X + 5, Y + 7))
					X += key_size + 10
				X = self.indent_x
				Y += 50
			
			text(t("Hotkeys are highlighted in dark blue"), self.indent_x, 440, menu_color_dark)
			text(t("Locked keys are highlighted in white"), self.indent_x, 470, (255, 255, 255))
			text(t("To change the hot key, click on it"), self.indent_x, 500, menu_color_medium)

			if Width - 30 - textInfo.size(t("Reset key settings"))[0] < self.game.mouse_x < Width - 30 and 420 < self.game.mouse_y < 450:
				win.blit(textInfo.render(t("Reset key settings"), True, menu_color_dark), (Width - 30 - textInfo.size(t("Reset key settings"))[0], 420))
				if click[0]:
					self.hot_keys = default_hot_keys
			else:
				win.blit(textInfo.render(t("Reset key settings"), True, menu_color_medium), (Width - 30 - textInfo.size(t("Reset key settings"))[0], 420))

			pygame.draw.rect(win, menu_color_medium, (self.indent_x, 530, Width - 500, 150))
			pygame.draw.rect(win, menu_color_dark, (self.indent_x, 530, Width - 500, 150), 5)
			text(changed_key if looked_key is None else f"Выбрана клавиша {looked_key}.\nНажмите {close_key}, чтобы отменить, либо выберите клавишу, которую Вы хотите назначить вместо неё.", 400, 545, menu_color_dark)
			
			changed_key_key = ""
			if changed_key == "":
				changed_key_value = None
			else:
				changed_key_value = key_values_combined[changed_key]

			if changed_key_value is None:
				win.blit(textInfo.render(changed_key_key, True, menu_color_dark), (400, 575))
			else:
				for key, val in self.hot_keys.items():
					if val == changed_key_value:
						text("\n" + key, 400, 575, menu_color_dark)
						break

			if changed_key != "" and release:
				
				if looked_key is None:
					if changed_key != "" and check_keys(changed_key) and not check_blocked_keys(key):
						looked_key = changed_key
				elif changed_key != looked_key and looked_key is not None and not check_blocked_keys(changed_key) and not check_keys(changed_key):
					for key, val in self.hot_keys.items():
						if val == key_values_combined[looked_key]:
							self.hot_keys[key] = changed_key_value
							break
					looked_key = None

			if self.game.alt_pressed:
				draw_key("ESC", 44, 108)

			animate_click(dt, self.game.mouse_x, self.game.mouse_y)

			win_fill(alpha=100 - self.Settings["Display"]["Brightness"])	# Если в настройках установлена яркость ниже 100, то экран становится темнее
			
			if not self.game.does_lighten:
				win_lighten(win)
				self.game.does_lighten = True
			if next_screen is not None:
				win_darken(win)
				self.game.does_lighten = False
				return next_screen

			pygame.display.update()

	def Game(self):

		next_screen = None
		ui_system.load_page(self, "Game", extra_buttons=list(self.buttons.values()))

		while True:
			
			click = pygame.mouse.get_pressed()
			self.game.mouse_x, self.game.mouse_y = pygame.mouse.get_pos()
			release = False
			dt = clock.tick(self.game.max_fps) / 1000.0
			
			events = pygame.event.get()
			self.game.mobile_control.handle_events(events)
			
			for event in events:
				if event.type == pygame.QUIT:
					Saver.save_objects(saves_path + "Settings/Settings.save", self.Settings)
					self.game.save()
					sys.exit()
				
				elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
					release = True
				
				elif event.type == pygame.KEYUP:
					if event.key == self.hot_keys["Show keys"]:
						self.game.alt_pressed = not self.game.alt_pressed
					if event.key == self.hot_keys["Close"]:
						Saver.save_objects(saves_path + "Settings/Settings.save", self.Settings)
						next_screen = self.game.main_menu.main_menu
				elif event.type == pygame.MOUSEWHEEL:
					ui_system.update_bias(event.y)
					ui_system.set_positions("Game")
			
			# Очистка экрана
			self.bg.draw(win)
			
			# Обработка UI
			result = ui_system.draw("Game", menu=self)
			if result:
				return result 
			ui_system.handle_events(events, self.game.mouse_x, self.game.mouse_y, release, "Game")
			
			self.back_button.main()
			self.show_reset_settings()
			
			if self.back_button.is_released:
				Saver.save_objects(saves_path + "Settings/Settings.save", self.Settings)
				next_screen = self.game.main_menu.main_menu

			if self.game.alt_pressed:
				draw_key("ESC", 44, 108)
				
			# Анимация и эффекты
			animate_click(dt, self.game.mouse_x, self.game.mouse_y)
			win_fill(alpha=100 - self.Settings["Display"]["Brightness"])
			if next_screen is not None:
				win_darken(win)
				self.game.does_lighten = False
				return next_screen

			pygame.display.update()
	
	def Color(self):

		next_screen = None
		ui_system.load_page(self, "Color", extra_buttons=list(self.buttons.values()))

		while True:
			
			click = pygame.mouse.get_pressed()
			self.game.mouse_x, self.game.mouse_y = pygame.mouse.get_pos()
			release = False
			dt = clock.tick(self.game.max_fps) / 1000.0
			
			events = pygame.event.get()
			self.game.mobile_control.handle_events(events)
			
			for event in events:
				if event.type == pygame.QUIT:
					Saver.save_objects(saves_path + "Settings/Settings.save", self.Settings)
					self.game.save()
					sys.exit()
				
				elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
					release = True
				
				elif event.type == pygame.KEYUP:
					if event.key == self.hot_keys["Show keys"]:
						self.game.alt_pressed = not self.game.alt_pressed
					if event.key == self.hot_keys["Close"]:
						Saver.save_objects(saves_path + "Settings/Settings.save", self.Settings)
						next_screen = self.game.main_menu.main_menu
				elif event.type == pygame.MOUSEWHEEL:
					ui_system.update_bias(event.y)
					ui_system.set_positions("Color")
			
			# Очистка экрана
			self.bg.draw(win)
			
			# Обработка UI
			result = ui_system.draw("Color", menu=self)
			if result:
				return result 
			ui_system.handle_events(events, self.game.mouse_x, self.game.mouse_y, release, "Color")
			
			self.back_button.main()
			self.show_reset_settings()
			
			if self.back_button.is_released:
				Saver.save_objects(saves_path + "Settings/Settings.save", self.Settings)
				next_screen = self.game.main_menu.main_menu

			if self.game.alt_pressed:
				draw_key("ESC", 44, 108)

			# Анимация и эффекты
			animate_click(dt, self.game.mouse_x, self.game.mouse_y)
			win_fill(alpha=100 - self.Settings["Display"]["Brightness"])
			if next_screen is not None:
				win_darken(win)
				self.game.does_lighten = False
				return next_screen

			pygame.display.update()
	
