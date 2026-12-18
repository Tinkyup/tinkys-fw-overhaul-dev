"""Owner 2026-12-03 (per-unit outfit choice, value 5 = the alternate look the owner picked per character; list in
design/alt_looks_candidates_en.md). Package-time step on the single-pack AssetTable (after pack_switch_outfit_data.py):
  usage: outfit_alt_data.py <tree>     (.../04007EF01F8AE000)
For every row alternative that holds the picked variant tag V (the story-variant AID), one alternative is appended to the
same row: V -> FWALT (the per-person key outfit_cycle_code.py adds while the person's 衣装 value is 5) and the character's
own AID present (added when the alternative had none, e.g. Theodora's weapon rows; Lyrah's copies use her own AID_FW_ライラー
instead of the story Raksha's AID_ライラー). The existing alternatives are unchanged; no rows are added.
Owner 2026-12-03 (playable Lyrah: class outfit -> Raksha -> Lyrah; no alternate step): LYRAH below, run first.
Raksha becomes her Part 1-2 look (value 3, the only value without FWT3 outside events) and Lyrah her Part 3 look (FWT3):
- the story Raksha rows (alternative AID_ライラー + AID_ラクシャ, rows 2214-2216) get an alternative AID_FW_ライラー + !FWT3;
- her own rows (every alternative holds AID_FW_ライラー, rows 2218-2221) get FWT3 in every alternative;
- her body (体モデル CD_012, 足音, 鎧(服)材質) moves from 2218 into a new row right after it, keyed like the game's own
  body rows (vanilla Dietrich 1665): FWT3 + JID_無職 / デフォルト衣装 / デモ / 拠点, so value 1 (no デフォルト衣装) shows the class
  outfit with her head. Game code (0x7ece40 / 0x7f1ac0, traced 2026-12-03): every matching row is applied in list order, a
  later row's filled field overwrites, an absent field keeps the earlier value, 'null' clears.
Owner 2026-12-04 (Maria / Castor "exactly the way you fixed lyrah"): MARIA_CASTOR below, run after LYRAH; both leave
PICKS and join P3_PIDS. Only the FWSW rows are live (Original Outfits is always OFF, so FWSW is always present); rows found
by content:
- Maria: class outfit (value 1) -> 104 look (value 3: CD_104 / HR_104 / AE_104F / AF_104 / AC_104, head HD_104) -> 105 look
  (value 4 and value 0 / cutscenes: CD_105 / HR_105 / ...). Live 105 rows (head [AID_マーナ, FWSW], body [.. FWSW] groups)
  get FWT3; the no-outfits 104 rows (head, body + on-foot set AB_104FA_W#) get the same alternatives with FWSW + !FWT3
  (the 104 body row with the 105 body row's groups, so the riding-pose gate SID_歩兵 / !重装移動 / !資格試験 is kept); a new
  row after the 104 body row gives the 104 body (体モデル, 足音, 鎧(服)材質, no animation) for FWSW + !FWT3 + JID_無職 /
  デフォルト衣装 / デモ / 拠点 (mounted with her outfit). The Martila row's alternatives SID_[e]FW_mk_MariaLook (her body on
  a mount; it matched in every class, so value 1 showed no class outfit), 拠点 and デモ get FWT3, and the MariaLook one
  also デフォルト衣装. Its story Martila alternative (AID_マルティラ) is kept.
- Castor: class outfit -> Part 1-2 clothes (value 3: CD_110, CD_110(-B) for AID_カストール腰の武器なし) -> the mod's armour
  CD_348a (value 4 / 0 / cutscenes; owner 2026-12-04 picked CD_348a over the story knight's CD_348d). Live CD_348a rows
  get FWT3; the CD_110 / CD_110(-B) rows get the same alternatives with FWSW + !FWT3. The story knight row
  (AID_カストール騎士) is kept.
- Value 1 has no デフォルト衣装 key: traced 2026-12-04, values 1 / 2 set +0xE2C bit 8 (0x7F0158) and 0x7F0168 then skips the
  block that adds デフォルト衣装 ([0x2219D38], 0x7F0240) from the class lock (前期 / 後期デフォルト兵種 = 137 classes).
Owner 2026-12-05 (Maria still clips on mounts): in MARIA_CASTOR, AB_104FA_W0 (her on-foot idle clips) moves from the
head rows into the SID_歩兵-gated body rows (previous version: outfit_alt_data.before_mariaw0.py).
Owner 2026-12-04 ("fortuna, eishet and solel have no class outfits"): CLASS_BODY below, run after MARIA_CASTOR. Their
base row ([AID] alone: Fortuna 2198 CD_008, Solel 2181 CD_003, Eishet 2224 CD_103) carried the body, so it won in every
class. As Lyrah's: 体モデル / 足音 / 鎧(服)材質 move into a new row right after it keyed [AID, JID_無職 / デフォルト衣装 / デモ /
拠点]. Eishet's on-foot battle set AB_103FA_W# (the base row's only animation) moves into a second new row keyed like the
game's lord rows and Maria's body row: [AID, JID_無職] / [AID, SID_歩兵, デフォルト衣装, !重装移動, !資格試験] / [AID, デモ] /
[AID, 拠点] (also the riding-pose fix left open in "Solel, Lyrah, Gladius, Maria: riding pose"). Class bodies: the 60
female class body models exist as variants a / b (Fortuna, Eishet 体格 1), male ones for 体格 4 as vanilla Dietrich; the
letter per 体格 is inferred from the files and vanilla use, not traced.
Not included: Eishet 'Iliana' (AID_イリアナ is only on her normal look row 2223, so it would look the same); Cai (owner: none).
Owner 2026-12-04: the five "dressed up" variants (AID_*おめかし: Leda, Olympia, Sirocco, Buccaneer, Moo) are removed from
PICKS ("they look no different"); Orchel's disguise (AID_オルヘル変装) too, her value 5 is now ORCHEL_MAXIM's.
ORCHEL_MAXIM (owner 2026-12-04), run after CLASS_BODY. Owner 2026-12-05 ("Orchel: part1 masked outfit as part 1 default, part 3
outfit as part 3 default"): the three new rows below need FWALT instead of !FWALT, so value 4 / the Part 3 default is her
Part 3 outfit (rows [O, FWT3]: CD_009, HD_021, HR_009, AC_009) and value 5 is unmasked + her Part 1 outfit CD_021.
- Maxim ("Jester part 1/2 look ... should be with face paint and Mohawk"): the story Jester rows ([AID_マクシム,
  AID_ジェスター] head HD_028x / HR_028x / AF_028x, and its body row) get [AID_マクシム, !FWT3] alternatives (body: + JID_無職 /
  デフォルト衣装 / 拠点). AID_ジェスター is a global key (Variable.bin) only ON between two story dates; !FWT3 = value 3 off events
  (events always have FWT3), so cutscenes are unchanged.
- Orchel (Lyrah format: class -> masked + Part 1 outfit -> unmasked + Part 1 outfit -> unmasked + Part 2 outfit):
  AID_オルヘル仮面無し is a global key (Variable.bin: ON while 進行_容姿変化_同期_オルヘルが猫の仮面を装着 is OFF), so the story
  unmasked rows ([AID_オルヘル, AID_オルヘル仮面無し] head HD_021 / HR_021, body CD_021x, and its blaze face row) replaced the
  masked look (base row: head null + AC_021, body CD_021) at every value. Those alternatives get FWT3 (value 3 no longer
  matches them; events always have FWT3, so cutscenes are unchanged). New rows, all with !デモ (cutscenes unchanged):
  after her FWT3 quiver row: unmasked head (copy of the 仮面無し head row + the base row's マスク０-２ colours) for FWT3 +
  !FWALT; body CD_021 (copy of her base body row) for FWT3 + !FWALT + JID_無職 / デフォルト衣装 / 拠点; after the blaze rows:
  the 仮面無し blaze face row for FWT3 + !FWALT.
  Values: 1 class outfit + unmasked head; 3 masked + CD_021; 4 unmasked + CD_021; 5 her own Part 3 rows (CD_009, head
  HD_021 + HR_009, unmasked), since none of the new rows match FWALT. Owner 2026-12-04: "Orchel option 4 should be part 3
  outfit unmasked" (was unmasked + CD_021x). The disguise is no longer reachable from the button.
BERTRAND (owner 2026-12-06: "defaults: part 1 look in part 1, part 2 look in part 2, part 3 look in part 3"; his Part 1
look was missing from the button), run after ORCHEL_MAXIM. The vanilla Part 2 king alternative [AID_ベルトラン, 2部,
進行_変化_第二部_ベルトランの姿を視認した] (row 1722) gets !FWP12 (outfit_cycle_code.py adds FWP12 at value 3 outside
events), so value 3 is his Part 1 look in Part 2 too while values 0-2 / cutscenes keep the king in Part 2. His own Part 3
rows ([AID_ベルトラン, FWT3]: head HD_018y, hair HR_018k, body CD_018y, quiver; not the cutscene face row, not the
sword-animation row) get !FWALT, so value 5 (FWT3 + FWALT) is the king look instead of being overridden by them.
Previous version outfit_alt_data.before_bertp1.py.
LYRAH_DRAGON (owner 2026-12-06, screenshot: dragon form drawn as a stretched human figure), after the PICKS alternatives:
every alternative with AID_FW_ライラー gets !JID_FW_ライラー竜 (not those naming JID_FW_ライラー竜), so her outfit rows no
longer override the dragon class rows 659 / 660. Previous version outfit_alt_data.before_lyrdragon.py.
MARIA_CASTOR, owner 2026-12-06 (unique idle only with magic or nothing equipped): W0 row also !剣 / !弓; body rows lose AB_104FA_W# (her own bow idle W4); the no-outfits Part 3 look rows lose their AB_104FA entries (W0 joins the gated row). Previous version
outfit_alt_data.before_mariamagic.py.
MARIA_CASTOR, owner 2026-12-06 (songs with a weapon): head rows and the Part 3 look row also list AB_104cFA_W0 (song only,
maria_song_set.py). Previous version outfit_alt_data.before_mariasongset.py.
MARIA_CASTOR, owner 2026-12-06 (after a song / dance she went back to her unarmed unique idle, weapons clipping): her W0
idle row also tests !特殊 (the song items are kind 7). Previous version outfit_alt_data.before_mariasong.py.
BERTRAND, owner 2026-12-06 follow-up (Part 3 showed the king at values 3 and 5): all king alternatives of row 1722 (also the
AID_ベルトランブレザラント王 ones, not only the Part 2 story-flag one) get !FWP12. Previous version
outfit_alt_data.before_bertking.py.
PIDS (the persons whose 衣装 value may reach 5) are the main PID of each character; outfit_cycle_code.py reads them from here,
and P3_PIDS (the persons whose value may reach 4), checked against the table here before the alternatives are added."""
import sys, struct
for p in ('/home/claude', '/home/claude/work72', '/home/claude/gd'): sys.path.insert(0, p)
# (variant tag, AID the variant rows use, the character's own AID, main PID)
# Owner 2026-12-05 (per character, which look is Part 1-2 / Part 3): removed Dietrich without cloak, Theodora one arm,
# Fiana as Fatima. Mode 'p12' = the variant is the character's Part 1-2 look (value 3, and the default in Parts 1-2):
# alternatives get V -> !FWT3 + !デモ (cutscenes keep the story's own variant keys), no value 5. Mode 'alt' = value 5
# (FWALT) as before; their default is the normal look in every Part.
PICKS = [('AID_イシュマールフード', 'AID_イシュマール', 'AID_イシュマール', 'PID_イシュマール', 'p12'),   # Eshmel: hooded P1-2, normal P3
         ('AID_グルジン', 'AID_グラディウス', 'AID_グラディウス', 'PID_グラディウス', 'p12'),            # Gladius: Cruaidin P1-2, unmasked P3
         ('AID_ベンディッツ眼帯無し', 'AID_ベンディッツ', 'AID_ベンディッツ', 'PID_ベンディッツ', 'alt'),
         ('AID_タホウニア身代わり', 'AID_タホウニア', 'AID_タホウニア', 'PID_タホウニア', 'alt'),
         ('AID_マジーデマント有り', 'AID_マジーデ', 'AID_マジーデ', 'PID_マジーデ', 'alt'),
         ('AID_クレール仮面', 'AID_クレール', 'AID_クレール', 'PID_クレール', 'p12'),                  # Credna: masked P1-2, unmasked P3
         ('AID_死の宣告者', 'AID_シンラ', 'AID_シンラ', 'PID_シンラ', 'alt'),
         # owner 2026-12-06: "add bertrand part 2 outfit (king, not timeskip) as his alt" (row 1722: CD_018v / HD_018x / HR_018v)
         ('AID_ベルトランブレザラント王', 'AID_ベルトラン', 'AID_ベルトラン', 'PID_ベルトラン', 'alt')]
# Owner 2026-12-04: Orchel's value 5 is her unmasked Part 2 look (ORCHEL_MAXIM below), not a picked variant.
# Backported P2 battle outfits. Only the per-unit alternate selects these bodies.
# Values are body model, footstep and clothing sounds from AssetTable_P2 rows 42–44.
BATTLE_LOOKS = {
    'PID_ジュラ': ('CD_002x', 'Heels', 'ClothCloak'),
    'PID_スミルノス': ('CD_005x', 'Boots', 'ClothCloak'),
    'PID_アウロラ': ('CD_010x', 'Heels', 'MetalClothes1'),
}
PIDS = list(BATTLE_LOOKS) + [p[3] for p in PICKS if p[4] == 'alt'] + ['PID_オルヘル']
P12_PIDS = [p[3] for p in PICKS if p[4] == 'p12']   # value 4 must stay reachable (normal look in Parts 1-2)
# Owner 2026-12-03 (button order class -> P1-2 -> P3 (skip if none) -> alternate): the main PIDs (no '_' after PID_) whose
# Person AID (field 137) appears with FWT3 in a 条件 alternative of the merged AssetTable, i.e. the unit has a Part 3-only
# model row. outfit_cycle_code.py reads it; the package-time run below asserts it still matches the table.
P3_PIDS = [
    'PID_アナトリア', 'PID_アレキサンドラ', 'PID_イオ', 'PID_イニオニ', 'PID_ウルタンド', 'PID_ウーシュラ', 'PID_エスメラルダ',
    'PID_オリンピア', 'PID_オルヘル', 'PID_カイ', 'PID_カストール', 'PID_カターニャ', 'PID_キリーク', 'PID_ギルキルス', 'PID_ゲイツ',
    'PID_コウカ', 'PID_ゴライアス', 'PID_サラン', 'PID_シモン', 'PID_シロッコ', 'PID_ジャスミン', 'PID_セオドラ',
    'PID_セテス', 'PID_ソフィア', 'PID_タリムーン', 'PID_ダイトウ', 'PID_ダンテ', 'PID_ティアラ', 'PID_ディエゴ',
    'PID_ディートリヒ', 'PID_トビヤス', 'PID_ナジャ', 'PID_ヌディーヌ', 'PID_ノクチュラ', 'PID_ハルヴィン', 'PID_バッカニア',
    'PID_ピーテル', 'PID_ファビオ', 'PID_フィアナ', 'PID_ベルトラン', 'PID_ペペ', 'PID_ボナパルテ', 'PID_マクシム', 'PID_マーナ',
    'PID_ミカエラ', 'PID_ムウ', 'PID_ライサンダー', 'PID_リリアン', 'PID_ルルディヤー', 'PID_レダ', 'PID_ロレッタ', 'PID_FW_ライラー',
] + P12_PIDS
if __name__ == '__main__':
    from isfile import IsFile
    from isschema import Schema
    from dump import cell
    from sk import SK
    T = sys.argv[1]; G = T + '/Mods/romfs/GameData/'
    PP = SK(G + 'Person.bin')
    for v, base, own, pid, mode in PICKS: assert PP.get(pid, 137) == own, (pid, PP.get(pid, 137))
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
    def set_list(o, f, vals):            # string[] field: (count u16, 8 u16, -> count string pointers)
        a = o + f[3]; assert f[1] == 'string[]'; K.ptr.pop(a + 8, None)
        inner = K.append(bytes(8 * len(vals)))
        for q, tk in enumerate(vals): K.set_ptr(inner + 8 * q, ('s', tk))
        struct.pack_into('<HH', K.data, a, len(vals), 8); K.set_ptr(a + 8, ('d', inner))
    from transplant import Merger
    def LYRAH():
        _c = [Schema(K).inst[0]]
        def I(refresh=False):
            if refresh: _c[0] = Schema(K).inst[0]
            return _c[0]
        ro = lambda r: _c[0]['rows'] + rs * r
        conds = [cell(K, ro(r), F0) or [] for r in range(I()['count'])]
        rak = [r for r, c in enumerate(conds) if any('AID_ライラー' in a and 'AID_ラクシャ' in a for a in c)]
        own = [r for r, c in enumerate(conds) if c and all('AID_FW_ライラー' in a for a in c)]
        assert len(rak) == 3 and len(own) == 4 and conds[own[0]] == [['AID_FW_ライラー']] and own[0] == rak[-1] + 2, (rak, own)
        for r in rak:
            c = conds[r]; assert len(c) == 1, c
            set_cond(ro(r), c + [[{'AID_ライラー': 'AID_FW_ライラー', 'AID_ラクシャ': '!FWT3'}.get(x, x) for x in c[0]]])
        for r in own: set_cond(ro(r), [a + ['FWT3'] for a in conds[r]])
        b = own[0]; K2 = IsFile(K.encode()); i2 = Schema(K2).inst[0]
        maxid = max(struct.unpack_from('<H', K.data, ro(r) + 0x16)[0] for r in range(I()['count']))
        Merger(K, K2).insert_rows(I()['name'], None, [i2['rows'] + rs * b], rs, at_index=b + 1)
        I(True)
        BODY = ('体モデル', '足音', '鎧(服)材質')
        def clear(o, f):
            nm_, ty, sz, pos = f
            for a in range(o + pos, o + pos + sz, 8): K.ptr.pop(a, None)   # any pointer slot inside the field ('data' holds one at +0)
            K.data[o + pos:o + pos + sz] = bytes(sz)
        for f in t['fields'][1:]:
            if f[0] in BODY: clear(ro(b), f)
            else: clear(ro(b + 1), f)
        set_cond(ro(b + 1), [['AID_FW_ライラー', 'FWT3', x] for x in ('JID_無職', 'デフォルト衣装', 'デモ', '拠点')])
        struct.pack_into('<H', K.data, ro(b + 1) + 0x16, maxid + 1)
        for r in range(I()['count']): struct.pack_into('<H', K.data, ro(r) + 0x10, r)
        K.slot_order = [sl for sl in K.slot_order if sl in K.ptr] + (lambda so: [sl for sl in K.ptr if sl not in so])(set(K.slot_order))
        return b
    def MARIA_CASTOR():
        inst_ = Schema(K).inst[0]; n = inst_['count']; ro = lambda r: inst_['rows'] + rs * r
        FN = {f[0]: f for f in t['fields']}
        conds = [cell(K, ro(r), F0) or [] for r in range(n)]
        val = lambda r, f: cell(K, ro(r), FN[f])
        def one(pred):
            m = [r for r in range(n) if pred(conds[r])]; assert len(m) == 1, m; return m[0]
        G4 = ('JID_無職', 'デフォルト衣装', 'デモ', '拠点')
        grp = lambda aid, sw: [[aid, x, sw] for x in G4]
        # ---- Maria
        A = 'AID_マーナ'; MK = 'SID_[e]FW_mk_MariaLook'
        h104 = one(lambda c: c == [[A, '!FWSW']]); h105 = one(lambda c: c == [[A, 'FWSW']])
        b104 = one(lambda c: c == grp(A, '!FWSW'))
        b105 = one(lambda c: len(c) == 4 and all(a[0] == A and a[-1] == 'FWSW' for a in c) and ['JID_無職'] == c[0][1:2] and 'SID_歩兵' in c[1])
        mart = one(lambda c: [A, MK, 'FWSW'] in c)
        assert (val(h104, '髪モデル'), val(h105, '髪モデル'), val(b104, '体モデル'), val(b105, '体モデル'), val(mart, '体モデル')) == \
            ('HR_104', 'HR_105', 'CD_104', 'CD_105', 'CD_105'), 'Maria rows changed'
        assert val(b104, 'アニメ') == val(b105, 'アニメ') == ['AB_104FA_W#'] and h104 < h105 < b104 < b105 < mart
        # Owner 2026-12-05 ("Maria on mounts is still broken - clipping"): AB_104FA_W0 holds her on-foot idle clips
        # (IdleLoop / IdleStart / IdleDLoop / IdleDStart; Cai's / Theodora's W0 hold Blaze-art clips only), and the head
        # rows gave it in every class. Moved in front of W# in the two body rows (SID_歩兵-gated for the default outfit),
        # as vanilla pairs [W0, W#] (rows 3-4).
        assert val(h104, 'アニメ') == ['AE_104F', 'AB_104FA_W0'] and val(h105, 'アニメ') == ['AE_105F', 'AB_104FA_W0'], 'Maria anim rows changed'
        # owner 2026-12-06 (songs did not play with a weapon equipped): + AB_104cFA_W0, the song-only battle set
        # (maria_song_set.py: BlazeArts1/2 = AB_104FA_W0_BlazeArts1, nothing else), ungated on her head rows.
        set_list(ro(h104), FN['アニメ'], ['AE_104F', 'AB_104cFA_W0']); set_list(ro(h105), FN['アニメ'], ['AE_105F', 'AB_104cFA_W0'])
        # Owner 2026-12-05 ("maria doesn't have proper wielding idle animation linked for gauntlets, spears and axes"):
        # her own set has idle clips only in W0 and W4 (update romfs Animation/AB/104FA). Animation lists add up row by row
        # and the most specific set is searched first (generic rows 3-4 come first), so with [W0, W#] a lance / axe /
        # gauntlet idle missing from 104FA_W2/W3/W5 fell to her W0 idle instead of the generic AB_999FA_W#. The body rows
        # keep [W#] (as in the base game); W0 goes into a new row just before b104, gated to the same on-foot cases and
        # to not holding 槍 / 斧 / 格闘 (row 677-681 weapon keys).
        # owner 2026-12-06 ("maria's bow and sword idle are always her unique idle which should only apply when she has magic
        # equipped"): AB_104FA_W# only adds her own bow idle (104FA has W0 and W4 only), so the body rows get no animation
        # set (field zeroed, like an empty vanilla list); bows fall to the generic AB_999FA_W4. W0 comes from the row below.
        for r in (b104, b105):
            fa = FN['アニメ']; K.ptr.pop(ro(r) + fa[3] + 8, None); K.data[ro(r) + fa[3]:ro(r) + fa[3] + fa[2]] = bytes(fa[2])
        set_cond(ro(h104), conds[h104] + [[A, 'FWSW', '!FWT3']])
        set_cond(ro(h105), [a + ['FWT3'] for a in conds[h105]])
        set_cond(ro(b104), conds[b104] + [a + ['!FWT3'] for a in conds[b105]])
        set_cond(ro(b105), [a + ['FWT3'] for a in conds[b105]])
        fix = {(A, MK, 'FWSW'): [A, MK, 'デフォルト衣装', 'FWSW', 'FWT3'], (A, '拠点', 'FWSW'): [A, '拠点', 'FWSW', 'FWT3'],
               (A, 'デモ', '!PID_冥将_マリア', 'FWSW'): [A, 'デモ', '!PID_冥将_マリア', 'FWSW', 'FWT3']}
        assert all(list(k) in conds[mart] for k in fix), conds[mart]
        set_cond(ro(mart), [fix.get(tuple(a), a) for a in conds[mart]])
        # ---- Castor
        C = 'AID_カストール'; W = 'AID_カストール腰の武器なし'
        c110 = one(lambda c: c == grp(C, '!FWSW')); c348 = one(lambda c: c == grp(C, 'FWSW'))
        cb110 = one(lambda c: c == [[C, W, '!FWSW']]); cb348 = one(lambda c: c == [[C, W, 'FWSW']])
        assert [val(r, '体モデル') for r in (c110, c348, cb110, cb348)] == ['CD_110', 'CD_348a', 'CD_110(-B)', 'CD_348a'], 'Castor rows changed'
        assert c110 < c348 < cb110 < cb348
        for lo, hi in ((c110, c348), (cb110, cb348)):
            set_cond(ro(lo), conds[lo] + [a[:-1] + ['FWSW', '!FWT3'] for a in conds[lo]])
            set_cond(ro(hi), [a + ['FWT3'] for a in conds[hi]])
        # ---- Maria's 104 body for mounts / hub / cutscene / no class: new row after b104 (body fields only)
        K2 = IsFile(K.encode()); i2 = Schema(K2).inst[0]
        maxid = max(struct.unpack_from('<H', K.data, ro(r) + 0x16)[0] for r in range(n))
        Merger(K, K2).insert_rows(inst_['name'], None, [i2['rows'] + rs * b104], rs, at_index=b104 + 1)
        inst_ = Schema(K).inst[0]; nb = b104 + 1
        for f in t['fields'][1:]:
            if f[0] in ('体モデル', '足音', '鎧(服)材質'): continue
            for a in range(ro(nb) + f[3], ro(nb) + f[3] + f[2], 8): K.ptr.pop(a, None)
            K.data[ro(nb) + f[3]:ro(nb) + f[3] + f[2]] = bytes(f[2])
        set_cond(ro(nb), [[A, x, 'FWSW', '!FWT3'] for x in G4])
        struct.pack_into('<H', K.data, ro(nb) + 0x16, maxid + 1)
        for r in range(inst_['count']): struct.pack_into('<H', K.data, ro(r) + 0x10, r)
        K.slot_order = [sl for sl in K.slot_order if sl in K.ptr] + (lambda so: [sl for sl in K.ptr if sl not in so])(set(K.slot_order))
        # ---- Maria's W0 idle set: new row before b104 (アニメ only)
        # owner 2026-12-06 ("after maria uses a song or dances, her pose reverted back to her unique idle ... causing weapons
        # to clip"): + !特殊. The look's weapon keys come from the item at unit+0x7A0 (0x7EC58C -> 0x7F0E40 reads its 種類 +0x48 /
        # アセットフラグ +0x1B8; kind 7 -> 特殊, row 684 puts W8_000 in hand); her songs are the kind-7 song items (inferred: that
        # field holds the song / dance item afterwards). With 特殊 she now uses the dancer / generic idles like other dancers.
        # owner 2026-12-06 ("maria's bow and sword idle are always her unique idle which should only apply when she has magic
        # equipped"): + !剣 / !弓, so W0 is only for magic (黒魔 / 白魔) or nothing equipped.
        w0cond = [a + ['!剣', '!槍', '!斧', '!弓', '!格闘', '!特殊'] for a in cell(K, ro(b104), F0) + cell(K, ro(b105 + 1), F0)]
        maxid = max(struct.unpack_from('<H', K.data, ro(r) + 0x16)[0] for r in range(inst_['count']))
        K2 = IsFile(K.encode()); i2 = Schema(K2).inst[0]
        Merger(K, K2).insert_rows(inst_['name'], None, [i2['rows'] + rs * b104], rs, at_index=b104)
        inst_ = Schema(K).inst[0]; w0 = b104
        for f in t['fields'][1:]:
            for a in range(ro(w0) + f[3], ro(w0) + f[3] + f[2], 8): K.ptr.pop(a, None)
            K.data[ro(w0) + f[3]:ro(w0) + f[3] + f[2]] = bytes(f[2])
        set_list(ro(w0), FN['アニメ'], ['AB_104FA_W0']); set_cond(ro(w0), w0cond)
        struct.pack_into('<H', K.data, ro(w0) + 0x16, maxid + 1)
        for r in range(inst_['count']): struct.pack_into('<H', K.data, ro(r) + 0x10, r)
        K.slot_order = [sl for sl in K.slot_order if sl in K.ptr] + (lambda so: [sl for sl in K.ptr if sl not in so])(set(K.slot_order))
        # owner 2026-12-06 (same request): the Part 3 look rows from the no-outfits tree ([AID_マーナ, 3部, MariaLook marker, ...],
        # merged by pack_switch_outfit_data.py) carry AB_104FA_W0 / AB_104FA_W# ungated. Those entries are taken out and
        # their conditions, with the same weapon gate, become further alternatives of the W0 row.
        MKL = 'SID_[e]FW_mk_MariaLook'; extra = []
        for x in range(inst_['count']):
            an = cell(K, ro(x), FN['アニメ']) or []; cx = cell(K, ro(x), F0) or []
            if x == w0 or not any(a.startswith('AB_104FA_') for a in an): continue
            if not cx or not all(MKL in a and '3部' in a for a in cx): continue
            keep = [a for a in an if not a.startswith('AB_104FA_')]
            if 'AB_104FA_W0' in an: keep.append('AB_104cFA_W0')   # song-only set (see the head rows above)
            if keep: set_list(ro(x), FN['アニメ'], keep)
            else:
                fa = FN['アニメ']; K.ptr.pop(ro(x) + fa[3] + 8, None); K.data[ro(x) + fa[3]:ro(x) + fa[3] + fa[2]] = bytes(fa[2])
            extra += [a + ['!剣', '!槍', '!斧', '!弓', '!格闘', '!特殊'] for a in cx if a + ['!剣', '!槍', '!斧', '!弓', '!格闘', '!特殊'] not in extra]
        assert extra, 'Part 3 Maria look rows not found'
        set_cond(ro(w0), w0cond + extra)
        assert [x for x in range(inst_['count']) if 'AB_104FA_W0' in (cell(K, ro(x), FN['アニメ']) or []) and any('FWSW' in a for a in cell(K, ro(x), F0) or [])] == [w0]
        return dict(h104=h104, h105=h105, maria_w0=w0, b104=b104 + 1, b104new=nb + 1, b105=b105 + 2, mart=mart + 2, c110=c110 + 2,
                    c348=c348 + 2, cb110=cb110 + 2, cb348=cb348 + 2)
    def CLASS_BODY():
        FN = {f[0]: f for f in t['fields']}; out = {}
        BODY = ('体モデル', '足音', '鎧(服)材質')
        def ins_copy(b, keep, cond):
            inst_ = Schema(K).inst[0]; ro = lambda r: inst_['rows'] + rs * r
            maxid = max(struct.unpack_from('<H', K.data, ro(r) + 0x16)[0] for r in range(inst_['count']))
            K2 = IsFile(K.encode()); i2 = Schema(K2).inst[0]
            Merger(K, K2).insert_rows(inst_['name'], None, [i2['rows'] + rs * b], rs, at_index=b + 1)
            inst_ = Schema(K).inst[0]; o = ro(b + 1)
            for f in t['fields'][1:]:
                if f[0] not in keep: clr(o, f)
            set_cond(o, cond); struct.pack_into('<H', K.data, o + 0x16, maxid + 1)
            for r in range(inst_['count']): struct.pack_into('<H', K.data, ro(r) + 0x10, r)
            K.slot_order = [sl for sl in K.slot_order if sl in K.ptr] + (lambda so: [sl for sl in K.ptr if sl not in so])(set(K.slot_order))
        def clr(o, f):
            for a in range(o + f[3], o + f[3] + f[2], 8): K.ptr.pop(a, None)
            K.data[o + f[3]:o + f[3] + f[2]] = bytes(f[2])
        for aid, body, anim in (('AID_フォトナ', 'CD_008', None), ('AID_ソレル', 'CD_003', None), ('AID_イシエト', 'CD_103', 'AB_103FA_W#')):
            inst_ = Schema(K).inst[0]; ro = lambda r: inst_['rows'] + rs * r
            m = [r for r in range(inst_['count']) if (cell(K, ro(r), F0) or [[]])[0] == [aid]]; assert len(m) == 1, (aid, m); b = m[0]
            assert cell(K, ro(b), FN['体モデル']) == body, (aid, cell(K, ro(b), FN['体モデル']))
            if anim: assert cell(K, ro(b), FN['アニメ']) == [anim], cell(K, ro(b), FN['アニメ'])
            else: assert not any(x.startswith('AB_') for x in cell(K, ro(b), FN['アニメ']) or [])
            n0 = Schema(K).inst[0]['count']
            if anim:
                ins_copy(b, ('アニメ',), [[aid, 'JID_無職'], [aid, 'SID_歩兵', 'デフォルト衣装', '!重装移動', '!資格試験'], [aid, 'デモ'], [aid, '拠点']])
            ins_copy(b, BODY, [[aid, x] for x in ('JID_無職', 'デフォルト衣装', 'デモ', '拠点')])
            inst_ = Schema(K).inst[0]
            for f in t['fields'][1:]:
                if f[0] in BODY or (anim and f[0] == 'アニメ'): clr(ro(b), f)
            assert inst_['count'] == n0 + (2 if anim else 1)
            out[aid] = b
        return out
    def ORCHEL_MAXIM():
        FN = {f[0]: f for f in t['fields']}
        def rows():
            i_ = Schema(K).inst[0]; return i_, (lambda r: i_['rows'] + rs * r), [cell(K, i_['rows'] + rs * r, F0) or [] for r in range(i_['count'])]
        def one(conds, pred):
            m = [r for r, c in enumerate(conds) if pred(c)]; assert len(m) == 1, m; return m[0]
        def insert(src, pos, cond, colours_from=None):
            i_, ro, _ = rows()
            maxid = max(struct.unpack_from('<H', K.data, ro(r) + 0x16)[0] for r in range(i_['count']))
            col = {}
            if colours_from is not None:
                for nm in ('マスク０', 'マスク１', 'マスク２'):
                    f = FN[nm]; a = ro(colours_from) + f[3]; assert not any(x in K.ptr for x in range(a, a + f[2])); col[nm] = bytes(K.data[a:a + f[2]])
            K2 = IsFile(K.encode()); i2 = Schema(K2).inst[0]
            Merger(K, K2).insert_rows(i_['name'], None, [i2['rows'] + rs * src], rs, at_index=pos)
            i_, ro, _ = rows(); o = ro(pos)
            for nm, raw in col.items(): K.data[o + FN[nm][3]:o + FN[nm][3] + len(raw)] = raw
            set_cond(o, cond); struct.pack_into('<H', K.data, o + 0x16, maxid + 1)
            for r in range(i_['count']): struct.pack_into('<H', K.data, ro(r) + 0x10, r)
            K.slot_order = [sl for sl in K.slot_order if sl in K.ptr] + (lambda so: [sl for sl in K.ptr if sl not in so])(set(K.slot_order))
        # ---- Maxim / Jester
        M, J = 'AID_マクシム', 'AID_ジェスター'
        i_, ro, conds = rows()
        jh = one(conds, lambda c: c == [[M, J]]); jb = one(conds, lambda c: c == [[M, J, x] for x in ('JID_無職', 'デフォルト衣装', 'デモ', '拠点')])
        assert (cell(K, ro(jh), FN['頭モデル']), cell(K, ro(jh), FN['髪モデル']), cell(K, ro(jb), FN['体モデル'])) == ('HD_028x', 'HR_028x', 'CD_028'), 'Jester rows changed'
        set_cond(ro(jh), conds[jh] + [[M, '!FWT3']])
        set_cond(ro(jb), conds[jb] + [[M, '!FWT3', x] for x in ('JID_無職', 'デフォルト衣装', '拠点')])
        # ---- Orchel
        O, U = 'AID_オルヘル', 'AID_オルヘル仮面無し'; GR = ('JID_無職', 'デフォルト衣装', '拠点')
        i_, ro, conds = rows()
        base = one(conds, lambda c: c == [[O]]); bb = one(conds, lambda c: c == [[O, x] for x in ('JID_無職', 'デフォルト衣装', 'デモ', '拠点')])
        uh = one(conds, lambda c: c == [[O, U]]); ub = one(conds, lambda c: c == [[O, U, x] for x in ('JID_無職', 'デフォルト衣装', 'デモ', '拠点')])
        ublz = one(conds, lambda c: c == [[O, U, 'SID_ブレイズ中']]); blz3 = one(conds, lambda c: c == [[O, 'FWT3', 'SID_ブレイズ中']])
        q3 = one(conds, lambda c: c and all(a[:2] == [O, 'FWT3'] and 'デフォルト衣装' in a for a in c))
        assert [cell(K, ro(r), FN['体モデル']) for r in (bb, ub)] == ['CD_021', 'CD_021x'] and cell(K, ro(base), FN['アクセサリ']) == ['AC_021(Jnt_C_Head)']
        assert (cell(K, ro(uh), FN['頭モデル']), cell(K, ro(uh), FN['髪モデル'])) == ('HD_021', 'HR_021') and base < bb < uh < ub < q3 < blz3 and ublz < blz3
        for r in (uh, ub, ublz): set_cond(ro(r), [a + ['FWT3'] for a in conds[r]])
        insert(ublz, blz3 + 1, [[O, 'FWT3', 'FWALT', '!デモ', 'SID_ブレイズ中']]); new_blz = blz3 + 1   # copy of the 仮面無し blaze row
        i_, ro, _ = rows(); assert (cell(K, ro(new_blz), FN['表情アニメ']), cell(K, ro(new_blz), FN['容姿'])) == ('AF_021e', 'オルヘル仮面無し豹変')
        insert(uh, q3 + 1, [[O, 'FWT3', 'FWALT', '!デモ']], colours_from=base)
        insert(bb, q3 + 2, [[O, 'FWT3', 'FWALT', '!デモ', x] for x in GR])
        # Split rather than stack head accessories. Keep story conditions on
        # the original rows and change just one field in each gameplay copy.
        for cond, field, old, new in (
            (['AID_コウカ'], 13, ['AC_107(Jnt_C_Head)'], ['AC_107x(Jnt_C_Head)']),
            (['AID_ゴライアス', 'FWT3'], 4, 'HR_029y', 'HR_029k'),
        ):
            _, ro, conds = rows()
            base = one(conds, lambda c: c == [cond])
            f = t['fields'][field]
            assert cell(K, ro(base), f) == old
            # AC_107 holds the flower and feathers. The special-outfit
            # ornament AC_107x goes with the class body only.
            keep = ['デモ', 'デフォルト衣装', 'JID_無職', '拠点'] if field == 13 else ['デモ']
            insert(base, base + 1, [cond + ['!' + token for token in keep]])
            _, ro, _ = rows()
            set_cond(ro(base), [cond + [token] for token in keep])
            if field == 13:
                set_list(ro(base + 1), f, new)
            else:
                K.set_ptr(ro(base + 1) + f[3], ('s', new))
            assert cell(K, ro(base), f) == old and cell(K, ro(base + 1), f) == new
        # Clone only a body row, leaving the character's face, hair, accessories,
        # animations and class/mount conditions in their existing rows.
        for pid, (body, step, cloth) in BATTLE_LOOKS.items():
            aid = PP.get(pid, 137)
            assert aid == pid.replace('PID_', 'AID_') and pid not in P3_PIDS
            i_, ro, conds = rows()
            base = one(conds, lambda c: c == [[aid, x] for x in ('JID_無職', 'デフォルト衣装', 'デモ', '拠点')])
            assert cell(K, ro(base), FN['体モデル']) == body[:-1]
            insert(base, base + 1, [[aid, 'FWALT', '!デモ']])
            _, ro, _ = rows()
            for index, value in ((1, body), (19, step), (21, cloth)):
                f = t['fields'][index]
                assert f[1] == 'string', f
                K.set_ptr(ro(base + 1) + f[3], ('s', value))
        return dict(jester_head=jh, jester_body=jb, orchel_new=(q3 + 1, q3 + 2), orchel_blaze=new_blz + 2)

    def BERTRAND():   # owner 2026-12-06: Part 1 look at value 3 in every Part; king (row 1722) at value 5
        FN = {f[0]: f for f in t['fields']}
        i_ = Schema(K).inst[0]; ro = lambda r: i_['rows'] + rs * r
        conds = [cell(K, ro(r), F0) or [] for r in range(i_['count'])]
        KING = ['AID_ベルトラン', '2部', '進行_変化_第二部_ベルトランの姿を視認した']
        m = [r for r, c in enumerate(conds) if KING in c]; assert len(m) == 1, m; king = m[0]
        assert cell(K, ro(king), FN['体モデル']) == 'CD_018v' and any('AID_ベルトランブレザラント王' in a for a in conds[king])
        # owner 2026-12-06 (Part 3: "shows 2 part 2 (king) outfits", no Part 1 look): the king alternatives keyed on
        # AID_ベルトランブレザラント王 (+ JID_無職 / デフォルト衣装 / デモ / 拠点) matched value 3 too once he carries that key;
        # every king alternative now gets !FWP12 (FWP12 is never added during events, so cutscenes keep the king)
        set_cond(ro(king), [a + ['!FWP12'] if (a == KING or 'AID_ベルトランブレザラント王' in a) else a for a in conds[king]])
        # his own Part 3 rows (every alternative starts [AID_ベルトラン, FWT3]); not the cutscene face row (デモ only)
        p3 = [r for r, c in enumerate(conds) if c and all(a[:2] == ['AID_ベルトラン', 'FWT3'] for a in c) and c != [['AID_ベルトラン', 'FWT3', 'デモ']]]
        got = [(cell(K, ro(r), FN['頭モデル']), cell(K, ro(r), FN['髪モデル']), cell(K, ro(r), FN['体モデル']), cell(K, ro(r), FN['アクセサリ'])) for r in p3]
        assert got == [('HD_018y', 'HR_018y', None, ['AC_018y(Jnt_C_Head)']), (None, 'HR_018k', None, []), (None, None, 'CD_018y', []),
                       (None, None, None, ['null(Loc_C_Quiver)'])], (p3, got)
        for r in p3: set_cond(ro(r), [a + ['!FWALT'] for a in conds[r]])
        return dict(king=king, p3=p3)
    def TAHONIA():   # owner 2026-12-08: "when in battle master class, her default outfit is replaced by the class alt": the game's own row
        # (Battlemaster -> CD_114y outside cutscenes and the hub) comes after her body row CD_114; now only without デフォルト衣装 (value 1, class outfit)
        i_ = Schema(K).inst[0]; C = ['AID_タホウニア', 'JID_バトルマスター', '!デモ', '!拠点']
        m = [r for r in range(i_['count']) if (cell(K, i_['rows'] + rs * r, F0) or []) == [C]]; assert len(m) == 1, m
        assert cell(K, i_['rows'] + rs * m[0], t['fields'][1]) == 'CD_114y'; set_cond(i_['rows'] + rs * m[0], [C + ['!デフォルト衣装']])
    assert not any('AID_FW_ライラー' in a and '!FWT3' in a for r in range(inst['count']) for a in cell(K, inst['rows'] + rs * r, F0) or []), 'already applied'
    assert not any('FWALT' in a or ('!FWT3' in a and '!デモ' in a and any(x in a for x in ('AID_イシュマール', 'AID_グラディウス', 'AID_クレール'))) for r in range(inst['count']) for a in cell(K, inst['rows'] + rs * r, F0) or []), 'already applied'
    LB = LYRAH(); MC = MARIA_CASTOR(); CB = CLASS_BODY(); OM = ORCHEL_MAXIM(); BT = BERTRAND(); TAHONIA(); inst = Schema(K).inst[0]
    aids = set(); main = [k for k in PP.rows if isinstance(k, str) and k.startswith('PID_') and '_' not in k[4:].removeprefix('FW_')]
    for r in range(inst['count']):
        for alt in cell(K, inst['rows'] + rs * r, F0) or []:
            if 'FWT3' in alt: aids |= {x for x in alt if x.startswith('AID_')}
    p3 = sorted(k for k in main if PP.get(k, 137) in aids)
    assert sorted(set(p3) | set(P12_PIDS)) == sorted(P3_PIDS), ('P3_PIDS out of date', sorted((set(p3) | set(P12_PIDS)) ^ set(P3_PIDS)))
    before = {}; plan = {}
    for r in range(inst['count']):
        o = inst['rows'] + rs * r; c = cell(K, o, F0) or []
        add = []
        for v, base, own, pid, mode in PICKS:
            for alt in c:
                if v not in alt: continue
                if mode == 'alt': new = [('FWALT' if tk == v else own if tk == base else tk) for tk in alt]
                else:
                    new = []
                    for tk in alt: new += ['!FWT3', '!デモ'] if tk == v else [own if tk == base else tk]
                    if 'デモ' in alt: continue          # a cutscene-only alternative: cutscenes keep the story's keys
                if own not in new: new.append(own)
                add.append(new)
        if add: before[r] = c; plan[r] = c + add
    # LYRAH_DRAGON (owner 2026-12-06, screenshot: her dragon form drew as a stretched human figure): her outfit rows
    # (Raksha / Lyrah looks, animations, accessories) come after the dragon class rows 659 / 660 and override them field by
    # field; the game's own dragon Lyrah is a separate person, so its rows never needed this. Every alternative with
    # AID_FW_ライラー gets !JID_FW_ライラー竜, except the alternatives that name the dragon class itself (her dragon look row).
    DRG = 'JID_FW_ライラー竜'; DR = set()
    def nodrg(c): return [a + ['!' + DRG] if ('AID_FW_ライラー' in a and DRG not in a and '!' + DRG not in a) else a for a in c]
    for r in range(inst['count']):
        c = plan[r] if r in plan else (cell(K, inst['rows'] + rs * r, F0) or [])
        n_ = nodrg(c)
        if n_ != c:
            if r not in plan: before[r] = c
            plan[r] = n_; DR.add(r)
    for r, cond in plan.items(): set_cond(inst['rows'] + rs * r, cond)
    open(G + 'AssetTable.bin', 'wb').write(K.encode())
    K2 = IsFile(open(G + 'AssetTable.bin', 'rb').read()); i2 = Schema(K2).inst[0]
    n = 0
    for r in range(i2['count']):
        c = cell(K2, i2['rows'] + rs * r, F0) or []
        if r in plan: assert c == plan[r] and (r in DR or c[:len(before[r])] == before[r]); n += len(plan[r]) - len(before[r])
        assert all(DRG in a or '!' + DRG in a for a in c if 'AID_FW_ライラー' in a), (r, c)
    for nm_, r in MC.items(): print('Maria/Castor', nm_, r, cell(K2, i2['rows'] + rs * r, F0))
    for aid in CB:   # looked up again: later insertions shift the indices CLASS_BODY saw
        b = next(r for r in range(i2['count']) if (cell(K2, i2['rows'] + rs * r, F0) or [[]])[0] == [aid])
        for r in range(b, b + (3 if aid == 'AID_イシエト' else 2)):
            o = i2['rows'] + rs * r; print('class body', r, cell(K2, o, F0), [(f[0], cell(K2, o, f)) for f in t['fields'][1:] if f[0] in ('体モデル', '足音', '鎧(服)材質', 'アニメ', '体格', '頭モデル')])
    print('Orchel / Maxim', OM)
    print('Lyrah dragon exclusion rows', sorted(DR))
    print('Bertrand', BT, [cell(K2, i2['rows'] + rs * r, F0) for r in [BT['king']] + BT['p3']])
    print('part 3 looks: persons', len(p3)); print('alternate looks: rows', len(plan), 'alternatives added', n, 'characters', len(PICKS))
