"""Class-change lines (Classchange.msbt) for added units that had none (or blank ones).
Same method as the level-up lines (work155/build.py): speaker + expression + PartVoice clip that
character already uses. Eshmel: plain Ism0/Ism1 copies of his vanilla gendered lines, reusing their voice."""
import sys, os, struct, json, zstandard
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/work155')
import msbtx
from atr import atr
PV = ['None', 'Greeting1', 'Greeting2', 'AfternoonGreeting1', 'AfternoonGreeting2', 'NightGreeting1', 'NightGreeting2', 'Calling1', 'Calling2', 'Calling3', 'CallingSavior', 'Delight', 'Angry', 'Furious', 'Sorrow', 'Surprise', 'Laughter', 'Thought1', 'Thought2', 'Praise', 'Gratitude', 'GreatGratitude', 'Resolve', 'Despair', 'Shock', 'Amaze', 'Bewilderment', 'Contempt', 'Positive', 'Negative', 'Please', 'BringTopics', 'CompileTopics', 'ChangeTopics', 'StartTopics', 'EndTopics', 'Suggestion', 'Reply', 'Yes', 'No', 'Apathy']
SPEAKER = {'Fot': 'フォトナ', 'Mar': 'マーズ', 'Smi': 'スミルノス', 'Cla': 'クレール', 'Jun': 'ジュラ', 'Car': 'カーラ', 'Mna': 'マーナ', 'Ann': 'アンナ'}
LOOKS = {'Mna': ('Maria', 'マルティラ')}
# code: [(en, cn, expression, partvoice) for _00, _01, _02]
L = {
'Fot': [("A new guise? How amusing.", "新的装束吗？真是有趣。", '期待', 'Laughter'),
        ("Hm. 'Tis not unbecoming, I suppose.", "嗯，倒也不失体面。", 'ニコ', 'Positive'),
        ("And so the threads of fate shift once more.", "命运之线，又一次改变了。", 'キメ', 'Resolve')],
'Mar': [("Hah! A fine new way to wage war!", "哈！新的作战方式，不错！", '喜び同意', 'Laughter'),
        ("This form befits a god of battle.", "这身装束配得上战神。", '期待', 'Praise'),
        ("Let us test it on the battlefield at once.", "立刻到战场上试一试吧。", '真剣', 'Resolve')],
'Smi': [("Fascinating! I'll have to take notes.", "太有意思了！得记下来才行。", '歓喜', 'Delight'),
        ("Oh, this is rather comfortable.", "哦，还挺舒服的嘛。", 'ニコ', 'Laughter'),
        ("New techniques to study. Splendid!", "又有新的技巧可以研究了。太好了！", '期待', 'Praise')],
'Cla': [("Oh! Does this look all right?", "哦！这样……看起来还好吗？", '驚き', 'Delight'),
        ("Hehe... I could get used to this.", "嘿嘿……我好像能习惯呢。", 'ニコ', 'Laughter'),
        ("I'll do my best. Really, I will!", "我会尽力的。真的会！", '期待', 'Yes')],
'Jun': [("A new path. I shall walk it gladly.", "新的道路。我乐意前行。", '安らぎ', 'Delight'),
        ("How wonderful. I feel lighter already.", "真好。我已经感觉轻快了些。", '喜び', 'Gratitude'),
        ("I will put this strength to good use.", "我会善用这份力量。", '同意', 'Resolve')],
'Car': [("Oh, how delightful. A new hunt awaits.", "哦，真令人开心。新的狩猎在等着吾。", '歓喜', 'Delight'),
        ("Does this suit me? I rather like it.", "适合吾吗？吾倒是挺喜欢的。", '期待', 'Laughter'),
        ("My arrows shall fly all the truer for it.", "吾的箭会因此更加精准。", '同意', 'Praise')],
'Mna': [("A new costume for a new stage.", "新的舞台，就该配新的戏服。", '企み', 'Laughter'),
        ("Heh. Not bad. Not bad at all.", "呵，不错，真不错。", 'ニコ', 'Praise'),
        ("Let's see how they dance to this tune.", "看看他们如何随这曲调起舞吧。", '悪意', 'Contempt')],
'Ann': [("Ahem! A new look for a new role!", "咳咳！新的角色，新的造型！", 'ニコ', 'Laughter'),
        ("Ohohoho! Simply splendid, if I do say so!", "哦呵呵呵！容我自夸一句，真是太棒了！", '歓喜', 'Positive'),
        ("Lord Solel would approve. Probably.", "索雷尔大人应该会认可的。大概吧。", '期待', 'Thought1')],
}
SP = json.load(open('/home/claude/work155/speakers.json', encoding='utf8'))
PVU = json.load(open('/home/claude/work155/partvoice.json', encoding='utf8'))
for c, lines in L.items():
    for ln in lines:
        assert ln[2] in SP[SPEAKER[c]], (c, ln[2]); assert ln[3] in PVU[SPEAKER[c]], (c, ln[3])
C = zstandard.ZstdCompressor(level=19)
K = 'MID_SV_ClassChange_{}_{:02d}'
for li, lang in ((0, 'USen'), (1, 'CNzh')):
    src = f'/home/claude/msg_in/usen/{lang}/Classchange.msbt.zst'
    dst = f'/home/claude/out143/04007EF01F8AE000/Mods/romfs/Msg/{lang}/Classchange.msbt.zst'
    m, _ = msbtx.load(src); n0 = len(m.labels)
    tail = bytearray(m.atr_tail)
    def sptr(s):
        b = s.encode() + b'\x00'; k = tail.find(b'\x00' + b)
        if k >= 0: k += 1
        else: k = len(tail); tail.extend(b)
        return m._ob + k
    def setattr_(lab, speaker, expr, pv, looks=None):
        r = m.atr_recs[m.labels[lab]]
        if looks: struct.pack_into('<I', r, 16, sptr(looks[0])); struct.pack_into('<I', r, 20, sptr(looks[1]))
        struct.pack_into('<I', r, 12, sptr(speaker)); struct.pack_into('<I', r, 24, sptr(expr))
        r[53] = PV.index(pv); r[69] = 1; m.aocm[m.labels[lab]] = 255
    added = filled = 0
    for c, lines in L.items():
        for d in '01':
            for n, ln in enumerate(lines):
                lab = K.format(c + d, n); b = ln[li].encode() + b'\x00'
                if lab in m.labels:
                    assert not m.texts[m.labels[lab]].split(b'\x00')[0], lab   # only blank vanilla entries
                    m.texts[m.labels[lab]] = b; filled += 1
                else:
                    m.add(lab, b, K.format('Led0', n)); added += 1
                setattr_(lab, SPEAKER[c], ln[2], ln[3], LOOKS.get(c))
    # Eshmel: plain Ism0 / Ism1 copies of his vanilla Ism0M lines, voice reused from them
    for d in '01':
        for n in range(3):
            lab = K.format('Ism' + d, n); s = K.format('Ism0M', n)
            m.add(lab, bytes(m.texts[m.labels[s]]), s); added += 1
            r = m.atr_recs[m.labels[lab]]
            for f in (14, 15): struct.pack_into('<I', r, m.atr_pos[f], sptr(s))
    m.atr_tail = bytes(tail)
    open(dst, 'wb').write(C.compress(m.encode()))
    # verify: vanilla texts and attributes of untouched labels unchanged; new ones readable
    v, _ = msbtx.load(src); m2, _ = msbtx.load(dst)
    touched = {K.format(c + d, n) for c in L for d in '01' for n in range(3)} | {K.format('Ism' + d, n) for d in '01' for n in range(3)}
    bad = [l for l in v.labels if l not in touched and (v.texts[v.labels[l]] != m2.texts[m2.labels[l]] or atr(v, l) != atr(m2, l))]
    assert not bad, bad[:5]
    for l in ('MID_SV_ClassChange_Fot0_00', 'MID_SV_ClassChange_Mna1_02', 'MID_SV_ClassChange_Ann0_01', 'MID_SV_ClassChange_Ism0_00'):
        i = m2.labels[l]; r = m2.atr_recs[i]
        print(lang, l, '|', m2.texts[i].split(b'\x00')[0].decode(), '|', atr(m2, l)[3:7], PV[r[53]], 'reuse', atr(m2, l)[14])
    print(lang, 'labels', n0, '->', len(m2.labels), 'added', added, 'filled', filled)
