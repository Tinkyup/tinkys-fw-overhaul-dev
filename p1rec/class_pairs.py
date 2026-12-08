"""Owner 2026-12-08: class abilities also work in a paired class ("if a character in that class with the class abilities reclass to the
other class, they keep the class ability ONLY in that target class"); list approved ("approve") with the additions Anatolia + The
Godhand, Talimun + The Avatar, Anna + The Calamity, Cai / Nydine + The Cavalier; then "I missed Sirocco, add The Blade and The Avatar", "remove the blade from him". 73 units, 24 pairs.
The stub at 0x6C7014 (class_abil_patch.py) reads only the first skill of the first 必要スキル group, so a second OR group would not
work. Per pair a new empty marker SID_[e]FW_job_<class>＋<class> goes into 所持スキル (Job field 14) of every Job that has one of the
classes' own markers (dismounted rows too), and the units' rows ask for it in place of the old marker.
Lyrah: only her [e] row has a class marker (the other one is her dragon form). Dyan: also SID_[e]FW_王臣[m].
Tahonia: the AssetTable row of her running strike gets a second group for The Eternal (main + Timeskip option).
Nydine, Twin Tomes: magic uses x2 for black and white (SID_魔法[全]); 配置確率 0xEE on the [e] row marks it for twin_tomes_code.py
(both magic types usable). Twin Tomes and Supply Line texts: uses do not stack (0x85E9A0 keeps the highest multiplier).
Help tags name every class. Backups bak_clspair/ (first run); idempotent, edits the current files. Run again after tahonia_battlemaster.py,
lyrah_heal_dragon.py or a script that rebuilds Skill / Job / AssetTable from an older backup; then skill_tiers_fix.py (called here)."""
import sys, os, re, shutil, subprocess, zstandard
for p in ('/home/claude', '/home/claude/work72', '/home/claude/gd', '/home/claude/p1rec'): sys.path.insert(0, p)
from sk import SK
from dump import cell
import msbtx
C={'BM':'バトルマスター','ET':'ジ・エターナル','DR':'ドルイド','AV':'ジ・アヴァタール','CK':'フォートレス','SS':'シャドーシーカー','CA':'ザ・カラミティ','SE':'ホーリーランサー','TR':'ザ・トライデント',
 'GK':'グレートナイト','CV':'ザ・キャバリアー','DA':'踊り子','AP':'ジ・アプサラス','BK':'ボウナイト','BA':'マスターアーチ','WM':'バトルモンク','GH':'ザ・ゴッドハンド','WI':'ワイズマン','OR':'オリハルディア',
 'SM':'ソードマスター','BL':'ザ・ブレイド','AW':'覚者','BS':'鍛冶師','SR':'セーレ','VA':'ヴァルキュリウム','BC':'バイヴ・カハ','TK':'トリックスター','CL':'カラドリオス','HS':'ハイエピタフ'}
U={('BM','ET'):'ベルトラン マクシム ミカエラ シモン ムウ ナジャ ハルヴィン ノクチュラ マジーデ タホウニア カストール',('ET','BM'):'イシエト',
 ('DR','AV'):'ティアラ ダンテ ファビオ コウカ クレオブロス',('AV','DR'):'ガンシン ライラー',('CK','ET'):'ゴライアス バッカニア ダイトウ ジャスミン セントリオン',
 ('SS','CA'):'ディエゴ ペペ ヌッツォ チルネシュ ダヤン',('CA','SS'):'レヒネル',('SE','TR'):'ウルタンド エスメラルダ ニネ サラン',('GK','CV'):'トビヤス ライサンダー クラプカ ギルキルス',
 ('DA','AP'):'ウーシュラ レダ マーナ ミュソン',('BK','CA'):'ピーテル リリアン キロイカ',('BA','CA'):'イニオニ アスワン チェイエン',('WM','GH'):'トロイア ヨーカイ ヒョウシ',('GH','WM'):'ロン',
 ('WI','AV'):'オリンピア ソフィア オルフェウス',('OR','CV'):'ルルディヤー イオ キリーク',('SM','BL'):'ディートリヒ グザラン グラディウス',('AW','AV'):'シンラ',('AW','AV','GH'):'アナトリア',
 ('BS','ET'):'オルヘル',('SR','CV'):'セテス',('VA','AV'):'ボナパルテ',('BC','AV'):'フィアナ',('CV','SE','TR'):'イシュマール',('TK','AV'):'タリムーン',('TK','CA'):'アンナ',('CL','CV'):'カイ ヌディーヌ',('HS','AV'):'シロッコ'}
U={u:p for p,l in U.items() for u in l.split()}
EN={'BM':'Battlemaster','ET':'The Eternal','DR':'Druid','AV':'The Avatar','CK':'Castle Knight','SS':'Shadow Seeker','CA':'The Calamity','SE':'Sentinel','TR':'The Trident','GK':'Great Knight','CV':'The Cavalier','DA':'Dancer','AP':'The Apsara','BK':'Bow Knight','BA':'Bow Adept','WM':'War Monk','GH':'The Godhand','WI':'Wiseman','OR':'Orichaldia','SM':'Swordmaster','BL':'The Blade','AW':'Awakened','BS':'Blacksmith','SR':'Seere','VA':'Valkyrium','BC':'Badhbh Cath','TK':'Trickster','CL':'Caladrius','HS':'High Savant'}
CN={'BM':'战斗将领','ET':'永霸神将','DR':'德鲁伊','AV':'圣转神将','CK':'要塞','SS':'探影者','CA':'绝祸神将','SE':'圣枪师','GK':'英勇骑士','CV':'烈骏神将','DA':'舞者','BK':'弓骑士','BA':'宗师射手','WM':'武僧','GH':'破拳神将','WI':'贤士','OR':'奥利哈铁骑','SM':'刀剑将领','AW':'觉者','BS':'锻造师','SR':'系尔','VA':'瓦尔基里姆','BC':'巴伊波·卡哈','TK':'欺诈师','CL':'神鸵兵','HS':'高阶墓志铭'}
import re
def fill(tok,w,sep):
    L=['']
    for t in tok:
        c=(L[-1]+sep+t) if L[-1] else t
        if len(c)<=w: L[-1]=c
        else: L.append(t)
    return L
def wen(p,old):
    b=re.sub(r'^\[[^\]]+\] ?','',old.replace('\n',' '))
    b=re.sub(r'Trigger % = [A-Z][a-z]+( ÷ 2)?\.',lambda m:m.group(0).replace(' ','~'),b)
    b=re.sub(r'(\d) (spaces|HP)',r'\1~\2',b)
    for s in ('/',):
        L=fill([('['+s.join(EN[c] for c in p)+']').replace(' ','~')]+b.split(' '),55,' ')
        if len(L)<=3: break
    return [x.replace('~',' ') for x in L]
def wcn(p,old):
    b=re.sub(r'^【[^】]+】','',old.replace('\n',''))
    t=[x for x in re.findall(r'（[^）]*）(?:%几率发动[。，]|，|。)?|[^，。（]+[，。]?',b)]
    u=[]
    for x in t:
        if u and (x.startswith('%') or x.startswith('（') and u[-1][-1] not in '。，' or re.match(r'根据$',u[-1])): u[-1]+=x
        else: u.append(x)
    return fill(['【'+'／'.join(CN[c] for c in p)+'】']+u,24,'')
CN.update(TR='岚枪神将', AP='神乐神将', BL='刃辉神将')
OWN = {'マクシム': ("[Battlemaster/The Eternal] Defeating a foe grants\nAvo+30 through unit's next combat. If unit attacks\nfirst, unit cannot be countered. Trigger % = Spd.", None),
 'ライラー': (None, '【圣转神将／德鲁伊】魔法命中时使敌人陷入\n防转状态。龙形态时击破敌人后HP全回复。\n均根据（魅力÷2）%几率发动。'),
 'ディエゴ': (None, '【探影者／绝祸神将】根据（技巧÷2）%几率发动。\n命中时，使敌人陷入混乱状态。先攻时，\n根据速度%几率发动。可在敌人反击前追击。'),
 'レダ': (None, '【舞者／神乐神将】打倒敌人时，魅力+2。\n（持续到地图结束，上限为+10）命中时，\n根据（魅力÷2）%几率发动。使敌人陷入混乱状态。'),
 'オリンピア': (None, '【贤士／圣转神将】根据（魅力÷2）%几率发动。\n魔法命中时，使敌人陷入混乱状态。HP将归0时，\n根据魅力%几率发动。残留1HP。'),
 'イシュマール': (None, '【烈骏神将／圣枪师／岚枪神将】敌方行动阶段中，\n根据（魅力÷2）%几率发动。自己变为先攻。\n周围2格内的我方魔防+3。'),
 'ヌディーヌ': ("[Caladrius/The Cavalier] Guaranteed to hit.\nTrigger % = Mag. Can use black and white magic. Uses\nare multiplied by 2. (Doesn't stack with class's own)",
   '【神鸵兵／烈骏神将】根据魔力%几率发动。\n必定命中。可使用黑魔法与白魔法，\n使用次数变为2倍。（不与兵种自身的倍率叠加）'),
 'シロッコ': ("[High Savant/The Avatar] With magic, makes a follow-up\nregardless of AS. Trigger % = Mag ÷ 2.\nIgnores the effects of foe's favorable terrain.",
   '【高阶墓志铭／圣转神将】装备魔法时，\n根据（魔力÷2）%几率发动。可无视攻速进行追击。\n若敌人处于有利地形，无视该地形的影响。'),
 'ボナパルテ': ("[Valkyrium/The Avatar] Multiplies black and white\nmagic uses by 2 (doesn't stack with class's own). At\nstart of unit's phase, restores a little HP to unit.",
   '【瓦尔基里姆／圣转神将】黑魔法与白魔法的\n使用次数变为2倍。（不与兵种自身的倍率叠加）\n自己的行动阶段开始时，小幅回复自己的HP。')}
O = '/home/claude/out143/04007EF01F8AE000/'; R = O + 'Mods/romfs/'; BK = '/home/claude/p1rec/bak_clspair/'; os.makedirs(BK, exist_ok=True)
F = {'Skill.bin': R + 'GameData/Skill.bin', 'Job.bin': R + 'GameData/Job.bin', 'AssetTable.bin': R + 'GameData/AssetTable.bin',
     'AssetTable_ts.bin': O + 'Timeskip looks in Part 1/Romfs/GameData/AssetTable.bin',
     'USen_Skill.msbt.zst': R + 'Msg/USen/Skill.msbt.zst', 'CNzh_Skill.msbt.zst': R + 'Msg/CNzh/Skill.msbt.zst'}
for n, p in F.items():
    if not os.path.exists(BK + n): shutil.copy(p, BK + n)
M1 = lambda c: 'SID_[e]FW_job_' + C[c]
MK = lambda p: 'SID_[e]FW_job_' + '＋'.join(C[c] for c in sorted(p, key=list(C).index))
PAIRS = sorted({tuple(sorted(p, key=list(C).index)) for p in U.values()}, key=lambda p: [list(C).index(c) for c in p])
assert len(U) == 73 and len(PAIRS) == 24
# ---- Skill.bin
S = SK(F['Skill.bin']); assert S.F[30][0] == '必要スキル' and S.F[12][0] == '習得優先'
PJ = next(j for j, f in enumerate(S.F) if f[3] == 0x27a); assert S.F[PJ][0] == '配置確率'
# the new markers take over rows of the 32 unused shared class skills SID_FW_cls_* (in no table since the unit abilities replaced them), so no
# skill number above 4095 is needed (skill_limit_code.py allows those, but none has been used yet)
P_ = SK(R + 'GameData/Person.bin')
def used(T): return [(k, f[0]) for k in T.rows for j, f in enumerate(T.F) if ('data' in f[1] or 'string' in f[1]) and 'SID_FW_cls_' in repr(T.get(k, j))]
assert used(S) == used(P_) == []
def take(old, new, src):
    K = S.K; rs = S.t['rs']; a, b = S.o(old), S.o(src); h = bytes(K.data[a:a + 0x20]); sl = {t - b: v for t, v in K.ptr.items() if b <= t < b + rs}
    for t in [t for t in K.ptr if a <= t < a + rs and t - a not in sl]: del K.ptr[t]; K.slot_order.remove(t)
    K.data[a:a + rs] = K.data[b:b + rs]; K.data[a:a + 0x20] = h   # +0x10 place, +0x16 skill number stay
    for d, v in sl.items():
        if a + d not in K.ptr: K.slot_order.append(a + d)
        K.ptr[a + d] = v
    K.set_ptr(a + 8, ('s', new))
    l = [l for l in K.labels if l[0] == a]; assert len(l) == 1 and l[0][1] == old; l[0][1] = new
    S.reload()
for p in PAIRS:
    if MK(p) not in S.rows: take(next(k for k in S.rows if k and k.startswith('SID_FW_cls_')), MK(p), M1('BM'))
    assert [S.get(MK(p), j) for j in range(len(S.F))] == [S.get(M1('BM'), j) for j in range(len(S.F))]
NY = 'SID_[e]FW_ucls_ヌディーヌ'
for u, p in U.items():
    ks = [k for k in S.rows if k and re.fullmatch(r'SID_(\[e\])?FW_ucls_%s(\[.*\])?' % u, k)] + (['SID_[e]FW_王臣[m]'] if u == 'ダヤン' else [])
    hit = 0
    for k in ks:
        v = S.get(k, 30) or []; w = [[MK(p) if x == M1(p[0]) else x for x in g] for g in v]
        if k == NY: w = [['SID_魔法[全]' if x == 'SID_白魔法' else x for x in g] for g in w]
        if w != v: S.nested(k, 30, w)
        hit += any(MK(p) in g for g in w); assert all(x == MK(p) or not x.startswith('SID_[e]FW_job_') for g in w for x in g), (k, w)
    assert hit >= (1 if u == 'ライラー' else 2), (u, ks)
assert not [k for k in S.rows if k and k != NY and S.get(k, PJ) == 0xEE]; S.num(NY, PJ, 0xEE)
S.save(F['Skill.bin'])
# ---- Job.bin
J = SK(F['Job.bin']); assert J.F[14][0] == '所持スキル'
for j in J.rows:
    if not j: continue
    v = J.get(j, 14) or []; w = [x for x in v if x not in {MK(p) for p in PAIRS}] + [MK(p) for p in PAIRS if any(M1(c) in v for c in p)]
    if w != v: J.strs(j, 14, w)
J.save(F['Job.bin'])
# ---- texts
for n, (l, f, wd) in enumerate((('USen', wen, 55), ('CNzh', wcn, 24))):
    M, _ = msbtx.load(F[l + '_Skill.msbt.zst']); ch = 0
    for u, p in U.items():
        i = M.labels[S.get('SID_FW_ucls_' + u, 2)]; old = M.texts[i].decode().rstrip('\0')
        t = OWN.get(u, (None, None))[n] or '\n'.join(f(p, old)); q = t.split('\n'); assert len(q) <= 3 and max(map(len, q)) <= wd, (u, l, q)
        if t != old: M.texts[i] = t.encode() + b'\0'; ch += 1
    if ch: open(F[l + '_Skill.msbt.zst'], 'wb').write(zstandard.ZstdCompressor(level=19).compress(M.encode()))
    print(l, 'texts changed', ch)
# ---- Tahonia
def rows(A): return [[cell(A.K, A.i['rows'] + A.t['rs'] * r, f) for f in A.F] for r in range(A.i['count'])]
for n in ('AssetTable.bin', 'AssetTable_ts.bin'):
    A = SK(F[n]); hit = [r for r, v in enumerate(rows(A)) if v[0] and v[0][0][:1] == ['AID_タホウニア'] and 'AB_993FA_W5' in repr(v)]; assert len(hit) == 1, hit
    a = A.i['rows'] + A.t['rs'] * hit[0]; c = cell(A.K, a, A.F[0]); w = [[c[0][0], x] + c[0][2:] for x in ('JID_バトルマスター', 'JID_ジ・エターナル')]
    if c != w: A.rows['@'] = a; A.nested('@', 0, w); A.save(F[n])
    X, Y = rows(SK(BK + n)), rows(SK(F[n])); assert len(X) == len(Y); print(n, 'rows changed', [r for r in range(len(X)) if X[r] != Y[r]])
# ---- number / order, checks, diff
for s in (['skill_tiers_fix.py'], ['check_class_abilities.py', R], ['skill_loop_check.py', R]):
    r = subprocess.run([sys.executable, '/home/claude/p1rec/' + s[0]] + s[1:], capture_output=True, text=True); print(s[0], r.returncode, r.stdout[-900:].strip(), r.stderr[-1500:]); assert r.returncode == 0
X, Y = SK(BK + 'Skill.bin'), SK(F['Skill.bin']); print('new rows', len(set(Y.rows) - set(X.rows)), 'gone', sorted(set(X.rows) - set(Y.rows)))
num = lambda T, k: int.from_bytes(T.K.data[T.o(k) + 0x16:T.o(k) + 0x18], 'little'); print('numbers changed', [k for k in X.rows if k in Y.rows and num(X, k) != num(Y, k)], 'highest', max(num(Y, k) for k in Y.rows))
D = [(k, Y.F[j][0]) for k in X.rows if k in Y.rows for j in range(len(Y.F)) if X.get(k, j) != Y.get(k, j)]; print('Skill cells', len(D), sorted({d[1] for d in D}), [d for d in D if 'ucls' not in d[0]])
X, Y = SK(BK + 'Job.bin'), SK(F['Job.bin']); assert list(X.rows) == list(Y.rows)
D = [(k, j) for k in X.rows for j in range(len(Y.F)) if X.get(k, j) != Y.get(k, j)]; assert {j for _, j in D} <= {14}; print('Job rows', len(D))
for k, _ in D: print(' ', k, [x[14:] for x in Y.get(k, 14) if '＋' in x and x.startswith('SID_[e]FW_job_')])
