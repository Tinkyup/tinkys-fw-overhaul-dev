# Prestige personal abilities (Lv 100): draft for owner review

Status: **approved by the owner (2026-12-04, "all with my notes"); being built in parts** (CHANGES.md "Prestige abilities"). Built (89 of 89), by row #: 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 48, 49, 50, 51, 52, 53, 54, 55, 56, 57, 58, 59, 60, 61, 62, 63, 64, 65, 66, 67, 68, 69, 70, 71, 72, 73, 74, 75, 76, 77, 78, 79, 80, 81, 82, 83, 84, 85, 86, 87, 88, 89 (33 = flat growth +30, owner; 27 any-HP, 42 and 89 need the code patches closecall_anyhp_code.py / spread_status_code.py). All untested in game. Abilities and learnsets change only after the owner approves.

## How the list was made
- **Current ability.** For game units, this is the personal ability (category 10, the same category as Cai's Brio) in the unit's own learnset (`LID_<name>` in Growth.bin, the out143 tree).
  - Several units also have Lv 20 / 35 "+" and "++" tiers. Where they exist, the prestige version builds on the "++" tier.
- **Mod recruits** (Eishet, Solel, Cleobulus, …): their personal line is the Lv 1 / 20 / 35 mod ability. Both are listed where a unit has two.
- **Names.** The text is the game's own English ability text from Skill.msbt. Numbers the game text leaves blank are left out. Brio's "Mov+1" is the one that was read from the ability's argument.
- **Unit names** are the game's internal name labels (`MPID_…`), plus the `PID_` key. Some differ from the English display names (for example Kai = Cai, Ditlih = Dietrich).
- **"Model"** names an existing ability that already has the same kind of effect (aura, map-wide, after-combat, …). It's only a starting point for the build. I haven't checked that every combination works.
  - **New** marks an effect type I didn't find in an existing ability. That one would need code work, or a redesign.

## Owner's changes to base abilities (from the review)
- Maxim, Blink of an Eye: Avo+50 -> Avo+30.
- Dante, Stage Directions: 5 -> 4 spaces.
- Eshmel (Ishmal), Light of Salvation: 5 -> 4 spaces.
- Cirnesh, Killing Angle: redesigned (row 81). Owner 2026-12-04: Killing Angle+ (Lv 35) = Dex ÷ 2 % effective against armor, Crit+15 (tiers +10 / +15 / +20).
- Ganshin, Furnace Heart: redesigned (row 85). Owner 2026-12-04: it rolls after each combat; the boost lasts until his next phase.
- Solel: Herald back to personal, one personal to learned (row 78, pick pending).

## Superseding (owner: yes; traced 2026-12-03)
- Families: the skill loader (0x6ff7c0) walks Skill.bin in row order. Consecutive rows with a non-zero, rising 習得優先 are
  linked as one family (number at ext+0x468); 0 or a drop starts a new one. So a family is row position + 習得優先, not
  the name. Examples in the data: 殺意 (1) -> 殺意＋＋ (2) (殺意＋ = 0, outside); 弓姫 1-2-3; 預兆 1-2.
- Adding a skill to a unit (0x8535ac): if the unit already has one of the same family, the entry is overwritten in place
  by the new skill (0x8536f8), or the new one is skipped when the owned tier is >= it (with flag w2; meaning of w2 not
  traced). So the lower tier is replaced, not hidden, and family members never stack.
- Build rule: each prestige row goes right after the unit's top tier in Skill.bin with 習得優先 = top + 1. Bases at 0
  (e.g. Brio: 活発 / 活発＋ both 0, no family today) get 1 and the prestige row 2, adjacent; otherwise they would stack.
- Not traced: the functor at [0x220a4e0] that 0x70b6b0 calls with the lower tier; how equip slots show it.

## Before building
1. **Lv 100 needs the No Level Cap boon** (the normal cap is 99). Without it, nobody reaches the prestige abilities. Options: keep Lv 100, or use Lv 99 instead.
2. **Upgrade or extra?** Owner: supersede (see above).
3. **Equip slots.** If learned abilities must be equipped, the prestige version uses a slot.

## The list

| # | Unit | Current personal | Prestige version (draft) | Model |
|---|---|---|---|---|
| 1 | Kai (`PID_カイ`) | Brio: Mov+1 | **Prestige Brio:** unit and all allies Mov+1. | Flamekeeper ("unit and all allies") |
| 2 | Tiara (`PID_ティアラ`) | Tactician's Wit: Rng to combat arts usable on allies | **Prestige Wit:** also Rng+1 to attack magic; allies within 2 spaces gain Tactician's Wit. | Brave Assist (aura) |
| 3 | Peter (`PID_ピーテル`) | Steady Aim: Rng with bow combat arts | **Prestige Aim:** Rng+1 with all bow attacks; bow combat arts also get Hit+20. | Warrior's Eyes (Rng+1 with weapon type) |
| 4 | Hurtando (`PID_ウルタンド`) | Patch Up: heals an ally within 2 spaces after its combat | **Prestige Triage:** heals all allies within 3 spaces by 30% max HP after their combat, and removes status effects. | Patch Up |
| 5 | Beltran (`PID_ベルトラン`) | Requiem Style: follow-up regardless of AS (trigger %) | **Prestige Requiem:** always triggers; follow-up also gets Atk+5. | Requiem Style |
| 6 | Gates (`PID_ゲイツ`) | Brave Assist: Def to allies within 2 spaces | **Prestige Assist:** Def+5, Res+5 to allies within 3 spaces. | Brave Assist |
| 7 | Maxim (`PID_マクシム`) | Blink of an Eye: after Swap / Foul Play, Def+5, Avo+50. **Base change (owner): Avo+50 -> Avo+30.** | **Prestige Blink:** the swapped ally gets the same bonus, and unit can move again (2 spaces). | Hare's Leap (move after action) |
| 8 | Goliath (`PID_ゴライアス`) | Heavyweight Class: Bld+5, Def+2 | **Prestige Heavyweight:** Bld+10, Def+5; unit can't suffer a follow-up during combat. Trigger % = Def. (Replaces the push immunity, which only mattered against the few foes that shove.) | Caretaker (no follow-up) |
| 9 | Dante (`PID_ダンテ`) | Stage Directions: Ddg/Avo+10 to allies within 5 spaces (trigger = ally's Cha). **Base change (owner): 5 -> 4 spaces.** | **Prestige Directions:** always triggers; also Hit+10. | Stage Directions |
| 10 | Ditlih (`PID_ディートリヒ`) | Murderous Intent (++ at Lv 35): Crit if attacking first | **Prestige Intent:** Crit+30 and Atk+5 when attacking first; a critical hit also grants Mov+2 after combat. | Off the Leash (Mov after combat) |
| 11 | Fabio (`PID_ファビオ`) | Dark Calling: Ddg-5, Avo-10 to adjacent foes. His learned Dark Secrets (Lv 20 / 35) extend Dark Calling's range to 2 / 3 spaces. | **Prestige Calling:** Ddg-10, Avo-20 to foes in Dark Calling's range (3 spaces with Dark Secrets+). Dark Secrets has to extend Prestige Calling too (a range extension, so the debuffs don't stack with Dark Calling; the link is unchecked). | Dark Calling / Dark Secrets |
| 12 | Esmeralda (`PID_エスメラルダ`) | Brawn: equipment Wt reduced to 80% | **Prestige Brawn:** equipment Wt reduced to 50%; Str+3. | Brawn |
| 13 | Michaela (`PID_ミカエラ`) | Veteran's Mettle: Hit vs adjacent foe | **Prestige Mettle:** Hit+20, Crit+10 vs adjacent foe; unit can't be doubled by adjacent foes. | Caretaker (no follow-up) |
| 14 | Orhel (`PID_オルヘル`) | Solid and Sturdy: Def, armored | **Prestige Sturdy:** Def+5, Res+5; takes no extra damage from armor-effective weapons. (Solid and Sturdy's own text says the unit is armored, so armor-effective weapons do hit Orchel; not checked in code.) | Solid and Sturdy (effective-damage immunity: **New**) |
| 15 | Diego (`PID_ディエゴ`) | Caretaker: allies within 2 spaces can't be doubled (trigger = Dex) | **Prestige Caretaker:** always triggers, range 3. | Caretaker |
| 16 | Loretta (`PID_ロレッタ`) | Steadfast: Avo if HP ≥ 50% | **Prestige Steadfast:** Avo+30 and Ddg+10 at any HP. | Steadfast |
| 17 | Seteth (`PID_セテス`) | Ready for Battle: attacks first in the first enemy-phase combat (trigger %) | **Prestige Readiness:** always triggers, every enemy-phase combat. | Hunter's Snare (enemy-phase first strike) |
| 18 | Niney (`PID_ニネ`) | Spirits' Voices: Hit/Avo vs magic | **Prestige Voices:** Hit/Avo+30 vs magic, and takes half damage from magic. | Dilute Magic |
| 19 | Seodola (`PID_セオドラ`) | Royal Resolve: half damage when attacked (trigger = Def) | **Prestige Resolve:** trigger = Def × 1.5; allies within 2 spaces also get Royal Resolve. | Royal Guard (aura half damage) |
| 20 | Bonaparte (`PID_ボナパルテ`) | Sage Advice: Dex to allies within 2 spaces | **Prestige Advice:** Dex ×1.5 for allies within 3 spaces. | Sage Advice |
| 21 | Tobias (`PID_トビヤス`) | Power Arts: Atk with combat arts | **Prestige Arts:** Atk+7 and Crit+10 with combat arts. | Power Arts |
| 22 | Lillian (`PID_リリアン`) | Safety First: Hit if foe can't counter | **Prestige Safety:** Hit+20, Atk+5 if foe can't counter. (Her Lv 25 Crackshot is unchanged.) | Safety First |
| 23 | Lysander (`PID_ライサンダー`) | Racing Attack: Avo if attacking first | **Prestige Racing:** Avo+30 and AS+4 if attacking first. (His Lv 25 Charge is unchanged.) | Headlong Rush |
| 24 | Talimun (`PID_タリムーン`) | Swashbuckler's Luck: Lck | **Prestige Luck:** Lck+10; all allies Lck+5. | Flamekeeper (map-wide) |
| 25 | Ursula (`PID_ウーシュラ`) | Management Skills: storage access for unit and nearby allies | **Prestige Management:** storage access for all allies. | Management Skills (range) |
| 26 | Lourdija (`PID_ルルディヤー`) | Falcon: AS if attacking first | **Prestige Falcon:** AS+6 and Crit+15 if attacking first. (The no-follow-up part was dropped: at high AS the foe rarely doubles anyway.) | Falcon |
| 27 | Simon (`PID_シモン`) | Close Call: survive at 1 HP (trigger = Lck) | **Prestige Close Call:** always triggers once per map at any HP. | Unbroken Core (once-per-map: **New**) |
| 28 | Fianna (`PID_フィアナ`) | Graceful Light: healing magic cost 0 (trigger = Lck) | **Prestige Light:** healing restores +10 HP; after using assist magic, unit can use assist magic one more time. Trigger % = Lck. (Base Graceful Light keeps its cost-0 trigger.) | Healing Knowledge / Cooler Heads (extra assist) |
| 29 | Leda (`PID_レダ`) | Blindside: can't be countered if attacking first (trigger = Spd) | **Prestige Blindside:** always triggers. | Blindside |
| 30 | Buccaneer (`PID_バッカニア`) | Guardian's Duty: damage reduced when attacked | **Prestige Duty:** own damage 80%; allies within 2 spaces take half damage, he takes the other half (at least 1 HP left; off at 1 HP). (Owner 2026-12-07; was: same reduction for allies.) | Royal Guard (aura) |
| 31 | Scirocco (`PID_シロッコ`) | Goddess's Favor: restores HP after combat | **Prestige Favor:** restores 30% max HP after combat to unit and allies within 2 spaces. | Patch Up |
| 32 | Olympia (`PID_オリンピア`) | Competitive Zeal: Crit with magic | **Prestige Zeal:** Crit+20, Atk+5 with magic. | Competitive Zeal |
| 33 | Moo (`PID_ムウ`) | Signs of Growth: better growth on level-up | **Prestige Growth:** on level-up, each +1 stat gain has a 25% chance to become +2. | **New** (growth roll) |
| 34 | Anhatolyah (`PID_アナトリア`) | Celestial Flow 1/2/3: Avo | **Prestige Flow:** Avo+40, and after a dodge, Atk+5 until unit's next phase. | Warrior's Clarity (until next phase) |
| 35 | Nazha (`PID_ナジャ`) | Quick Draw: Atk if attacking first (trigger %) | **Prestige Draw:** always triggers; Atk+8. | Quick Draw |
| 36 | Sarang (`PID_サラン`) | Cooler Heads: after Draw Back, can use assist magic | **Prestige Cooler Heads:** after Draw Back, the drawn ally takes half damage until their next phase. | Blink of an Eye / Royal Resolve (half damage) |
| 37 | Daitoh (`PID_ダイトウ`) | One Chance: Atk if neither can follow up | **Prestige Chance:** Atk+10, Crit+15 if neither can follow up; also, foe can't make a follow-up. Trigger % = Lck ÷ 2. | One Chance / Caretaker |
| 38 | Halvin (`PID_ハルヴィン`) | Adaptability: Hit+2 after each combat until map end (max +30) | **Prestige Adaptability:** Hit+2 and Avo+2 after each combat (max +60 each). | Spirit of Silver (stacking) |
| 39 | Ishmal (`PID_イシュマール`) | Light of Salvation: neutralizes Underworld Boon on foes within 5 spaces. **Base change (owner): 5 -> 4 spaces.** | **Prestige Salvation:** range 8; allies in range also get Atk+3. | Light of Salvation |
| 40 | Kouka (`PID_コウカ`) | Zhu Ming: Hit with magic | **Prestige Zhu Ming:** Hit+20, Mag+5 with magic. | Zhu Ming |
| 41 | Troja (`PID_トロイア`) | Yun Shou: Hit with gauntlets | **Prestige Yun Shou:** Hit+20, Atk+5 with gauntlets; follow-up regardless of AS (trigger = Dex). | Python Technique |
| 42 | Fotona (`PID_フォトナ`) | Fortune's Dance (++): all stats +20 and 30 HP to the danced ally | **Prestige Dance:** also affects allies adjacent to the target. | **New** (multi-target dance) |
| 43 | Marna (`PID_マーナ`) | Underworld Echo: Hit/Avo-15 to foes within 2 spaces (plus her songs) | **Prestige Echo:** Hit/Avo-25 to foes within 3 spaces. | Underworld Echo |
| 44 | Juno (`PID_ジュラ`) | Frozen Mirror: 25% damage from criticals, Ddg+20 | **Prestige Mirror:** criticals deal 0 damage; Ddg+30. (No reflect effect found: the English ability texts have none. The closest is Retaliatory Blow, which multiplies unit's damage after the foe attacks first.) | Frozen Mirror |
| 45 | Mars (`PID_マーズ`) | Warrior's Eyes (++): Avo vs distant foes, Rng+1 with swords | **Prestige Eyes:** the Avo bonus also applies against adjacent foes. | Warrior's Eyes |
| 46 | Smirnoth (`PID_スミルノス`) | Dilute Magic (++): half magic damage, Res+5 | **Prestige Dilute:** allies within 2 spaces also take half magic damage. | Royal Guard (aura) |
| 47 | Clair (`PID_クレール`) | Divine Hurdle: half damage, ends after some attacks | **Prestige Hurdle:** refreshes every turn. | Returning Hurdle |
| 48 | Cara (`PID_カーラ`) | Huntress's Grace (++): Avo+100, Atk+5 vs foes 2+ away (plus her chants) | **Prestige Grace:** also applies to allies within 2 spaces. | Brave Assist (aura) |
| 49 | Aurora (`PID_アウロラ`) | Blinking Star (++): Shld+5 (10 vs undead) | **Prestige Star:** Shld+10 (20 vs undead) for unit and allies within 2 spaces. | Brave Assist (aura) |
| 50 | Gujaran (`PID_グザラン`) | Hot-Headed: random Hit / Avo / Crit | **Prestige Hot-Headed:** grants all three. | Hot-Headed |
| 51 | Yanghai (`PID_ヨーカイ`) | Monkly Havoc: full HP after a kill (trigger = Lck ÷ 2) | **Prestige Havoc:** always triggers; can act again once per turn after a kill. | King's Order / Solomon's Key (act again) |
| 52 | Io (`PID_イオ`) | With My Steed: [Cavalry] Shld, Ddg if attacking first | **Prestige Steed:** applies in every combat; Mov+1 while cavalry. | With My Steed |
| 53 | Pepe (`PID_ペペ`) | Hunter's Snare: first strike vs damaged foes in enemy phase (trigger %) | **Prestige Snare:** Hunter's Snare also applies to allies within 2 spaces. | Hunter's Snare / Brave Assist (aura) |
| 54 | Noctura (`PID_ノクチュラ`) | Warrior's Clarity: Avo after combat until next phase | **Prestige Clarity:** Avo+30, Ddg+10 until next phase. | Warrior's Clarity |
| 55 | Sophia (`PID_ソフィア`) | Healing Knowledge: healing restores extra HP | **Prestige Healing:** extra HP doubled; healing also removes status effects. | Healing Knowledge |
| 56 | Catania (`PID_カターニャ`) | Punishing Squall: Hit if AS much higher | **Prestige Squall:** Hit+20, Crit+20 if AS higher at all. | Punishing Squall |
| 57 | Nedine (`PID_ヌディーヌ`) | Barge Through: [Cavalry] move through foes | **Prestige Barge:** also on foot; Mov+1. | Barge Through |
| 58 | Zaccone (`PID_ザーコネ`) | Hatchet Man: Hit with axes | **Prestige Hatchet:** Hit+20, Atk+5, Crit+10 with axes. | Hatchet Man |
| 59 | Majiide (`PID_マジーデ`) | Hellbent Axe: Str with axes | **Prestige Hellbent:** Str+7, Hit+20, Crit+10 with axes. | Hellbent Axe |
| 60 | Venditz (`PID_ベンディッツ`) | Wheeled Warrior: [Chariot] Hit | **Prestige Wheels:** Hit+20, Atk+5, Mov+1 as a charioteer. | Wheeled Warrior |
| 61 | Inioni (`PID_イニオニ`) | Heavy-Bow User: Str with bows | **Prestige Heavy-Bow:** Str+7, Bld+5, Rng+1 with bows. | Warrior's Eyes (Rng+1) |
| 62 | Jasmine (`PID_ジャスミン`) | Expert Counter: Hit if foe attacks first | **Prestige Counter:** Hit+20, Atk+5 if foe attacks first; follow-up regardless of AS. | Price in Flesh |
| 63 | Alexandra (`PID_アレキサンドラ`) | Silver Maiden: Hit/Avo+5 per ally within 2 spaces | **Prestige Maiden:** +10 per ally, range 3. | Silver Maiden |
| 64 | Nuzzo (`PID_ヌッツォ`) | Har Hali Wisdom: Atk if effective | **Prestige Wisdom:** Atk+10 and Hit+20 if effective. | Har Hali Wisdom |
| 65 | Centlion (`PID_セントリオン`) | Sturdy Corundum (++): half damage in first enemy-phase combat, Def+5 | **Prestige Corundum:** half damage in every enemy-phase combat. | Sturdy Corundum |
| 66 | Aswan (`PID_アスワン`) | Princess of Arrows (++): bow Hit+20, Atk+5, Crit+15 | **Prestige Arrows:** also Rng+1 with bows. | Warrior's Eyes |
| 67 | Nathan (`PID_ネイサン`) | Headlong Rush (++): AS, Hit if attacking first | **Prestige Rush:** bonuses doubled. | Headlong Rush |
| 68 | Hrih (`PID_キリーク`) | Steady Hands (++): AS, Avo if foe attacks first | **Prestige Hands:** bonuses doubled. | Steady Hands |
| 69 | Kiroica (`PID_キロイカ`) | Tyranny: Atk+3, Crit+10 vs damaged / statused foes | **Prestige Tyranny:** Atk+7, Crit+25. | Tyranny |
| 70 | Anna (`PID_アンナ`) | Sleight of Hand (++): after Foul Play, Atk+7, Avo+30, Crit+20 | **Prestige Sleight:** keeps the ++ bonuses (Atk+7, Avo+30, Crit+20 after Foul Play), and unit can then move again (2 spaces). | Hare's Leap |
| 71 | Gradius (`PID_グラディウス`) | Duke's Ambition: halves foe's Hit (trigger %) | **Prestige Ambition:** always triggers. | Duke's Ambition |
| 72 | Krapka (`PID_クラプカ`) | Spirit of Silver: Def+1 after each combat (max +10); + : +1 (max +15); ++ : +2 (max +16) | **Prestige Silver:** Def+2 and Res+2 after each combat (max +32 each). | Spirit of Silver |
| 73 | Tahuonia (`PID_タホウニア`) | Python Technique (++): follow-up and Atk+5 with gauntlet arts | **Prestige Python:** always triggers; Atk+8. | Python Technique |
| 74 | Castor (`PID_カストール`) | Windstorm (++): Hit/Avo if attacking first | **Prestige Windstorm:** also AS+4; after combat, can move 2 spaces. | Hare's Leap |
| 75 | Long (`PID_ロン`) | Qi Mastery: Avo when attacked (trigger = Dex) / Reversing Palm (L20/35) | **Prestige Qi Gong:** Qi Gong always triggers (no Mag roll): with gauntlets, the first strike is physical, the follow-up magical, and unit makes a follow-up regardless of AS. | Qi Gong (SID_FW_気功) |
| 76 | Gillquils (`PID_ギルキルス`) | Royal Guard: unit and allies within 2 spaces take half damage (trigger = Def) / Barge Through | **Prestige Guard:** range 3; trigger = Def × 1.5. | Royal Guard |
| 77 | Isheth / Eishet (`PID_イシエト`) (mod) | Devoted Tide: heals a third of damage dealt (trigger = Lck) | **Prestige Tide:** always triggers; heals half of damage dealt. | Devoted Tide |
| 78 | Soleil / Solel (`PID_ソレル`) (mod) | Herald of the Games: Hit/Avo+10 to allies within 2 spaces | **Prestige Herald:** Hit/Avo+15 to all allies. **Needs (owner):** base Herald of the Games goes back to his personal abilities, and one of his three existing personals moves to his learned, equippable list. The owner suggests Divine Awakening (Str/Mag/Dex/Spd/Lck/Def/Res+5); the other two are Divine Protection and Overflowing Soul. Awaiting the owner's pick. | Flamekeeper (map-wide) |
| 79 | Cleobulus (`PID_クレオブロス`) (mod) | Chief Scholar: Mag+5 to allies within 2 spaces | **Prestige Scholar:** Mag+10, Res+5 to allies within 3 spaces. | Chief Scholar |
| 80 | Myson (`PID_ミュソン`) (mod) | Riddler's Step (L20/35): half damage (trigger = Lck) | **Prestige Step:** trigger = Lck × 1.5; also Avo+20. | Riddler's Step |
| 81 | Cirnesh (`PID_チルネシュ`) (mod) | Killing Angle (L20/35): Crit+15 / +30 if foe attacks first. **Base redesign (owner):** Killing Angle = effective against armor (Trigger % = Dex ÷ 2), Crit+10. | **Prestige Angle:** effective against armor (Trigger % = Dex), Crit+20. | **New** (effectiveness as a trigger) |
| 82 | Cheyen (`PID_チェイエン`) (mod) | Hare's Leap (L20/35): [Infantry] move 3 after combat | **Prestige Leap:** move 3 after combat on any unit type; Avo+20 until next phase. | Hare's Leap |
| 83 | Shinra (`PID_シンラ`) (mod) | Iron Litany: Str/Mag+2 per kill (max +10) | **Prestige Litany:** +3 per kill (max +15); also Def+1 per kill. | Iron Litany |
| 84 | Hyoushi (`PID_ヒョウシ`) (mod) | Glib Tongue: foe can't follow up if unit attacks first | **Prestige Tongue:** applies in every combat. | Glib Tongue |
| 85 | Ganshin (`PID_ガンシン`) (mod) | Furnace Heart: Atk+3, Hit+10 if attacking first. **Base redesign (owner):** Def/Res ×1.5 until unit's next phase, Trigger % = Mag ÷ 2. | **Prestige Furnace:** Def/Res ×2 until unit's next phase, Trigger % = Mag. | Long Vigil (×1.5 Def/Res) |
| 86 | Dayan (`PID_ダヤン`) (mod) | Flawless Plan: Hit+20, Crit+10 if attacking first | **Prestige Plan:** Hit+30, Crit+20 if attacking first; also applies to allies within 2 spaces. | Flawless Plan / Brave Assist (aura) |
| 87 | Lechner (`PID_レヒネル`) (mod) | Off the Leash: Mov+1 per kill (max +3) | **Prestige Leash:** max +5; each kill also gives Atk+2 until map end. | Off the Leash / Iron Litany |
| 88 | Orpheus (`PID_オルフェウス`) (mod) | Long Vigil: Def/Res ×1.5 for unit and allies within 5 spaces | **Prestige Vigil:** also Avo+20 in that range. | Long Vigil |
| 89 | Lyra / Lyrah (`PID_FW_ライラー`) (mod) | Puppet Strings (L20/35): Confusion on magic hit (trigger = Cha) | **Prestige Strings:** always triggers; Confusion also spreads to foes adjacent to the target. | **New** (spread) |

Not on the list: units whose own learnset has no personal ability in category 10 or a Lv 1 / 20 / 35 mod line. The game's crowns and diadems (Person `強制スキル`, for example Cai's 使徒の天冠) aren't learnset abilities, so they aren't included.
