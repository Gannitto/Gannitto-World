import os
import time
import pygame
import Saver
import sys

pygame.init()

if getattr(sys, "frozen", False):
	path = sys._MEIPASS + "/"
else:
	path = os.path.dirname(os.path.abspath(__file__)) + os.sep

default_settings = {
		
		"Display": {
			"Brightness": 100,
			"Inventory transparency": 90,
			"Distance": 0,
			"Display hitboxes": False,
			"Display chunk boundaries": False,
			"Shadows": True,
			"Inventory slots animation": True,
			"UI animations": True,
			"FPS": 60,
			"Mouse click display": True,
			"Description of the object on hover": True,
			"Dim screen when turned off": True,
			"Show intro": True,
			"View distance": 1,
			"UI scaling": 1,
			"World scaling": 1,
			"Small font size": 20,
			"Big font size": 40,
			"Screen width": 0,
			"Screen height": 0
			},
		"User": {
			"Nickname": "Player",
			"Developer mode": False
			},
		"Sound": {
			"Music volume": 100,
			"Sound volume": 100
			},
		"Game": {
			"Automatically pick up items": True,
			"Mobile control": False,
			"Mouse wheel sensitivity": 100,
			"Cursor blink rate": 0.7,
			"Profiling": False,
			"Swap mouse buttons": False
			},
		"Color": {
			"Text color": (0, 180, 0),
			"Dark text color": (0, 100, 0),
			"Menu color light": (192, 203, 220),
			"Menu color medium": (139, 155, 180),
			"Menu color dingy": (90, 105, 136),
			"Menu color dark": (58, 68, 102),
			"Hint color": (150, 220, 150)
			},
		"Languages": {
			"Language": "English"
			},
		"Keys": ["a",
		   "s",
		   "w",
		   "d",
		   "e",
		   "c",
		   "TAB", "SPACE"
		   ],
		"Multiplayer": {
			"Connection via the internet": True,
			"Port": 5555,
			"External port": 5555,
			"Host IP": "127.0.0.1",
			"Host port": 5555
			},
		"Edit world": {
			"World name": "",
			"God mode": False
			}
		
		}

default_hot_keys = {
	
		"TAB menu": pygame.K_TAB,
		"Help": pygame.K_F1,
		"Menu": pygame.K_F2,
		"Screenshot": pygame.K_F3,
		"Change screen": pygame.K_F11,
		"Throw away the item": pygame.K_e,
		"Use item": pygame.K_SPACE,
		"Inventory": pygame.K_i,
		"Set Ron home": pygame.K_HOME,
		"Open chat": pygame.K_c,
		"Execute command": pygame.K_SLASH,
		"Noclip in backrooms": pygame.K_n,
		"Change build mode": pygame.K_b,
		"Show keys": pygame.K_LALT,
		"Close": pygame.K_ESCAPE,
		"Move left": pygame.K_a,
		"Move right": pygame.K_d,
		"Move down": pygame.K_s,
		"Move up": pygame.K_w,
		"Slot 1": pygame.K_1,
		"Slot 2": pygame.K_2,
		"Slot 3": pygame.K_3,
		"Slot 4": pygame.K_4,
		"Slot 5": pygame.K_5,
		"Slot 6": pygame.K_6,
		"Slot 7": pygame.K_7,
		"Slot 8": pygame.K_8,
		"Slot 9": pygame.K_9,
		"Slot 0": pygame.K_0
		
		}

default_statistics = {
		"Visits to game": 0,
		"Hours played": 0,
		"Objects destroyed": 0,
		}

clock = pygame.time.Clock()
colors = {
	"Normal": (39, 155, 80),
	"Normal2": (0, 255, 0),
	"Backrooms": (100, 100, 0),
	"Backrooms2": (100, 80, 0)
}

try:
	from jnius import autoclass, PythonJavaClass, java_method

	PythonActivity = autoclass("org.kivy.android.PythonActivity")
	View = autoclass("android.view.View")

	class UIRunnable(PythonJavaClass):
		__javainterfaces__ = ["java/lang/Runnable"]

		@java_method("()V")
		def run(self):
			activity = PythonActivity.mActivity
			window = activity.getWindow()
			decor_view = window.getDecorView()
			flags = (
				View.SYSTEM_UI_FLAG_LAYOUT_STABLE
				| View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION
				| View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN
				| View.SYSTEM_UI_FLAG_HIDE_NAVIGATION
				| View.SYSTEM_UI_FLAG_FULLSCREEN
				| View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY
			)
			decor_view.setSystemUiVisibility(flags)

	ui_runnable = UIRunnable()
	PythonActivity.mActivity.runOnUiThread(ui_runnable)
	enable_immersive_mode = ui_runnable.run
except:
	pass
