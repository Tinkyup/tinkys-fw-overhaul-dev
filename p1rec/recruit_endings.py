"""Owner 2026-12-05: endings for all added recruits ("add it for all added recruits").
The epilogue list comes from Ending.bin 後日談_表示順 (base game: 63 people, no added recruit). Checked in code:
0x19ECD80 walks that table by its own row count ([[0x216AE30]+0x40..0x48], one heap entry per row, no fixed array);
0x19EF780 builds the label MID_END_Solo_Living_{識別子}_001 (and the 1Lost / 2Dead / 3Dead / Pair variants) and
checks with 0xA60680 that the label exists before showing it, so units without a variant text are skipped there.
- GameData/Ending.bin (new in the pack, from the update's file gd/x/GameData/Ending.bin): 26 rows added to 後日談_表示順
  after PID_コウカ (before the lords' block), 表情(生存時) 喜び like every non-lord row. Every other table unchanged.
- Msg/{USen,CNzh}/Ending.msbt.zst (new in the pack, from the update's files): MID_END_Solo_Living_<id>_001 for the 20
  recruits without one (Gladius, Cleobulus, Myson and Anna had blank labels in the base game, which are filled). Jurah,
  Mars, Smyrnos, Credna, Kalla and Aurora keep the base game's own texts (present but never shown before).
Always rebuilt from the update's files (idempotent)."""
import sys, os, struct, shutil, zstandard
sys.path[:0] = ['/home/claude', '/home/claude/gd', '/home/claude/work72']
from isfile import IsFile
from isschema import Schema
from dump import cell
import msbtx
R = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/'; VG = '/home/claude/gd/x/GameData/Ending.bin'
VM = '/mnt/user-data/uploads/131072/romfs/Msg/%s/Ending.msbt.zst'
NEW = ['PID_アンナ', 'PID_カストール', 'PID_グラディウス', 'PID_クレオブロス', 'PID_ミュソン', 'PID_マーナ', 'PID_ロン', 'PID_イシエト',
       'PID_ガンシン', 'PID_ギルキルス', 'PID_レヒネル', 'PID_シンラ', 'PID_チルネシュ', 'PID_チェイエン', 'PID_ヒョウシ', 'PID_ダヤン',
       'PID_オルフェウス', 'PID_ソレル', 'PID_FW_ライラー', 'PID_フォトナ', 'PID_ジュラ', 'PID_マーズ', 'PID_スミルノス', 'PID_クレール',
       'PID_カーラ', 'PID_アウロラ']
T = {
 'Gra': ("After the war, Gladius returned to the road,\nseeking strong opponents wherever they could\nbe found. He never again fought under an\nassumed name. In his later years he settled\nin Dagsion and trained young swordsmen at\nthe arena. When asked about the White-Maned\nDemon, he would only say that the boy had\nlearned well.",
         "战争结束后，古拉迪乌斯再度踏上旅途，\n四处寻觅强大的对手。\n此后他再未隐姓埋名参加比试。\n晚年，他定居鞑古席翁，\n在斗技场指导年轻的剑士。\n每当有人问起白发鬼，\n他只会说：“那小子学得不错。”"),
 'Cas': ("After the war, Castor returned to Ribeira\nvillage. Aurora's temple pardoned the old\nvulkan for his service, and he spent his\nremaining years fishing and keeping house.\nThe villagers said the Windstorm had finally\nfound calm, though Cai insisted his father\nstill swung a halberd better than anyone.",
         "战争结束后，卡司托尔回到了利贝拉村。\n欧若拉神殿念及这位老瓦尔坎的功绩，\n赦免了他的罪。\n此后他钓鱼、操持家务，安度余生。\n村民们都说“暴风”终于平息了，\n可凯伊坚称，父亲挥长戟的本事\n依然无人能及。"),
 'Lon': ("After the war, Long traveled with Anatolia\nfor a time before returning to what remained\nof Kunlun. He taught his fists to any child\nwilling to learn, so that the village's ways\nwould outlive the village itself. Under the\nsea of stars, he is said to have trained\nevery morning until the day he died.",
         "战争结束后，龙与爱娜特莉亚\n同行了一段时间，随后回到了\n昆仑之乡的旧址。他将拳法传授给\n每一个愿意学习的孩子，\n好让昆仑的武艺比村子流传得更久。\n据说直到离世那天，\n他每个清晨都在星海下锻炼拳法。"),
 'Ish': ("When the underworld fell, Eishet chose to\nremain among mortals. Calling herself Iliana\nno longer, she traveled Dagda with Yanjin and\nBabbu, attending every great fight she could\nfind. Wherever she went, mortals found her\ncharming and unsettling in equal measure.\nShe never once admitted to enjoying their\ncompany.",
         "冥界崩毁后，伊谢艾特选择留在凡人之间。\n她不再自称伊莉亚娜，\n带着岩进和小奥托游历鞑古扎之地，\n只要有精彩的战斗就一定前去观看。\n无论到哪里，人们都觉得她既迷人\n又令人不安。\n她始终不肯承认自己喜欢和凡人相处。"),
 'Gan': ("After the war, Yanjin remained at his lady's\nside, as he had sworn. He kept an exact record\nof every day they spent together. Long after\nhis Heart Core had gone quiet, the record was\nfound, its final entry reading only: \"She\nlaughed today. The record is agreeable.\"",
         "战争结束后，岩进一如誓言，\n始终陪伴在大人身边。\n他把与她共度的每一天都精确地记录下来。\n许久之后，在他的心核早已沉寂之时，\n人们发现了那份记录。\n最后一页只写着：\n“今天大人笑了。这份记录令人满意。”"),
 'Gil': ("After the war, Gilchris returned to Arago and\nreclaimed his throne. Having fought beside\ncommoners and mercenaries, he ruled with a\nwider eye than before. Historians remember\nGilchris I as a vain king who nonetheless\nbrought Arago its longest years of peace.",
         "战争结束后，吉尔奇鲁斯回到亚拉格，\n重登王位。\n曾与平民和佣兵并肩作战的他，\n以比从前更开阔的眼光治理国家。\n史书记载，吉尔奇鲁斯一世虽是一位\n爱慕虚荣的国王，却为亚拉格带来了\n最为长久的和平。"),
 'Lec': ("When the underworld fell, many expected\nLechner to fall with it. Instead, the Mad Dog\nkept breathing, and promptly disappeared with\na full purse. Rumors of a raider guarding\nthe very caravans he once plundered spread\nalong Arago's roads for years. No one ever\nlearned whether they were true.",
         "冥界崩毁时，许多人以为勒希聂尔\n也会随之消亡。然而这条疯狗\n依然活着，并且立刻揣着满满的钱袋\n消失了。此后多年，亚拉格的道路上\n一直流传着一个传闻：有个劫匪\n竟在护卫他曾经劫掠过的商队。\n没人知道传闻是真是假。"),
 'Shi': ("After the war, Shenlo returned to the Order\nof Mithras and reported all he had learned.\nHis account was not well received. He left\nthe Order soon after and wandered Dagda,\nreciting the litany at the graves of those\nwho had fallen. In time, he took disciples\nof his own, and never once struck them.",
         "战争结束后，神罗回到米特拉斯修道会，\n报告了自己的所见所闻。\n他的报告并不受欢迎。\n不久后，他离开修道会，游历鞑古扎之地，\n在阵亡者的墓前诵念祷文。\n后来，他也收了自己的弟子，\n却从未打过他们一下。"),
 'Cir': ("After the war, Churness and his sister\nreturned to Arago and founded a mercenary\ncompany. Its reputation for honest contracts\nwas built by Chiara; its reputation for\nwinning at dice was built by Churness. The\ncompany outlived them both, its banner\nshowing a sword and a bow side by side.",
         "战争结束后，齐尔涅修与妹妹回到亚拉格，\n创立了一支佣兵团。\n佣兵团守约的名声来自齐厄伊妍，\n赌骰子必赢的名声则来自齐尔涅修。\n这支佣兵团比他们二人存续得更久，\n其旗帜上始终画着并列的一剑一弓。"),
 'Che': ("After the war, Chiara kept the books for the\nmercenary company she founded with her\nbrother. She was known to haggle any client\ndown to a fair price, and any debtor up to\none. Her ledgers, preserved in Arago, are\nprized by historians as the most precise\nrecord of the postwar years.",
         "战争结束后，齐厄伊妍为她与哥哥\n一同创立的佣兵团管理账目。\n据说她能把任何雇主的价钱压到公道，\n也能把任何欠债的人逼到还清。\n她留在亚拉格的账簿，\n被史学家视为战后年间最为精确的记录。"),
 'Hyo': ("After the war, Baozi vanished, along with a\nnumber of valuables belonging to the Order\nof Mithras. For years afterward, the Order's\nagents chased rumors of a thread-wielding\nthief across Dagda. They never caught him.\nHe is said to have died old and comfortable,\nhaving bet on the winning side to the end.",
         "战争结束后，豹子消失了，\n米特拉斯修道会的不少宝物也随之不见。\n此后多年，修道会的密探循着传闻，\n在鞑古扎之地追查一个使妖线的盗贼，\n却始终没能抓到他。\n据说他到老都过得舒舒服服，\n直到最后都押对了赢家。"),
 'Day': ("After the war, Dyan returned to Saramis and\nserved his sister as a minister, never again\nseeking the throne. His plans were as\nelaborate as ever, but now they served the\nkingdom. Those who knew him said he had\nproven his sister right after all.",
         "战争结束后，达洋回到萨拉弥斯，\n以臣子身份辅佐姐姐，\n再也没有觊觎王位。\n他的计划依旧缜密周详，\n只不过如今都是为了王国。\n认识他的人都说，\n他终究证明了姐姐没有饶错人。"),
 'Orp': ("After the war, Orpheus returned to Solomon,\nwhich he now kept alongside Anatolia rather\nthan alone. He spent his mornings watching\nthe sky, as he always had. Visitors to\nSolomon in later ages told of a gentle keeper\nwho greeted them, and who never seemed to\ngrow any older.",
         "战争结束后，奥尔菲乌斯回到了索罗门。\n如今他不再独自守望，\n而是与爱娜特莉亚一同看守那里。\n他依旧每天清晨仰望天空。\n后世造访索罗门的人们都说，\n那里有一位温和的看守者迎接他们，\n而他似乎从来不会老去。"),
 'Fot': ("When the war ended, Fortuna withdrew from\nthe sight of mortals. The temples raised in\nher name stood empty, yet good fortune never\nseemed to leave the land of Dagda. Those\nwho strove hardest were said to be the\nluckiest, and it became a saying that the\ngoddess still danced for anyone who tried.",
         "战争结束后，芙托娜从凡人眼前消失了。\n以她之名修建的神殿虽然无人主持，\n好运却似乎从未离开鞑古扎之地。\n人们常说，越是努力的人运气越好，\n后来甚至流传出这样一句话：\n“女神依然在为努力的人起舞。”"),
 'Sol': ("After the war, Solel returned to Dagsion and\nresumed his place as host of the Heroic\nGames. He added a new prize to the games:\nthe chance to cross lances with the Sunbearer\nhimself. Many tried. According to the\narena's records, none ever won.",
         "战争结束后，索雷尔回到鞑古席翁，\n继续主持大剑斗祭。\n他为大剑斗祭增设了一项新的奖赏：\n与太阳神本人以长枪交手的机会。\n挑战者络绎不绝，但据斗技场的记录，\n从未有人获胜。"),
 'Lyr': ("After the war, Lyrah set aside the name of\nRaksha and the Order she had led. What became\nof her is not recorded. Travelers spoke of\na woman who appeared at festivals across\nDagda, sampling the rarest delicacies, and\nwho vanished whenever anyone asked her name.",
         "战争结束后，莱菈舍弃了拉苦裟之名，\n也离开了她曾领导的修道会。\n她此后的下落并无记载。\n只有旅人们说，鞑古扎各地的祭典上\n常出现一位品尝稀有珍馐的女子，\n每当有人问起她的名字，\n她便会消失不见。"),
 'Mna': ("After the war, Mahna took up her vihuela and\nwandered Dagda once more. The songs she\ncomposed about the war spread to every\ntavern in the land, though each told the\nstory a little differently. When asked which\nversion was true, she would only smile and\nplay another song.",
         "战争结束后，玛娜再次带着比维拉琴\n游历鞑古扎之地。\n她以这场战争为题创作的歌曲\n传遍了各地的酒馆，\n但每一首讲述的故事都略有不同。\n每当有人问起哪个版本才是真的，\n她只是笑一笑，再弹起另一首曲子。"),
 'Ann': ("After the war, Anna returned to Solel's temple\nand to the business of the Heroic Games. Under\nher management the games drew larger crowds\nthan ever, and the souvenir stalls turned a\nhandsome profit. The temple's records note\nthat its finances were never healthier, and\nthat no one ever quite knew how.",
         "战争结束后，安娜回到索雷尔神殿，\n继续负责大剑斗祭的运营工作。\n在她的管理下，大剑斗祭的观众\n比以往任何时候都多，\n纪念品摊位也赚得盆满钵满。\n据神殿的记录，神殿的财政从未如此宽裕，\n却没人说得清她是怎么做到的。"),
 'Cle': ("After the war, Cleobulus chose to remain in\nDagda rather than return to Thales. He\nopened a bathhouse in Dagsion, famous for\nits scented oils and its owner's endless\ncomplaints. Its patrons agreed the baths\nwere the finest in the land, and the owner's\ncompany the hardest to endure.",
         "战争结束后，克雷欧布洛斯选择留在\n鞑古扎之地，没有回到塔烈斯身边。\n他在鞑古席翁开了一家浴场，\n以香油和店主没完没了的牢骚闻名。\n客人们一致认为，那里的浴池\n是全国最好的，而店主却是最难忍受的。"),
 'Mys': ("After the war, Myson remained in Dagda and\ndevoted himself to quiet study. His careful\nnotes on the land's birds, beasts, and magic\nfilled dozens of volumes. He never returned\nbeneath Fódlan. Scholars who later found his\nnotes were astonished to learn their author\nhad once been sent to Dagda as an agent.",
         "战争结束后，谬森留在鞑古扎之地，\n潜心于安静的研究。\n他对这片土地上的鸟兽与魔法\n所作的周密笔记，写满了几十册。\n他再也没有回到芙朵拉的地底。\n后来发现这些笔记的学者们得知，\n作者曾是被派往鞑古扎的密探，无不惊讶。"),
}
for k, (en, cn) in T.items():
    assert max(map(len, en.split('\n'))) <= 46 and len(en.split('\n')) <= 12, (k, [len(x) for x in en.split('\n')])
    assert max(map(len, cn.split('\n'))) <= 20 and len(cn.split('\n')) <= 12 and not any('a' <= c.lower() <= 'z' for c in cn), (k, [len(x) for x in cn.split('\n')])
# ---------------- Ending.bin
os.makedirs(R + 'GameData', exist_ok=True)
K = IsFile(open(VG, 'rb').read())
def inst():
    S = Schema(K); x = [x for x in S.inst if x['name'] == '後日談_表示順'][0]; return x, S.types[x['type']]
x, t = inst(); rs = t['rs']; assert rs == 48 and x['count'] == 63
rows = lambda: [cell(K, x['rows'] + rs * r, t['fields'][0]) for r in range(x['count'])]
cur = rows(); assert not set(NEW) & set(cur)
at = x['rows'] + rs * (cur.index('PID_コウカ') + 1); src = x['rows'] + rs * cur.index('PID_コウカ')
lab_rows = {l[0] for l in K.labels}
K.insert(at, rs * len(NEW)); x, t = inst()
src_b = bytes(K.data[src:src + rs]); src_p = {r: K.ptr[src + r] for r in range(0, rs, 8) if src + r in K.ptr}
for j, pid in enumerate(NEW):
    o = at + rs * j; K.data[o:o + rs] = src_b
    for r, v in src_p.items(): K.ptr[o + r] = v; K.slot_order.append(o + r)
    K.ptr.pop(o + 32, None); K.set_ptr(o + 32, ('s', pid))
    if src in lab_rows: K.labels.append([o, pid])
K.labels.sort(key=lambda l: l[0])
cnt = 63 + len(NEW); struct.pack_into('<H', K.data, x['at'] + 0x12, cnt)
gid = max(struct.unpack_from('<H', K.data, x['rows'] + rs * r + 0x16)[0] for r in range(cnt))
for r in range(cnt):
    o = x['rows'] + rs * r; struct.pack_into('<H', K.data, o + 0x10, r)
for j in range(len(NEW)): struct.pack_into('<H', K.data, at + rs * j + 0x16, gid + 1 + j)
open(R + 'GameData/Ending.bin', 'wb').write(K.encode())
# check
K = IsFile(open(R + 'GameData/Ending.bin', 'rb').read()); KV = IsFile(open(VG, 'rb').read()); S, SV = Schema(K), Schema(KV)
for a, b in zip(S.inst, SV.inst):
    ta, tb = S.types[a['type']], SV.types[b['type']]
    A = [[cell(K, a['rows'] + ta['rs'] * r, f) for f in ta['fields']] for r in range(a['count'])]
    B = [[cell(KV, b['rows'] + tb['rs'] * r, f) for f in tb['fields']] for r in range(b['count'])]
    if a['name'] == '後日談_表示順':
        i0 = [q[0] for q in B].index('PID_コウカ') + 1
        assert A == B[:i0] + [[p, '喜び'] for p in NEW] + B[i0:], a['name']
        idx = [struct.unpack_from('<H', K.data, a['rows'] + ta['rs'] * r + 0x10)[0] for r in range(a['count'])]; assert idx == list(range(a['count']))
        ids = [struct.unpack_from('<H', K.data, a['rows'] + ta['rs'] * r + 0x16)[0] for r in range(a['count'])]; assert len(set(ids)) == len(ids)
    else: assert A == B, a['name']
print('Ending.bin order', len(A) if False else cnt)
# ---------------- Ending.msbt
from sk import SK
P = SK(R + 'GameData/Person.bin'); IDN = {k: P.get(k, 1) for k in NEW}
C = zstandard.ZstdCompressor(level=19)
for li, lang in enumerate(('USen', 'CNzh')):
    M, _ = msbtx.load(VM % lang); n0 = set(M.labels)
    for pid in NEW:
        idn = IDN[pid]; lb = 'MID_END_Solo_Living_%s_001' % idn
        if idn in T:
            tx = (T[idn][li] + '\0').encode()
            if lb in M.labels:
                assert not bytes(M.texts[M.labels[lb]]).strip(b'\0'), lb; M.texts[M.labels[lb]] = tx
            else: M.add(lb, tx, 'MID_END_Solo_Living_Kai_002')
        else: assert lb in M.labels and bytes(M.texts[M.labels[lb]]).strip(b'\0'), lb
    os.makedirs(R + 'Msg/' + lang, exist_ok=True); open(R + 'Msg/%s/Ending.msbt.zst' % lang, 'wb').write(C.compress(M.encode()))
    M2, _ = msbtx.load(R + 'Msg/%s/Ending.msbt.zst' % lang); MV, _ = msbtx.load(VM % lang)
    ch = [l for l in MV.labels if bytes(M2.texts[M2.labels[l]]) != bytes(MV.texts[MV.labels[l]])]
    added = set(M2.labels) - set(MV.labels)
    assert sorted(ch) == sorted('MID_END_Solo_Living_%s_001' % i for i in ('Gra', 'Cle', 'Mys', 'Ann')), ch
    assert sorted(added) == sorted('MID_END_Solo_Living_%s_001' % i for i in T if i not in ('Gra', 'Cle', 'Mys', 'Ann')), added
    print(lang, 'filled', len(ch), 'added', len(added), 'labels', len(M2.labels))
print('ok')
