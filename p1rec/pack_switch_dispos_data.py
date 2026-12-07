"""One pack, step 2 data (owner 2026-12-03): romfs GameData/DispoN/ = the map files the Original Difficulty switch loads
(pack_switch_dispos_code.py redirects GameData/Dispos/ -> GameData/DispoN/ and falls back to Dispos/ when a file is not here).
Usage: pack_switch_dispos_data.py <with-difficulty tree> <no-difficulty tree>   (both .../04007EF01F8AE000; package.sh builds
the no-difficulty tree with make_nodiff.py first).
For every Dispos file of the with-difficulty tree:
- in the no-difficulty tree and different -> that version;
- not in the no-difficulty tree (make_nodiff.py dropped it because it became the base game's file) -> the base game's copy
  (gd/x/GameData/Dispos; asserted to exist);
- identical -> copied too; base-game map files the mod doesn't ship -> the base game's copy.
Fix 2026-12-07 (owner: Talimun's paralogue, nothing spawns, instant game over): the code fallback never runs (0x66CC80 always puts the
requested path in its list, whether the file exists or not, so the list is never empty), so DispoN must hold EVERY map file.
Previous version: pack_switch_dispos_data.before_full.py.
Files only in the no-difficulty tree: asserted none. Writes into the with-difficulty tree (replaces DispoN/ there)."""
import sys, os, shutil, hashlib
W, N = sys.argv[1], sys.argv[2]
DW = W + '/Mods/romfs/GameData/Dispos/'; DN = N + '/Mods/romfs/GameData/Dispos/'; VAN = '/home/claude/gd/x/GameData/Dispos/'
OUT = W + '/Mods/romfs/GameData/DispoN/'
h = lambda p: hashlib.md5(open(p, 'rb').read()).hexdigest()
fw, fn = set(os.listdir(DW)), set(os.listdir(DN))
assert not (fn - fw), sorted(fn - fw)
if os.path.exists(OUT): shutil.rmtree(OUT)
os.makedirs(OUT)
diff = drop = same = 0
for f in sorted(fw):
    if f in fn:
        if h(DW + f) != h(DN + f): shutil.copy(DN + f, OUT + f); diff += 1
        else: shutil.copy(DW + f, OUT + f); same += 1
    else:
        assert os.path.exists(VAN + f), ('no base copy', f)
        shutil.copy(VAN + f, OUT + f); drop += 1
base = sorted(set(os.listdir(VAN)) - fw)
for f in base: shutil.copy(VAN + f, OUT + f)
assert set(os.listdir(OUT)) == fw | set(os.listdir(VAN)) and all(os.path.getsize(OUT + f) for f in os.listdir(OUT))
print('DispoN: changed', diff, 'dropped->base', drop, 'identical', same, 'base game only', len(base), 'files', len(os.listdir(OUT)))
