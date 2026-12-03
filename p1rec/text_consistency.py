"""Make mod-added text match the game's own sizes and names.
English: item names within the game's longest item name (23 characters), help lines within its longest help line.
Chinese: same sizes (names 9, help lines 17, skill help lines 24), and the game's own names for people, places
and terms in every line the mod added or changed (lines identical to the game's are never touched)."""
import sys, re, os, glob, zstandard, collections
sys.path.insert(0, '/home/claude')
import msbtx
G = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/Msg/'; VAN = '/home/claude/msg_in/usen/'
C = zstandard.ZstdCompressor(level=19)
body = lambda b: b.split(b'\0')[0].decode('utf8')
def setb(M, lab, txt): M.texts[M.labels[lab]] = (txt + '\x00').encode()
log = collections.Counter()
# ---- Item names and help, both languages
ITEM = {
 'USen': dict(cut=(('MIID_FW_Mount_', 'Mount Deed: '), ('MIID_FW_Legion_', 'Contract: '), ('MIID_FW_Manual_', 'Manual: ')), maxname=23, maxhelp=46, help={
   'MIID_H_FW_Mount': "A deed for this mount. Cai delivers it to\nyour stable. Needs the Mount Deeds patch.",
   'MIID_H_FW_Legion': "A contract for this battalion. Theodora\nsends it to your army. Needs the Battalion\nContracts patch.",
   'MIID_H_FW_Manual': "Use to learn this authority art.\nNeeds the Authority Manuals patch.",
   'MIID_H_FW_SolelPermission': "A writ bearing Solel's seal. It can pardon a\nprisoner held by the temples or grant Aurora\nleave from her temple."}),
 'CNzh': dict(cut=(('MIID_FW_Mount_', '坐骑契约：'), ('MIID_FW_Legion_', '契约：'), ('MIID_FW_Manual_', '教本：')), maxname=9, maxhelp=17, help={
   'MIID_H_FW_Mount': "这匹坐骑的契约。凯伊会将它\n送到你的马厩。需要安装\n“坐骑契约”代码补丁。",
   'MIID_H_FW_Legion': "这支军团的契约。赛奥朵拉会将\n它派往你的军队。需要安装\n“军团契约”代码补丁。",
   'MIID_H_FW_Manual': "使用后习得这项指挥战技。\n需要安装“指挥教本”代码补丁。",
   'MIID_H_FW_SolelPermission': "盖有索雷尔印章的许可状。\n可赦免神殿关押的囚犯，\n或准许欧若拉离开神殿。",
   'MIID_H_MiracleJewel': None})}
for lang, cfg in ITEM.items():
    fn = G + lang + '/Item.msbt.zst'; M, _ = msbtx.load(fn)
    for pre, cut in cfg['cut']:
        for l, i in M.labels.items():
            if l.startswith(pre):
                t = body(M.texts[i])
                if t.startswith(cut): setb(M, l, t[len(cut):]); log[lang + ' item name'] += 1
                assert len(body(M.texts[i])) <= cfg['maxname'], (l, body(M.texts[i]))
    for l, t in cfg['help'].items():
        if t is None:      # Chinese Miracle Jewel help: only the line break moves
            old = body(M.texts[M.labels[l]]); raw = M.texts[M.labels[l]]
            assert old.startswith('受到攻击时，有（幸运÷2）%几率发动。\n'), old
            M.texts[M.labels[l]] = raw.replace('有（幸运÷2）%几率发动。\n受到的伤害变为0。'.encode(), '有（幸运÷2）%\n几率发动。受到的伤害变为0。'.encode()); log[lang + ' item help'] += 1
            continue
        assert max(len(x) for x in t.split('\n')) <= cfg['maxhelp'] and t.count('\n') <= 2, (l, t)
        setb(M, l, t); log[lang + ' item help'] += 1
    open(fn, 'wb').write(C.compress(M.encode()))
# ---- Chinese: the game's own names, in lines the mod added or changed
NAMES = [('西奥多拉', '赛奥朵拉'), ('狄奥多拉', '赛奥朵拉'), ('奥萝拉', '欧若拉'), ('阿纳托利亚', '爱娜特莉亚'), ('安纳托利娅', '爱娜特莉亚'),
         ('森图里奥', '盛托利翁'), ('克里克', '齐利科'), ('克蕾德娜', '柯雷尔'), ('鞑古大帝', '鞑古扎大帝'), ('朱拉', '茱拉'), ('丽妲', '蕾达'),
         ('斯米尔诺斯', '史米尔诺斯'), ('塔霍妮娅', '塔霍尼雅'), ('伊修马尔', '伊修玛尔'), ('奥尔赫尔', '欧露赫露'), ('特洛伊娅', '特洛伊亚'),
         ('克拉普卡', '库拉普卡'), ('贝尔特朗', '贝特兰'), ('卡菈', '卡拉'), ('塔利穆恩', '谭利穆恩'), ('福托娜', '芙托娜'), ('马尔斯', '马兹'),
         ('阿斯旺', '亚丝望'), ('达格西昂', '鞑古席翁'), ('莫萨', '莫札'), ('阿拉哥', '亚拉格'), ('萨拉米斯', '萨拉弥斯'),
         ('英雄竞技大会', '大剑斗祭'), ('蟒蛇之技', '琵冬流格斗术'), ('昆仑村', '昆仑之乡'), ('角斗士的终结', '剑斗士的终结')]
CAI = re.compile('(?<!诺)凯(?![伊洛])')
def rewrap(t, lim, maxlines):
    """re-break a text whose lines no longer fit; keeps a leading <TAG>"""
    m = re.match(r'(<[A-Z]+>)?(.*)', t, re.S); tag, s = m.group(1) or '', m.group(2).replace('\n', '')
    if max(len(x) for x in (tag + m.group(2)).split('\n')) <= lim: return t
    out = []; 
    while len(s) > lim - (len(tag) if not out else 0):
        room = lim - (len(tag) if not out else 0)
        cut = [i + 1 for i, c in enumerate(s[:room]) if c in '，。？！、…）' and i + 1 < len(s) and s[i + 1] not in '，。？！、…）”']
        k = max(cut) if cut and max(cut) >= room // 2 else room
        out.append(s[:k]); s = s[k:]
    out.append(s); assert len(out) <= maxlines, t
    return tag + '\n'.join(out)
LIM = {'MSID_H_': (24, 3), 'MSID_': (11, 1), 'MID_LGV_': (21, 2), 'MID_LGA_': (21, 1), 'MID_Skill_': (19, 1), 'MID_LevelUp_': (19, 1),
       'MID_SV_': (24, 2), 'MID_GiftReaction_': (24, 2), 'MID_Likes_': (19, 1), 'MID_Roster_': (30, 2), 'MID_ScoutInfo_': (24, 2), 'MID_FT_': (24, 1)}
for fn in sorted(glob.glob(G + 'CNzh/*.msbt.zst')):
    b = os.path.basename(fn); v = VAN + 'CNzh/' + b
    if b in ('Bird.msbt.zst',): continue
    M, _ = msbtx.load(fn); V = msbtx.load(v)[0] if os.path.exists(v) else None; ch = 0
    vl = collections.defaultdict(lambda: [0, 0])
    if V:
        for l, i in V.labels.items():
            f = re.match(r'(M[A-Z]+ID_H_|M[A-Z]+ID_|MID_[A-Za-z]+_)', l); f = f.group(1) if f else ''
            t = re.sub(r'\x0e.{0,8}', '', body(V.texts[i]))
            vl[f][0] = max(vl[f][0], max(len(x) for x in t.split('\n'))); vl[f][1] = max(vl[f][1], t.count('\n') + 1)
    for l, i in M.labels.items():
        raw = M.texts[i]
        if V and l in V.labels and V.texts[V.labels[l]] == raw: continue
        t = body(raw)
        if '\x0e' in t: 
            n = t
            for a, c in NAMES: n = n.replace(a, c)
            if n != t: setb(M, l, n); ch += 1; log['CN name'] += 1
            continue
        n = t
        for a, c in NAMES: n = n.replace(a, c)
        n = CAI.sub('凯伊', n)
        if n != t: log['CN name'] += 1
        if l == 'MID_Skill_LevelUp_Max_Smi0_00' or l == 'MID_Skill_LevelUp_Max_Smi1_00': n = '已经通晓了。接下来研究什么好呢……'
        f = re.match(r'(M[A-Z]+ID_H_|M[A-Z]+ID_|MID_[A-Za-z]+_)', l); f = f.group(1) if f else ''
        lim, ml = vl[f] if vl[f][0] else (99, 9)
        if b == 'Item.msbt.zst' and not l.startswith('MIID_H_'): lim = 99      # names handled above
        if lim < 99 and max(len(x) for x in n.split('\n')) > lim:
            w = rewrap(n, lim, max(ml, 2) if f != 'MSID_H_' else 3)
            if w != n: log['CN rewrap'] += 1; n = w
        if n != t: setb(M, l, n); ch += 1
    if ch: open(fn, 'wb').write(C.compress(M.encode()))
print(dict(log))
