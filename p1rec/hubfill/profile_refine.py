"""Profile.bin: the fourteen mod-added units had placeholder facility values (every emotion 1, every task 1, every play
'01', several with no height / birthday). Personal values in the game's own ranges:
 emotions 喜怒哀苦笑勇愛憎 0-3 (theatre acting), tasks 掃除 警護 猫世 書庫 神歌 神像 0-2, 観劇 per play 00 dislike / 01 / 02 like
 (the three special plays are 02 for nearly every recruit in the game), 演説 0-3."""
import sys, struct
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/work72'); sys.path.insert(0, '/home/claude/gd')
from sk import SK
PATH = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/Profile.bin'
P = SK(PATH); FN = [f[0] for f in P.F]
E0, T0, W, SP, H, MO, DA = FN.index('喜'), FN.index('掃除'), FN.index('観劇'), FN.index('演説'), FN.index('身長(cm)'), FN.index('月'), FN.index('日')
#            emotions (8)               tasks (6)            plays: comedy A B C, tragedy A B C, opera A B C   speech height birthday
U = {
 'フォトナ':   ([3, 1, 1, 0, 2, 1, 2, 0], [0, 0, 1, 1, 2, 2], [2, 1, 2, 1, 0, 1, 2, 2, 1], 3, 162, (1, 1)),
 'カストール': ([1, 2, 2, 2, 1, 3, 2, 0], [1, 2, 0, 0, 1, 1], [1, 1, 0, 2, 2, 1, 0, 1, 1], 1, None, None),
 'マーナ':     ([1, 1, 3, 1, 0, 0, 2, 1], [0, 0, 2, 1, 2, 1], [0, 1, 1, 2, 1, 2, 2, 2, 2], 2, None, None),
 'ロン':       ([2, 0, 1, 1, 1, 3, 1, 0], [2, 2, 1, 1, 1, 1], [1, 1, 1, 1, 2, 0, 1, 0, 1], 2, None, None),
 'イシエト':   ([1, 3, 0, 2, 1, 2, 0, 3], [0, 1, 2, 0, 0, 1], [1, 0, 1, 2, 2, 2, 0, 1, 0], 1, 150, (10, 31)),
 'ガンシン':   ([0, 2, 1, 2, 0, 2, 3, 1], [2, 2, 0, 1, 1, 2], [0, 0, 0, 1, 2, 1, 1, 1, 1], 0, 190, (8, 8)),
 'ギルキルス': ([1, 2, 2, 1, 0, 0, 1, 2], [0, 0, 1, 1, 0, 1], [1, 2, 1, 2, 1, 2, 1, 1, 0], 3, 176, (12, 25)),
 'レヒネル':   ([1, 3, 0, 2, 2, 2, 0, 2], [0, 2, 1, 0, 0, 0], [2, 1, 2, 0, 1, 0, 0, 0, 1], 0, 183, (3, 13)),
 'シンラ':     ([0, 2, 1, 2, 0, 3, 0, 2], [2, 2, 0, 2, 2, 1], [0, 0, 0, 1, 2, 1, 1, 0, 1], 2, 180, (9, 9)),
 'チルネシュ': ([2, 1, 1, 1, 3, 1, 1, 0], [0, 1, 1, 0, 0, 1], [2, 2, 1, 0, 1, 1, 1, 0, 1], 1, None, None),
 'チェイエン': ([2, 0, 1, 0, 2, 2, 2, 0], [1, 2, 1, 2, 1, 0], [1, 2, 2, 1, 0, 1, 2, 1, 1], 1, None, None),
 'ヒョウシ':   ([2, 1, 1, 2, 3, 0, 0, 1], [0, 1, 1, 0, 0, 0], [2, 2, 1, 0, 0, 1, 1, 1, 0], 2, 168, (4, 1)),
 'ダヤン':     ([1, 2, 1, 1, 0, 1, 1, 2], [0, 0, 1, 2, 1, 1], [1, 1, 2, 2, 2, 1, 1, 1, 2], 3, 170, (6, 21)),
 'オルフェウス': ([2, 0, 3, 1, 1, 1, 3, 0], [1, 1, 2, 2, 2, 1], [1, 1, 1, 2, 1, 2, 2, 2, 2], 2, 172, (2, 29)),
}
n = 0
for name, (emo, task, plays, sp, h, bd) in U.items():
    keys = [k for k in P.rows if k and (k == 'PRF_' + name or k.startswith('PRF_' + name + '（'))]
    assert keys, name
    for k in keys:
        o = P.o(k)
        for j, v in enumerate(emo): P.K.data[o + P.F[E0 + j][3]] = v
        for j, v in enumerate(task): P.K.data[o + P.F[T0 + j][3]] = v
        P.K.data[o + P.F[SP][3]] = sp
        if h and P.get(k, H) == 0: struct.pack_into('<H', P.K.data, o + P.F[H][3], h)
        if bd and P.get(k, MO) == 0: P.K.data[o + P.F[MO][3]] = bd[0]; P.K.data[o + P.F[DA][3]] = bd[1]
        w = bytes(plays + [2, 2, 2]); fo = o + P.F[W][3]
        assert struct.unpack_from('<H', P.K.data, fo)[0] == 12
        arr = P.K.append(w + bytes(4)); P.K.ptr.pop(fo + 8, None); P.K.set_ptr(fo + 8, ('d', arr)); n += 1
P.save(PATH)
Q = SK(PATH)
for name in U:
    k = 'PRF_' + name; print(name, [Q.get(k, E0 + j) for j in range(8)], [Q.get(k, T0 + j) for j in range(6)], ''.join(x[1] for x in Q.get(k, W)), Q.get(k, SP), Q.get(k, H), Q.get(k, MO), Q.get(k, DA))
print('rows', n)
