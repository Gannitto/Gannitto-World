import os
import sys

IS_ANDROID = "ANDROID_ARGUMENT" in os.environ

if IS_ANDROID:
	import pygame

	def _ensure_scrap():
		if not pygame.get_init():
			pygame.init()
		if not pygame.scrap.get_init():
			pygame.scrap.init()

	def copy(text: str) -> None:
		_ensure_scrap()
		pygame.scrap.put(pygame.SCRAP_TEXT, str(text).encode("utf-8"))

	def paste() -> str:
		_ensure_scrap()
		raw = pygame.scrap.get(pygame.SCRAP_TEXT)
		if not raw:
			return ""
		return raw.decode("utf-8", errors="ignore").rstrip("\x00")

else:
	import pyperclip as _real_pyperclip
	copy = _real_pyperclip.copy
	paste = _real_pyperclip.paste

