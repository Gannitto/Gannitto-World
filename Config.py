import pygame
import copy
import Saver
from Globals import default_settings, default_hot_keys, default_statistics, path, saves_path

def merge_defaults(loaded, defaults):
    """Добавляет отсутствующие ключи из defaults в loaded (включая вложенные словари)."""
    if not isinstance(loaded, dict) or not isinstance(defaults, dict):
        return loaded
    
    # Копируем, чтобы не изменять исходный словарь по умолчанию в памяти
    result = copy.deepcopy(defaults)
    
    for key, value in loaded.items():
        if key in result and isinstance(result[key], dict) and isinstance(value, dict):
            result[key] = merge_defaults(value, result[key])
        else:
            result[key] = value
            
    return result

def load_and_sync(filepath, default_data):
    """Загружает файл, дополняет новыми ключами и пересохраняет при необходимости."""
    try:
        loaded_data = Saver.load_objects(filepath)
        synced_data = merge_defaults(loaded_data, default_data)
        
        if synced_data != loaded_data:
            Saver.save_objects(filepath, synced_data)
            
        return synced_data
    except (FileNotFoundError, EOFError):
        # EOFError защитит от краша, если файл сохранения вдруг оказался пустым или битым
        data = copy.deepcopy(default_data)
        Saver.save_objects(filepath, data)
        return data

# Загрузка и синхронизация всех трех файлов
Settings = load_and_sync(saves_path + "Settings/Settings.save", default_settings)
hot_keys = load_and_sync(saves_path + "Settings/Hot keys.save", default_hot_keys)
statistics = load_and_sync(saves_path + "Settings/Statistics.save", default_statistics)

text_color = Settings["Color"]["Text color"]
menu_color_light = Settings["Color"]["Menu color light"]
menu_color_medium = Settings["Color"]["Menu color medium"]
menu_color_dingy = Settings["Color"]["Menu color dingy"]
menu_color_dark = Settings["Color"]["Menu color dark"]

slot_size = 64 * Settings["Interface"]["UI scaling"]

textInfo = pygame.font.Font(path + "GannittoWorld-Regular.ttf", Settings["Interface"]["Small font size"])
bigTextInfo = pygame.font.Font(path + "GannittoWorld-Regular.ttf", Settings["Interface"]["Big font size"])
win = pygame.display.set_mode((Settings["Display"]["Screen width"], Settings["Display"]["Screen height"]), pygame.FULLSCREEN)
Width, Height = pygame.display.get_surface().get_size()

