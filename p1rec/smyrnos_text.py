"""Smyrnos's Channels: the English help text gets the Atk line the Chinese one already had (2026-12-08). Idempotent. EUen is copied from USen by package.sh."""
import sys, zstandard
sys.path.insert(0, '/home/claude')
import msbtx
P = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/Msg/USen/Item.msbt.zst'; M, _ = msbtx.load(P); L = 'MIID_H_SmirnosGautlet1'
T = 'A Supreme Arc imbued with the power of lightning.\nAllows use of the Thoron Gauntlet combat art.\nGrants Atk+1 for every 5 Mag. (Max +20)'
assert max(map(len, T.split('\n'))) <= 55; old = M.texts[M.labels[L]]
if old != (T + '\0').encode(): M.texts[M.labels[L]] = (T + '\0').encode(); open(P, 'wb').write(zstandard.ZstdCompressor(level=19).compress(M.encode()))
N, _ = msbtx.load(P); print([l for l in N.labels if N.texts[N.labels[l]] != M.texts[M.labels[l]]], N.texts[N.labels[L]])
