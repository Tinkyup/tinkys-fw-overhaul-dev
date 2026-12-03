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
 'Shi': ('シンラ', {
  'MID_SV_ClassChange_%s0_00': ("A new form. I will master it.", "新的姿态。我会将它练至纯熟。"),
  'MID_SV_ClassChange_%s0_01': ("The body changes. The vow does not.", "身体会变。誓言不变。"),
  'MID_SV_ClassChange_%s0_02': ("I acknowledge this path.", "我认可这条道路。"),
  'MID_LevelUp_%s0_00': ("I acknowledge your ability.", "我承认你的实力。"),
  'MID_LevelUp_%s0_01': ("Discipline bears fruit.", "修行有了成果。"),
  'MID_LevelUp_%s0_02': ("One step nearer the brightest star.", "离最辉煌的星又近了一步。"),
  'MID_LevelUp_Max_%s0_00': ("You cannot stop our advance.", "你们无法阻挡我们前进。"),
  'MID_LevelUp_Min_%s0_00': ("How can this be?", "为什么……"),
  'MID_Skill_LevelUp_%s0_00': ("A new verse for the litany.", "祷文又添一节。"),
  'MID_Skill_LevelUp_%s0_01': ("I will put this to use.", "我会用上它。"),
  'MID_Skill_LevelUp_%s0_02': ("It is learned.", "学会了。"),
  'MID_Skill_LevelUp_Max_%s0_00': ("There is nothing further to learn here.", "这里已没有可学的了。"),
  'MID_Roster_Career_%s_001': ("Created as a Mediator and raised within the Order of Mithras.", "作为调停者被制造出来，在米特拉斯修道会中长大。"),
  'MID_Roster_Career_%s_002': ("Becomes a disciple of Magistra Raksha in Dagsion.", "在鞑古席翁成为拉苦裟导师的弟子。"),
  'MID_Roster_Career_%s_003': ("Scatters the Order's bait at the Heroic Games on his master's orders.", "奉导师之命，在大剑斗祭上撒下修道会的诱饵。"),
  'MID_Roster_Career_%s_004': ("Tracks the army across the continent to judge its worth.", "为判断其价值，横跨大陆追踪这支军队。"),
  'MID_Roster_Career_%s_005': ("Sets his mission aside and lends the army his fists.", "放下使命，将双拳借给这支军队。"),
  'MID_Roster_Dislike_%s_001': ("Sweets, idleness,\nwasted effort.", "甜食、懒散、白费力气。"),
  'MID_Roster_Hobby_%s_001': ("Reciting the litany.", "诵念祷文。"),
  'MID_Roster_Like_%s_001': ("Training, old texts,\nplain food.", "修行、古籍、朴素的饭菜。"),
  'MID_Roster_Position_%s_001': ("Mediator of the Order", "修道会的调停者")}),
 'Cir': ('チルネシュ', {
  'MID_SV_ClassChange_%s0_00': ("New kit! Feels like a lucky one.", "新装备！感觉会带来好运。"),
  'MID_SV_ClassChange_%s0_01': ("How do I look? Worth a raise?", "怎么样？值得涨工钱吧？"),
  'MID_SV_ClassChange_%s0_02': ("Let's see what this hand plays like.", "看看这手牌打起来如何。"),
  'MID_LevelUp_%s0_00': ("Hah! The dice are hot.", "哈！手气正旺。"),
  'MID_LevelUp_%s0_01': ("That's a winning roll.", "这一掷赢了。"),
  'MID_LevelUp_%s0_02': ("Chiara, did you see that?", "齐厄伊妍，看到了吗？"),
  'MID_LevelUp_Max_%s0_00': ("Jackpot! Every die a six!", "头奖！颗颗都是六点！"),
  'MID_LevelUp_Min_%s0_00': ("I rolled the dice...and got snake eyes.", "运气……很差啊……"),
  'MID_Skill_LevelUp_%s0_00': ("A new trick up my sleeve.", "袖子里又多了一招。"),
  'MID_Skill_LevelUp_%s0_01': ("That'll pay for itself.", "这招很快就能回本。"),
  'MID_Skill_LevelUp_%s0_02': ("Got it. Easy money.", "学会了。轻松钱。"),
  'MID_Skill_LevelUp_Max_%s0_00': ("House is out of chips. I've won it all.", "庄家没筹码了。我全赢了。"),
  'MID_Roster_Dislike_%s_001': ("Marked cards, unpaid\nwages, bad odds.", "做了记号的牌、拖欠的工钱、\n糟糕的赔率。"),
  'MID_Roster_Hobby_%s_001': ("Dice.", "掷骰子。"),
  'MID_Roster_Like_%s_001': ("His sister, a good\nwager, a full cup.", "妹妹、一场好赌、满杯的酒。"),
  'MID_Roster_Position_%s_001': ("Mercenary of Arago", "亚拉格的佣兵")}),
 'Che': ('チェイエン', {
  'MID_SV_ClassChange_%s0_00': ("A fresh start. I like our odds.", "新的开始。我看好这胜算。"),
  'MID_SV_ClassChange_%s0_01': ("Does it suit me? Be honest.", "适合我吗？说实话。"),
  'MID_SV_ClassChange_%s0_02': ("Let's see how far I can shoot now.", "看看现在我能射多远。"),
  'MID_LevelUp_%s0_00': ("My luck's turning.", "我转运了。"),
  'MID_LevelUp_%s0_01': ("Sharper than yesterday.", "比昨天更准了。"),
  'MID_LevelUp_%s0_02': ("Churness owes me a drink for that.", "就凭这个，齐尔涅修欠我一杯。"),
  'MID_LevelUp_Max_%s0_00': ("Oh! Lucky me!", "哦！我真走运！"),
  'MID_LevelUp_Min_%s0_00': ("It seems it was I who had the rotten luck.", "运气不好的……好像是我自己……"),
  'MID_Skill_LevelUp_%s0_00': ("One more arrow in the quiver.", "箭筒里又多了一支箭。"),
  'MID_Skill_LevelUp_%s0_01': ("I can work with this.", "这个我用得上。"),
  'MID_Skill_LevelUp_%s0_02': ("Noted. I won't forget it.", "记下了。不会忘的。"),
  'MID_Skill_LevelUp_Max_%s0_00': ("That's everything. I've done the sums.", "全学完了。账我算过了。"),
  'MID_Roster_Dislike_%s_001': ("Rigged games, damp\nbowstrings, debts.", "做了手脚的赌局、受潮的弓弦、\n债务。"),
  'MID_Roster_Hobby_%s_001': ("Keeping accounts.", "记账。"),
  'MID_Roster_Like_%s_001': ("Her brother, sweets,\na fair wager.", "哥哥、甜食、公平的赌局。"),
  'MID_Roster_Position_%s_001': ("Mercenary of Arago", "亚拉格的佣兵")})}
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
for k, idn in (('PRF_シンラ', 'Shi'),):
    Pr.sptr(k, ix('肩書'), f'MID_Roster_Position_{idn}_001'); Pr.strs(k, ix('経歴'), [f'MID_Roster_Career_{idn}_00{q}' for q in range(1, 6)])
    Pr.sptr(k, ix('趣味'), f'MID_Roster_Hobby_{idn}_001'); Pr.sptr(k, ix('好きなもの'), f'MID_Roster_Like_{idn}_001'); Pr.sptr(k, ix('嫌いなもの'), f'MID_Roster_Dislike_{idn}_001')
Pr.save(G + 'GameData/Profile.bin')
Pr = SK(G + 'GameData/Profile.bin')
for k in ('PRF_シンラ', 'PRF_チルネシュ', 'PRF_チェイエン'): print(k, [(PF[j], Pr.get(k, j)) for j in range(len(PF)) if Pr.get(k, j) not in (0, None, [], '', 1) and PF[j] not in ('観劇',)])
