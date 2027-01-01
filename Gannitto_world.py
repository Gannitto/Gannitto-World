import pygame
import time
import random
import math
from itertools import product
import Backrooms
import Saver
from Functions import win_fill, win_darken, draw_key, text,get_text_height, show_error_window, animate_click, destroy_object, take_screenshot, pick_up_item
from Build import check_build_objects, get_grid_position, draw_select_image, draw_select_image_arbitrarily
from Chunks import ChunkManager
from Inventory import Inventory
from Translator import translator, t
from Cache import load
from TimeSystem import TimeSystem
from Commands import CommandSystem
from Sound import play_sound, set_sound_volume, music_channel, update_sounds
from InputSystem import input_system
from Weather import WeatherSystem
from ItemActions import ItemActions
from Effects import EffectsSystem
from WorldLoader import WorldLoader
from InputHandler import InputHandler
from MobileControl import MobileControl
from VisualEffects import VisualEffects
from BarRenderer import BarRenderer
from TooltipSystem import TooltipSystem
from ModLoader import ModLoader
from Updater import Updater
from Assets import cave_texture, biome_textures, Inventory_slot, sign_images, tile_types
from Globals import path, saves_path, clock, colors
from Config import Settings, hot_keys, text_color, slot_size, textInfo, bigTextInfo, win, Width, Height
from UI import SettingsMenu, CharactersMenu, WorldsMenu, EditWorldMenu, MultiplayerSettingsMenu, MainMenu, RadialMenu, draw_panel
from Classes import Player, World, Object, Particle, Slime, Spider, Ron, update_ceilings_collapse
from GameState import GameState

pygame.init()

"""
Чтобы найти что-то на карте кода, просто вбейте в поиск

Карта кода:

Инициализация игры
Загрузка данных мира
Основной цикл игры
	Отображение объектов
	Отображение мобов
	Рон
	Отрисовка погоды
	Отображение частиц
	Механика освещения
	Отображение инвентаря
	Отображение полосы здоровья
	Механика мультиплеера
Меню редактирования мира
Меню

	########					########	 ###	  ###		   ########
   ##########				  #########		 ###	  ###		 ######### 
   #		####			 ###			 ###	  ###		###		   
   #############			  ########		 ###	  ###		 ########  
   #############			   ########		 ###	  ###		  ######## 
   #############					 ###	 ###	  ###				###
   ####   ####				 ##########		 ############		########## 
   ####   ####				#########		   ########		   #########   

"""

def save(darken:bool=True, save_world_settings:bool=False):

	"""
	Сохраняет игру
	darken - Затемнять ли экран
	save_world_settings - Сохранять ли настройки мира
	"""

	Saver.save_objects(saves_path + "Settings/Statistics.save", game.statistics)
	
	if game.world_name is not None:

		if game.start_time is not None:
			game.statistics["Hours played"] += (time.time() - game.start_time) / 3600
			game.start_time = time.time() # Сбрасываем точку отсчёта на случай автосохранений

		if game.multiplayer:
			pass
			# TODO сохранение данных о других игроках
		else:
			
			Saver.save_objects(saves_path + "Worlds/" + game.world_name + "/Mobs.save", world.mobs)
			Saver.save_objects(saves_path + "Worlds/" + game.world_name + "/Info.save", [player.x, player.y, Backrooms.InBackrooms, Backrooms.Level, world.current_cave, player.speed, player.HP, ron.x, ron.y, ron.home, ron.inventory, world.chunk_manager.generator.seed, time_system.current_time])
			Saver.save_objects(saves_path + "Worlds/" + game.world_name + "/Inventory.save", inventory.whole_inventory)
			Saver.save_objects(saves_path + "Worlds/" + game.world_name + "/Resources.save", inventory.resources)
			Saver.save_objects(saves_path + "Worlds/" + game.world_name + "/Effects.save", game.effects.effects)

			new_particles = []
			particle_count = 1
			for particle in world.particles:
				if particle.save_particle:
					pygame.image.save(particle.image, saves_path + "Worlds/" + game.world_name +"/Images/Particle " + str(particle_count) + ".png")
					particle.image_path = saves_path + "Worlds/" + game.world_name + "/Images/Particle " + str(particle_count) + ".png"
					particle_count += 1
					new_particles.append(particle)
			Saver.save_objects(saves_path + "Worlds/" + game.world_name + "/Particles.save", new_particles)
			world.chunk_manager.save_all_loaded_chunks()

		if save_world_settings: Saver.save_objects(saves_path + "Worlds/" + game.world_name + "/Settings.save", [game.difficulty, player.god_mode])
				
	if darken and Settings["Display"]["Dim screen when turned off"]:
		win_darken(win)

# Применение настроек TODO

pygame.display.set_icon(pygame.image.load(path + "Images/Icon.png"))
pygame.display.set_caption("Gannitto World")



# Инициализация игры

game = GameState()

game.save = save
game.player = Player()
player = game.player
game.world_to_screen = lambda X, Y, W, H, player=player: (X - player.x + Width // 2 - W // 2, player.y - Y + Height // 2 - H // 2)
world_to_screen = game.world_to_screen
game.world_rect_to_screen = lambda X, Y, W, H: (X - player.x + Width // 2 - W // 2, player.y - Y + Height // 2 - H // 2, W, H)
world_rect_to_screen = game.world_rect_to_screen
game.world = World(game)
world = game.world
game.time_system = TimeSystem()
time_system = game.time_system
game.ron = Ron(game)
ron = game.ron
game.inventory = Inventory(game)
inventory = game.inventory
game.command_system = CommandSystem(game)
command_system = game.command_system
game.item_actions = ItemActions(game)
item_actions = game.item_actions
game.radial_menu = RadialMenu(game, music_channel)
game.effects = EffectsSystem(game)
game.Backrooms = Backrooms
game.input_system = input_system
game.world_loader = WorldLoader(game)
game.input_handler = InputHandler(game, music_channel)
game.bar_renderer = BarRenderer(game)
game.tooltip = TooltipSystem(game)
tooltip = game.tooltip
game.mod_loader = ModLoader(game)
game.weather = WeatherSystem(world)
game.mobile_control = MobileControl(game)
game.visual_effects = VisualEffects(game)

# Основной цикл игры

def game_loop():
	
	game.start_time = time.time()
	Width, Height = pygame.display.get_surface().get_size()

	game.craft_list_max_offset = (len(inventory.recipes) + 1) * -(slot_size + 16) + Height
	next_screen = None

	# Загрузка данных мира
	if not game.multiplayer or game.multiplayer_role == "Host":
		game.world_loader.load_world()

	game.mod_loader.api.trigger("on_world_load")

	if Settings["Debug"]["Profiling"]:
		import cProfile
		import pstats
		profiler = cProfile.Profile()
		prof_state = "wait"  # Стадии: "wait" -> "running" -> "done"
		prof_timer = time.time()

	while True:
		
		if Settings["Debug"]["Profiling"]:

			now = time.time()

			# 1. Ждем 5 секунд после загрузки мира, пока всё прогрузится
			if prof_state == "wait" and now - prof_timer >= 5.0:
				print("################### Профайлинг начат. Ждём 10 сек")
				profiler.enable()
				prof_state = "running"
				prof_timer = now

			# 2. Записываем 10 секунд чистого геймплея и сохраняем отчет
			elif prof_state == "running" and now - prof_timer >= 10.0:
				print("################### Профайлинг завершён")
				profiler.disable()
				prof_state = "done"
				with open(path + "profile_report.txt", "w", encoding="utf-8") as f:
					stats = pstats.Stats(profiler, stream=f)
					stats.sort_stats("tottime")
					stats.print_stats(50)

		game.mouse_x, game.mouse_y = pygame.mouse.get_pos()
		mouse_x = game.mouse_x
		mouse_y = game.mouse_y
		tooltip.reset()
		raw_l, _, raw_r = pygame.mouse.get_pressed()
		if Settings["Game"]["Mobile control"] and game.mobile_rmb_mode and not game.check_windows():
			game.click_l = False
			game.click_r = raw_l
		else:
			game.click_l = raw_l
			game.click_r = raw_r

		Width, Height = pygame.display.get_surface().get_size()
		game.release = False
		game.release_r = False
		player.hovered_object = None
		player.breaking_object = None
		game.use_item_pressed = False

		dt = clock.tick(game.max_fps) / 1000.0
		time_system.update(dt)
		if game.multiplayer:
			game.events.clear()
		events = pygame.event.get()
		game.mobile_control.handle_events(events)
		result = game.input_handler.handle_events(events)
		if Settings["Game"]["Swap mouse buttons"]:
			game.click_l, game.click_r = game.click_r, game.click_l
			game.release, game.release_r = game.release_r, game.release
		if result:
			next_screen = result

		keys = pygame.key.get_pressed()

		# Если есть движение - двигаем игрока
		if player.dx != 0 or player.dy != 0:
			player.move(dt, game)
			game.events.append({"event_type": "player_moved", "x": player.x, "y": player.y, "direction": player.direction})
			if game.multiplayer:
				game.net.peers[game.net.player_id].x = player.x
				game.net.peers[game.net.player_id].y = player.y
				game.net.peers[game.net.player_id].direction = player.direction
		else:
			if player.is_moving:
				game.events.append({"event_type": "player_stopped", "x": player.x, "y": player.y})
			player.stop()
		
		# Обновляем анимацию
		player.update_animation(dt)
		# Обновление системы здоровья
		player.update_health_and_death(game, mouse_x, mouse_y)
		player.under_ceiling = get_grid_position(game, 64, 64, Width // 2, Height // 2) in world.visible_ceilings

		win.fill((0, 0, 0))

		if Width // 2 - 100 <= mouse_x <= Width // 2 + 100 and Height // 2 - 100 <= mouse_y <= Height // 2 + 100 and not game.check_windows():
			tooltip.set(
				title=t("Player"),
				subtitle=f"HP: {int(player.HP)}",
				priority=TooltipSystem.PRIORITY_PLAYER
			)


		if Backrooms.InBackrooms:
			
			Backrooms.handle_backrooms_logic(game, keys)
			for i, ii in product(range(-6, 6), range(-3, 3)):
				win.blit(biome_textures["Backrooms " + str(Backrooms.Level)], (Width - player.x % 256 + i * 256, player.y % 256 + ii * 256))

		else:

			current_chunk = world.chunk_manager.get_chunk_at(player.x, player.y)
			if current_chunk is not None:
				game.current_biome = current_chunk.biome
			else:
				game.current_biome = None
			world.render_loaded_chunks()
			update_sounds(game, player, world)
		
		for floor in world.visible_floors.values():
			floor.main(game)

		for mechanism in world.mechanisms:
			mechanism.main(world, player)
		
		for farmland in world.visible_farmlands.values():
			farmland.main(dt, game)

		if not Backrooms.InBackrooms and world.current_cave is None:
			
			pass
			# TODO тут сделать переход в закулисье

			# Backrooms.InBackrooms = True
			# color = colors["Backrooms"]
			# text_color = colors["Backrooms2"]

		if not Backrooms.InBackrooms:

			if world.current_cave is not None and -64 <= player.x <= 64 and -64 <= player.y <= 64 and game.release:

				player.x = world.current_cave.x
				player.y = world.current_cave.y - 128

				world.current_cave = None
			
			if world.current_cave is None:

				for cave in world.visible_caves:

					cave.main(game)
					get_in = cave.get_in(game)
					if get_in is not None:
						world.current_cave = get_in
						player.x = 0
						player.y = -128

			if world.current_cave is not None:
				
				win.fill((50, 50, 50))
				
				pygame.draw.rect(win, (100, 100, 100), (world.current_cave.own_width // 2 * -1 - player.x + Width // 2, player.y - world.current_cave.own_height // 2 + Height // 2, world.current_cave.own_width, world.current_cave.own_height))
				world.current_cave.render(game)
				win.blit(cave_texture, (0 - player.x + Width // 2 - world.current_cave.w // 2, player.y - 0 + Height // 2 - world.current_cave.h // 2))

				for object in world.current_cave.objects:
					object.main(game, dt)
				
			else:

				# Обновление мира
				world.update() #TODO оптимизировать

				# Отображение объектов

				for object in world.visible_objects:

					object.main(game, dt)

					if object.get_left_pressed(game):

						if object.name == "Pond":
							if object.special_flags[0] != 0 and inventory.whole_inventory[inventory.changed_slot] is not None and inventory.whole_inventory[inventory.changed_slot].name == "Bucket":

								inventory.reduce()

								inventory.increate("Water bucket")
								object.special_flags[0] -= 1
			
							if object.special_flags[1] != 0 and inventory.whole_inventory[inventory.changed_slot] is not None and inventory.whole_inventory[inventory.changed_slot].name == "Stone shovel" and object.get_left_pressed(game) and random.randint(1, 30) == 1:
								rand_x, rand_y = object.x +random.randint(-128, 128), object.y + random.randint(-128, 128)
								world.chunk_manager.get_chunk_at(rand_x, rand_y).items.append(Object("Clay", rand_x, rand_y, "Images/Items/Clay.png", pickable=True))
								object.special_flags[1] -= 1

						if object.name == "Pot":

							if inventory.whole_inventory[inventory.changed_slot] is not None and inventory.whole_inventory[inventory.changed_slot].type == "Flower":
								world.chunk_manager.get_chunk_at(object.x, object.y + 36).items.append(Object(inventory.whole_inventory[inventory.changed_slot].name, object.x, object.y + 36, 64, 64, inventory.whole_inventory[inventory.changed_slot].image))
								inventory.reduce()

					if object.name == "Dandelion" and time.time() - object.start_time > 1200:

						object.start_time = time.time()
						
						try:
							object.image_path = path + "Images/Objects/Dandelion " + str(int(object.image_path[-5]) + 1) + ".png"
							object.image = load(object.image_path, 64)
						except:
							world.chunk_manager.get_chunk_at(object.x, object.y).objects.remove(object)

						if object.image_path[-5] == "5":

							for _ in range(5):

								if random.randint(1, 5) == 1:
									world.particles.append(Particle(object.x, object.y, load(path + "Images/Items/Dandelion seed.png", 32), random.randint(-30, 30), random.randint(-30, 30), end_time=5, end_command=lambda particle: (world.chunk_manager.get_chunk_at(particle.x, particle.y).items.append(Object("Dandelion", particle.x, particle.y, "Images/Objects/Dandelion 1.png")))))
								else:
									world.particles.append(Particle(object.x, object.y, load(path + "Images/Items/Dandelion seed.png", 32), random.randint(-30, 30), random.randint(-30, 30), end_time=5))

				if player.breaking_object is None and player.started_break:
					player.started_break = False
					if game.multiplayer:
						game.events.append({"event_type": "object_stopped_breaking", "x": player.breaking_object_info[0], "y": player.breaking_object_info[1], "name": player.breaking_object_info[2]})
					player.breaking_object_info = None

				# Отображение предметов
				if inventory.whole_inventory[inventory.changed_slot] is None:
					last_changed_item = None
				else:
					last_changed_item = inventory.whole_inventory[inventory.changed_slot].name

				for item in world.visible_items:
					item.main(game, dt)
					try_pick = True
					if item.pickable and Settings["Game"]["Automatically pick up items"] and player.x - 150 < item.x < player.x + 150 and player.y - 150 < item.y < player.y + 150:
						pick_up_item(game, Particle, item)
						try_pick = False

					if try_pick and item.x - player.x + Width // 2 - item.image.get_width() // 2 <= mouse_x <= item.x - player.x + Width // 2 + item.image.get_width() // 2 and player.y - item.y + Height // 2 - item.image.get_height() // 2 <= mouse_y <= player.y - item.y + Height // 2 + item.image.get_height() // 2:
						held_item = inventory.whole_inventory[inventory.changed_slot]
						hint = t("[LMB] ") + t("Pick up")
						if item.pickable and held_item and held_item.name in ("Blue slime", "Pink slime"):
							hint += " | " + t("[RMB] ") + t("Glue to ground")
						tooltip.set(
							title=t("Item name " + item.name),
							hint=hint,
							priority=TooltipSystem.PRIORITY_ITEM
						)
						
						if game.click_l:
							pick_up_item(game, Particle, item)
						elif item.pickable and game.click_r and inventory.whole_inventory[inventory.changed_slot] is not None and inventory.whole_inventory[inventory.changed_slot].name in ("Blue slime", "Pink slime"):
							item.pickable = False
							inventory.reduce()

		else:

			for object in world.backrooms_objects:
				object.main()
		
		if not Backrooms.InBackrooms and world.current_cave is None and len(world.mobs) < 5:

			if time_system.day_phase == "Night":
				if random.randint(1, int(dt * 50000000)) == 1:
					world.mobs.append(Spider(player.x + random.randint(-Width, Width), player.y + random.randint(-Height, Height)))
			else:
				if random.randint(1, int(dt * 10000000)) == 1:
					world.mobs.append(Slime(player.x + random.randint(-Width, Width), player.y + random.randint(-Height, Height)))

		for projectile in world.projectiles:
			projectile.main(game)

		for wall in world.visible_walls.values():
			wall.main(game)
		
		if not Backrooms.InBackrooms and world.current_cave is None:

			# Отображение мобов
			for mob in world.mobs:
				mob.update(game, dt)
				mob.draw(game)

		# Отрисовка игрока
		player.render(game, dt)

		if game.multiplayer:
			game.net.show_players(game, dt)

		# Рон
		old_ron_pos = ron.x, ron.y
		ron.update(world, dt, not game.multiplayer or game.multiplayer_role == "Host")
		if game.multiplayer and game.multiplayer_role == "Host" and old_ron_pos != (ron.x, ron.y):
			game.events.append({"event_type": "ron_moved", "x": ron.x, "y": ron.y, "direction": ron.direction})

		for i in range(Settings["Display"]["Distance"]):
			win.blit(pygame.transform.scale(win, (Width - i * 2, Height - i * 2)), (i, i))

		if inventory.whole_inventory[inventory.changed_slot] is not None and inventory.whole_inventory[inventory.changed_slot].name in ("Gun", "Bow") and Settings["Game"]["Mobile control"]:
			win.blit(Inventory_slot, (Width - 370, Height - 74))
			win.blit(inventory.whole_inventory[inventory.changed_slot].image, (Width - 370, Height - 74))
		
		if inventory.whole_inventory[inventory.changed_slot] is not None and not game.chat_open:
			item_actions.handle_item_actions(game)

		if keys[hot_keys["Screenshot"]] and keys[hot_keys["Show keys"]]:
			take_screenshot(game)
		# Отрисовка погоды

		game.weather.update()
		game.weather.draw()
		
		# Отображение частиц

		particles_to_delete = []
		for particle in world.particles:

			particle.main(dt, game)
			
			if (particle.end_time is not None and time.time() - particle.start_time >= particle.end_time) or (particle.del_self_condition is not None and particle.del_self_condition(particle)):
				if particle.end_command is not None:
					particle.end_command(particle)
				particles_to_delete.append(particle)
		
		for particle in particles_to_delete:
			world.particles.remove(particle)

		# Механика освещения

		# 1 слой - естественный свет
		if world.current_cave is None:
			current_brightness = time_system.get_brightness()
			light_level = max((1 - current_brightness) * 200, 0)
		else:
			light_level = 180

		game.shadow_surface.fill((0, 0, 0, light_level))
		# 2 слой - тени
		# 3 слой - искусственное освещение
		world.chunk_manager.show_light_and_dark(light_level, player, game.shadow_surface) #TODO оптимизировать и сделать мягкие тени

		for ceiling in world.visible_ceilings.values():
			ceiling.main(game)
		
		if player.hovered_object is None and not game.check_windows() and inventory.whole_inventory[inventory.changed_slot] is not None and inventory.whole_inventory[inventory.changed_slot].name == "Chisel":

			draw_select_image(64, 64, game)
			pos = get_grid_position(game, 64, 64)
			if pos in world.visible_ceilings:
				chunk = world.chunk_manager.get_chunk_at(*pos)
				chunk.ceilings[pos].selected = True
				if game.click_l:
					tile_x = int(pos[0] // 64)
					tile_y = int(pos[1] // 64) - 3
					# Вычисляем локальные координаты в тайлах внутри чанка
					local_x = tile_x - (chunk.x * 2048 // 64) 
					local_y = tile_y - (chunk.y * 2048 // 64)
					if (local_x, local_y) in chunk.shadow_map:
						chunk.shadow_map[(local_x, local_y)] += 6
						if chunk.shadow_map[(local_x, local_y)] >= 16:
							del chunk.shadow_map[(local_x, local_y)]
					inventory.increate(chunk.ceilings[pos].ceiling_type)
					del chunk.ceilings[pos]
			elif pos in world.visible_floors and game.click_l:
				chunk = world.chunk_manager.get_chunk_at(*pos)
				inventory.increate(chunk.floors[pos].floor_type)
				del chunk.floors[pos]

		check_build_objects(game)

		if player.hovered_object is None and not game.check_windows() and inventory.whole_inventory[inventory.changed_slot] is not None and inventory.whole_inventory[inventory.changed_slot].name == "Stone hammer":

			break_pos = (player.x + mouse_x - Width // 2) // 256 * 256 + 128, (player.y - mouse_y + Height // 2) // 256 * 256 + 128
			draw_select_image(256, 256, game)

			if game.click_l:
				if break_pos in world.visible_walls:
					wall_obj = world.visible_walls[break_pos]
					inventory.increate(wall_obj.wall_type)
					
					# 1. Сначала разрушаем и удаляем саму стену из чанка,
					# чтобы has_direct_support больше её не видел
					destroy_object(wall_obj.image, wall_obj.x, wall_obj.y, world, Particle)
					game.events.append({"event_type": "wall_removed", "break_pos": break_pos})
					world.chunk_manager.get_chunk_at(*break_pos).walls.pop(break_pos, None)
					
					# 2. Обновляем соседние стены
					for wall in ((break_pos[0] - 256, break_pos[1]), (break_pos[0] + 256, break_pos[1]), (break_pos[0], break_pos[1] - 256), (break_pos[0], break_pos[1] + 256)):
						if wall in world.chunk_manager.get_chunk_at(*wall).walls:
							world.chunk_manager.get_chunk_at(*wall).walls[wall].update_neighbors(world)

					# 3. Запускаем пересчёт и обрушение потолков над сломанной стеной
					affected_ceilings = list(product(
						range(int(break_pos[0]) - 96, int(break_pos[0]) + 160, 64),
						range(int(break_pos[1]) - 96, int(break_pos[1]) + 160, 64)
					))
					update_ceilings_collapse(game, affected_ceilings)

		game.visual_effects.show_effects(dt)

		# Дальше идёт отображение интерфейса

		if player.hovered_object is not None:
			draw_select_image_arbitrarily(player.hovered_object.x, player.hovered_object.y, player.hovered_object.w, player.hovered_object.h, world_to_screen, world_rect_to_screen)
			subtitle = f"{t('Strength')} [{int(player.hovered_object.strength)}/{player.hovered_object.max_strength}]"
			if hasattr(player.hovered_object, "max_occupancy"):
				subtitle += f" | {t('Occupancy')} [{player.hovered_object.occupancy}/{player.hovered_object.max_occupancy}]"

			tooltip.set(
				title=player.hovered_object.name,
				subtitle=subtitle,
				hint=t("[LMB] ") + t("Break the object") + " | " + t("[LMB] ") + t("Interact with object"),
				priority=TooltipSystem.PRIORITY_OBJECT
			)

		result = game.mobile_control.show_buttons(dt)
		if result:
			next_screen = result

		# Отображение инвентаря

		min_dist = 512
		near_object = None
		for object in world.visible_objects:
			if object.name in ("Table", "Wall table", "Furnace"):
				distance = math.dist((player.x, player.y), (object.x, object.y))
				if distance < min_dist:
					near_object = object.name
					min_dist = distance

		inventory.draw_inventory(mouse_x, mouse_y, dt, near_object)
		# Отображение полосы здоровья
		game.bar_renderer.show_health_bar(game)

		game.effects.handle_effects(dt)
	
		inventory.draw_item_settings()

		# if inventory.whole_inventory[inventory.changed_slot] is not None:
		#	text(t("Item name " + inventory.whole_inventory[inventory.changed_slot].name), 10, 320 if game.inventory_open else 80)
		if inventory.whole_inventory[inventory.changed_slot] is not None:
			item_title = t("Item name " + inventory.whole_inventory[inventory.changed_slot].name)
			lines = [(item_title, text_color)]
			if inventory.whole_inventory[inventory.changed_slot] is not None and inventory.whole_inventory[inventory.changed_slot].name in tile_types:
				lines.append((f"{t('Build mode')}: {t('Floor') if player.build_floor else t('Ceiling')}", Settings["Color"]["Hint color"]))

			draw_panel(
				x=10,
				y=(slot_size + 16) * 4 + 10 if game.inventory_open else slot_size + 26,
				lines=lines,
				padding=6
			)


		if ron.x - player.x + Width // 2 - 128 <= mouse_x <= ron.x - player.x + Width // 2 + 128 and player.y - ron.y + Height // 2 - 128 <= mouse_y <= player.y - ron.y + Height // 2 + 128:
			tooltip.set("Ron", hint=t("[RMB] ") + t("Interact with NPC"), priority=TooltipSystem.PRIORITY_NPC)
			draw_select_image_arbitrarily(ron.x, ron.y, 256, 256, world_to_screen, world_rect_to_screen)
			if game.release_r and (not game.multiplayer or game.multiplayer_role == "Host"):
				ron.window[0] = True
		ron.show_window(game)

		if game.menu_open:

			debug_lines = [
				(f"X: {int(player.x // 50)}  Y: {int(player.y // 50)}", text_color),
				(f"Ron: {int(ron.x // 50)}, {int(ron.y // 50)}", (200, 200, 200)),
				(f"FPS: {int(clock.get_fps())}", Settings["Color"]["Hint color"]),
				(f"Time: {int(time_system.current_time)}", Settings["Color"]["Hint color"]),
				(f"Weather: {game.weather.weather}", Settings["Color"]["Hint color"]),
			]
			if Backrooms.InBackrooms:
				debug_lines.append((f"Backrooms | Level {Backrooms.Level}", (220, 180, 80)))

			draw_panel(
				x=10,
				y=400 if game.inventory_open else 300,
				lines=debug_lines,
				anchor="topleft",
				align="left"
			)

		if game.sign_input:
			win_fill()
			win.blit(sign_images[game.sign_input.name], (Width // 2 - 512, Height // 2 - 512))
			if not game.input_system.inputting:
				game.sign_input.text = game.input_system.last_text
				game.sign_input.update_text_surface()
				game.sign_input = None

		suggestions = []
		if game.chat_open:
			win_fill()
			chat_y = 30 if Settings["Game"]["Mobile control"] else Height - 50
			# win_fill(rect=(10, chat_y, Width - 20, 40))
			draw_panel(10, chat_y, [""], min_width=Width - 20)
			if input_system.inputting and input_system.input_name == "Chat":
				suggestions = command_system.get_autocomplete(input_system.input_text)
			if not input_system.inputting:

				game.chat_open = False
				if input_system.last_text != "" and input_system.last_text[0] == "/":
					result = command_system.execute(input_system.last_text)
					if result:
						for line in result:
							command_system.chat_message(line)
				elif input_system.last_text != "":
					if game.multiplayer:
						message_text = f"{game.net.peers[game.net.player_id].name}: {input_system.last_text}"
					else:
						message_text = f"{Settings['User']['Nickname']}: {input_system.last_text}"
					command_system.chat_message(message_text, True)

		chat_history_bottom_y = Height - 65
		if game.chat_open and suggestions:
			# Ограничиваем высоту списка до 15 строк, чтобы не уходил за экран
			visible_suggestions = suggestions[game.visible_suggestions_start_index:game.visible_suggestions_start_index + game.max_suggestions_num]
			panel_lines = []
			for i, (label, desc, _) in enumerate(visible_suggestions):
				line_text = f"{label} - {desc}" if desc else label
				color = (180, 220, 255) if i == game.suggestion_index - game.visible_suggestions_start_index else text_color
				panel_lines.append((line_text, color))
			
			panel_rect = draw_panel(
				x=10,
				y=Height - 60,
				lines=panel_lines,
				anchor="bottomleft",
				align="left",
				bg_color=(15, 18, 26, 235),
				border_width=2
			)
			chat_history_bottom_y = panel_rect.top - 10

		if len(game.chat) != 0:

			if game.chat_tick == 0:
				game.chat.remove(game.chat[0])
				if len(game.chat) != 0:
					game.chat_tick = 10
			
		# Отрисовка истории сообщений
		active_chat = game.main_chat if game.chat_open else game.chat
		if active_chat:
			chat_lines = [(msg, (255, 255, 255)) for msg in active_chat]
			draw_panel(
				x=10,
				y=chat_history_bottom_y,
				lines=chat_lines,
				anchor="bottomleft",
				align="left",
				bg_color=(20, 24, 34, 160 if not game.chat_open else 210),
				border_width=1 if not game.chat_open else 2
			)

		input_system.handle_input(events)
		game.chat_tick = max(0, game.chat_tick - dt)

		inventory.show_description()

		tooltip.draw()

		# Механика мультиплеера
		if game.multiplayer:
			game.net.handle_multiplayer(game)

		# Моды
		game.mod_loader.api.trigger("on_tick", dt)

		if keys[hot_keys["Screenshot"]] and not keys[hot_keys["Show keys"]]:
			take_screenshot(game)
		
		animate_click(dt, game.mouse_x, game.mouse_y)
		win_fill((200, 0, 0), 100 - Settings["Display"]["Brightness"])
		if next_screen is not None:
			win_darken(win)
			game.does_lighten = False
			return next_screen
		pygame.display.update()

# Загрузка менюшек

game.game_loop = game_loop
game.settings_menu = SettingsMenu(game, music_channel, set_sound_volume, Settings, hot_keys)
game.characters_menu = CharactersMenu(game)
game.edit_world_menu = EditWorldMenu(game, Settings)
game.multiplayer_settings_menu = MultiplayerSettingsMenu(game)
game.worlds_menu = WorldsMenu(game, input_system)
game.main_menu = MainMenu(game)

def loop():
	game.does_lighten = False
	current_screen = game.main_menu.main_menu
	while current_screen is not None:
		current_screen = current_screen()
	win_darken(win)
	game.does_lighten = False

def check_updates():

	channel = Settings["Game"].get("Update channel", "dev")
	updater = Updater(channel=channel)
	update_info = updater.check_for_updates()

	if update_info:
		# Здесь можно отрисовать окно Pygame "Загрузка обновления..." на экране win
		if updater.install_update(update_info):
			Updater.restart_game()

def main():

	# Обновление временно отключено, так как Updater пока что не работает
	# check_updates()
	game.statistics["Visits to game"] += 1
	if Settings["Display"]["Show intro"]:
		pass # TODO сделать интро

	if Settings["Debug"]["Developer mode"]:
		loop()
	else:
		try:
			loop()
		except Exception as e:
			music_channel.stop()
			if game.multiplayer:
				game.net.disconnect()
			show_error_window(e)

if __name__ == "__main__":
	main()

