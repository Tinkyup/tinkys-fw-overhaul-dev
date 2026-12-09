import sys, struct
sys.path.insert(0, '/home/claude/asf'); sys.path[:0] = ['/home/claude', '/home/claude/gd', '/home/claude/work72', '/home/claude/p1rec']
from isfile import IsFile
from isschema import Schema
from dump import cell
JP = {'DIT': 'ディートリヒ篇', 'KAI': 'カイ篇', 'SEO': 'セオドラ篇', 'LED': 'レダ篇'}; TLF = {'DIT': 'Dit', 'KAI': 'Kai', 'SEO': 'Seo', 'LED': 'Led'}
RNG = {'DIT': [(105, 118), (148, 170), (194, 202)], 'KAI': [(72, 96), (126, 132), (148, 160), (176, 186)], 'SEO': [(76, 82), (103, 110), (135, 142)], 'LED': [(93, 106), (135, 140)]}
for rt in RNG:
    p = '/home/claude/gd/x/GameData/Timeline_Part1_%s.bin' % TLF[rt]
    K = IsFile(open(p,'rb').read()); Sc = Schema(K); t = Sc.types[Sc.inst[0]['type']]; F = {f[0]: f for f in t['fields']}; RS = t['rs']
    lo = K.find_label(JP[rt]); base = K.target(lo + 0x20)[1]
    print('=====', rt)
    for a, b in RNG[rt]:
        for r in range(a, b):
            d = {n: cell(K, base + RS * r, F[n]) for n in ('種類', '引数', '条件', '区間フラグ', '場所', '目的タイプ', '到達目的地')}
            print(r, {k: v for k, v in d.items() if v not in ([], '', 0, None)})
