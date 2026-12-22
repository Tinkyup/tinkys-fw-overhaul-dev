"""Owner 2026-12-22: "only change the unit stats, not combat stats for now. for unit stats change to a % increase , propose the %", then
"approve" on the listed proposal (155 abilities): every ability, art, command and effect that gave a flat bonus to HP, Str, Mag, Dex, Spd,
Lck, Def, Res or Cha now gives a % of the unit's own stat. Mov, Bld, Vis and all combat stats stay as they were.
Proposal: +1 3%, +2 5%, +3 8%, +4 10%, +5 12%, +6 15%, +7 18%, +8/+9 20%, +10 25%, +12/+15 30%; max HP 1% per point; all-stat dances
10/15/20% HP included; stacking ones 3-7% per stack, 5 stacks.
Data: flat field (HP..Cha, s16) -> 0 and the multiplier of the same stat (float, field + 11) -> 1 + pct / 100. Stacking rows: 重複数 5, so
that stack_pct_code.py multiplies the % by the stacks (its gate) and min_one_code.py gives at least +1 per stack. Traced in main.mem:
0x902540 sums only rows with タイミング 2 (ldrb [skill,#0x73]; cmp #2), through 0x903520; no other code reads the flat Mag field.
So SID_[e]FW_HongHua_mag (Two Hearts, タイミング 4) never gave its Mag: it becomes a timing-2 row with the own-HP condition of
SID_[e]FW_Myson_lastword (its second condition, own strike count 1026 >= 1, only exists in combat).
Text (USen, CNzh and any other language in the tree): the value tags keep plain numbers (引数0) and '%' is added after the tag; labels with
the number typed in get the new number. Status labels shared with rows that stay flat get a % copy (MSID_H_FW_RP_*). "Str +2" and the like
take their number from 引数, now MID_FW_SkillPct_*. hidden_display_data.py carries the same texts for the six hidden abilities.
Usage: unit_pct_data.py [romfs folder] [--backup folder]. Default: the 131072 source tree. The same rows are in the native 1.2 Skill.bin.
Backups bak_unitpct/ (first run). In place, idempotent: every cell must hold the old or the new value."""
import sys, os, re, struct, shutil, textwrap, glob, zstandard
sys.path[:0] = ['/home/claude', '/home/claude/work72', '/home/claude/gd', '/home/claude/p1rec']
import msbtx
from sk import SK

av = sys.argv[1:]
BK = '/home/claude/p1rec/bak_unitpct/'
if '--backup' in av: i = av.index('--backup'); BK = os.path.join(av[i + 1], ''); del av[i:i + 2]
R = os.path.join(av[0], '') if av else '/home/claude/out143/04007EF01F8AE000/Mods/romfs/'
# effect row: {stat field: (flat before, % now)}
ROWS = {
 'SID_重装戦闘術': {'技': (8, 20)}, 'SID_重装戦闘術＋': {'技': (15, 30)}, 'SID_攻撃の基本': {'力': (3, 8)}, 'SID_[e]結界[魔防＋３]': {'魔防': (5, 12)},
 'SID_[e]瞬転[効果]': {'守備': (5, 12)}, 'SID_体力の強化': {'HP': (5, 5)}, 'SID_防衛の基本': {'守備': (3, 8)}, 'SID_神装': {'魔防': (15, 30)},
 'SID_FW_神力の覚醒_習得': {'力': (5, 12), '魔力': (5, 12), '技': (5, 12), '速さ': (5, 12), '幸運': (5, 12), '守備': (5, 12), '魔防': (5, 12)},
 'SID_神舞': {'魅力': (15, 30)}, 'SID_神技': {'技': (15, 30)}, 'SID_戦神': {'速さ': (15, 30)}, 'SID_神法': {'魔力': (15, 30)}, 'SID_武神': {'力': (15, 30)},
 'SID_神壁': {'守備': (15, 30)}, 'SID_神命': {'幸運': (15, 30)}, 'SID_狩猟の基本': {'技': (2, 5), '速さ': (2, 5)}, 'SID_魔力＋２': {'魔力': (2, 5)},
 'SID_魔術の基本': {'魔力': (2, 5), '魔防': (2, 5)}, 'SID_HP＋１０': {'HP': (10, 10)}, 'SID_攻勢の基本': {'力': (2, 5), '魔力': (2, 5)}, 'SID_信仰心': {'幸運': (5, 12)},
 'SID_天馬の寵愛': {'魔防': (5, 12)}, 'SID_魔防＋２': {'魔防': (2, 5)}, 'SID_魔防＋５': {'魔防': (5, 12)}, 'SID_魔防＋７': {'魔防': (7, 18)}, 'SID_抵抗魔装': {'魔防': (8, 20)},
 'SID_抵抗魔装＋': {'魔防': (15, 30)}, 'SID_速さ＋２': {'速さ': (2, 5)}, 'SID_力＋３': {'力': (3, 8)}, 'SID_[e]強戦士の血[剣]': {'速さ': (2, 5)},
 'SID_[e]強戦士の血[槍]': {'技': (2, 5)}, 'SID_[e]強戦士の血[斧]': {'力': (2, 5)}, 'SID_[e]強戦士の血[弓]': {'技': (2, 5)}, 'SID_[e]強戦士の血[格闘]': {'力': (2, 5)},
 'SID_[e]強戦士の血[黒魔]': {'魔力': (2, 5)}, 'SID_[e]強戦士の血[白魔]': {'魔防': (2, 5)}, 'SID_[e]強戦士の血＋[剣]': {'技': (2, 5), '速さ': (2, 5)},
 'SID_[e]強戦士の血＋[槍]': {'技': (2, 5), '守備': (2, 5)}, 'SID_[e]強戦士の血＋[斧]': {'力': (2, 5), '守備': (2, 5)}, 'SID_[e]強戦士の血＋[弓]': {'力': (2, 5), '技': (2, 5)},
 'SID_[e]強戦士の血＋[格闘]': {'力': (2, 5), '速さ': (2, 5)}, 'SID_[e]強戦士の血＋[黒魔]': {'魔力': (2, 5), '魔防': (2, 5)},
 'SID_[e]強戦士の血＋[白魔]': {'魔力': (2, 5), '魔防': (2, 5)}, 'SID_[e]注意喚起[効果]': {'速さ': (2, 5)}, 'SID_[e]注意喚起＋[効果]': {'速さ': (4, 10)},
 'SID_魅力の効能': {'魅力': (9, 20)}, 'SID_魅力の効能＋': {'魅力': (12, 30)}, 'SID_守備の効能': {'守備': (3, 8)}, 'SID_守備の効能＋': {'守備': (6, 15)}, 'SID_技の効能': {'技': (3, 8)},
 'SID_技の効能＋': {'技': (6, 15)}, 'SID_生命力の効能': {'HP': (3, 3)}, 'SID_生命力の効能＋': {'HP': (6, 6)}, 'SID_幸運の効能': {'幸運': (3, 8)}, 'SID_幸運の効能＋': {'幸運': (6, 15)},
 'SID_魔力の効能': {'魔力': (3, 8)}, 'SID_魔力の効能＋': {'魔力': (6, 15)}, 'SID_魔防の効能': {'魔防': (3, 8)}, 'SID_魔防の効能＋': {'魔防': (6, 15)}, 'SID_速さの効能': {'速さ': (3, 8)},
 'SID_速さの効能＋': {'速さ': (6, 15)}, 'SID_力の効能': {'力': (3, 8)}, 'SID_力の効能＋': {'力': (6, 15)}, 'SID_[e]冷狂の歌[強化]': {'守備': (4, 10), '魔防': (4, 10)},
 'SID_[e]SC00_05_冷狂の歌[強化]': {'守備': (10, 25), '魔防': (10, 25)}, 'SID_[e]冷狂の歌＋[強化]': {'守備': (7, 18), '魔防': (7, 18)},
 'SID_[e]冷狂の歌＋＋[強化]': {'守備': (10, 25), '魔防': (10, 25)}, 'SID_[e]熱狂の歌[強化]': {'力': (4, 10), '魔力': (4, 10)},
 'SID_[e]熱狂の歌＋[強化]': {'力': (7, 18), '魔力': (7, 18)}, 'SID_[e]熱狂の歌＋＋[強化]': {'力': (10, 25), '魔力': (10, 25)},
 'SID_FW_cls_ハイエピタフ': {'魔力': (2, 5), '技': (2, 5)}, 'SID_FW_cls_ザ・ブレイド': {'力': (3, 8)}, 'SID_守備＋５[潜在]': {'守備': (5, 12)},
 'SID_神力の覚醒': {'力': (5, 12), '魔力': (5, 12), '技': (5, 12), '速さ': (5, 12), '幸運': (5, 12), '守備': (5, 12), '魔防': (5, 12)},
 'SID_FW_cls_覚者': {'魔力': (2, 5), '速さ': (2, 5), '魔防': (2, 5)}, 'SID_FW_cls_シドー': {'速さ': (2, 5)}, 'SID_[e]FW_ucls_ソレル[h]': {'魔防': (3, 8)},
 'SID_[e]FW_ucls_ダヤン': {'技': (3, 8)}, 'SID_スピードモード': {'速さ': (5, 12)}, 'SID_[e]FW_ucls_イシュマール[h]': {'魔防': (3, 8)}, 'SID_FW_cls_バイヴ・カハ': {'魔力': (2, 5)},
 'SID_FW_cls_ヴァルキュリウム': {'魔力': (2, 5), '速さ': (2, 5)}, 'SID_FW_ucls_ミュソン[h]': {'魔防': (3, 8)}, 'SID_速さ＋３[潜在]': {'速さ': (3, 8)},
 'SID_FW_cls_戦車兵': {'力': (2, 5), '守備': (2, 5)}, 'SID_[e]戦刃の一撃[効果]': {'技': (2, 5)}, 'SID_[e]戦刃の一撃＋[効果]': {'技': (2, 5)},
 'SID_[e]ビートアップ[効果]': {'速さ': (1, 4)}, 'SID_[e]ビートアップ＋[効果]': {'速さ': (2, 5)}, 'SID_[e]助太刀[効果]': {'守備': (3, 8)},
 'SID_[e]FW_P_助太刀[効果]': {'守備': (5, 12), '魔防': (5, 12)}, 'SID_[e]クロスワイズ[効果]': {'技': (2, 5)}, 'SID_[e]クロスワイズ＋[効果]': {'技': (2, 5)},
 'SID_[e]特別な踊り[効果]': {'技': (5, 12), '速さ': (5, 12)},
 'SID_[e]特別な踊り（個人）[効果]': {'HP': (4, 10), '力': (4, 10), '魔力': (4, 10), '技': (4, 10), '速さ': (4, 10), '幸運': (4, 10), '守備': (4, 10), '魔防': (4, 10), '魅力': (4, 10)},
 'SID_部族の守り歌[値]': {'守備': (10, 25)}, 'SID_[e]守備の構え[効果]': {'守備': (3, 8)}, 'SID_[e]レイジアップ[効果]': {'力': (1, 3)}, 'SID_[e]レイジアップ＋[効果]': {'力': (1, 3)},
 'SID_[e]防衛指揮[効果]': {'守備': (2, 5)}, 'SID_[e]防衛指揮＋[効果]': {'守備': (3, 8)}, 'SID_[e]防衛指揮＋＋[効果]': {'守備': (5, 12)}, 'SID_[e]技術指揮[効果]': {'技': (2, 5)},
 'SID_[e]技術指揮＋[効果]': {'技': (3, 8)}, 'SID_[e]技術指揮＋＋[効果]': {'技': (5, 12)}, 'SID_[e]命運指揮[効果]': {'幸運': (2, 5)}, 'SID_[e]命運指揮＋[効果]': {'幸運': (3, 8)},
 'SID_[e]命運指揮＋＋[効果]': {'幸運': (5, 12)}, 'SID_[e]魔法指揮[効果]': {'魔力': (2, 5), '魔防': (2, 5)}, 'SID_[e]魔法指揮＋[効果]': {'魔力': (3, 8), '魔防': (3, 8)},
 'SID_[e]魔法指揮＋＋[効果]': {'魔力': (5, 12), '魔防': (5, 12)}, 'SID_[e]攻速指揮[効果]': {'速さ': (2, 5)}, 'SID_[e]攻速指揮＋[効果]': {'速さ': (3, 8)},
 'SID_[e]攻速指揮＋＋[効果]': {'速さ': (5, 12)}, 'SID_[e]攻勢指揮[効果]': {'力': (2, 5)}, 'SID_[e]攻勢指揮＋[効果]': {'力': (3, 8)}, 'SID_[e]攻勢指揮＋＋[効果]': {'力': (5, 12)},
 'SID_部族の祈り歌[値]': {'魔防': (10, 25)}, 'SID_[e]魔盾の構え[効果]': {'魔防': (3, 8)}, 'SID_[e]奪運[効果]': {'幸運': (2, 5)}, 'SID_[e]静心の呪歌[効果]': {'魔防': (3, 8)},
 'SID_[e]勇気の呪歌[効果]': {'技': (3, 8), '速さ': (3, 8)}, 'SID_[e]情動の呪歌[効果]': {'力': (2, 5)}, 'SID_[e]FW_Ultand': {'魔防': (5, 12)},
 'SID_[e]FW_Aurora_with_Ultand': {'魔防': (5, 12)}, 'SID_[e]FW_Talimun[e]': {'幸運': (5, 12)},
 'SID_[e]FW_Orchel': {'力': (5, 12), '魔力': (5, 12), '守備': (5, 12), '魔防': (5, 12)}, 'SID_[e]FW_Lyrah_veil[s]': {'魔力': (4, 10), '魔防': (4, 10)},
 'SID_[e]FW_HongHua_mag': {'魔力': (4, 10)}, 'SID_[e]突進[効果]': {'守備': (10, 25)}, 'SID_共なる奇跡': {'幸運': (3, 8)}, 'SID_共なる奇跡＋': {'幸運': (5, 12)},
 'SID_FW_学頭[h]': {'魔力': (5, 12)}, 'SID_守備＋２': {'守備': (2, 5)}, 'SID_[e]大魔結界（改）[魔防]': {'魔防': (3, 8)}, 'SID_[e]大魔結界（極）[魔防]': {'魔防': (5, 12)},
 'SID_[e]特別な踊り（個人改）[効果]': {'HP': (6, 15), '力': (6, 15), '魔力': (6, 15), '技': (6, 15), '速さ': (6, 15), '幸運': (6, 15), '守備': (6, 15), '魔防': (6, 15), '魅力': (6, 15)},
 'SID_[e]特別な踊り（個人極）[効果]': {'HP': (8, 20), '力': (8, 20), '魔力': (8, 20), '技': (8, 20), '速さ': (8, 20), '幸運': (8, 20), '守備': (8, 20), '魔防': (8, 20), '魅力': (8, 20)},
 'SID_強弓使い': {'力': (3, 8)}, 'SID_重量級の戦士': {'守備': (2, 5)}, 'SID_暴れ斧': {'力': (3, 8)}, 'SID_HP＋５': {'HP': (5, 5)}, 'SID_FW_P_怪力': {'力': (3, 8)},
 'SID_[e]FW_P_鋼玉の守護[守備]': {'守備': (5, 12)}, 'SID_[e]FW_P_大魔結界[魔防]': {'魔防': (5, 12)}, 'SID_FW_P_強弓使い': {'力': (7, 18)},
 'SID_FW_P_重量級の戦士': {'守備': (5, 12)}, 'SID_FW_P_暴れ斧': {'力': (7, 18)}, 'SID_FW_P_冒険王の英運': {'幸運': (10, 25)}, 'SID_[e]冒険王の英運＋[効果]': {'幸運': (5, 12)},
 'SID_[e]FW_P_学頭[h]': {'魔力': (10, 25), '魔防': (5, 12)}, 'SID_FW_P_朱き魔力': {'魔力': (5, 12)}, 'SID_[e]入れ知恵[効果]': {'技': (3, 8)}, 'SID_機械の体': {'守備': (5, 12)},
 'SID_機械の体＋': {'技': (10, 25), '守備': (5, 12)}, 'SID_[e]銀の精神[効果]': {'守備': (1, 5)}, 'SID_[e]銀の精神（改）[効果]': {'守備': (1, 6)},
 'SID_[e]銀の精神（極）[効果]': {'守備': (2, 7)}, 'SID_力＋２': {'力': (2, 5)}, 'SID_[e]鋼玉の守護（改）[守備]': {'守備': (3, 8)}, 'SID_[e]鋼玉の守護（極）[守備]': {'守備': (5, 12)},
 'SID_冒険王の英運': {'幸運': (3, 8)},}
# value tags: row: (引数0 before, now)
ARGS = {
 'SID_重装戦闘術': (['+8'], ['+20']), 'SID_重装戦闘術＋': (['+15'], ['+30']), 'SID_攻撃の基本': (['+3'], ['+8']), 'SID_結界': (['+5'], ['+12']),
 'SID_体力の強化': (['+5'], ['+5']), 'SID_防衛の基本': (['+3'], ['+8']), 'SID_神装': (['+15'], ['+30']), 'SID_FW_神力の覚醒_習得': (['+5'], ['+12']),
 'SID_神舞': (['+15'], ['+30']), 'SID_神技': (['+15'], ['+30']), 'SID_戦神': (['+15'], ['+30']), 'SID_神法': (['+15'], ['+30']), 'SID_武神': (['+15'], ['+30']),
 'SID_神壁': (['+15'], ['+30']), 'SID_神命': (['+15'], ['+30']), 'SID_狩猟の基本': (['+2'], ['+5']), 'SID_魔力＋２': (['+2'], ['+5']),
 'SID_魔術の基本': (['+2'], ['+5']), 'SID_HP＋１０': (['+10'], ['+10']), 'SID_攻勢の基本': (['+2'], ['+5']), 'SID_信仰心': (['+5'], ['+12']),
 'SID_天馬の寵愛': (['+5'], ['+12']), 'SID_魔防＋２': (['+2'], ['+5']), 'SID_魔防＋５': (['+5'], ['+12']), 'SID_魔防＋７': (['+7'], ['+18']),
 'SID_抵抗魔装': (['+8'], ['+20']), 'SID_抵抗魔装＋': (['+15'], ['+30']), 'SID_速さ＋２': (['+2'], ['+5']), 'SID_特別な踊り': (['+5'], ['+12']),
 'SID_力＋３': (['+3'], ['+8']), 'SID_注意喚起': (['+2'], ['+5']), 'SID_注意喚起＋': (['+4'], ['+10']), 'SID_魅力の効能': (['+9'], ['+20']),
 'SID_魅力の効能＋': (['+12'], ['+30']), 'SID_守備の効能': (['+3'], ['+8']), 'SID_守備の効能＋': (['+6'], ['+15']), 'SID_技の効能': (['+3'], ['+8']),
 'SID_技の効能＋': (['+6'], ['+15']), 'SID_生命力の効能': (['+3'], ['+3']), 'SID_生命力の効能＋': (['+6'], ['+6']), 'SID_幸運の効能': (['+3'], ['+8']),
 'SID_幸運の効能＋': (['+6'], ['+15']), 'SID_魔力の効能': (['+3'], ['+8']), 'SID_魔力の効能＋': (['+6'], ['+15']), 'SID_魔防の効能': (['+3'], ['+8']),
 'SID_魔防の効能＋': (['+6'], ['+15']), 'SID_速さの効能': (['+3'], ['+8']), 'SID_速さの効能＋': (['+6'], ['+15']), 'SID_力の効能': (['+3'], ['+8']),
 'SID_力の効能＋': (['+6'], ['+15']), 'SID_冷狂の歌': (['+4'], ['+10']), 'SID_冷狂の歌（バースト）': (['+4'], ['+10']), 'SID_SC14_14_冷狂の歌': (['+4'], ['+10']),
 'SID_SC00_05_冷狂の歌': (['+10'], ['+25']), 'SID_冷狂の歌＋': (['+7'], ['+18']), 'SID_冷狂の歌＋（バースト）': (['+7'], ['+18']), 'SID_冷狂の歌＋＋': (['+10'], ['+25']),
 'SID_冷狂の歌＋＋（バースト）': (['+10'], ['+25']), 'SID_熱狂の歌': (['+4'], ['+10']), 'SID_熱狂の歌（バースト）': (['+4'], ['+10']), 'SID_SC14_14_熱狂の歌': (['+4'], ['+10']),
 'SID_熱狂の歌＋': (['+7'], ['+18']), 'SID_熱狂の歌＋（バースト）': (['+7'], ['+18']), 'SID_熱狂の歌＋＋': (['+10', '+1'], ['+25', '+1']),
 'SID_熱狂の歌＋＋（バースト）': (['+10', '+1'], ['+25', '+1']), 'SID_守備＋５[潜在]': (['+5'], ['+12']), 'SID_神力の覚醒': (['+5'], ['+12']),
 'SID_スピードモード': (['+5', '+2'], ['+12', '+2']), 'SID_速さ＋３[潜在]': (['+3'], ['+8']), 'SID_戦刃の一撃': (['+2', '+10'], ['+5', '+25']),
 'SID_戦刃の一撃＋': (['+2', '+10'], ['+5', '+25']), 'SID_ビートアップ': (['+1', '+10'], ['+4', '+20']), 'SID_ビートアップ＋': (['+2', '+10'], ['+5', '+25']),
 'SID_クロスワイズ': (['+2', '+10'], ['+5', '+25']), 'SID_クロスワイズ＋': (['+2', '+10'], ['+5', '+25']), 'SID_部族の守り歌': (['+10'], ['+25']),
 'SID_FW_守りの歌': (['+10'], ['+25']), 'SID_守備の構え': (['+3', '-10'], ['+8', '-10']), 'SID_レイジアップ': (['+1', '+5'], ['+3', '+15']),
 'SID_レイジアップ＋': (['+1', '+5'], ['+3', '+15']), 'SID_防衛指揮': (['+2'], ['+5']), 'SID_防衛指揮＋': (['+3'], ['+8']), 'SID_防衛指揮＋＋': (['+5'], ['+12']),
 'SID_技術指揮': (['+2'], ['+5']), 'SID_技術指揮＋': (['+3'], ['+8']), 'SID_技術指揮＋＋': (['+5'], ['+12']), 'SID_命運指揮': (['+2'], ['+5']),
 'SID_命運指揮＋': (['+3'], ['+8']), 'SID_命運指揮＋＋': (['+5'], ['+12']), 'SID_魔法指揮': (['+2'], ['+5']), 'SID_魔法指揮＋': (['+3'], ['+8']),
 'SID_魔法指揮＋＋': (['+5'], ['+12']), 'SID_攻速指揮': (['+2'], ['+5']), 'SID_攻速指揮＋': (['+3'], ['+8']), 'SID_攻速指揮＋＋': (['+5'], ['+12']),
 'SID_攻勢指揮': (['+2'], ['+5']), 'SID_攻勢指揮＋': (['+3'], ['+8']), 'SID_攻勢指揮＋＋': (['+5'], ['+12']), 'SID_部族の祈り歌': (['+10'], ['+25']),
 'SID_FW_祈りの歌': (['+10'], ['+25']), 'SID_魔盾の構え': (['+3', '-10'], ['+8', '-10']), 'SID_奪運': (['+2', '+10'], ['+5', '+25']),
 'SID_奪運[＋１]': (['+2', '+10'], ['+5', '+25']), 'SID_奪運[＋２]': (['+2', '+10'], ['+5', '+25']), 'SID_奪運[＋３]': (['+2', '+10'], ['+5', '+25']),
 'SID_静心の呪歌': (['+3'], ['+8']), 'SID_勇気の呪歌': (['+3'], ['+8']), 'SID_情動の呪歌': (['+2'], ['+5']), 'SID_突進（味方）': (['+10'], ['+25']),
 'SID_FW_突進（騎馬）': (['+10'], ['+25']), 'SID_共なる奇跡': (['+3'], ['+8']), 'SID_共なる奇跡＋': (['+5'], ['+12']), 'SID_助太刀': (['+3'], ['+8']),
 'SID_助太刀＋': (['+3'], ['+8']), 'SID_守備＋２': (['+2'], ['+5']), 'SID_強弓使い': (['+3'], ['+8']), 'SID_暴れ斧': (['+3'], ['+8']), 'SID_HP＋５': (['+5'], ['+5']),
 'SID_入れ知恵': (['+3'], ['+8']), 'SID_機械の体': (['+5'], ['+12']), 'SID_機械の体＋': (['+5', '+10'], ['+12', '+25']), 'SID_銀の精神': (['+1', '+10'], ['+5', '+25']),
 'SID_銀の精神＋': (['+1', '+15'], ['+6', '+30']), 'SID_銀の精神＋＋': (['+2', '+16'], ['+7', '+35']), 'SID_力＋２': (['+2'], ['+5']),
 'SID_冒険王の英運': (['+3'], ['+8']), 'SID_冒険王の英運＋': (['+5'], ['+12']), 'SID_[e]結界[魔防＋３]': (['+5'], ['+12']), 'SID_[e]瞬転[効果]': (['+5'], ['+12']),
 'SID_[e]注意喚起[効果]': (['+2'], ['+5']), 'SID_[e]注意喚起＋[効果]': (['+4'], ['+10']), 'SID_[e]冷狂の歌[強化]': (['+4'], ['+10']),
 'SID_[e]SC00_05_冷狂の歌[強化]': (['+10'], ['+25']), 'SID_[e]冷狂の歌＋[強化]': (['+7'], ['+18']), 'SID_[e]冷狂の歌＋＋[強化]': (['+10'], ['+25']),
 'SID_[e]熱狂の歌[強化]': (['+4'], ['+10']), 'SID_[e]熱狂の歌＋[強化]': (['+7'], ['+18']), 'SID_[e]熱狂の歌＋＋[強化]': (['+10'], ['+25']),
 'SID_[e]戦刃の一撃[効果]': (['+2'], ['+5']), 'SID_[e]戦刃の一撃＋[効果]': (['+2'], ['+5']), 'SID_[e]ビートアップ[効果]': (['+1'], ['+4']),
 'SID_[e]ビートアップ＋[効果]': (['+2'], ['+5']), 'SID_[e]助太刀[効果]': (['+3'], ['+8']), 'SID_[e]クロスワイズ[効果]': (['+2'], ['+5']),
 'SID_[e]クロスワイズ＋[効果]': (['+2'], ['+5']), 'SID_[e]特別な踊り[効果]': (['+5'], ['+12']), 'SID_[e]特別な踊り（個人）[効果]': (['+10'], ['+10']),
 'SID_部族の守り歌[値]': (['+10'], ['+25']), 'SID_[e]守備の構え[効果]': (['+3', '-10'], ['+8', '-10']), 'SID_[e]レイジアップ[効果]': (['+1'], ['+3']),
 'SID_[e]レイジアップ＋[効果]': (['+1'], ['+3']), 'SID_[e]防衛指揮[効果]': (['+2'], ['+5']), 'SID_[e]防衛指揮＋[効果]': (['+3'], ['+8']),
 'SID_[e]防衛指揮＋＋[効果]': (['+5'], ['+12']), 'SID_[e]技術指揮[効果]': (['+2'], ['+5']), 'SID_[e]技術指揮＋[効果]': (['+3'], ['+8']),
 'SID_[e]技術指揮＋＋[効果]': (['+5'], ['+12']), 'SID_[e]命運指揮[効果]': (['+2'], ['+5']), 'SID_[e]命運指揮＋[効果]': (['+3'], ['+8']),
 'SID_[e]命運指揮＋＋[効果]': (['+5'], ['+12']), 'SID_[e]魔法指揮[効果]': (['+2'], ['+5']), 'SID_[e]魔法指揮＋[効果]': (['+3'], ['+8']),
 'SID_[e]魔法指揮＋＋[効果]': (['+5'], ['+12']), 'SID_[e]攻速指揮[効果]': (['+2'], ['+5']), 'SID_[e]攻速指揮＋[効果]': (['+3'], ['+8']),
 'SID_[e]攻速指揮＋＋[効果]': (['+5'], ['+12']), 'SID_[e]攻勢指揮[効果]': (['+2'], ['+5']), 'SID_[e]攻勢指揮＋[効果]': (['+3'], ['+8']),
 'SID_[e]攻勢指揮＋＋[効果]': (['+5'], ['+12']), 'SID_部族の祈り歌[値]': (['+10'], ['+25']), 'SID_[e]魔盾の構え[効果]': (['+3', '-10'], ['+8', '-10']),
 'SID_[e]奪運[効果]': (['+2'], ['+5']), 'SID_[e]静心の呪歌[効果]': (['+3'], ['+8']), 'SID_[e]勇気の呪歌[効果]': (['+3'], ['+8']), 'SID_[e]情動の呪歌[効果]': (['+2'], ['+5']),
 'SID_[e]突進[効果]': (['+10'], ['+25']), 'SID_[e]特別な踊り（個人改）[効果]': (['+5'], ['+15']), 'SID_[e]特別な踊り（個人極）[効果]': (['+10'], ['+20']),
 'SID_[e]冒険王の英運＋[効果]': (['+5'], ['+12']), 'SID_[e]入れ知恵[効果]': (['+3'], ['+8']), 'SID_[e]銀の精神[効果]': (['+1'], ['+5']),
 'SID_[e]銀の精神（改）[効果]': (['+1'], ['+6']), 'SID_[e]銀の精神（極）[効果]': (['+2'], ['+7']), 'SID_部族の祈り歌[効果]': (['+10'], ['+25']),
 'SID_部族の守り歌[効果]': (['+10'], ['+25']),}
# help labels with value tags: the tags that are now a %
TAGS = {
 'MSID_H_ArmorCombat': (0,), 'MSID_H_CombatBasics': (0,), 'MSID_H_SacredBarrier': (0,), 'MSID_H_PhysicalStrength': (0,), 'MSID_H_DefenseBasics': (0,),
 'MSID_H_DivineEquipment': (0,), 'MSID_H_DivineAwakening': (0,), 'MSID_H_DivineDance': (0,), 'MSID_H_DivineSkill': (0,), 'MSID_H_DivineBattle': (0,),
 'MSID_H_DivineMagic': (0,), 'MSID_H_DivineForce': (0,), 'MSID_H_DivineShield': (0,), 'MSID_H_DivineLife': (0,), 'MSID_H_HuntingBasics': (0,),
 'MSID_H_EnemyPotential_Mag': (0,), 'MSID_H_MagicBasics': (0,), 'MSID_H_EnemyPotential_HP': (0,), 'MSID_H_AttackBasics': (0,), 'MSID_H_Faith': (0,),
 'MSID_H_PegasusFavor': (0,), 'MSID_H_EnemyPotential_Res': (0,), 'MSID_H_MagicResist': (0,), 'MSID_H_EnemyPotential_Spd': (0,),
 'MSID_H_SpecialDance': (0,), 'MSID_H_EnemyPotential_Str': (0,), 'MSID_H_HeadsUp': (0,), 'MSID_H_CharmEfficacy': (0,), 'MSID_H_DefenseEfficacy': (0,),
 'MSID_H_TechniqueEfficacy': (0,), 'MSID_H_LifeEfficacy': (0,), 'MSID_H_LuckEfficacy': (0,), 'MSID_H_MPowerEfficacy': (0,),
 'MSID_H_MDefenseEfficacy': (0,), 'MSID_H_SpeedEfficacy': (0,), 'MSID_H_PowerEfficacy': (0,), 'MSID_H_FrozenSong': (0,), 'MSID_H_FrozenSong++': (0,),
 'MSID_H_EnthusiasticSong': (0,), 'MSID_H_EnthusiasticSong++': (0,), 'MSID_H_EnemyPotential_Def': (0,), 'MSID_H_SpeedMode': (0,),
 'MSID_H_WildFang': (0, 1), 'MSID_H_BeatUp': (0, 1), 'MSID_H_Crosswise': (0, 1), 'MSID_H_TribalSongD': (0,), 'MSID_H_Guard': (0,),
 'MSID_H_RageUp': (0, 1), 'MSID_H_DefenseCommand': (0,), 'MSID_H_TechnicalCommand': (0,), 'MSID_H_DestinyCommand': (0,), 'MSID_H_MagicCommand': (0,),
 'MSID_H_SpeedCommand': (0,), 'MSID_H_OffensiveCommand': (0,), 'MSID_H_TribalSongM': (0,), 'MSID_H_MagicGuard': (0,), 'MSID_H_LuckSteal': (0, 1),
 'MSID_H_ProtectionSong': (0,), 'MSID_H_CourageSong': (0,), 'MSID_H_EmotionalSong': (0,), 'MSID_H_Rush_P': (0,), 'MSID_H_SharedMiracle': (0,),
 'MSID_H_Backup': (0,), 'MSID_H_StrongArcher': (0,), 'MSID_H_RampageAx': (0,), 'MSID_H_Wisdom': (0,), 'MSID_H_MechanicalBody': (0,),
 'MSID_H_MechanicalBody+': (0, 1), 'MSID_H_SilverSpirit': (0, 1), 'MSID_H_AdventureKing': (0,), 'MSID_H_AdventureKing+': (0,), 'MSID_H_R_Res': (0,),
 'MSID_H_R_Def': (0,), 'MSID_H_R_Spd': (0,), 'MSID_H_R_Def_Res': (0,), 'MSID_H_R_Str_Mag': (0,), 'MSID_H_R_Tec': (0,), 'MSID_H_R_Tec_Spd': (0,),
 'MSID_H_FWMOD_050': (0,), 'MSID_H_R_Def_Avo': (0,), 'MSID_H_R_Str': (0,), 'MSID_H_R_Lck': (0,), 'MSID_H_R_Mag_Res': (0,), 'MSID_H_R_Res_Avo': (0,),}
# of these, status labels also used by rows that stay flat
SHARED = ['MSID_H_R_Res', 'MSID_H_R_Def', 'MSID_H_R_Spd', 'MSID_H_R_Tec', 'MSID_H_R_Str', 'MSID_H_R_Lck']
# help labels with the numbers typed in
LIT = [
 'MSID_H_Flickering', 'MSID_H_FW_Cls_HighSavant', 'MSID_H_FW_Cls_Blade', 'MSID_H_FW_Cls_Awakened', 'MSID_H_FW_Cls_Shido', 'MSID_H_FW_UCls_Sol',
 'MSID_H_FW_UCls_Day', 'MSID_H_FW_UCls_Ism', 'MSID_H_FW_Cls_Badhbh', 'MSID_H_FW_Cls_Valkyrium', 'MSID_H_FW_UCls_Mys', 'MSID_H_FW_Cls_Chariot',
 'MSID_H_FW_Disp_Ultand', 'MSID_H_FW_Disp_Aurora_bond', 'MSID_H_FW_Disp_Talimun', 'MSID_H_FW_Disp_Orchel', 'MSID_H_FW_Disp_Lyrah',
 'MSID_H_FW_Disp_HongHua', 'MSID_H_FW_ChiefScholar', 'MSID_H_FWMOD_068', 'MSID_H_FWMOD_069', 'MSID_H_FWMOD_047', 'MSID_H_FWMOD_048',
 'MSID_H_FWMOD_049', 'MSID_H_FWMOD_036', 'MSID_H_FW_P_Assist', 'MSID_H_FW_P_Blink', 'MSID_H_FW_P_Brawn', 'MSID_H_FW_P_Corundum', 'MSID_H_FW_P_Dilute',
 'MSID_H_FW_P_HeavyBow', 'MSID_H_FW_P_Heavyweight', 'MSID_H_FW_P_Hellbent', 'MSID_H_FW_P_Luck', 'MSID_H_FW_P_Scholar', 'MSID_H_FW_P_ZhuMing',
 'MSID_H_FWMOD_052', 'MSID_H_FWMOD_053',]
# names with the value in them: (引数 before, % now)
NAMES = {
 'SID_魔力＋２': ('MID_SkillPlus_2', 5), 'SID_HP＋１０': ('MID_SkillPlus_10', 10), 'SID_魔防＋２': ('MID_SkillPlus_2', 5), 'SID_魔防＋５': ('MID_SkillPlus_5', 12),
 'SID_魔防＋７': ('MID_SkillPlus_7', 18), 'SID_速さ＋２': ('MID_SkillPlus_2', 5), 'SID_力＋３': ('MID_SkillPlus_3', 8), 'SID_守備＋５[潜在]': ('MID_SkillPlus_5', 12),
 'SID_速さ＋３[潜在]': ('MID_SkillPlus_3', 8), 'SID_守備＋２': ('MID_SkillPlus_2', 5), 'SID_HP＋５': ('MID_SkillPlus_5', 5), 'SID_力＋２': ('MID_SkillPlus_2', 5),}
# stacking rows (the % is per stack, 5 stacks)
STACK = ('SID_[e]銀の精神[効果]', 'SID_[e]銀の精神（改）[効果]', 'SID_[e]銀の精神（極）[効果]', 'SID_[e]レイジアップ[効果]', 'SID_[e]レイジアップ＋[効果]',
         'SID_[e]ビートアップ[効果]', 'SID_[e]ビートアップ＋[効果]', 'SID_[e]クロスワイズ[効果]', 'SID_[e]クロスワイズ＋[効果]', 'SID_[e]奪運[効果]',
         'SID_[e]戦刃の一撃[効果]', 'SID_[e]戦刃の一撃＋[効果]')
HH, HH_LIKE = 'SID_[e]FW_HongHua_mag', 'SID_[e]FW_Myson_lastword'   # timing 4 -> 2, conditions as the existing own-HP stat row
HH_F = ('タイミング', '引数１', '比較', '引数２', '有効行動')
PCT = {1: 3, 2: 5, 3: 8, 4: 10, 5: 12, 6: 15, 7: 18, 8: 20, 9: 20, 10: 25, 12: 30, 15: 30}
CN = {'MSID_H_Flickering': '使用“替换”或“把戏”后，\n防守+12%，回避+30。\n（持续到自己的下一个行动阶段）'}   # one more line, 24 characters at most
ONE = 0x3f800000
bits = lambda p: struct.unpack('<I', struct.pack('<f', 1 + p / 100))[0]
ST_EN = '(?:Str|Mag|Dex|Spd|Lck|Def|Res|Cha)'
ST_CN = '(?:力量|魔力|技巧|速度|幸运|防守|魔防|魅力)'
LIT_EN = re.compile(r'((?<![A-Za-z/])(?:%s(?:/%s)*|all stats ))\+(\d+)(?![\d%%])' % (ST_EN, ST_EN))
LIT_CN = re.compile(r'(%s|所有能力)\+(\d+)(?![\d%%])' % ST_CN)
RP = lambda l: l.replace('MSID_H_R_', 'MSID_H_FW_RP_') if l in SHARED else l

def tag_pct(b, idx):
    """add % after the value tags (group 1) with these numbers"""
    out, i, n = b'', 0, 0
    while i < len(b):
        if b[i] == 0x0e:
            g, t, ln = struct.unpack_from('<HHH', b, i + 1); e = i + 7 + ln; out += b[i:e]
            if g == 1 and t in idx:
                n += 1
                if b[e:e + 1] != b'%': out += b'%'
            i = e
        elif b[i] == 0x0f: out += b[i:i + 5]; i += 5
        else: out += b[i:i + 1]; i += 1
    return out, n

def shown(b, args):
    """the text as displayed: value tags filled in, Grants / Inflicts by sign"""
    out, i = b'', 0
    while i < len(b):
        if b[i] == 0x0e:
            g, t, ln = struct.unpack_from('<HHH', b, i + 1); p = b[i + 7:i + 7 + ln]; i += 7 + ln
            if g == 1: out += args[t].encode()
            elif g == 5: out += p[2:2 + struct.unpack_from('<H', p, 0)[0]]
        elif b[i] == 0x0f: i += 5
        else: out += b[i:i + 1]; i += 1
    return out.decode().rstrip('\0')

def fit(v, lang, l):
    mx = 24 if lang == 'CNzh' else 55
    q = v.split('\n'); assert len(q) <= 3 and max(map(len, q)) <= mx, (lang, l, [len(x) for x in q], v)

def data():
    p = R + 'GameData/Skill.bin'; S = SK(p); num = {f[0]: j for j, f in enumerate(S.F) if j < 86}
    for k, d in ROWS.items():
        for st, (old, pc) in d.items():
            j = num[st]; f = j + 11
            assert 75 <= j <= 83 and S.F[f][:2] == (st, 'float') and S.F[j][1] == 's16', (k, st)
            now = (S.get(k, j), S.get(k, f)); assert now in ((old, ONE), (0, bits(pc))), (k, st, now)
            S.num(k, j, 0); struct.pack_into('<I', S.K.data, S.o(k) + S.F[f][3], bits(pc))
        assert S.get(k, 19) == 2 or k == HH, k
    for k in STACK: S.num(k, 49, 5)
    for j, f in enumerate(S.F):
        if j < 40 and f[0] in HH_F: S.num(HH, j, S.get(HH_LIKE, j))
    fl = list(range(66, 75)) + list(range(86, 97))
    gate = {k for k in S.rows if k and k in ROWS and S.get(k, 49) == 5 and any(S.get(k, j) not in (0, ONE) for j in fl)}
    assert gate == set(STACK), gate ^ set(STACK)
    for k, (old, new) in ARGS.items():
        assert S.get(k, 3) in (old, new), (k, S.get(k, 3))
        if S.get(k, 3) != new: S.strs(k, 3, new)
        l = S.get(k, 2)
        if l in SHARED: S.sptr(k, 2, RP(l))
        assert S.get(k, 2) in {RP(x) for x in TAGS}, (k, l)
    for k, (old, pc) in NAMES.items():
        assert S.get(k, 1) in (old, 'MID_FW_SkillPct_%d' % pc), (k, S.get(k, 1)); S.sptr(k, 1, 'MID_FW_SkillPct_%d' % pc)
    S.save(p)
    return {k: (S.get(k, 2), new) for k, (_, new) in ARGS.items()}

def text(p, args):
    lang = os.path.basename(os.path.dirname(p)); M, raw0 = msbtx.load(p); T = M.texts; n0 = len(T); own = lang in ('USen', 'EUen', 'CNzh'); skipped = []
    for l, idx in TAGS.items():
        if l not in M.labels and not own: skipped.append(l); continue   # labels the mod added only exist in English and Chinese
        b, n = tag_pct(T[M.labels[l]], idx); assert n == len(idx) or not own, (lang, l, n)
        if l not in SHARED: T[M.labels[l]] = b
        elif RP(l) in M.labels: T[M.labels[RP(l)]] = b
        else: M.add(RP(l), b, l)
    for pc in sorted({v[1] for v in NAMES.values()}):
        l = 'MID_FW_SkillPct_%d' % pc
        if l not in M.labels: M.add(l, ('+%d%%\0' % pc).encode(), 'MID_SkillPlus_5')
    for l in LIT:
        if l not in M.labels and not own: skipped.append(l); continue
        v = T[M.labels[l]].decode().rstrip('\0'); rx = LIT_CN if lang == 'CNzh' else LIT_EN
        w, n = rx.subn(lambda m: '%s+%d%%' % (m[1], PCT[int(m[2])]), v)
        if not n:
            if not rx.search(re.sub('%', '', v)): skipped.append(l)
            continue
        if lang != 'CNzh' and max(map(len, w.split('\n'))) > 55: w = '\n'.join(textwrap.wrap(w.replace('\n', ' '), 55))
        if lang == 'CNzh': w = CN.get(l, w)
        T[M.labels[l]] = (w + '\0').encode()
    if own:
        assert not skipped, (lang, skipped)
        for l, a in args.values(): fit(shown(T[M.labels[l]], a), lang, l)
        for l in LIT: fit(T[M.labels[l]].decode().rstrip('\0'), lang, l)
    open(p, 'wb').write(zstandard.ZstdCompressor(level=19).compress(M.encode()))
    print(lang, 'labels added', len(T) - n0, '| mod labels not in this language', len(skipped))

def main():
    fs = ['GameData/Skill.bin'] + sorted(os.path.relpath(x, R) for x in glob.glob(R + 'Msg/*/Skill.msbt.zst')); os.makedirs(BK, exist_ok=True)
    for f in fs:
        b = BK + f.replace('/', '_')
        if not os.path.exists(b): shutil.copy(R + f, b)
    args = data()
    for f in fs[1:]: text(R + f, args)
    # only the listed rows and fields may differ from the backup
    X, Y = SK(BK + 'GameData_Skill.bin'), SK(R + 'GameData/Skill.bin'); assert list(X.rows) == list(Y.rows); num = {f[0]: j for j, f in enumerate(X.F) if j < 86}
    ch = {}
    for k in X.rows:
        d = {j for j in range(len(X.F)) if X.get(k, j) != Y.get(k, j)}
        if d: ch[k] = d
    for k, d in ch.items():
        ok = {j + a for st in ROWS.get(k, ()) for j in [num[st]] for a in (0, 11)} | ({2, 3} if k in ARGS else set()) | ({1} if k in NAMES else set()) | ({49} if k in STACK else set())
        if k == HH: ok |= {j for j, f in enumerate(X.F) if j < 40 and f[0] in HH_F}
        assert d <= ok, (k, [X.F[j][0] for j in d - ok])
    print('effect rows', len(ROWS), '| rows changed', len(ch), '| stacking', len(STACK), '| tag labels', len(TAGS), '| typed labels', len(LIT))

if __name__ == '__main__': main()
