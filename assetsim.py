import sys; sys.path.insert(0,'/home/claude')
from assetrows import AT
FIELDS=['体モデル','頭モデル','髪モデル','馬モデル','右手','左手','アニメ']
def ok_token(tok, ctx):
    neg = tok.startswith('!'); t = tok[1:] if neg else tok
    v = t in ctx
    return v != neg
def matches(cond, ctx):
    if not cond: return False
    return any(all(ok_token(t, ctx) for t in alt if t) for alt in cond)
def sim(path, ctx, limit=40):
    a = AT(path); out = []
    for r in range(a.nrows('アセットテーブル')):
        c = a.field('アセットテーブル', r, '条件')
        if matches(c, ctx):
            vals = {f: a.field('アセットテーブル', r, f) for f in FIELDS}
            vals = {k: v for k, v in vals.items() if v not in (None, [], '')}
            out.append((r, c, vals))
    return out
