[app]
title = Gannitto World
package.name = gannittoworld
package.domain = org.gannitto
source.dir = .

# Нужные директории и конфигурация
source.include_exts = py,png,jpg,jpeg,ttf,ogg,mp3,wav,json,txt
source.include_patterns = Images/*,Locales/*,Sounds/*,Soundtracks/*
version = 0.1
requirements = python3==3.11.6,hostpython3==3.11.6,pygame,numpy==v1.26.4,pillow,vnoise,pyjnius,plyer
p4a.branch = master
p4a.local_recipes = ./recipes

orientation = landscape
fullscreen = 1
android.permissions = INTERNET,ACCESS_NETWORK_STATE

# Архитектуры процессоров arm64-v8a
android.archs = arm64-v8a

# Версии SDK/NDK
android.api = 34
android.minapi = 24
android.ndk = 25b
android.build_tools_version = 34.0.0
android.accept_sdk_license = True

# Внешний вид
presplash.filename = %(source.dir)s/Images/Presplash.png
icon.filename = %(source.dir)s/Images/Icon.png
icon.adaptive_foreground.filename = %(source.dir)s/Images/Icon.png
icon.adaptive_background.color = #63c74d

[buildozer]
log_level = 2
warn_on_root = 1

