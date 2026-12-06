"""The 8 pilot designs (redesign.py, owner: "Pilot looks good") keyed by inventory family. Song of Passion is not in the
inventory: SID_FW_熱狂の歌（マーナ） shows vanilla's own icon for that song (IconBlazeArts_HellPoint, as SID_熱狂の歌), so it
is not a borrowed icon."""
import sys; sys.path[:0] = ['/home/claude/iconjob']
from redesign import *
DESIGNS = [('cls_ソードマスター', d_edge_mastery), ('cls_カラドリオス', d_healing_wings), ('ucls_オルヘル', d_divinium_plating),
           ('ucls_ウーシュラ', d_quartermaster), ('ucls_シロッコ', d_whirlwind), ('献潮', d_devoted_tide), ('傀儡糸', d_puppet_strings)]
