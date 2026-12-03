"""Owner 2026-12-03 (per-unit outfit choice, value 5 = the alternate look the owner picked per character; list in
design/alt_looks_candidates_en.md). Package-time step on the single-pack AssetTable (after pack_switch_outfit_data.py):
  usage: outfit_alt_data.py <tree>     (.../04007EF01F8AE000)
For every row alternative that holds the picked variant tag V (the story-variant AID), one alternative is appended to the
same row: V -> FWALT (the per-person key outfit_cycle_code.py adds while the person's 衣装 value is 5) and the character's
own AID present (added when the alternative had none, e.g. Theodora's weapon rows; Lyrah's copies use her own AID_FW_ライラー
instead of the story Raksha's AID_ライラー). The existing alternatives are unchanged; no rows are added.
Not included: Eishet 'Iliana' (AID_イリアナ is only on her normal look row 2223, so it would look the same); Cai (owner: none).
PIDS (the persons whose 衣装 value may reach 5) are the main PID of each character; outfit_cycle_code.py reads them from here,
and P3_PIDS (the persons whose value may reach 4), checked against the table here before the alternatives are added."""
import sys, struct
for p in ('/home/claude', '/home/claude/work72', '/home/claude/gd'): sys.path.insert(0, p)
# (variant tag, AID the variant rows use, the character's own AID, main PID)
PICKS = [('AID_ディートリヒマント無し', 'AID_ディートリヒ', 'AID_ディートリヒ', 'PID_ディートリヒ'),
         ('AID_セオドラ片腕', 'AID_セオドラ', 'AID_セオドラ', 'PID_セオドラ'),
         ('AID_レダおめかし', 'AID_レダ', 'AID_レダ', 'PID_レダ'),
         ('AID_オルヘル変装', 'AID_オルヘル', 'AID_オルヘル', 'PID_オルヘル'),
         ('AID_イシュマールフード', 'AID_イシュマール', 'AID_イシュマール', 'PID_イシュマール'),
         ('AID_ラクシャ', 'AID_ライラー', 'AID_FW_ライラー', 'PID_FW_ライラー'),
         ('AID_マルティラ', 'AID_マーナ', 'AID_マーナ', 'PID_マーナ'),
         ('AID_カストール騎士', 'AID_カストール', 'AID_カストール', 'PID_カストール'),
         ('AID_グルジン', 'AID_グラディウス', 'AID_グラディウス', 'PID_グラディウス'),
         ('AID_ベンディッツ眼帯無し', 'AID_ベンディッツ', 'AID_ベンディッツ', 'PID_ベンディッツ'),
         ('AID_オリンピアおめかし', 'AID_オリンピア', 'AID_オリンピア', 'PID_オリンピア'),
         ('AID_シロッコおめかし', 'AID_シロッコ', 'AID_シロッコ', 'PID_シロッコ'),
         ('AID_タホウニア身代わり', 'AID_タホウニア', 'AID_タホウニア', 'PID_タホウニア'),
         ('AID_バッカニアおめかし', 'AID_バッカニア', 'AID_バッカニア', 'PID_バッカニア'),
         ('AID_ファティマ', 'AID_フィアナ', 'AID_フィアナ', 'PID_フィアナ'),
         ('AID_マジーデマント有り', 'AID_マジーデ', 'AID_マジーデ', 'PID_マジーデ'),
         ('AID_ムウおめかし', 'AID_ムウ', 'AID_ムウ', 'PID_ムウ')]
PIDS = [p[3] for p in PICKS]
# Owner 2026-12-03 (button order class -> P1-2 -> P3 (skip if none) -> alternate): the main PIDs (no '_' after PID_) whose
# Person AID (field 137) appears with FWT3 in a 条件 alternative of the merged AssetTable, i.e. the unit has a Part 3-only
# model row. outfit_cycle_code.py reads it; the package-time run below asserts it still matches the table.
P3_PIDS = [
    'PID_アナトリア', 'PID_アレキサンドラ', 'PID_イオ', 'PID_イニオニ', 'PID_ウルタンド', 'PID_ウーシュラ', 'PID_エスメラルダ',
    'PID_オリンピア', 'PID_オルヘル', 'PID_カイ', 'PID_カターニャ', 'PID_キリーク', 'PID_ギルキルス', 'PID_ゲイツ',
    'PID_コウカ', 'PID_ゴライアス', 'PID_サラン', 'PID_シモン', 'PID_シロッコ', 'PID_ジャスミン', 'PID_セオドラ',
    'PID_セテス', 'PID_ソフィア', 'PID_タリムーン', 'PID_ダイトウ', 'PID_ダンテ', 'PID_ティアラ', 'PID_ディエゴ',
    'PID_ディートリヒ', 'PID_トビヤス', 'PID_ナジャ', 'PID_ヌディーヌ', 'PID_ノクチュラ', 'PID_ハルヴィン', 'PID_バッカニア',
    'PID_ピーテル', 'PID_ファビオ', 'PID_フィアナ', 'PID_ベルトラン', 'PID_ペペ', 'PID_ボナパルテ', 'PID_マクシム',
    'PID_ミカエラ', 'PID_ムウ', 'PID_ライサンダー', 'PID_リリアン', 'PID_ルルディヤー', 'PID_レダ', 'PID_ロレッタ',
]
if __name__ == '__main__':
    from isfile import IsFile
    from isschema import Schema
    from dump import cell
    from sk import SK
    T = sys.argv[1]; G = T + '/Mods/romfs/GameData/'
    PP = SK(G + 'Person.bin')
    for v, base, own, pid in PICKS: assert PP.get(pid, 137) == own, (pid, PP.get(pid, 137))
    K = IsFile(open(G + 'AssetTable.bin', 'rb').read()); S = Schema(K); inst = S.inst[0]; t = S.types[inst['type']]
    rs = t['rs']; F0 = t['fields'][0]; assert F0[0] == '条件'; cpos = F0[-1]
    def set_cond(o, cond):
        a = o + cpos; K.ptr.pop(a + 8, None)
        outer = K.append(bytes(16 * len(cond)))
        for m, alt in enumerate(cond):
            inner = K.append(bytes(8 * len(alt)))
            for q, tk in enumerate(alt): K.set_ptr(inner + 8 * q, ('s', tk))
            struct.pack_into('<HH', K.data, outer + 16 * m, len(alt), 8); K.set_ptr(outer + 16 * m + 8, ('d', inner))
        struct.pack_into('<HH', K.data, a, len(cond), 16); K.set_ptr(a + 8, ('d', outer))
    aids = set(); main = [k for k in PP.rows if isinstance(k, str) and k.startswith('PID_') and '_' not in k[4:]]
    for r in range(inst['count']):
        for alt in cell(K, inst['rows'] + rs * r, F0) or []:
            if 'FWT3' in alt: aids |= {x for x in alt if x.startswith('AID_')}
    p3 = sorted(k for k in main if PP.get(k, 137) in aids)
    assert p3 == sorted(P3_PIDS), ('P3_PIDS out of date', sorted(set(p3) ^ set(P3_PIDS)))
    before = {}; plan = {}
    for r in range(inst['count']):
        o = inst['rows'] + rs * r; c = cell(K, o, F0) or []
        assert 'FWALT' not in str(c), 'already applied'
        add = []
        for v, base, own, pid in PICKS:
            for alt in c:
                if v not in alt: continue
                new = [('FWALT' if tk == v else own if tk == base else tk) for tk in alt]
                if own not in new: new.append(own)
                add.append(new)
        if add: before[r] = c; plan[r] = c + add
    for r, cond in plan.items(): set_cond(inst['rows'] + rs * r, cond)
    open(G + 'AssetTable.bin', 'wb').write(K.encode())
    K2 = IsFile(open(G + 'AssetTable.bin', 'rb').read()); i2 = Schema(K2).inst[0]
    n = 0
    for r in range(i2['count']):
        c = cell(K2, i2['rows'] + rs * r, F0) or []
        if r in plan: assert c == plan[r] and c[:len(before[r])] == before[r]; n += len(plan[r]) - len(before[r])
    print('part 3 looks: persons', len(p3)); print('alternate looks: rows', len(plan), 'alternatives added', n, 'characters', len(PICKS))
