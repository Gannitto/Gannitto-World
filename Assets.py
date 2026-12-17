import pygame
from Globals import path
from Config import Settings, slot_size, Width, Height
from Cache import load

def load_textures(path_to_image: str, num: int, size: int, use_cache=True):
	return [load(f"{path_to_image}{i}.png", size, use_cache=use_cache) for i in range(num)]

wall_types = ("Wooden wall", "Dark wood wall", "Birch wood wall", "Spruce wood wall", "Brick wall", "Stone brick wall", "Wooden fence", "Dark wood fence", "Birch wood fence", "Spruce wood fence")
door_types = ("Wooden door",)
wall_images = {}

for wall_type in wall_types:
	wall_images[wall_type] = load_textures(f"{path}Images/Walls/{wall_type}/", 16, 256)

for door_type in door_types:
	wall_images[door_type] = (
		load(path + "Images/Walls/" + door_type + "/1.png", 256),
		load(path + "Images/Walls/" + door_type + "/2.png", 256),
		load(path + "Images/Walls/" + door_type + "/1 Open.png", 256),
		load(path + "Images/Walls/" + door_type + "/2 Open.png", 256)
	)

tile_types = ("Wooden tile", "Dark wood tile", "Birch wood tile", "Spruce wood tile")
tile_images = {}
for tile_type in tile_types:
	tile_images[tile_type] = load(f"{path}Images/Items/{tile_type}.png", 64)

floor_types = ("Wooden tile", "Dark wood tile", "Birch wood tile", "Spruce wood tile")
ceiling_types = ("Wooden tile", "Dark wood tile", "Birch wood tile", "Spruce wood tile")

tile_colors = {
		"Wooden tile": (194, 154, 95),
		"Dark wood tile": (125, 92, 44),
		"Birch wood tile": (215, 175, 114),
		"Spruce wood tile": (169, 114, 43),
		}

slime_types = ("Blue Slime", "Pink Slime")
slime_images = {}
red_slime_images = {}
color_surface = pygame.Surface((128, 128), pygame.SRCALPHA)
color_surface.fill((200, 0, 0, 200))
for slime_type in slime_types:
	slime_images[slime_type] = load_textures(f"{path}Images/Mobs/{slime_type} ", 4, 128)
	red_slime_images[slime_type] = load_textures(f"{path}Images/Mobs/{slime_type} ", 4, 128, use_cache=False)
	for frame in red_slime_images[slime_type]:
		frame.blit(color_surface, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)

spider_animation_images = {
		"Left": load(path + "Images/Mobs/Spider.png", 256),
		"Left attack": load(path + "Images/Mobs/Spider attack.png", 256),
		"Right": load(path + "Images/Mobs/Spider 2.png", 256),
		"Right attack": load(path + "Images/Mobs/Spider 2 attack.png", 256)
		}

color_surface = pygame.Surface((256, 256), pygame.SRCALPHA)
color_surface.fill((200, 0, 0, 150))

spider_red_animation_images = {
		"Left": load(path + "Images/Mobs/Spider.png", 256, use_cache=False),
		"Left attack": load(path + "Images/Mobs/Spider attack.png", 256, use_cache=False),
		"Right": load(path + "Images/Mobs/Spider 2.png", 256, use_cache=False),
		"Right attack": load(path + "Images/Mobs/Spider 2 attack.png", 256, use_cache=False)
		}

for frame in spider_red_animation_images.values():
	frame.blit(color_surface, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)

punch_images = load_textures(path + "Images/Objects/Punch ", 2, 256)
butterfly_images = load_textures(path + "Images/Mobs/Butterfly ", 3, 32)
wire_images = load_textures(path + "Images/Objects/Wire ", 16, 64)
random_box_images = load_textures(path + "Images/Objects/Random Box ", 4, 64)

Portal_1 = load(path + "Images/Objects/Portal 1.png", 128, 256)
Portal_2 = load(path + "Images/Objects/Portal 2.png", 128, 256)

Vending_machine_image = load(path + "Images/Objects/Vending machine.png", 304, 560)

arrow_up = load(path + "Images/Buttons/Arrow.png", slot_size)
arrow_left = pygame.transform.rotate(arrow_up, 90)
arrow_right = pygame.transform.rotate(arrow_up, -90)
arrow_down = pygame.transform.rotate(arrow_up, 180)

arrow_up2 = load(path + "Images/Buttons/Arrow 2.png", slot_size)
arrow_left2 = pygame.transform.rotate(arrow_up2, 90)
arrow_right2 = pygame.transform.rotate(arrow_up2, -90)
arrow_down2 = pygame.transform.rotate(arrow_up2, 180)

big_arrow_up = load(path + "Images/Buttons/Arrow.png", slot_size * 2)
big_arrow_left = pygame.transform.rotate(big_arrow_up, 90)
big_arrow_right = pygame.transform.rotate(big_arrow_up, -90)
big_arrow_down = pygame.transform.rotate(big_arrow_up, 180)

big_arrow_up2 = load(path + "Images/Buttons/Arrow 2.png", slot_size * 2)
big_arrow_left2 = pygame.transform.rotate(big_arrow_up2, 90)
big_arrow_right2 = pygame.transform.rotate(big_arrow_up2, -90)
big_arrow_down2 = pygame.transform.rotate(big_arrow_up2, 180)

Heart = load(path + "Images/Heart.png", 32)
web_texture = load(path + "Images/Objects/Piece of web.png", 128)
explosion_texture = load(path + "Images/Objects/Explosion.png", 128)
cave_texture = load(path + "Images/Objects/Cave.png", 128)
drop_texture = load(path + "Images/Objects/Drop.png", 64)
no_file_texture = load(path + "Images/No-file texture.png", 64, convert_alpha=False)

bg_scale_factor = max(Width // 128, Height // 64)
Screensaver2 = load(path + "Images/Screensavers/Screensaver 2.png", Height * 128 // 64, Height, False)

farmland_image = load(path + "Images/Objects/Farmland.png", 128)
wet_texture = load(path + "Images/Objects/Wet.png", 128)
plant_types = ("Wheat", "Cucumber", "Tomato", "Corn", "Onion")
seed_types = {
		"Wheat seeds": "Wheat",
		"Cucumber seeds": "Cucumber",
		"Tomato seeds": "Tomato",
		"Corn seeds": "Corn",
		"Onion": "Onion"
		}

plant_images = {}
for plant_type in plant_types:
	plant_images[plant_type] = load_textures(f"{path}Images/Plants/{plant_type} ", 4, 128)

sign_types = ("Wooden sign", "Dark wood sign", "Birch wood sign", "Spruce wood sign")
sign_images = {}
for sign_type in sign_types:
	sign_images[sign_type] = load(f"{path}Images/Objects/{sign_type}.png", 1024)

biomes = ("Desert", "Field", "Forest", "Swamp", "Taiga")
biome_textures = {}
for biome in biomes:
	biome_textures[biome] = load(path + f"Images/Biomes/{biome}.png", 256, convert_alpha=False)

Backrooms_portal_images = load_textures(path + "Images/Objects/Backrooms portal ", 10, 256)

Inventory_slot = load(path + "Images/Slots/Inventory slot.png", slot_size).convert_alpha()
Changed_inventory_slot = load(path + "Images/Slots/Inventory slot 2.png", slot_size).convert_alpha()

Craft_list_inventory_slot = load(path + "Images/Slots/Craft list slot.png", slot_size).convert_alpha()
Changed_craft_list_inventory_slot = load(path + "Images/Slots/Craft list slot 2.png", slot_size).convert_alpha()

Object_inventory_slot = load(path + "Images/Slots/Object inventory slot 2.png", slot_size).convert_alpha()

Tool_inventory_slot = load(path + "Images/Slots/Tool inventory slot 2.png", slot_size).convert_alpha()

Split_items1 = load(path + "Images/Slots/Split items.png", slot_size).convert_alpha()
Split_items2 = load(path + "Images/Slots/Split items 2.png", slot_size).convert_alpha()

Compact_inventory1 = load(path + "Images/Slots/Compact inventory.png", slot_size).convert_alpha()
Compact_inventory2 = load(path + "Images/Slots/Compact inventory 2.png", slot_size).convert_alpha()

Craft_list_slot1 = load(path + "Images/Slots/Craft list slot.png", slot_size).convert_alpha()
Craft_list_slot2 = load(path + "Images/Slots/Craft list slot 2.png", slot_size).convert_alpha()

Game_menu_slot1 = load(path + "Images/Slots/Game menu slot.png", slot_size).convert_alpha()
Game_menu_slot2 = load(path + "Images/Slots/Game menu slot 2.png", slot_size).convert_alpha()

Menu_slot1 = load(path + "Images/Slots/Menu slot.png", slot_size).convert_alpha()
Menu_slot2 = load(path + "Images/Slots/Menu slot 2.png", slot_size).convert_alpha()

Multiplayer_slot1 = load(path + "Images/Slots/Multiplayer slot.png", slot_size).convert_alpha()
Multiplayer_slot2 = load(path + "Images/Slots/Multiplayer slot 2.png", slot_size).convert_alpha()

Close_slot1 = load(path + "Images/Slots/Close slot.png", slot_size).convert_alpha()
Close_slot2 = load(path + "Images/Slots/Close slot 2.png", slot_size).convert_alpha()

Reference_slot1 = load(path + "Images/Slots/Reference slot.png", slot_size).convert_alpha()
Reference_slot2 = load(path + "Images/Slots/Reference slot 2.png", slot_size).convert_alpha()

Open_inventory_slot = load(path + "Images/Slots/Open inventory slot.png", slot_size).convert_alpha()
Open_inventory_slot2 = load(path + "Images/Slots/Open inventory slot 2.png", slot_size).convert_alpha()

Chat_slot1 = load(path + "Images/Slots/Chat slot.png", slot_size).convert_alpha()
Chat_slot2 = load(path + "Images/Slots/Chat slot 2.png", slot_size).convert_alpha()

Tab_menu_slot1 = load(path + "Images/Slots/TAB menu slot.png", slot_size).convert_alpha()
Tab_menu_slot2 = load(path + "Images/Slots/TAB menu slot 2.png", slot_size).convert_alpha()

Inventory_slot.set_alpha(Settings["Display"]["Inventory transparency"])
Changed_inventory_slot.set_alpha(Settings["Display"]["Inventory transparency"])
Craft_list_inventory_slot.set_alpha(Settings["Display"]["Inventory transparency"])
Changed_craft_list_inventory_slot.set_alpha(Settings["Display"]["Inventory transparency"])
Object_inventory_slot.set_alpha(Settings["Display"]["Inventory transparency"])
Tool_inventory_slot.set_alpha(Settings["Display"]["Inventory transparency"])
Split_items1.set_alpha(Settings["Display"]["Inventory transparency"])
Split_items2.set_alpha(Settings["Display"]["Inventory transparency"])
Compact_inventory1.set_alpha(Settings["Display"]["Inventory transparency"])
Compact_inventory2.set_alpha(Settings["Display"]["Inventory transparency"])
Craft_list_slot1.set_alpha(Settings["Display"]["Inventory transparency"])
Craft_list_slot2.set_alpha(Settings["Display"]["Inventory transparency"])
Game_menu_slot1.set_alpha(Settings["Display"]["Inventory transparency"])
Game_menu_slot2.set_alpha(Settings["Display"]["Inventory transparency"])
Menu_slot1.set_alpha(Settings["Display"]["Inventory transparency"])
Menu_slot2.set_alpha(Settings["Display"]["Inventory transparency"])
Multiplayer_slot1.set_alpha(Settings["Display"]["Inventory transparency"])
Multiplayer_slot2.set_alpha(Settings["Display"]["Inventory transparency"])
Close_slot1.set_alpha(Settings["Display"]["Inventory transparency"])
Close_slot2.set_alpha(Settings["Display"]["Inventory transparency"])
Reference_slot1.set_alpha(Settings["Display"]["Inventory transparency"])
Reference_slot2.set_alpha(Settings["Display"]["Inventory transparency"])
Open_inventory_slot.set_alpha(Settings["Display"]["Inventory transparency"])
Open_inventory_slot2.set_alpha(Settings["Display"]["Inventory transparency"])
Chat_slot1.set_alpha(Settings["Display"]["Inventory transparency"])
Chat_slot2.set_alpha(Settings["Display"]["Inventory transparency"])
Tab_menu_slot1.set_alpha(Settings["Display"]["Inventory transparency"])
Tab_menu_slot2.set_alpha(Settings["Display"]["Inventory transparency"])

select_images = {
	(512, 512): load(path + "Images/Select/512x512.png", 512),
	(256, 256): load(path + "Images/Select/256x256.png", 256),
	(128, 128): load(path + "Images/Select/128x128.png", 128),
	(64, 64): load(path + "Images/Select/64x64.png", 64)
}

