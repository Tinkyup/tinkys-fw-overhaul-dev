"""Father's Blessing, the link of Nomved and his daughter Ninae, and his own ability icons.
Owner 2026-12-28: "he needs a link personal with ninae", then "Different bonus for each" on the decision card; "do his personal abilities and learned
unique and class abilities have new icons?", "the new icons should be in the exact same style as base and added icons".
usage: nomved_ninae.py [romfs folder] [--backup folder]. Default: the out143 tree, backup p1rec/bak_nomved_ninae. Safe to run again.
- Within 2 spaces of each other: Nomved gets Avo+15 and his healing magic restores +10 HP; Ninae gets Atk+4 and Prt/Rsl+5.
- Built like the link of Aurora and Ultand: each one hands the other a marker (reach 1-2, SID_[e]FW_mk_*), the bonus rows ask for the partner's
  marker. Skill.bin: 9 rows at the end, the pad row keeps the highest number. Person.bin: 強制スキル of the two; display rows come last.
- Icons: iconjob/rd/nomved.py (textures in Icon_System.arc.zst, field 表示アイコン)."""
import sys, struct, shutil
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / p) for p in ('', 'gd', 'work72', 'work33', 'iconjob/rd', 'iconjob')]
from sk import SK
import msbtx, zstandard, nomved as art
NOM, NIN, PAD = 'PID_ノムヴェデ', 'PID_ニネ', 'SID_[e]FW_zz_exclpad'
E = 'SID_[e]FW_'
ROWS = [(E + 'mk_Nomved[e]', E + 'mk_Aurora[e]'), (E + 'mk_Nomved', E + 'mk_Aurora'), (E + 'mk_Ninae[e]', E + 'mk_Aurora[e]'), (E + 'mk_Ninae', E + 'mk_Aurora'),
        (E + 'Nomved_with_Ninae', E + 'Dadao'), (E + 'Nomved_with_Ninae_heal', E + 'Ultand_heal'), (E + 'Ninae_with_Nomved', E + 'Dadao'),
        (E + 'disp_Nomved_bond', E + 'disp_Ultand'), (E + 'disp_Ninae_bond', E + 'disp_Ultand')]
BONUS = {E + 'Nomved_with_Ninae': {57: 0, 58: 0, 59: 0, 60: 0, 62: 15}, E + 'Ninae_with_Nomved': {57: 4, 58: 4, 59: 5, 60: 5, 62: 0}}
FORCED = {NOM: [E + 'mk_Nomved', E + 'Nomved_with_Ninae', E + 'Nomved_with_Ninae_heal', E + 'disp_Nomved_bond'],
          NIN: [E + 'mk_Ninae', E + 'Ninae_with_Nomved', E + 'disp_Ninae_bond']}
TEXT = {'MSID_FW_Disp_Nomved_bond': ("Father's Blessing", '父亲的祝福'), 'MSID_FW_Disp_Ninae_bond': ("Father's Blessing", '父亲的祝福'),
        'MSID_H_FW_Disp_Nomved_bond': ('When Nomved and Ninae are within 2 spaces of each\nother, grants Avo+15, and his healing magic restores\n+10 HP.',
                                       '诺姆维迪与妮涅相距2格以内时，\n回避+15，使用魔法回复时\n额外回复10HP。'),
        'MSID_H_FW_Disp_Ninae_bond': ('When Ninae and Nomved are within 2 spaces of each\nother, grants Atk+4, Prt/Rsl+5.', '妮涅与诺姆维迪相距2格以内时，\n攻击力+4，耐物·耐魔+5。')}
number = lambda s, k: struct.unpack_from('<H', s.K.data, s.o(k) + 22)[0]
def dump(s): return {k: [s.get(k, j) for j in range(len(s.F))] for k in s.rows if k}
def skills(path):
    s = SK(str(path)); old = dump(s); ids = {k: number(s, k) for k in old}
    assert s.F[57][0] == '物攻' and s.F[60][0] == '魔防' and s.F[62][0] == '回避' and s.F[120][0] == '付与効果スキル' and s.F[154][0] == '表示アイコン'
    fresh = ROWS[0][0] not in s.rows
    if fresh:
        for new, src in ROWS: s.clone(src, new)
        struct.pack_into('<H', s.K.data, s.o(PAD) + 22, max(number(s, k) for k in s.rows if k) + 1)
        for who in ('Nomved', 'Ninae'):
            s.strs(E + 'mk_' + who, 120, [E + 'mk_' + who + '[e]'])
            s.sptr(E + 'disp_%s_bond' % who, 0, 'MSID_FW_Disp_%s_bond' % who); s.sptr(E + 'disp_%s_bond' % who, 2, 'MSID_H_FW_Disp_%s_bond' % who)
        for k, v in BONUS.items():
            for j, n in v.items(): s.num(k, j, n)
        s.nested(E + 'Nomved_with_Ninae', 30, [[E + 'mk_Ninae[e]']]); s.nested(E + 'Ninae_with_Nomved', 30, [[E + 'mk_Nomved[e]']])
        s.nested(E + 'Nomved_with_Ninae_heal', 30, [['SID_回復魔法', E + 'mk_Ninae[e]']])
    for k, icon in art.LINKS.items(): s.sptr(k, 154, icon)
    s.save(str(path)); t = SK(str(path)); now = dump(t)
    # only the new rows, the pad's number and the icons differ
    assert set(now) == set(old) | {n for n, _ in ROWS} and number(t, PAD) == max(number(t, k) for k in now) and len({number(t, k) for k in now}) == len(now)
    for k, v in now.items():
        src = old[k] if k in old else old[dict(ROWS)[k]]; d = {j for j in range(len(v)) if v[j] != src[j]}
        if k in old: assert d <= ({154} if k in art.LINKS else set()) and (k == PAD or number(t, k) == ids[k]), (k, d)
        else: assert d <= {0, 2, 30, 57, 58, 59, 60, 62, 120, 154}, (k, d)
    for who, other in (('Nomved', 'Ninae'), ('Ninae', 'Nomved')):
        aura, bonus = now[E + 'mk_' + who], now['%s%s_with_%s' % (E, who, other)]
        assert aura[120] == [E + 'mk_%s[e]' % who] and (aura[46], aura[47]) == (1, 2) and bonus[30] == [[E + 'mk_%s[e]' % other]]
    return fresh
def person(path):
    p = SK(str(path)); old = dump(p); assert p.F[13][0] == '強制スキル'
    for pid, add in FORCED.items():
        have = [k for k in p.get(pid, 13) if k not in add]; at = next((i for i, k in enumerate(have) if k.startswith(E + 'disp_')), len(have))
        new = have[:at] + [k for k in add if '_disp_' not in k and 'disp_' not in k] + have[at:] + [k for k in add if 'disp_' in k]
        if new != p.get(pid, 13): p.strs(pid, 13, new)
    p.save(str(path)); now = dump(SK(str(path)))
    assert all(now[k] == old[k] for k in old if k not in FORCED) and all(now[k][:13] + now[k][14:] == old[k][:13] + old[k][14:] for k in FORCED)
    return {k: now[k][13] for k in FORCED}
def text(path, li):
    m, _ = msbtx.load(str(path)); old = {k: m.texts[i] for k, i in m.labels.items()}
    for k, v in TEXT.items():
        lines = v[li].split('\n'); assert len(lines) <= 3 and max(map(len, lines)) <= (55, 24)[li], k
        b = v[li].encode() + b'\0'
        if k in m.labels: m.texts[m.labels[k]] = b
        else: m.add(k, b, 'MSID_H_FW_Disp_Ultand' if '_H_' in k else 'MSID_FW_Disp_Ultand')
    path.write_bytes(zstandard.ZstdCompressor(level=19).compress(m.encode()))
    n, _ = msbtx.load(str(path)); assert {k: n.texts[i] for k, i in n.labels.items()} == {**old, **{k: v[li].encode() + b'\0' for k, v in TEXT.items()}}
FILES = ('GameData/Skill.bin', 'GameData/Person.bin', 'Msg/USen/Skill.msbt.zst', 'Msg/CNzh/Skill.msbt.zst', 'Layout/Textures/Icon_System.arc.zst')
def run(romfs, backup):
    for f in FILES:
        if not (backup / f).exists(): (backup / f).parent.mkdir(parents=True, exist_ok=True); shutil.copy2(romfs / f, backup / f)
    print('skill rows', 'added' if skills(romfs / FILES[0]) else 'already there'); print(person(romfs / FILES[1]))
    text(romfs / FILES[2], 0); text(romfs / FILES[3], 1); print('icons', 'added' if art.textures(romfs / FILES[4]) else 'already there')
if __name__ == '__main__':
    a = sys.argv[1:]; bk = ROOT / 'p1rec/bak_nomved_ninae'
    if '--backup' in a: i = a.index('--backup'); bk = Path(a[i + 1]); del a[i:i + 2]
    run(Path(a[0]) if a else ROOT / 'out143/04007EF01F8AE000/Mods/romfs', bk)
