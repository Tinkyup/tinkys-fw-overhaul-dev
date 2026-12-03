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
 'Hyo': ('ヒョウシ', {
  'MID_SV_ClassChange_%s0_00': ("New gear, same me. Heheheh.", "新行头，老样子。嘿嘿嘿。"),
  'MID_SV_ClassChange_%s0_01': ("Ooh. I could get used to this.", "哦。这个我用得惯。"),
  'MID_SV_ClassChange_%s0_02': ("Right, right. Let's see what it can do.", "对，对。看看它有多大能耐。"),
  'MID_LevelUp_%s0_00': ("Heheheh. Getting good at this.", "嘿嘿嘿。越来越顺手了。"),
  'MID_LevelUp_%s0_01': ("Not bad, if I say so myself.", "不赖嘛，我自己都这么觉得。"),
  'MID_LevelUp_%s0_02': ("See? I told you I'd still win.", "瞧见没？我说过我照样会赢。"),
  'MID_LevelUp_Max_%s0_00': ("Well, isn't this all going just great?", "哎呀，这不是一切顺利吗？"),
  'MID_LevelUp_Min_%s0_00': ("Why, why, why... Why is it always like this?", "为什么，为什么……为什么老是这样？"),
  'MID_Skill_LevelUp_%s0_00': ("A new trick. I like tricks.", "新花招。我喜欢花招。"),
  'MID_Skill_LevelUp_%s0_01': ("Ooh, somebody's going to hate this.", "哦，有人要恨死这招了。"),
  'MID_Skill_LevelUp_%s0_02': ("Got it. Easy.", "学会了。简单。"),
  'MID_Skill_LevelUp_Max_%s0_00': ("Nothing left to steal here.", "这里没东西可偷学了。"),
  'MID_Roster_Career_%s_001': ("Created as a Mediator and raised within the Order of Mithras.", "作为调停者被制造出来，在米特拉斯修道会中长大。"),
  'MID_Roster_Career_%s_002': ("Masters the phantom thread and serves as the Order's agent in Dagsion.", "精通妖线，作为修道会的密探在鞑古席翁活动。"),
  'MID_Roster_Career_%s_003': ("Loses a sacred relic and falls under his master's suspicion.", "弄丢了圣物，受到导师的猜疑。"),
  'MID_Roster_Career_%s_004': ("Turns on the Order and flees with what he can carry.", "背叛修道会，带着拿得动的东西逃走。"),
  'MID_Roster_Career_%s_005': ("Joins the army after deciding it is the winning side.", "认定这支军队是赢家后加入。"),
  'MID_Roster_Dislike_%s_001': ("Giving things back", "把东西还回去"),
  'MID_Roster_Hobby_%s_001': ("Eavesdropping", "偷听"),
  'MID_Roster_Like_%s_001': ("Winning, by any means", "不择手段地赢"),
  'MID_Roster_Position_%s_001': ("Former Mediator", "前调停者"),
 }),
 'Day': ('ダヤン', {
  'MID_SV_ClassChange_%s0_00': ("Attire befitting my station.", "与我身份相称的装束。"),
  'MID_SV_ClassChange_%s0_01': ("I will show you my fitness to rule!", "我会让你看看我为王的器量！"),
  'MID_SV_ClassChange_%s0_02': ("Naturally. I was born for this.", "理所当然。我生来如此。"),
  'MID_LevelUp_%s0_00': ("As planned.", "一切按计划进行。"),
  'MID_LevelUp_%s0_01': ("It is not merely guile, you see.", "看到了吧，我可不是只有智谋。"),
  'MID_LevelUp_%s0_02': ("A prince improves by the day.", "王子每天都在进步。"),
  'MID_LevelUp_Max_%s0_00': ("I alone deserve the throne!", "只有我才配得上王位！"),
  'MID_LevelUp_Min_%s0_00': ("It...it can't be... My plan was flawless!", "不……不可能……我的计划明明万无一失！"),
  'MID_Skill_LevelUp_%s0_00': ("Another piece on my board.", "我的棋盘上又多了一枚棋子。"),
  'MID_Skill_LevelUp_%s0_01': ("I shall put this to use.", "这个我会善加利用。"),
  'MID_Skill_LevelUp_%s0_02': ("Learned. Naturally.", "学会了。理所当然。"),
  'MID_Skill_LevelUp_Max_%s0_00': ("I have nothing left to learn here.", "这里已经没有我可学的了。"),
  'MID_Roster_Career_%s_001': ("Born the younger prince of Saramis, brother to Theodora.", "生为萨拉弥斯的次子，赛奥朵拉的弟弟。"),
  'MID_Roster_Career_%s_002': ("Schemes for the throne and declares himself the next king.", "为夺取王位而策划阴谋，自称下一任国王。"),
  'MID_Roster_Career_%s_003': ("Raises an army against his sister and is defeated.", "举兵反抗姐姐，战败。"),
  'MID_Roster_Career_%s_004': ("Is captured a second time and stripped of his claim.", "第二次被俘，被剥夺了继承权。"),
  'MID_Roster_Career_%s_005': ("Joins the army to prove his sister spared the right man.", "为证明姐姐没有饶错人而加入军队。"),
  'MID_Roster_Dislike_%s_001': ("Being lectured", "被人说教"),
  'MID_Roster_Hobby_%s_001': ("Board games", "下棋"),
  'MID_Roster_Like_%s_001': ("Flawless plans", "万无一失的计划"),
  'MID_Roster_Position_%s_001': ("Prince of Saramis", "萨拉弥斯王子"),
 }),
 'Orp': ('オルフェウス', {
  'MID_SV_ClassChange_%s0_00': ("A new shape. How strange, and how good.", "新的姿态。多么奇妙，多么好。"),
  'MID_SV_ClassChange_%s0_01': ("I had forgotten one could change.", "我都忘了人是可以改变的。"),
  'MID_SV_ClassChange_%s0_02': ("Thank you. I will remember this.", "谢谢。我会记住的。"),
  'MID_LevelUp_%s0_00': ("Something has changed. How welcome.", "有什么改变了。真令人高兴。"),
  'MID_LevelUp_%s0_01': ("Even now, I can still grow.", "即使到了现在，我仍能成长。"),
  'MID_LevelUp_%s0_02': ("A little further along.", "又往前走了一点。"),
  'MID_LevelUp_Max_%s0_00': ("I waited a long time to feel this.", "为了这种感觉，我等了很久。"),
  'MID_LevelUp_Min_%s0_00': ("That is all right. I can wait.", "没关系。我可以等。"),
  'MID_Skill_LevelUp_%s0_00': ("Something new to remember.", "又有新的东西可以记住了。"),
  'MID_Skill_LevelUp_%s0_01': ("I will keep this carefully.", "我会好好保存它。"),
  'MID_Skill_LevelUp_%s0_02': ("I understand.", "我明白了。"),
  'MID_Skill_LevelUp_Max_%s0_00': ("I have learned all there is here.", "这里能学的，我都学会了。"),
  'MID_Roster_Career_%s_001': ("Keeps watch over Solomon since before living memory.", "自无人记得的年代起就守望着索罗门。"),
  'MID_Roster_Career_%s_002': ("Leaves a message for Anatolia, daughter of Nuwa.", "给女娲之女爱娜特莉亚留下了一段话。"),
  'MID_Roster_Career_%s_003': ("Waits alone for her to reach Solomon.", "独自等待她抵达索罗门。"),
  'MID_Roster_Career_%s_004': ("Entrusts Anatolia with the stewardship of Solomon.", "将索罗门的管理托付给爱娜特莉亚。"),
  'MID_Roster_Career_%s_005': ("Leaves Solomon for the first time to walk with the army.", "第一次离开索罗门，与军队同行。"),
  'MID_Roster_Dislike_%s_001': ("Closed doors", "紧闭的门"),
  'MID_Roster_Hobby_%s_001': ("Watching the sky", "仰望天空"),
  'MID_Roster_Like_%s_001': ("Mornings", "清晨"),
  'MID_Roster_Position_%s_001': ("Keeper of Solomon", "索罗门的看守者"),
 }),
}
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
for k, idn in (('PRF_ヒョウシ', 'Hyo'), ('PRF_ダヤン', 'Day'), ('PRF_オルフェウス', 'Orp')):
    Pr.sptr(k, ix('肩書'), f'MID_Roster_Position_{idn}_001'); Pr.strs(k, ix('経歴'), [f'MID_Roster_Career_{idn}_00{q}' for q in range(1, 6)])
    Pr.sptr(k, ix('趣味'), f'MID_Roster_Hobby_{idn}_001'); Pr.sptr(k, ix('好きなもの'), f'MID_Roster_Like_{idn}_001'); Pr.sptr(k, ix('嫌いなもの'), f'MID_Roster_Dislike_{idn}_001')
Pr.save(G + 'GameData/Profile.bin')
Pr = SK(G + 'GameData/Profile.bin')
for k in ('PRF_ヒョウシ', 'PRF_ダヤン', 'PRF_オルフェウス'): print(k, [(PF[j], Pr.get(k, j)) for j in range(len(PF)) if Pr.get(k, j) not in (0, None, [], '', 1) and PF[j] not in ('観劇',)])
