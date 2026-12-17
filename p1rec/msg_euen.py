"""UK English text (owner 2026-12-04: "The new added stuff don't have description in UK English, only US English").
The game reads Msg/EUen when set to UK English; the mod ships Msg/USen and Msg/CNzh only, so a UK game showed the base
game's EUen files: no names or help text for anything the mod adds.
Checked 2026-12-04: for each of the 43 Msg files the mod ships in USen, the base game's (update 131072) USen and EUen
files are byte-identical (compressed .msbt.zst). So EUen = a copy of the mod's USen file gives UK players the same text
the base game would (US spelling, as the base game's EUen already uses for these files).
Usage: msg_euen.py <tree .../04007EF01F8AE000>   (package.sh runs it on the single pack; out143 is not changed).
With the game dump present every file is checked again. Cloud builds allow the 48 verified tables
(43 on 2026-12-04, Audience / Ending / System_Hub / System_Bmap on 2026-12-10, Ride on 2026-12-16)."""
import sys, os, shutil, filecmp
T = sys.argv[1] + '/Mods/romfs/Msg/'; VAN = '/mnt/user-data/uploads/131072/romfs/Msg/'
CHECKED = {
    'Achievement', 'Arena_Train', 'Bird', 'Classchange', 'Die', 'GiftReaction', 'Gmap_CaptureAnimal', 'Gmap_Explore',
    'Gmap_Wait', 'Item', 'LG_1_M02', 'LG_1_M03', 'LG_1_M04', 'LG_1_M05', 'LG_1_M06', 'LG_1_M07',
    'LG_1_M08', 'LG_1_M09', 'LG_1_M10', 'LG_1_M11', 'LG_1_M12', 'LG_2_M01', 'LG_2_M02', 'LG_2_M03',
    'LG_2_M04', 'LG_3_M02', 'LG_3_M03', 'LG_3_M04', 'LG_3_M05', 'LG_3_M06', 'LG_Common', 'Levelup',
    'LikesDislikes', 'Meal', 'Roster', 'Scout', 'ScoutInfo', 'Serve', 'Skill', 'Stage_Act',
    'Stage_Watch', 'System_Facility', 'Thermae',
    # checked 2026-12-10 (update 131072 files staged from the owner's PC): USen == EUen byte-identical
    'Audience', 'Ending', 'System_Hub', 'System_Bmap', 'Ride',
}
src = sorted(os.listdir(T + 'USen'))
have_dump = os.path.isdir(VAN + 'EUen')
os.makedirs(T + 'EUen', exist_ok=True)
for f in src:
    if have_dump:
        assert os.path.exists(VAN + 'EUen/' + f), ('no base EUen file', f)
        assert filecmp.cmp(VAN + 'USen/' + f, VAN + 'EUen/' + f, shallow=False), ('base USen != EUen', f)
    else:
        assert f.split('.')[0] in CHECKED, ('not checked against the base EUen file', f)
    shutil.copyfile(T + 'USen/' + f, T + 'EUen/' + f)
assert sorted(os.listdir(T + 'EUen')) == src
print('EUen: copied', len(src), 'files from USen', '(checked against the base game)' if have_dump else '(checked list)')
