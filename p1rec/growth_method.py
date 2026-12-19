"""131072 Growth Method. Run after enemy sliders. Preserve existing row IDs."""
import sys, struct, os, shutil, zstandard
sys.path.insert(0, '/home/claude'); sys.path.insert(0, '/home/claude/work72'); sys.path.insert(0, '/home/claude/gd')
from isfile import IsFile
from isschema import Schema
from dump import cell, key
import msbtx
R = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/'
BK = '/home/claude/p1rec/bak_growthmethod/'; os.makedirs(BK, exist_ok=True)
FILES = ('GameData/Reward.bin', 'Msg/USen/Achievement.msbt.zst', 'Msg/CNzh/Achievement.msbt.zst')
for f in FILES:
    b = BK + f.replace('/', '_')
    if not os.path.exists(b): shutil.copy(R + f, b)
KIND, SUF, TAG, AFTER, N = 70, '10章以降', 'FWGrowth', '経験値', 3
values = ['MATID_FWGrowth' + v for v in ('Fixed', 'Mixed', 'Random')]
P = R + 'GameData/Reward.bin'; K = IsFile(open(P, 'rb').read())
def inst():
    S = Schema(K); x = [x for x in S.inst if x['name'] == '因果報酬'][0]; return S, x, S.types[x['type']]
S, x, t = inst(); rs = t['rs']; cnt = x['count']; rows = x['rows']
kinds = [K.data[rows + rs * r + 0x38] for r in range(cnt)]
if KIND not in kinds:
    keys = [key(K, rows + rs * r) for r in range(cnt)]
    tm = max(i for i,k in enumerate(kinds) if k == 1)
    assert tm == 4 and keys[0] == AFTER and rs == 64 and SUF not in keys
    gmax = max(struct.unpack_from('<H', K.data, rows + rs * r + 0x16)[0] for r in range(cnt))
    end = rows + rs * cnt
    K.insert(end, rs * N); S, x, t = inst(); rows = x['rows']; assert end == rows + rs * cnt
    src = rows + rs * kinds.index(68)
    for j in range(N):
        a = end + rs * j
        K.data[a:a + rs] = K.data[src:src + rs]
        for sl, v in list(K.ptr.items()):
            if src <= sl < src + rs and sl - src != 8: K.ptr[a + sl - src] = v; K.slot_order.append(a + sl - src)
        if j == 0: K.set_ptr(a + 8, ('s', SUF)); K.labels.append([a, SUF])
        K.set_ptr(a + 0x20, ('s', 'MATID_Reward_%s' % TAG)); K.set_ptr(a + 0x28, ('s', values[j]))
        K.set_ptr(a + 0x30, ('s', 'MATID_H_Reward_%s' % TAG))
        struct.pack_into('<H', K.data, a + 0x16, gmax + 2 + j)
        K.data[a + 0x38] = KIND; K.data[a + 0x39] = 2; K.data[a + 0x3a] = j + 1; K.data[a + 0x3b] = 0
        struct.pack_into('<H', K.data, a + 0x3c, 0)
    K.labels.sort(key=lambda l: l[0])
    struct.pack_into('<H', K.data, x['at'] + 0x12, cnt + N)
    # move the new rows right after AFTER
    cnt += N; first = tm + 1; mine = list(range(cnt - N, cnt))
    order = mine + list(range(first, cnt - N))
    blob = {r: (bytes(K.data[rows + rs * r: rows + rs * (r + 1)]),
                {sl - (rows + rs * r): K.ptr[sl] for sl in K.ptr if rows + rs * r <= sl < rows + rs * (r + 1)},
                [l[1] for l in K.labels if l[0] == rows + rs * r]) for r in order}
    for sl in [sl for sl in K.ptr if rows + rs * first <= sl < rows + rs * cnt]: del K.ptr[sl]
    K.labels = [l for l in K.labels if not (rows + rs * first <= l[0] < rows + rs * cnt)]
    for pos, r in enumerate(order, first):
        a = rows + rs * pos; d, pt, lb = blob[r]
        K.data[a:a + rs] = d
        for o, v in pt.items(): K.ptr[a + o] = v
        for n in lb: K.labels.append([a, n])
        struct.pack_into('<H', K.data, a + 0x10, pos)
    K.slot_order = [sl for sl in K.slot_order if sl in K.ptr] + [sl for sl in K.ptr if sl not in set(K.slot_order)]
    K.labels.sort(key=lambda l: l[0])
    open(P, 'wb').write(K.encode())
# ---- check against the backup: old rows unchanged except their position field, new rows as designed
K = IsFile(open(P, 'rb').read()); S, x, t = inst(); rows = x['rows']; cnt = x['count']; F = t['fields']
K0 = IsFile(open(BK + 'GameData_Reward.bin', 'rb').read()); S0 = Schema(K0); x0 = [y for y in S0.inst if y['name'] == '因果報酬'][0]
old = [[cell(K0, x0['rows'] + rs * r, f) for f in F] + [key(K0, x0['rows'] + rs * r), K0.data[x0['rows'] + rs * r + 0x16]] for r in range(x0['count'])]
new = [[cell(K, rows + rs * r, f) for f in F] + [key(K, rows + rs * r), K.data[rows + rs * r + 0x16]] for r in range(cnt)]
me = [r for r in range(cnt) if K.data[rows + rs * r + 0x38] == KIND]
if KIND not in [K0.data[x0['rows'] + rs * r + 0x38] for r in range(x0['count'])]:
    assert [new[r] for r in range(cnt) if r not in me] == old, 'other rows changed'
assert len(me) == N and me == list(range(me[0], me[0] + N)) and me[0] == 5 and key(K, rows + rs * 5) == SUF
assert [new[r][:8] for r in me] == [['MATID_Reward_' + TAG, values[j], 'MATID_H_Reward_' + TAG, KIND, 2, j + 1, 0, 0] for j in range(N)]
assert all(struct.unpack_from('<H', K.data, rows + rs * r + 0x10)[0] == r for r in range(cnt))
print('rows', me[0], '-', me[-1], 'of', cnt, new[me[0]])
# ---- text

TX = {
    'USen': ('Growth Method', 'Choose how stats grow when leveling up.\nMixed uses normal growth. Random rolls anew.\nUse Left, Right or Confirm. Default is Mixed.', 'Fixed', 'Mixed', 'Random'),
    'CNzh': ('成长方式', '选择升级时的能力成长方式。\n混合沿用原有规则，随机每次升级重新抽取。\n按左右键或确认键切换。默认为混合。', '固定', '混合', '随机')
}
for lang, strings in TX.items():
    path = R + 'Msg/%s/Achievement.msbt.zst' % lang
    m, _ = msbtx.load(path)
    labels = ['MATID_Reward_FWGrowth', 'MATID_H_Reward_FWGrowth'] + values
    for label, txt in zip(labels, strings):
        assert len(txt.splitlines()) <= 3 and max(map(len, txt.splitlines())) <= (24 if lang=='CNzh' else 55)
        if lang == 'CNzh': assert not any(c.isascii() and c.isalpha() for c in txt)
        v = txt.encode() + b'\0'
        if label in m.labels: m.texts[m.labels[label]] = v
        else: m.add(label, v, 'MATID_H_Reward_ExpUp' if label == labels[1] else 'MATID_Reward_DungeonChasePlus')
    open(path,'wb').write(zstandard.ZstdCompressor(level=19).compress(m.encode()))
    check, _ = msbtx.load(path)
    orig, _ = msbtx.load(BK + 'Msg_' + lang + '_Achievement.msbt.zst')
    assert all(check.texts[check.labels[l]] == orig.texts[i] for l,i in orig.labels.items() if l not in labels)
    assert all(check.texts[check.labels[l]] == t.encode()+b'\0' for l,t in zip(labels,strings))
    print(lang, strings)
