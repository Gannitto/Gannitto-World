import re
import math
from typing import List, Tuple
from Classes import Slime, Spider
from Translator import t

class CommandSystem:

	def __init__(self, game):

		self.game = game
		self.player = game.player
		self.init_commands()
		self.last_command_output = None

		self.clear_callbacks = {
				"inventory": lambda: (self.game.inventory.whole_inventory.clear(), self.game.inventory.whole_inventory.extend([None] * 30)),
				"mobs": lambda: self.game.world.mobs.clear()
				}

		self.spawn_mobs = {
				"slime": Slime,
				"spider": Spider
				}

		self.arg_completers = {
			"help": {
				0: lambda: list(self.commands.keys())
			},
			"clear": {
				0: lambda: list(self.clear_callbacks.keys())
			},
			"spawn": {
				0: lambda: list(self.spawn_mobs.keys()),
				1: lambda: [str(int(self.player.x))],
				2: lambda: [str(int(self.player.y))]
			},
			"tp": {
				0: lambda: [str(int(self.player.x))],
				1: lambda: [str(int(self.player.y))]
			},
			"give": {
				0: lambda: list(self.game.inventory.resources.keys()),
				1: lambda: ["1", "10", "99"]
			},
			"find": {
				1: lambda: ["true", "false"]
			}

		}

		self.variables = {
			"player_x": (lambda: int(self.player.x), "X координата игрока"),
			"player_y": (lambda: int(self.player.y), "Y координата игрока"),
			"hp": (lambda: int(self.player.HP), "Текущее здоровье игрока"),
			"speed": (lambda: self.player.speed, "Скорость игрока"),
			"ron_x": (lambda: int(self.game.ron.x), "X координата Рона"),
			"ron_y": (lambda: int(self.game.ron.y), "Y координата Рона"),
			"time": (lambda: int(self.game.time_system.current_time), "Игровое время"),
			"biome": (lambda: str(self.game.current_biome), "Текущий биом"),
			"seed": (lambda: self.game.world.chunk_manager.generator.seed, "Сид мира"),
			"changed_slot": (lambda: self.game.inventory.changed_slot, "Номер выбранного слота"),
			"changed_item": (lambda: None if game.inventory.whole_inventory[game.inventory.changed_slot] is None else game.inventory.whole_inventory[game.inventory.changed_slot].name, "Название предмета в руке"),
			"_": (lambda: str(self.last_command_output), "Системная переменная вывода последней команды")
		}

		self.user_vars = {}

	def split_commands(self, text: str) -> List[str]:
		"""
		Разбивает строку на отдельные команды по разделителю &&,
		игнорируя && внутри двойных кавычек и экранированные символы.
		"""
		commands = []
		current = []
		in_quotes = False
		i = 0
		n = len(text)

		while i < n:
			ch = text[i]

			if ch == "\\" and i + 1 < n:
				current.append(text[i:i+2])
				i += 2
				continue

			if ch == '"':
				in_quotes = not in_quotes
				current.append(ch)
				i += 1
				continue

			if not in_quotes and text[i:i+2] == "&&":
				cmd = "".join(current).strip()
				if cmd:
					commands.append(cmd)
				current = []
				i += 2
				continue

			current.append(ch)
			i += 1

		last_cmd = "".join(current).strip()
		if last_cmd:
			commands.append(last_cmd)

		return commands

	def extract_last_command(self, input_text: str) -> Tuple[str, str]:
		"""
		Находит последний разделитель && вне кавычек.
		Возвращает (префикс_цепочки_включая_пробелы, текст_текущей_команды).
		"""
		in_quotes = False
		last_split_end = 0
		i = 0
		n = len(input_text)

		while i < n:
			ch = input_text[i]
			if ch == "\\" and i + 1 < n:
				i += 2
				continue
			if ch == '"':
				in_quotes = not in_quotes
				i += 1
				continue
			if not in_quotes and input_text[i:i+2] == "&&":
				# Пропускаем сам && и все пробелы сразу после него
				j = i + 2
				while j < n and input_text[j].isspace():
					j += 1
				last_split_end = j
				i = j
				continue
			i += 1

		return input_text[:last_split_end], input_text[last_split_end:]


	def parse_command(self, command_text: str) -> Tuple[str, List[str]]:

		"""
		Разобрать строку команды на имя и аргументы.
		Поддерживает кавычки для аргументов с пробелами
		и экранирование через \\ (как в терминале).
		"""
		text = command_text.strip()
		if not text:
			return "", []

		args: List[str] = []
		current: List[str] = []
		in_quotes = False
		has_content = False  # был ли хоть один символ в текущем аргументе
		i = 0
		n = len(text)

		while i < n:
			ch = text[i]

			if ch == "\\" and i + 1 < n:
				# Экранирование: следующий символ — обычный символ
				current.append(text[i + 1])
				has_content = True
				i += 2
				continue

			if in_quotes:
				if ch == '"':
					in_quotes = False
					# Закрывающая кавычка завершает "кавычковую" часть,
					# но аргумент может продолжаться (например: "a b"c)
					has_content = True
				else:
					current.append(ch)
				i += 1
				continue

			if ch == '"':
				in_quotes = True
				has_content = True	# пустые кавычки "" тоже дают аргумент
				i += 1
				continue

			if ch.isspace():
				if has_content:
					args.append("".join(current))
					current = []
					has_content = False
				i += 1
				continue

			current.append(ch)
			has_content = True
			i += 1

		if has_content:
			args.append("".join(current))

		if not args:
			return "", []

		command_name = args[0].lower()
		return command_name, args[1:]

	def replace_match(self, match):
		var_name = match.group(1)
		if var_name in self.variables:
			return '"' + str(self.variables[var_name][0]()) + '"'
		if var_name in self.user_vars:
			return '"' + str(self.user_vars[var_name]) + '"'
		# Если переменной нет, оставляем как есть (или можно вызывать исключение)
		return match.group(0)

	def resolve_variables(self, text: str) -> str:
		"""Заменяет вхождения $var_name на их актуальные значения"""
		return re.sub(r"(?<!\\)\$([a-zA-Z_][a-zA-Z0-9_]*)", self.replace_match, text)

	def execute(self, command_text: str):
		"""Выполнить одну или несколько команд (через &&) по очереди до первой ошибки"""
		if not command_text.startswith("/"):
			return ["Команда должна начинаться с /"]

		raw_commands = self.split_commands(command_text)
		all_outputs = []

		for idx, single_cmd in enumerate(raw_commands):
			# Для второй и последующих команд разрешаем писать как с /, так и без /
			if single_cmd.startswith("/"):
				single_cmd = single_cmd[1:]
			elif idx == 0:
				return ["Команда должна начинаться с /"]

			# Резолвим переменные перед КАЖДОЙ командой, чтобы работало: /set x 10 && /tp $x 20
			resolved_cmd = self.resolve_variables(single_cmd)
			cmd_name, args = self.parse_command(resolved_cmd)

			if not cmd_name:
				continue

			if cmd_name not in self.commands:
				all_outputs.append(f"Нет такой команды: {cmd_name}. Используйте /help")
				break

			try:
				result = self.commands[cmd_name][0](*args)
				self.last_command_output = None
				if result is not None:
					# Некоторые команды возвращают текст ошибки строкой (например, clear, spawn, set_var)
					if isinstance(result, str) and result.startswith(("Ошибка", "Нет такого", "Нет такой")):
						all_outputs.append(result)
						break
					all_outputs.extend(result.split("\n"))
					self.last_command_output = result

			except TypeError as e:
				all_outputs.append(f"Ошибка в аргументах команды {cmd_name}: {e}")
				break
			except SyntaxError as e:
				all_outputs.append(f"Ошибка в синтаксисе команды {cmd_name}: {e}")
				break
			except Exception as e:
				all_outputs.append(f"Ошибка выполнения команды {cmd_name}: {e}")
				break

		return all_outputs if all_outputs else None

	def get_autocomplete(self, input_text: str) -> list[tuple[str, str, str]]:
		"""
		Возвращает список кортежей:
		(отображаемый_текст, описание, строка_для_вставки_в_чат)
		"""
		if not input_text.startswith("/"):
			return []

		# Отделяем предыдущие команды в цепочке (всё до последнего && включительно)
		chain_prefix, current_cmd = self.extract_last_command(input_text)
		is_chained = len(chain_prefix) > 0

		# Определяем, есть ли слэш в начале текущей команды
		has_slash = current_cmd.startswith("/")
		if not is_chained and not has_slash:
			return []

		slash_str = "/" if has_slash else ""
		raw = current_cmd[1:] if has_slash else current_cmd

		# 1. Игрок всё ещё вводит имя самой команды (нет пробелов)
		if " " not in raw:
			prefix = raw.lower()
			matches = []
			for cmd_name, (_, desc) in self.commands.items():
				if cmd_name.startswith(prefix):
					short_desc = desc.split("\n")[0]
					display = f"{slash_str}{cmd_name}"
					full_insert = f"{chain_prefix}{slash_str}{cmd_name} "
					matches.append((display, short_desc, full_insert))
			return sorted(matches, key=lambda x: x[0])

		# 2. Игрок вводит аргументы команды
		ends_with_space = raw.endswith(" ") and not raw.endswith("\\ ")
		cmd_name, args = self.parse_command(raw)

		if cmd_name not in self.commands:
			return []

		# Определяем индекс текущего аргумента и то, что игрок уже успел в нём набрать
		if ends_with_space:
			arg_index = len(args)
			current_prefix = ""
			base_text = current_cmd
		else:
			arg_index = max(0, len(args) - 1)
			current_prefix = args[-1] if args else ""
			last_quote = current_cmd.rfind('"')
			last_space = current_cmd.rfind(' ')
			cut_pos = max(last_space + 1, last_quote) if last_quote > last_space else last_space + 1
			base_text = current_cmd[:cut_pos]

		# Проверяем, вводит ли игрок переменную (например: /tp $pl или /chat_message "HP: $h)
		dollar_pos = current_cmd.rfind("$")
		if dollar_pos != -1 and " " not in current_cmd[dollar_pos:]:
			var_prefix = current_cmd[dollar_pos + 1:].lower()
			text_before_dollar = current_cmd[:dollar_pos]
			var_matches = []

			for var_name, (getter, desc) in self.variables.items():
				if var_name.lower().startswith(var_prefix):
					current_val = getter()
					full_desc = f"{desc} (сейчас: {current_val})"
					suffix = "" if current_cmd.count('"') % 2 == 1 else " "
					full_insert = f"{chain_prefix}{text_before_dollar}${var_name}{suffix}"
					var_matches.append((f"${var_name}", full_desc, full_insert))

			for var_name, value in self.user_vars.items():
				if var_name.lower().startswith(var_prefix):
					full_desc = f"Пользовательская переменная (сейчас: {value})"
					suffix = "" if current_cmd.count('"') % 2 == 1 else " "
					full_insert = f"{chain_prefix}{text_before_dollar}${var_name}{suffix}"
					var_matches.append((f"${var_name}", full_desc, full_insert))

			if var_matches:
				return sorted(var_matches, key=lambda x: x[0])

		# Ищем подсказки для этого аргумента
		completer = self.arg_completers.get(cmd_name, {}).get(arg_index)
		if completer:
			options = completer()
			matches = []
			for opt in options:
				if opt.lower().startswith(current_prefix.lower()):
					formatted_opt = f'"{opt}"' if " " in opt else opt
					full_insert = f"{chain_prefix}{base_text}{formatted_opt} "
					matches.append((opt, "", full_insert))

			if matches:
				return sorted(matches, key=lambda x: x[0])

		# 3. Если вариантов для аргумента нет — показываем шпаргалку по синтаксису команды
		desc_lines = self.commands[cmd_name][1].split("\n")
		if len(desc_lines) > 1:
			return [(desc_lines[1], "Синтаксис", input_text)]

		return []


	def chat_message(self, message: str, send_to_peers: bool = False):
		"""Отправляет сообщение в чат"""
		self.game.chat.append(message)
		self.game.main_chat.append(message)
		self.game.chat_tick = 10
		if self.game.multiplayer and bool(send_to_peers):
			self.game.events.append({"event_type": "chat_message", "message_text": message})

	# Далее идут игровые команды, которые можно ввести в чате

	def tp(self, x, y, player=None):
		"""Телепортация игрока на указанные координаты"""
		if player is None:
			player = self.player
		player.x = int(x)
		player.y = int(y)
		player.update_rect()
		if self.game.multiplayer:
			self.game.events.append({"event_type": "player_tp", "x": player.x, "y": player.y, "direction": player.direction})
			self.game.net.peers[self.game.net.player_id].x = player.x
			self.game.net.peers[self.game.net.player_id].y = player.y
			self.game.net.peers[self.game.net.player_id].direction = player.direction

	def command_help(self, command: str=""):
		if command == "":
			return "Команды можно использовать, если у вас включён режим бога или вы взломали код вселенной. Для ознакомления со списком команд введите /command_list"
		elif command in self.commands:
			return self.commands[command][1]
		else:
			return "Нет такой команды: " + command

	def command_list(self):
		return "\n".join(self.commands.keys())

	def kukusiki_hack(self):
		hack_list = ("рожи дыбильные", "лысый кал", "хитрожопые скоты", "спина и дождь", "маслодонное кино", "помидорный чай", "пьяный хлеб", "флюрография гуся")
		message = "Смори, Ришный Мцэць взломал код вселенной и скинул нам этот шифрованный список:\n"
		message += "\n".join(hack_list)
		return message

	def clear(self, list_to_clear):
		if list_to_clear in self.clear_callbacks:
			self.clear_callbacks[list_to_clear]()
		else:
			return "Нет такого списка: " + list_to_clear

	def spawn(self, mob, x=None, y=None):
		if mob in self.spawn_mobs:
			x = x or self.game.player.x
			y = y or self.game.player.y
			x = int(x)
			y = int(y)
			self.game.world.mobs.append(self.spawn_mobs[mob](x, y))
		else:
			return "Нет такого моба: " + mob
	
	def find(self, object_name: str, search_items: str = "false"):
		"""Ищет ближайший объект по названию в загруженных чанках"""
		target = object_name.lower()
		include_items = search_items.lower() in ("true", "1", "yes", "да")
		
		nearest_obj = None
		min_dist = float("inf")
		player_pos = (self.player.x, self.player.y)

		# Проходим по всем загруженным чанкам
		for chunk in self.game.world.chunk_manager.chunks.values():
			if not chunk.is_loaded:
				continue
			
			# Объединяем списки объектов и (опционально) предметов
			entities = chunk.objects + (chunk.items if include_items else [])
			
			for obj in entities:
				if obj.name.lower() == target:
					dist = math.dist(player_pos, (obj.x, obj.y))
					if dist < min_dist:
						min_dist = dist
						nearest_obj = obj

		if nearest_obj is None:
			return f"Объект '{object_name}' не найден поблизости."

		# Делим на 50, так как в твоём debug-меню координаты игрока отображаются именно так
		dist_blocks = int(min_dist // 50)

		return f"Ближайший '{nearest_obj.name}': X={nearest_obj.x}, Y={nearest_obj.y} (дистанция: ~{dist_blocks})"


	def effect(self, effect, timer=5):
		self.game.effects.add_effect(effect, int(timer))

	def set_var(self, name: str, value: str):
		"""Создаёт или обновляет пользовательскую переменную"""
		if not re.match(r"^[a-zA-Z_][a-zA-Z0-9_]*$", name):
			return "Ошибка: имя переменной должно состоять из латинских букв, цифр и _"
		
		if name in self.variables:
			return f"Ошибка: имя '{name}' зарезервировано системным объектом"

		# Пробуем автоматически привести числовые строки к int или float
		if value.isdigit() or (value.startswith("-") and value[1:].isdigit()):
			parsed_val = int(value)
		else:
			try:
				parsed_val = float(value)
			except ValueError:
				parsed_val = value

		self.user_vars[name] = parsed_val
		return f"Переменная ${name} = {parsed_val}"

	def list_vars(self):
		"""Выводит все пользовательские переменные в чат"""
		if not self.user_vars:
			return "Пользовательских переменных пока нет. Используйте /set ИМЯ ЗНАЧЕНИЕ"
		
		lines = [f"${k} = {v}" for k, v in self.user_vars.items()]
		return "Пользовательские переменные:\n" + "\n".join(lines)
	
	def init_commands(self):

		self.commands = {

				"help": (self.command_help, "Выдаёт справку\n/help КОМАНДА"),
				"command_list": (self.command_list, "Выдаёт список команд\n/command_list"),
				"kukusiki_hack": (self.kukusiki_hack, "Раскрывает код вселенной\n/kukusiki_hack"),
				"clear": (self.clear, "Очищает какой-либо игровой список. Доступны: инвентарь, мобы"),
				"spawn": (self.spawn, "Создаёт моба на заданных координатах"),
				"find": (self.find, "Ищет ближайший объект по названию\n/find \"НАЗВАНИЕ\" [искать_предметы=false]"),
				"tp": (self.tp, "Телепортация игрока на указанные координаты\n tp X Y"),
				"effect": (self.effect, "Выдаёт игроку эффект на заданное время"),
				"set": (self.set_var, "Задать пользовательскую переменную\n/set ИМЯ ЗНАЧЕНИЕ"),
				"vars": (self.list_vars, "Показать все пользовательские переменные\n/vars"),
				"give": (self.game.inventory.increate, "Выдача предмета в инвентарь\n give ПРЕДМЕТ КОЛИЧЕСТВО=1"),
				"get_brightness": (lambda: str(self.game.time_system.get_brightness()), "Получение текущей яркости днейвного цикла\n/get_brightness"),
				"get_time_of_day": (self.game.time_system.get_time_of_day, "Получение текущего времени в 24-часовом формате\n/get_time_of_day"),
				"set_time_speed": (self.game.time_system.set_time_speed, "Изменить скорость времени\n/time_scale МНОЖИТЕЛЬ"),
				"reset_to_day": (self.game.time_system.reset_to_day, "Обнулить время до дня\n/reset_to_day"),
				"set_time": (self.game.time_system.set_time, "Задать время\n/set_time СЕКУНДЫ"),
				"skip_time": (self.game.time_system.skip_time, "Перемотать время вперёд\n/skip_time СЕКУНДЫ"),
				"structure": (self.game.world.chunk_manager.spawn_structure, "Заспавнить структуру"),
				"echo": (str, "Вывести сообщение в чат\n/echo ТЕКСТ")

				}

