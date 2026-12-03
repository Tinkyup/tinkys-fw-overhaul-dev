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
 'Gil': ('ギルキルス', {
  'MID_SV_ClassChange_%s0_00': ("New regalia. Fitting for a king.", "新的礼装。配得上国王。"),
  'MID_SV_ClassChange_%s0_01': ("Well? Do I look the part?", "如何？像样吗？"),
  'MID_SV_ClassChange_%s0_02': ("Let them tremble before Arago.", "让他们在亚拉格面前颤抖吧。"),
  'MID_LevelUp_%s0_00': ("Hah! As expected of a king.", "哈！不愧是国王。"),
  'MID_LevelUp_%s0_01': ("Did you see that? Did you?", "看到了吗？看到了吧？"),
  'MID_LevelUp_%s0_02': ("Stepmother would be proud.", "继母会为我骄傲的。"),
  'MID_LevelUp_Max_%s0_00': ("Oh, I see. This is my test.", "原来如此。这就是我的考验。"),
  'MID_LevelUp_Min_%s0_00': ("Nothing ever goes my way!", "从来没有一件事顺心！"),
  'MID_Skill_LevelUp_%s0_00': ("A king learns quickly.", "国王学得很快。"),
  'MID_Skill_LevelUp_%s0_01': ("I shall make use of this.", "朕会善加利用。"),
  'MID_Skill_LevelUp_%s0_02': ("Hmph. Simple enough.", "哼。小事一桩。"),
  'MID_Skill_LevelUp_Max_%s0_00': ("There is nothing left to teach me.", "已经没什么可以教我的了。"),
  'MID_Roster_Career_%s_001': ("Born heir to the throne of Arago.", "生为亚拉格王位的继承人。"),
  'MID_Roster_Career_%s_002': ("Raised by his stepmother, the chancellor, whom he trusts above all.", "由身为宰相的继母抚养长大，对她最为信任。"),
  'MID_Roster_Career_%s_003': ("Takes the crown as Gilchris I and weds Aswan.", "即位为吉尔奇鲁斯一世，迎娶亚丝望。"),
  'MID_Roster_Career_%s_004': ("Seeks the death of Bertrand, the White-Maned Demon, at the Dagsion games.", "在鞑古席翁的竞技中图谋除掉白发鬼贝特兰。"),
  'MID_Roster_Career_%s_005': ("Leaves his throne behind to ride with the army.", "抛下王座，随军出征。"),
  'MID_Roster_Dislike_%s_001': ("Bertrand, daggers,\nbeing left alone.", "贝特兰、匕首、孤身一人。"),
  'MID_Roster_Hobby_%s_001': ("Holding court.", "临朝听政。"),
  'MID_Roster_Like_%s_001': ("His stepmother, Aswan,\ngold, loyal guards.", "继母、亚丝望、黄金、\n忠诚的卫兵。"),
  'MID_Roster_Position_%s_001': ("King of Arago", "亚拉格之王")}),
 'Lec': ('レヒネル', {
  'MID_SV_ClassChange_%s0_00': ("New collar, same dog.", "换了项圈，还是那条狗。"),
  'MID_SV_ClassChange_%s0_01': ("Hah. This'll do nicely.", "哈。这个不错。"),
  'MID_SV_ClassChange_%s0_02': ("Who do I get to bite first?", "先让我咬谁？"),
  'MID_LevelUp_%s0_00': ("Hehe. Sharper teeth.", "嘿嘿。牙更利了。"),
  'MID_LevelUp_%s0_01': ("I didn't get here through connections.", "我可不是靠关系混到今天的。"),
  'MID_LevelUp_%s0_02': ("Legs feel faster already.", "腿脚已经更快了。"),
  'MID_LevelUp_Max_%s0_00': ("Hah! The Mad Dog's off the leash!", "哈！疯狗脱缰了！"),
  'MID_LevelUp_Min_%s0_00': ("Tch. That all?", "啧。就这点？"),
  'MID_Skill_LevelUp_%s0_00': ("Another dirty trick. Good.", "又一个阴招。很好。"),
  'MID_Skill_LevelUp_%s0_01': ("I can use this.", "这个用得上。"),
  'MID_Skill_LevelUp_%s0_02': ("Old dog, new trick.", "老狗学了新把戏。"),
  'MID_Skill_LevelUp_Max_%s0_00': ("Nothing left to chew on here.", "这儿没什么可啃的了。"),
  'MID_Roster_Career_%s_001': ("Grows up a thief on the streets of Kassite.", "在卡西托的街头以盗窃为生长大。"),
  'MID_Roster_Career_%s_002': ("Spared as a boy by the viceroy's daughter, he repays the town with ruin.", "年少时被总督之女放过，却以毁灭回报了那座城镇。"),
  'MID_Roster_Career_%s_003': ("Earns the name Mad Dog as a raider and smuggler.", "作为劫匪和走私贩，得名“疯狗”。"),
  'MID_Roster_Career_%s_004': ("Is killed guarding a cargo, and is raised again by the underworld.", "在护送货物时被杀，又被冥界复活。"),
  'MID_Roster_Career_%s_005': ("Slips his leash and sells his fangs to the army.", "挣脱锁链，把獠牙卖给了军队。"),
  'MID_Roster_Dislike_%s_001': ("Chains, empty purses,\nbeing betrayed.", "镣铐、空钱袋、被人背叛。"),
  'MID_Roster_Hobby_%s_001': ("Counting coin.", "数钱。"),
  'MID_Roster_Like_%s_001': ("Meat, drink, a fat\ncaravan, open road.", "肉、酒、肥美的商队、\n畅通的路。"),
  'MID_Roster_Position_%s_001': ("The Mad Dog", "疯狗")})}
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
for k, idn in (('PRF_ギルキルス', 'Gil'), ('PRF_レヒネル', 'Lec')):
    Pr.sptr(k, ix('肩書'), f'MID_Roster_Position_{idn}_001'); Pr.strs(k, ix('経歴'), [f'MID_Roster_Career_{idn}_00{q}' for q in range(1, 6)])
    Pr.sptr(k, ix('趣味'), f'MID_Roster_Hobby_{idn}_001'); Pr.sptr(k, ix('好きなもの'), f'MID_Roster_Like_{idn}_001'); Pr.sptr(k, ix('嫌いなもの'), f'MID_Roster_Dislike_{idn}_001')
Pr.save(G + 'GameData/Profile.bin')
Pr = SK(G + 'GameData/Profile.bin')
for k in ('PRF_ギルキルス', 'PRF_レヒネル'): print(k, [(PF[j], Pr.get(k, j)) for j in range(len(PF)) if Pr.get(k, j) not in (0, None, [], '', 1) and PF[j] not in ('観劇',)])
