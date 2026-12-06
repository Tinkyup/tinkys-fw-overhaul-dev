"""Retired 2026-12-06 (owner: "none of the new icons are showing"). This script used to append the 3 class path icons and
the redesigned ability icons to Layout/Textures/Icon_Skill.arc with Japanese names and self-pointing dictionary nodes,
which the game does not find. iconjob/rd/install.py now puts all of them into Icon_System.arc with ASCII names and a
rebuilt dictionary (see its docstring). The mod did not ship Icon_Skill.arc before these icons, so this removes the
mod's copy; the game then uses its own. Previous version: add_path_icons.before_ascii.py."""
import os
OUT = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/Layout/Textures/Icon_Skill.arc.zst'
if os.path.exists(OUT): os.remove(OUT); print('removed', OUT)
else: print('Icon_Skill.arc not shipped')
