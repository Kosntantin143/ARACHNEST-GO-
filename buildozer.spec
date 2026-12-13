[app]
title = Arachnest Go
package.name = arachnestgo
package.domain = org.arachnest
source.dir = .
source.include_exts = py
version = 0.1
icon.filename = %(source.dir)s/icon.png
requirements = python3,numpy,pygame,pyopengl
p4a.local_recipes = ./recipes
orientation = landscape
fullscreen = 1
android.archs = arm64-v8a
android.api = 33
android.minapi = 24
android.accept_sdk_license = True
android.release_artifact = apk

[buildozer]
log_level = 2
warn_on_root = 1
