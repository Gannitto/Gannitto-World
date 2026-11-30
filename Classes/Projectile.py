import pygame
import math
import random
import time
import math
from Cache import load
from Assets import explosion_texture
from Globals import Width, Height, path, win
from Config import Settings
from Classes.Particle import Particle

class Projectile:

	def __init__(self, x: int, y: int, mouse_x: int, mouse_y: int, type: str, damage_count: int):
		
		"""
		Снаряд, который непрерывно летит в заданном направлении
		x - Координата x
		y - Координата y
		mouse_x - x мыши
		mouse_y - y мыши
		type - Тип патрона, например стрела
		"""

		self.x = x
		self.y = y

		self.angle = math.atan2(Height / 2 - mouse_y, Width / 2 - mouse_x)
		self.x_vel = math.cos(self.angle) * 100
		self.y_vel = math.sin(self.angle) * 100
		self.image = pygame.transform.rotate(load(path + "Images/Items/" + type + ".png", 64), math.atan2(mouse_x - Width / 2, mouse_y - Height / 2) * 180 / math.pi + 180)
		self.damage_count = damage_count
		self.end_time = int(time.time()) + 3

	def main(self, game):

		"""Показывает снаряд"""

		self.x -= int(self.x_vel)
		self.y += int(self.y_vel)
		
		win.blit(self.image, game.world_to_screen(self.x, self.y, 64, 64))

		if Settings["Display"]["Display hitboxes"]:
			pygame.draw.rect(win, (0, 0, 0), game.world_rect_to_screen(self.x, self.y, 64, 64), 3)
		if time.time() >= self.end_time:
			game.world.projectiles.remove(self)

		for mob in game.world.mobs:
			if mob.rect.collidepoint((self.x, self.y)):
				game.world.projectiles.remove(self)
				mob.damage(game, self.damage_count)
				return

		for object in game.world.visible_objects:
			if object.rect.collidepoint((self.x, self.y)) and object.breakable:
				game.world.projectiles.remove(self)
				object.damage(game, self.damage_count)
				return

class ExplodingProjectile:

	def __init__(self, x: int, y: int, mouse_x: int, mouse_y: int, type: str, damage_count: int, target_pos: tuple, explosion_radius: int = 256):
		
		"""
		Снаряд, который летит до заданной точки и потом взрывается
		x - Координата x
		y - Координата y
		mouse_x - x мыши
		mouse_y - y мыши
		type - Тип патрона, например граната
		"""

		self.x = x
		self.y = y
		self.start_x = x
		self.start_y = y
		self.explosion_radius = explosion_radius

		self.angle = math.atan2(Height / 2 - mouse_y, Width / 2 - mouse_x)
		self.x_vel = math.cos(self.angle) * 50
		self.y_vel = math.sin(self.angle) * 50
		self.image = pygame.transform.rotate(load(path + "Images/Items/" + type + ".png", 64), math.atan2(mouse_x - Width / 2, mouse_y - Height / 2) * 180 / math.pi + 180)
		self.damage_count = damage_count
		self.dist_x = abs(target_pos[0] - self.x)
		self.dist_y = abs(target_pos[1] - self.y)

	def main(self, game):

		"""Показывает снаряд"""

		self.x -= int(self.x_vel)
		self.y += int(self.y_vel)
		
		rect = self.image.get_rect()
		rect_rotated = pygame.transform.rotate(self.image, -10)
		rect_copy = rect.copy()
		rect_copy.center = rect_rotated.get_rect().center
		
		win.blit(rect_rotated.subsurface(rect_copy).copy(), game.world_to_screen(self.x, self.y, 64, 64))

		if Settings["Display"]["Display hitboxes"]:
			pygame.draw.rect(win, (0, 0, 0), game.world_rect_to_screen(self.x, self.y, 64, 64), 3)
		if abs(self.x - self.start_x) > self.dist_x or abs(self.y - self.start_y) > self.dist_y:
			radius = 20
			for _ in range(150):
				angle = random.uniform(0, 2 * math.pi)
				radius -= 0.1
				game.world.particles.append(Particle(self.x, self.y, explosion_texture.copy(), x_bias=radius * math.cos(angle), y_bias=radius * math.sin(angle), increased_transparency=30, end_time=0.3))
			game.world.projectiles.remove(self)
			for mob in game.world.mobs:
				dist = math.dist((self.x, self.y), (mob.x, mob.y))
				if dist <= self.explosion_radius:
					mob.damage(game, int((self.explosion_radius - dist) * self.damage_count / 32))

			for object in game.world.visible_objects:
				if object.breakable:
					dist = math.dist((self.x, self.y), (object.x, object.y))
					if dist <= self.explosion_radius:
						object.damage(game, int((self.explosion_radius - dist) * self.damage_count / 32))

