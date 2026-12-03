src = open('/home/claude/p1rec/build_pair_msgs.py', encoding='utf8').read()
exec(src[:src.index('SK_T = {')])
IT = {'MIID_FW_MegalithShard': ("Megalith Shard", "石标碎片"),
      'MIID_H_FW_MegalithShard': ("A fragment shed by a Grand Megalith. Found\ndeep in the dungeons that house them.\nOrpheus needs five to mend his Heart Core.", "从伟大石标上剥落的碎片。\n藏于安放石标的迷宫深处。\n奥尔菲乌斯需要五块来修复心核。")}
SC = {'m05_001': ("You came back. I would go with you now,\nif this body allowed it.", "你回来了。若这副身体允许，\n我现在就想随你同行。"),
      'm05_002': ("My Heart Core is failing. It was cut from\nthe same stone as the Grand Megaliths.", "我的心核正在衰竭。\n它与伟大石标出自同一块石头。"),
      'm05_003': ("Bring me five Megalith Shards. With them,\nI can mend it and walk beside you.", "请带五块石标碎片给我。\n有了它们，我就能修好心核。"),
      'm06_001': ("Five shards. They still remember the\nstone they came from.", "五块碎片。它们还记得\n自己出自哪块石头。"),
      'm06_002': ("My Heart Core turns again. Thank you.\nLet us go.", "我的心核又转动了。\n谢谢。我们走吧。"),
      'm07_001': None,
      'm08_001': ("You do not have five yet. That is all\nright.", "你还没有集齐五块。\n没关系。"),
      'm08_002': ("The Megaliths keep them. I will wait.", "它们在伟大石标那里。\n我会等。")}
for lang, li in (('USen', 0), ('CNzh', 1)):
    d = G + f'Msg/{lang}/'
    def run(fn, items, spk=None):
        M, _ = msbtx.load(d + fn); n0 = len(M.labels)
        for lab, txt, like in items: put(M, lab, txt, like, spk)
        open(d + fn, 'wb').write(C.compress(M.encode())); print(lang, fn, len(M.labels) - n0)
    run('Item.msbt.zst', [(l, t[li], 'MIID_H_FW_SolelPermission' if '_H_' in l else 'MIID_FW_SolelPermission') for l, t in IT.items()])
    M, _ = msbtx.load(d + 'Scout.msbt.zst'); m03 = M.texts[M.labels['MID_LGV_Scout_Orp_m03_001']].split(b'\0')[0].decode()
    it = []
    for m in ('m05', 'm06', 'm07', 'm08'):
        it.append((f'MID_LGV_Scout_Orp_{m}', '<TH>', f'MID_LGV_Scout_Cas_{m}'))
        for k, t in SC.items():
            if k.startswith(m): it.append((f'MID_LGV_Scout_Orp_{k}', t[li] if t else m03, f'MID_LGV_Scout_Cas_{k}'))
    for lab, txt, _ in it + [(l, t[li], 0) for l, t in IT.items()]:
        for ln in txt.split('\n'): assert len(ln) <= (52 if li == 0 else 24), (lab, ln)
    run('Scout.msbt.zst', it, 'オルフェウス')
    M, _ = msbtx.load(d + 'Scout.msbt.zst')
    for l in ('MID_LGV_Scout_Orp_m05_003', 'MID_LGV_Scout_Orp_m07_001'):
        i = M.labels[l]; j = M.labels[l.replace('Orp', 'Cas')]
        print(l, repr(M.texts[i].split(b'\0')[0].decode()), [fget(M, i, n) for n in range(len(M.atr_pos))], [fget(M, j, n) for n in range(len(M.atr_pos))])
    assert sorted(x.replace('Orp','Cas') for x in M.labels if '_Orp_m0' in x and x[18:21] in ('m05','m06','m07','m08')) == sorted(x for x in M.labels if '_Cas_m0' in x and x[18:21] in ('m05','m06','m07','m08'))
