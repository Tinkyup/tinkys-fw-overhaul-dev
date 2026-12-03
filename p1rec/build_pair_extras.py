"""Eishet / Yanjin: level-up, class-change and roster text (cloned from Long's entries, speaker swapped, no voice),
Profile roster fields, plus their bath and theatre lines (added to build_thermae.py / build_stage.py tables)."""
import sys, struct, re, zstandard
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/work72')
import msbtx
from sk import SK
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/'
C = zstandard.ZstdCompressor(level=19)
def fget(M, i, n):
    o = struct.unpack_from('<I', M.atr_recs[i], M.atr_pos[n])[0] - M._ob; t = bytes(M.atr_tail); return t[o:t.find(b'\0', o)].decode('utf8', 'replace')
def fset(M, i, n, val):
    off = M._ob + len(M.atr_tail); M.atr_tail = bytes(M.atr_tail) + val.encode() + b'\x00'; struct.pack_into('<I', M.atr_recs[i], M.atr_pos[n], off)
T = {
 'Ish': ('イシエト', {
  'MID_SV_ClassChange_%s0_00': ("Ooh, a new dress to play in.", "哇，可以穿着玩的新衣服。"),
  'MID_SV_ClassChange_%s0_01': ("Does it suit me, Babbu?", "适合我吗，小奥托？"),
  'MID_SV_ClassChange_%s0_02': ("Let's go break something.", "去弄坏点什么吧。"),
  'MID_LevelUp_%s0_00': ("Heehee. Stronger again.", "嘻嘻。又变强了。"),
  'MID_LevelUp_%s0_01': ("Did you see that, Babbu?", "看到了吗，小奥托？"),
  'MID_LevelUp_%s0_02': ("Father would be so proud.", "父亲一定会很骄傲。"),
  'MID_LevelUp_Max_%s0_00': ("One good thing, at last!", "终于有一件好事了！"),
  'MID_LevelUp_Min_%s0_00': ("That's all? How boring.", "就这样？真无聊。"),
  'MID_Skill_LevelUp_%s0_00': ("A new trick to play with.", "又多了个可以玩的把戏。"),
  'MID_Skill_LevelUp_%s0_01': ("This could be fun.", "这个可能会很有趣。"),
  'MID_Skill_LevelUp_%s0_02': ("I learn quickly, you know.", "我学得很快的。"),
  'MID_Skill_LevelUp_Max_%s0_00': ("Nothing left to learn here.", "这里没什么可学的了。"),
  'MID_Roster_Career_%s_001': ("Born in the underworld, a daughter of its lord.", "生于冥界，冥界之主的女儿。"),
  'MID_Roster_Career_%s_002': ("Comes to Dagsion and is revered as the goddess Iliana.", "来到达格西昂，被奉为女神伊莉亚娜。"),
  'MID_Roster_Career_%s_003': ("Stays close to Solel to keep his eyes from her sisters' plans.", "接近索莱尔，使其无暇察觉姐妹们的计划。"),
  'MID_Roster_Career_%s_004': ("Takes Yanjin into her service and tends his Heart Core.", "收岩进为侍从，并照看他的心核。"),
  'MID_Roster_Career_%s_005': ("Leaves her seat among the gods to travel with the army.", "离开神位，随军同行。"),
  'MID_Roster_Dislike_%s_001': ("Boredom, vegetables,\nbeing ignored.", "无聊、蔬菜、被人无视。"),
  'MID_Roster_Hobby_%s_001': ("Tea parties with Babbu.", "和小奥托开茶会。"),
  'MID_Roster_Like_%s_001': ("Father, Babbu, sweets,\na good fight to watch.", "父亲、小奥托、甜食、\n值得一看的战斗。"),
  'MID_Roster_Position_%s_001': ("Daughter of the Underworld", "冥界之女")}),
 'Gan': ('ガンシン', {
  'MID_SV_ClassChange_%s0_00': ("A new configuration. Understood.", "新的配置。明白了。"),
  'MID_SV_ClassChange_%s0_01': ("I will adapt at once.", "我会立刻适应。"),
  'MID_SV_ClassChange_%s0_02': ("May it serve my lady well.", "愿它能为大人效力。"),
  'MID_LevelUp_%s0_00': ("My fire burns steadier.", "我的火焰更稳定了。"),
  'MID_LevelUp_%s0_01': ("For Lady Iliana.", "为了伊莉亚娜大人。"),
  'MID_LevelUp_%s0_02': ("Output has improved.", "输出提升了。"),
  'MID_LevelUp_Max_%s0_00': ("I did not know I could do this.", "我不知道自己能做到这种地步。"),
  'MID_LevelUp_Min_%s0_00': ("Apologies. I will do better.", "抱歉。我会做得更好。"),
  'MID_Skill_LevelUp_%s0_00': ("Recorded and understood.", "已记录，已理解。"),
  'MID_Skill_LevelUp_%s0_01': ("A useful refinement.", "有用的改良。"),
  'MID_Skill_LevelUp_%s0_02': ("I will apply it precisely.", "我会精确地运用它。"),
  'MID_Skill_LevelUp_Max_%s0_00': ("There is nothing further to refine.", "已无可再改良之处。"),
  'MID_Roster_Career_%s_001': ("Built far from Dagda, with a furnace known as a Heart Core.", "在远离达格达之地被制造，体内有名为心核的熔炉。"),
  'MID_Roster_Career_%s_002': ("Leaves his makers and comes to Dagsion.", "离开制造者，来到达格西昂。"),
  'MID_Roster_Career_%s_003': ("Meets Lady Iliana and swears himself to her, body and soul.", "遇见伊莉亚娜大人，立誓将身心奉献于她。"),
  'MID_Roster_Career_%s_004': ("Fights the White-Maned Demon in a private match at the Crystal Palace.", "在水晶宫的私人比试中与白发鬼交手。"),
  'MID_Roster_Career_%s_005': ("Follows his lady when she joins the army.", "追随大人一同加入军队。"),
  'MID_Roster_Dislike_%s_001': ("Sweet foods, failing\nhis lady.", "甜食、辜负大人的期待。"),
  'MID_Roster_Hobby_%s_001': ("Keeping exact records.", "做精确的记录。"),
  'MID_Roster_Like_%s_001': ("Lady Iliana, quiet nights,\nwell-kept tools.", "伊莉亚娜大人、安静的夜晚、\n保养得当的工具。"),
  'MID_Roster_Position_%s_001': ("Devotee of Lady Iliana", "伊莉亚娜的信徒")})}
FILES = {'Classchange': 'MID_SV_ClassChange', 'Levelup': ('MID_LevelUp', 'MID_Skill_LevelUp'), 'Roster': 'MID_Roster'}
n = 0
for lang, li in (('USen', 0), ('CNzh', 1)):
    for fn, pre in FILES.items():
        p = G + f'Msg/{lang}/{fn}.msbt.zst'; M, _ = msbtx.load(p)
        for idn, (spk, d) in T.items():
            for pat, t in d.items():
                if not pat.startswith(pre): continue
                lab = pat % idn; like = pat % 'Lon'; assert like in M.labels, like
                b = (t[li] + '\x00').encode()
                if lab in M.labels: M.texts[M.labels[lab]] = b
                else: M.add(lab, b, like); n += 1
                i = M.labels[lab]
                if M.atr:
                    for q in range(len(M.atr_pos)):
                        v = fget(M, i, q)
                        if v == 'ロン': fset(M, i, q, spk)
                        elif v.startswith('MID_'): fset(M, i, q, '')
        open(p, 'wb').write(C.compress(M.encode()))
print('entries added', n)
Pr = SK(G + 'GameData/Profile.bin'); PF = [f[0] for f in Pr.F]; ix = PF.index
for k, idn in (('PRF_イシエト', 'Ish'), ('PRF_ガンシン', 'Gan')):
    Pr.sptr(k, ix('肩書'), f'MID_Roster_Position_{idn}_001'); Pr.strs(k, ix('経歴'), [f'MID_Roster_Career_{idn}_00{q}' for q in range(1, 6)])
    Pr.sptr(k, ix('趣味'), f'MID_Roster_Hobby_{idn}_001'); Pr.sptr(k, ix('好きなもの'), f'MID_Roster_Like_{idn}_001'); Pr.sptr(k, ix('嫌いなもの'), f'MID_Roster_Dislike_{idn}_001')
Pr.save(G + 'GameData/Profile.bin')
Pr = SK(G + 'GameData/Profile.bin')
for k in ('PRF_イシエト', 'PRF_ガンシン'): print(k, [(PF[j], Pr.get(k, j)) for j in range(len(PF)) if Pr.get(k, j) not in (0, None, [], '', 1) and PF[j] not in ('観劇',)])
