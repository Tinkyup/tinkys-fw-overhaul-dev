# FEFW mod update: changes in this package

Copy everything in `romfs/GameData` into your mod's `romfs/GameData` folder.
Each file is your latest version with these changes on top.

## Job.bin
- **Dismounted classes:** all 22 now have the same growth rates as their mounted versions, so they match your tier totals.
  - Basic and Intermediate: 60
  - Advanced: 80 (Caladrius and Elephant Rider: 100)
  - Master: 100
  - Divine: 140
- **Priest:** growth total 70 to 60 (HP 15 to 10, Luck 15 to 10).
- **White magic:** Caladrius and Badhbh Cath can now use it (aptitude 2), including their dismounted versions.
- **Unchanged:** your Hard-difficulty enemy changes are still included.

## Growth.bin (personal level-up skills)
- **Jurah:** Divine Protection at level 1.
- **Kalla:** Great Sniper Evasion at level 1. Bow Hit +15 and Windstorm are removed from her list. She gets her own copy, `SID_狙撃大回避（カーラ）`. It's the personal type, so it shows in her personal-skill slot instead of the class-skill area, and has the same 2-space trigger and +100 Avoid. Enemies still use the original.
- **Credna:** Hurdle at level 1. The game's own Hurdle (`SID_障壁`) only works on large monsters and staggers the unit when it breaks, so she gets her own copy, `SID_障壁（クレドナ）`. It's a personal skill with no size requirement and no stagger, and the same effect: half damage from attacks, canceled after 2 attacks. Enemy monsters still use the original.
- **Smyrnos:** Dilute Magic at level 1.
- **Flame lords:** story-only Blaze Arts are now learned by level on the game's regular milestones (5-level steps, matching the game's own 10/25/35), finishing at 35. Level-based arts the game already had are unchanged.
  - **Leda:** Icewater+ 5, Passion+ 10, Madness 15, Underworld Madness 20, Icewater++ 25, Passion++ 30, Angels 35.
  - **Cai:** Underworld Calm at 35. Underworld Inferno stays at 25.
  - **Theodora:** Underworld Calm at 25. Dazzling Comet stays at 35.
  - **Bertrand:** Underworld Madness at 35. Storm Awakening stays at 20.
  - **Anatolia:** her whole Dragon Strike line is now level-based, and each Celestial Flow stage comes at the same level as the art that needs it: Dragon Strike 0 at 1, Celestial Flow 1 + Dragon Strike I at 10, Celestial Flow 2 + Dragon Strike I (Seven-Star Rotation) at 20, Grasp Truths at 25, Celestial Flow 3 + Dragon Strike I (Seven-Star Dunjia) at 35.
  - **Eshmel:** Purifying Flash and Light of Salvation at 10, Purifying Flash (evolving version) at 25, Grasp Truths at 35.
  - **Orchel:** Elizabeth at 10. Kept early because his other arts can't be used without it.
  - **Talimun and Dietrich:** nothing to add. All their arts are already level-based and end at 35.

## Skill.bin
- **Great Sniper Evasion:** now triggers against foes 2+ spaces away (was 3+). Its description is updated to match.
- **Anatolia, all stages:** her stages no longer use story flags. A new stage replaces the old one through learn priority (see below), not through disabling skills: the extra disabling-skill entries tried earlier greyed out arts she should have been able to use, so all of them are back to the game's original value. Celestial Flow 2, its Seven-Star Rotation state and Grasp Truths no longer need any flag.
- **Eshmel's evolving Purifying Flash:** works outside Part 3. It replaces his basic Purifying Flash through learn priority. The basic one's disabling skills are back to the original value.
- **Dark Moon:** "Mag" is placed in all four description text slots, as a test for the blank trigger text.
- **Earlier changes still included:** stat-based trigger rates, and so on.

## Variable.bin
- **Leda's songs:** the unlocks are on by default for Song of Passion+ and ++, Song of Icewater+ and ++, Song of Madness, Song of Angels and Underworld Madness.
  - Underworld Madness may stay locked until Part 2, because the game recalculates that flag.
- **Orchel:** the Elizabeth unlock is on by default. It normally turns on at the start of Part 2, and it also enables his hidden Guardian Angel skill. His Overblaze permission was already on in your save.
- **Anatolia:** her Celestial Flow unlock flags no longer affect anything, because every stage is now gated by the skills she learns.
- **Cai and Theodora:** Underworld Calm unlocks are on by default.
- **Bertrand:** Underworld Madness unlock is on by default.
- **Eshmel:** Overblaze permission, Purifying Flash and Grasp Truths unlocks are on by default.

## Person.bin
- **Default classes:** every class is a default class (Part 1 and Part 3 lists) for every unit.
  - This was made from the Person.bin you uploaded.
  - Units stay in their default outfit in every class, and the outfit button is greyed out everywhere.

## Not included
- **Saves:** upload your latest save to apply the save-side changes. Those are:
  - Leda's new songs;
  - the new skills for Jurah, Kalla, Credna and Smyrnos;
  - removing Bow Hit +15 and Windstorm from Kalla.
- **AssetTable.bin and Costume.bin:** use the original timeskip mod, or the toggle/Costume test files from before.

## Eshmel's hood (Variable.bin)
- Eshmel is never hooded. The game normally keeps his hood up for all of Part 1 and Part 2 and only removes it in Part 3. Both hood switches (`AID_イシュマールフード` and `進行_容姿変化_同期_イシュマールがフードの姿`) now have a condition that can never be met, so he always shows his unhooded head. This also applies in cutscenes.

## Aurora's Starlight (Variable.bin)
- Aurora's level-1 Starlight now works from the start. Starlight is a hidden skill that gives her the Starlight spell (Mt 13, Hit 90, range 1–3, 3 uses, effective vs. underworld foes). It normally waits for a story unlock. `使用許可_スターライト` and the flag it is recalculated from, `同期_日付_使用許可_スターライト`, are now on by default.

## Stage priorities for Anatolia's and Eshmel's arts (Skill.bin)
- When two skills share a name, the game keeps only the one with the higher learn priority (`習得優先`). That's how Icewater++ replaces Icewater+. Anatolia's Dragon Strike stages and Eshmel's two spears all had priority 0, so learning a new stage, or the game catching up on a skipped level, left the old stage beside the new one.
- Each stage now outranks the one before it. Anatolia: stage 0 = 1, stage 1 = 2, Seven-Star Rotation = 3, Seven-Star Dunjia = 4, for each art and its burst forms. Eshmel: first spear = 1, evolving spear = 2.

## Credna's mask (Variable.bin)
- Credna is never masked. The game normally keeps her mask on during Part 1 until Part 2 starts. Both mask switches (`AID_クレール仮面` and `進行_容姿変化_同期_クレールが仮面を装着`) now have a condition that can never be met, the same as Eshmel's hood. This also applies in cutscenes.

## Anatolia's Dragon Strike hit rates (Skill.bin)
- Base hit raised on every stage, in all three versions (normal, Seven-Star Rotation, Seven-Star Dunjia):
  - Dragon Strike 0 / I: 60 → 75
  - Dragon Strike II / III: 70 → 90
  - Radiant Dragon Strike, Rotating Dragon Strike, Seven-Star Heavenly Dragon: 100 (from 80 / 90 / 100)
- Power and everything else are unchanged.

## Enhanced weapon durability (Item.bin)
- Built on the `Item.bin` from FEFW_Mod_latest (Nov 18). Replace that one with this.
- Every weapon with enhanced versions gets more durability, based on its +0 durability and rounded up to the next multiple of 5:
  - Earlier tiers +20%, middle tiers +50%, max tier +100%.
  - Weapons that go to +3: +1 earlier, +2 middle, +3 max.
  - Weapons that go to +5: +1–2 earlier, +3–4 middle, +5 max.
  - Wooden weapons (to +9): +1–4 earlier, +5–8 middle, +9 max.
- 90 weapon families, 342 rows. Examples: Silver Sword 20 → 25 / 30 / 40; Iron Axe 25 → 30 / 30 / 40 / 40 / 50; Wooden Sword 10 → 15 (+1 to +8) → 20.
- Charms (お守り) have no durability and are unchanged. Cerberus and Salamander already gained durability when enhanced, so they keep whichever value is higher (Cerberus 5 → 10 / 10 / 10, Salamander 3 → 5 ×4 → 10).

## Personal Special Dance (Skill.bin)
- New personal skill `SID_特別な踊り（個人）`: a copy of the Dancer's mastery skill Special Dance. When the unit uses Dance, the danced ally gets HP/Str/Mag/Dex/Spd/Lck/Def/Res/Cha +10 for the current phase (the original gives Dex/Spd +3).
- Personal type (type 10), so it's always active and shows in the personal slot. It still needs Dance, so it only does something on a unit that can Dance.
- Built from copies of Special Dance's helpers: `SID_[e]特別な踊り（個人）[付与]` (grant) and `SID_[e]特別な踊り（個人）[効果]` (the +10 stat block). It reuses the original visual effect. Dance (`SID_踊る`) attaches the new grant helper alongside the original one. The helper only activates for a unit that has the new skill.
- The danced ally is also healed 10 HP right away, through a fourth helper, `SID_[e]特別な踊り（個人）[回復]`. It uses the same flat-heal effect as Goddess's Grace (effect 9, value 10) and Goddess's Grace's heal animation, and fires when the ally is danced. The +10 HP stat buff raises max HP; this heal restores current HP.
- Given to Fortuna as a forced skill in `Person.bin` (she had no level-up list or forced skills at all), so she has it from now on with no level needed. Her Apsara class can Dance, so it works for her. Person.bin changed only in her row.
- Its description reuses Special Dance's text with +10, so in-game it reads "Dex/Spd+10" even though all nine stats get +10.

## Unit skills review: suggestions applied (Skill.bin, Growth.bin, Person.bin)
Upgrades work like the game's own "+" skills: each one has a higher learn priority, so learning it replaces the earlier version. Each helper skill requires its own main skill, so a replaced version's helpers stop working. Units already past a new level get the skill on their next level-up (the game teaches skipped levels then).

**Fixes**
- 15 skills had list entries I wrote at 8 bytes; the game uses 16. Rewritten with the same content: 11 of Anatolia's Dragon Strikes, Eshmel's first spear, Dance, and Fortuna's grant helper. Fortuna's dance probably didn't work before this.
- Fortuna: her dance's grant helper is now also a forced skill, so it works even though she learned Dance before this skill existed.

**Changed skills**
- Theodora: Royal Resolve trigger 30% → Def%.
- Seteth: Pass Judgment also triggers when Ready for Battle triggers.
- Jasmine: Raging Counter Atk+5; Raging Counter+ Atk+6, Crit+15.
- Goliath: Heavyweight Class also grants Def+2.
- Mikaela: Redblade's Will+ is a flat Atk+6 against adjacent foes.
- Tobias: All-Out Attack trigger Str÷2 → Str.
- Ultand: Pray for Safety also grants Avo+10 / +15.
- Maxim: Blink of an Eye Def+5 and Avo+10; Flickering Edge Atk+4 / +7.
- Aurora: Blinking Star gives Shld+3 against all foes, +6 against undead.
- Nezha: Never Stop trigger 50% / 75%.
- Dietrich: Murderous Intent Crit+15.
- Ursula, Dadao: the 35 versions trigger on Lck / Str instead of half.
- Alexandra: Soar works whenever she's flying.
- Nuzzuo: Precision Strike always gives Hit+10 / +20, and doubles when effective.
- Dante: Stage Directions also grants Avo+10.
- Noctula: Warrior's Clarity Avo+10.
- Fabio: Dark Calling also inflicts Avo-10.
- Buccar: Guardian's Duty 80% damage; Retaliatory Blow+ ×1.5.
- Kiroc: Tyranny also works if the foe is damaged.
- Lilian: Upper Hand needs 90% hit.
- Olympia: Ardent Nosferatu works with all magic.
- Peter: Correct for Drift needs 80% hit.
- Leda: Blindside trigger Spd.
- Esmeralda: Throwing Arm+ is back to vanilla: it works only when throwing a spear (the all-lance change was reverted).
- Sirocco: Goddess's Favor heals 10 HP.
- Troy: Modified Weapon works with any gauntlet.

**Learn levels moved**
- Eshmel Scorching Sun 20 / 35, Hong Hua Amplify Magic 20 / 35, Troy Modified Weapon 20 / 35.

**New skills (level 20 / 35)**
- Aswan: bow Atk+3, Crit+10 / Atk+5, Crit+15.
- Castor: Windstorm Hit/Avo+20 / +25.
- Centurio: Sturdy Corundum plus Def+3 / +5.
- Smyrnos: Dilute Magic plus Res+3 / +5.
- Tahonia: gauntlet art Atk+3 / +5.
- Klapka: Spirit of Silver max +15 / Def+2 per combat (max +16).
- Nathan and Anna: Headlong Rush AS+4, Hit+15 / AS+5, Hit+20.
- Creek: Steady Hands AS+4, Avo+15 / AS+5, Avo+20.
- Jurah: heal 10 / 20 HP after combat.
- Kalla: Great Sniper Evasion plus Atk+3 / +5.
- Credna: Predictive Sense Hit+30 / Hit+30, Atk+3.
- Theodora: Direct Hit +15 / +20 Blaze damage.
- Dietrich: Bestial Impulse +4 per combat / Murderous Intent Crit+25.
- Talimun: Winds of Victory Hit/Avo+25 at 35.
- Cai: Flamekeeper for himself only at 20; the full one stays at 35.
- Aurora: Blinking Star Shld+4 (+8 vs undead) / +5 (+10).
- Mars: Warrior's Eyes Avo+30 / +40.
- Fortuna: Special Dance all stats +15 and heal 20 / +20 and heal 30.

New level-up tables were made for Castor (`LID_カストール`) and Fortuna (`LID_フォトナ`) and linked in Person.bin.

**Descriptions:** these still use the game's original text, so some show the old numbers or conditions until the Skill.msbt text is edited.

## Dark Moon trigger (Skill.bin)
- Dark Moon (`SID_暗月`) now triggers at Mag ÷ 2 %, the same as Amplify Magic (it was Mag %; the original game uses a flat 10%). Its description argument is "Mag ÷ 2". The effect, halving the foe's Shld when attacking, is unchanged.

## Caretaker trigger (Skill.bin)
- Diego's Caretaker (`SID_用心棒` / `SID_用心棒＋`) now triggers at Dex % instead of Res %. The trigger lives in its helper `SID_[e]用心棒[付与]`. The effect is unchanged: adjacent allies can't suffer a follow-up attack during combat. Its range is now within 2 spaces instead of adjacent: the outer range of `SID_用心棒` went from 1 to 2, which matches Caretaker+. The description's stat argument is now "Dex", so the trigger stat should read correctly in-game. The word "adjacent" in the description stays until the text is edited.

## Adjacent-ally skills extended to 2 spaces (Skill.bin)
Every skill that affects adjacent allies now reaches allies within 2 spaces. The change is the outer range, from 1 to 2. Where a "+" version already reached 2 spaces, it now reaches 3, so the upgrade still adds something.
- Patch Up (Ultand).
- Pray for Safety / Pray for Safety+ (Ultand).
- Sage Advice; Additional Intel / Additional Intel+ (Bonaventure).
- Brave Assist (Gaitz).
- Spirits' Guidance (Ninae) goes from 1 to 2; Spirits' Guidance+ goes from 2 to 3.
- Watchfulness / Watchfulness+ (Sha Lan).
- Silver Maiden (Alexandra) now counts allies within 2 spaces. Its counter helper changed too.
- Caretaker (Diego) was already set to 2.
- Unused data, so no effect in game: Brave Assist+ and Caretaker+ went from 2 to 3. Patch Up+ was already 3. No unit, class or item has any of them.
- Class and general skills: Barrier, Attack Formation / Attack Formation+, Defense Formation / Defense Formation+, Protect Allies.
- Not changed:
  - skills aimed at adjacent foes (Pin Down, Bind skills, Rein, Threaten, Distraction, Close Quarters, Dark Calling);
  - movement assists (Swap, Draw Back, Shove, Propel);
  - "against an adjacent foe" combat skills.
- The in-game descriptions still say "adjacent" until the text is edited.

## Blacksmith can use white magic (Job.bin)
- Blacksmith (`JID_鍛冶師`, 锻造师) now has white magic, set the same as its black magic. Proficiency went from −1 (can't use) to 1, and the rank cap went from 0 to 3. Nothing else about the class changed.

## Skill text (Msg/USen + Msg/CNzh Skill.msbt.zst, plus label pointers in Skill.bin)
These are built from the Msg folders you sent. Only Skill.msbt changed. The other 1,046 message files are untouched, so they aren't in this package.
- New names for the level 20/35 upgrades, which used to show the same name as the original:
  - "+" at Lv 20 and "++" at Lv 35: Direct Hit, Princess of Arrows, Blinking Star, Special Dance, Predictive Sense, Windstorm, Sturdy Corundum, Headlong Rush, Steady Hands, Great Sniper Evasion, Warrior's Eyes, Dilute Magic, Python Technique, Spirit of Silver.
  - "+" only: Bestial Impulse, Winds of Victory, Goddess's Favor (Jurah Lv 35).
  - Cai's Lv 20 skill is now "Flamekeeper (Self)" / 冥炎之主（自身）.
- Rewritten descriptions (English and Chinese) for every skill whose effect changed. Chinese text now names the trigger stat in Chinese (力量/技巧/幸运…) instead of showing the English "Str/Dex".
- All the adjacent-ally skills now say "within 2 spaces", and Spirits' Guidance+ says 3. Dark Calling+ and Dark Calling++ say 2 and 3 spaces.
- The texts shown on allies are updated too: Pray for Safety, Dark Calling, Stage Directions, Caretaker, Additional Intel and Special Dance.
- Implementation: 76 new text labels (`MSID_FWMOD_*`, `MSID_H_FWMOD_*`) were added. Where a label was used only by changed skills, its text was edited in place (24 labels). Text that unchanged skills still use was left as it was.

## Personal copies renamed
The original skills keep their names.
- Kalla: Great Sniper Evasion copy → **Huntress's Grace / 猎神之姿**, with + at Lv 20 and ++ at Lv 35.
- Fortuna: Special Dance copy → **Fortune's Dance / 命运之舞**, with + at Lv 20 and ++ at Lv 35.
- Credna: Hurdle copy → **Divine Hurdle / 神之障壁**.

## Chinese text, Makeshift+/++, Fortune's Dance icon, name fix
- **English stat names in the Chinese text.** Your mod fills the trigger stat into descriptions from Skill.bin, as English words like "Dex" or "Mag ÷ 2". Both languages share those values, so Chinese descriptions showed English. The stat is now written into the Chinese text directly (技巧, （魔力÷2）, …). This affects 66 descriptions, including Makeshift. English text is unchanged.
- **Credna** learns Makeshift+ at Lv 20 and Makeshift++ at Lv 35. Each one replaces the one before it.
  - Makeshift+: Dex %, then Lck % (two separate rolls; either one triggers it).
  - Makeshift++: Dex %, Lck %, then Str % (three rolls). The game can't add stats together into one chance, so this is three separate rolls instead.
  - The extra rolls are hidden helper skills. Base Makeshift's learn priority was set to 1 so the upgrades can replace it.
- **Fortune's Dance** (and +/++) now uses the Dance icon `IconSkill_Dance`.
- **Name fix.** The Lv 20/35 upgrades share the original skill's name label again, and the "+"/"++" comes from an argument. The game replaces an old skill with its upgrade only when both have the same name label, and yesterday's new labels could have stopped that from happening. Cai's skill still shows "Flamekeeper (Self)" / 冥炎之主（自身） through an argument.

## Icons for created skills
- The game finds a skill's icon by its ID (`IconSkill_<SID>`) when no icon is set. New skills such as `SID_弓姫（改）` have no artwork under their own ID, so they showed blank.
- All 32 created skills that had no icon set now point to the original skill's icon. For example, `SID_弓姫（改）/（極）` use `IconSkill_SID_弓姫`.
- Fortune's Dance and its +/++ versions now use `IconSkill_SID_特別な踊り`, the same icon as Special Dance. Before, they used the Dance command icon.

## Upgrade replacement: equip priority
- In the base game, each upgrade has a higher 装備優先 (equip priority) than the skill it replaces. For example, All-Out Attack is 200 and All-Out Attack+ is 210, and Swords Lv1–5 go 10, 20, 30, … Upgrades with the same name label and a higher priority replace the old skill.
- My Lv 20/35 copies kept the same 装備優先 as the original. Direct Hit, Direct Hit+ and Direct Hit++ were all 220, so the upgrades didn't replace the original. Every copy now gets the original's value +10 at Lv 20 and +20 at Lv 35.
- Flamekeeper (Self) is now 190, below Flamekeeper's 200. Windstorm's learn priority went from 0 to 1, in line with its upgrades.
- Units who already learned two tiers keep both until the save is cleaned up. Replacement only happens at the moment a skill is learned.

## Anna: new personal skill "Sleight of Hand / 妙手"
- Removed from LID_アンナ: Elephant Rush, Steady Hands and Headlong Rush (all Lv 1), plus the Headlong Rush+/++ upgrades at Lv 20/35.
- New personal skill line:
  - Lv 1 Sleight of Hand: Avo+15, Crit+10 during combat. Atk+4 more in a combat where she avoids an attack.
  - Lv 20 Sleight of Hand+: Avo+20, Crit+15, Atk+5 on avoid.
  - Lv 35 Sleight of Hand++: Avo+25, Crit+20, Atk+6 on avoid.
  - Each tier replaces the one before it.
- How it's built:
  - The main skills (`SID_妙手（アンナ…）`) are copies of Headlong Rush with its attacks-first condition removed.
  - The on-avoid part is a hidden copy of Flickering Edge (`SID_[e]妙手（アンナ…）[回避]`) for each tier. All three are in Anna's forced skills (Person.bin), and each one only works while she owns its tier.
  - The Atk bonus applies to both physical and magic attacks.
  - Icon: `IconSkill_SID_影晦まし`.

## Kiroc, Catania, Theodora
- **Kiroc (Menace / 威迫):**
  - Menace now triggers at Dex % (was Cha ÷ 2).
  - Menace+ rolls Dex %, then Spd %. Either roll triggers it. The Spd roll is a hidden helper `SID_[e]威迫＋[速さ]` in Kiroc's forced skills (Person.bin).
  - Possible side effect: if both rolls succeed in the same combat, the foe's Ddg may be halved twice.
- **Catania (Wind My Friend+ / 风を味方に＋):**
  - The Atk+3 part now needs only AS ≥ foe's AS (was AS+5).
  - The Avo+20 part still needs AS ≥ foe's AS+8.
  - Base Wind My Friend (Lv 20) is unchanged.
- **Theodora:**
  - At Lv 35 she now learns Elephant Rush (戦象の進撃, Anna's old skill: +1 use of Staggering Blows when she's an elephant rider) instead of Direct Hit++. Direct Hit+ at Lv 20 is now her top tier.
  - Save: Direct Hit++ was swapped back to Direct Hit+ in her learned and equipped skills, and Elephant Rush was added.

## Credna: Predictive Sense removed
- Removed from LID_クレール: Predictive Sense (Lv 1), Predictive Sense+ (Lv 20) and Predictive Sense++ (Lv 35). Her list is now Makeshift (Lv 5), Divine Hurdle, Makeshift+ (Lv 20) and Makeshift++ (Lv 35).
- Orchel still has Predictive Sense, and the skills themselves stay in Skill.bin.
- Save: Predictive Sense+ was removed from her learned skills.

## Class mastery buffs (44 skills)
These apply to everyone with the skill, enemies included. The full list with old and new values is in the "Mastery buffs" tab of the review sheet. Description numbers come from each skill's arguments, so the in-game text updates automatically.
- **Tier 1 Basics:** Attack Basics Str+3, Defense Basics Def+3; Hunting, Magic and Offense Basics +2 to both of their stats.
- **Tier 2:**
  - Ravaging Arts: crit damage +10.
  - Crescendo: Hit+5 per kill, still capped at +30 (stacks reduced from 10 to 6).
  - In Shadow Avo+20; Great Counter Atk+5; Regroup Avo+30; Attack, Get Back Avo+20; Bind Dexterity −5.
  - Piety Lck+5; Sense Threat Avo+30; Bolster Health HP+5; Protecting Wings Res+5; Charger Prt+15.
- **Tier 3:**
  - Marksmanship Hit+20; Hunter's Eye Atk+5; Countershot 75%.
  - Special Dance (the Dancer version, not Fortuna's) Dex/Spd+5; Brace Prt+5; Focused Counter Hit+20; Practiced Art Hit+15.
  - Bind Speed −5; Barrier Res+5; Song of Courage +3; Besieger Hit+30; Elephant Vanguard Hit+20.
- **Tier 4:**
  - Resolute Stance Shld+8; Intercept −8 damage; Bind Resistance −5; Song of Calm Res+3; Magic Burial Atk+10.
  - Lightning Reflexes needs AS+7; Ambush Atk+6.
- **Tier 5 Divine skills:** +15.

## Jurah: Frozen Mirror / 冰镜之佑 (replaces Divine Protection)
- New Lv 1 personal skill, a stronger version of Jurah's Ice Mirror: she takes 25% damage from critical hits (the shield gives 50%) and gets Ddg+20.
- How it's built:
  - The crit-damage part is a copy of the Ice Mirror's effect (`SID_ジュラの氷盾効果`) with its forced shield equip removed.
  - The Ddg+20 is a hidden helper in her forced skills (Person.bin).
- Save: Divine Protection was swapped for Frozen Mirror in her learned skills.

## Proficiency-level abilities buffed
These apply to all 7 weapon types, for everyone who uses them, enemies included. The in-game numbers update automatically.
- **Weapon proficiency skills**, the same for all 7 weapon types:

  | Skill | Was | Now |
  |---|---|---|
  | Lv 1 | Hit+3 | Hit+5 |
  | Lv 2 | Hit+5 | Hit+10 |
  | Lv 3 | Hit/Avo+5 | Hit/Avo+10 |
  | Lv 4 | Hit/Avo+7 | Hit/Avo+15 |
  | Lv 5 | Hit/Avo+10 | Hit/Avo+20 |
  | Faire | Hit/Avo+10, Atk+3 | Hit/Avo+20, Atk+5 |

- **Knightly Senses** and **Read the Winds:** Avo+20 (was +10).
- **Vanguard / Vanguard+:** Shld+3 / +6 (was +2 / +4).
- **Flitting Flier / Flitting Flier+:** Avo/AS+3 / +6 (was +2 / +4).
- **Airfighter / Airfighter+:** Hit+10 / +20 (was +5 / +10).
- **Build / Build+:** Bld+7 / +15 (was +5 / +10).
- **Unchanged:** Infantry/Cavalry Move (terrain cost −1/−2) and Gambit Mastery (+1 gambit use).

## Proficiency abilities, part 2 (the per-unit pools)
Each unit's own level-up list has extra abilities learned from infantry, armored and command proficiency. These now get the same kind of buff. Numbers are listed as old → new, and description numbers update automatically.
- **Infantry:**
  - Close Quarters Mov −1 → −2 (+: −2 → −3).
  - Steady Shot Hit 5 → 10 (+: 10 → 20).
  - Dodge Avo 5 → 10 (+: 10 → 20).
  - Positioning Avo 10 → 20 (+: Avo 15 → 25, Shld 3 → 5).
  - Avoid Fatality Ddg 10 → 20 (+: 20 → 30).
  - Sniper Evasion Avo 10 → 20 (+: 20 → 30).
  - Surprise Attack Hit 15 → 25; Close-Call Evasion Avo 20 → 30; Combat Advantage Atk 5 → 8.
- **Armored:**
  - Narrow Defense Shld 3 → 5.
  - Armored Combat Dex 5 → 8 (+: 10 → 15).
  - Bowblock and Spearblock Shld 5 → 8; Superior Bowblock 10 → 15.
  - Armored Leap Avo 10 → 20 (+: 20 → 30).
  - Resistant Armor Res 5 → 8 (+: 10 → 15).
  - Absolute Defense / + Shld 10 → 15.
- **Command:**
  - Attack Formation and Defense Formation +1 → +2 (+: +2 → +3).
  - Distraction Hit −3 → −5 (+: −5 → −10); Rein Avo −3 → −5 (+: −5 → −10); Threaten Crit −5 → −10 (+: −10 → −15).
  - Counter Snipers, Cavalry, Mages and Fliers (and their + versions) Hit/Avo −5 → −10.
  - Frontline Gambit Atk 5 → 8.
- **Left alone:**
  - proc skills: Evasion, the Fends, Crit/Pursuit Defense, Healing Armor, Counterflurry, Heavy Break;
  - movement and utility: Armored Move, Infantry Move, Pass, Canto, Gambit Mastery.

## Proficiency abilities, part 3 (the ones left alone before)
- **Proc skills now roll the full stat instead of half:**
  - Evasion: Lck ÷ 2 → Lck. Evasion+ already used Lck.
  - Absolute Defense: Def ÷ 2 → Def. Absolute Defense+ already used Def.
  - Magic Fend → Res, Strength Fend → Str, Dexterity Fend → Dex, Luck Fend → Lck, Defense Fend → Def.
- **Armored Move:** Mov +2 (was +1); Armored Move+ Mov +3 (was +2).
- **Infantry Canto:** move up to 2 spaces after combat (was 1).
- **Gambit Mastery:** +2 gambit uses (was +1).
- **Still unchanged:**
  - Crit Defense and Pursuit Defense (Def %), Healing Armor (Mag %), Counterflurry (Dex %): these already roll the full stat.
  - Heavy Break / + (×1.5 / ×2) and Pass.
  - Infantry/Cavalry Move: terrain cost can't drop below 1, so −3 would barely differ from −2.
- Text: the Fend descriptions were edited in English and Chinese. Evasion and Absolute Defense update through their arguments, and their Chinese text was edited.
- Reverted: Evasion is back to Lck ÷ 2 % and Absolute Defense to Def ÷ 2 %, because their "+" versions are the full-stat upgrade. The Fends have no "+" versions, so they keep the full-stat trigger.

## Anna: Sleight of Hand reworked around Foul Play (Trickster mastery, range 1–5)
- New effect: after Anna uses Foul Play, she gets a buff that lasts until her next phase:
  - Sleight of Hand: Atk+3, Avo+15, Crit+10.
  - Sleight of Hand+: Atk+5, Avo+20, Crit+15.
  - Sleight of Hand++: Atk+7, Avo+30, Crit+20.
- Removed: the old always-on Avo/Crit bonus and the extra Atk after avoiding an attack. Her forced skills no longer carry the old avoid helpers.
- How it's built:
  - It's a copy of Maxim's Blink of an Eye (瞬転), which buffs after Swap. Each tier has a helper chain `SID_[e]妙手（アンナ…）[付与] → [完了付与] → [効果]2`.
  - Each `[付与]` requires both Foul Play (`SID_トリック`) and its own tier. The `[付与]` helpers are in Anna's forced skills (Person.bin).
- She needs Foul Play available, i.e. the Trickster mastery learned and equipped.

## Awakened gauntlets + Anatolia's class
- Awakened (`JID_覚者`, 觉者) already has gauntlet proficiency 1, so it can already use gauntlets. Job.bin is unchanged for this.
- Save: Anatolia's current class changed from War Monk (`JID_バトルモンク`) to Awakened. Awakened was already in her unlocked class list. The change was made in the main save data and in both snapshots inside the save.

## Anatolia: Blaze Art burst stages greyed out (fix attempt)
- Her higher Dragon Strike stages are "burst" skills. They aren't learned; the game swaps to them when the Blaze gauge reaches each stage's threshold (3/6/9/11).
- In the base game, every burst-only skill has learn priority 0. Eshmel's 白鴉烈光槍２–５ and all other flame lords' bursts follow this.
- During the duplicate fix I had given all of Anatolia's arts learn priorities, including the burst-only stages. Those stages had the same name and the same or higher priority as the art she actually holds.
- Fix: 12 burst-only stages are back to priority 0: 龍波２/３, 煌龍波0/煌龍波, the 七星回旋 2/3/煌龍波/波動廻龍勁, and the 七星遁甲 2/3/煌龍波/波動廻龍勁 stages. The 4 learned arts keep their priorities so they still replace each other on level-up: 龍波０, 龍波１, 龍波１（七星回旋）, 龍波１（七星遁甲）.

## Upgrade IDs renamed to the base game's "＋" pattern
- **What your save showed:** units kept both tiers. Credna had Makeshift and Makeshift+, Anna had Sleight of Hand and Sleight of Hand+, and 12 others were the same. Base-game upgrade chains replaced correctly in the same save: for example, Sofia only has Distant Healing+, and Anatolia's Fluidity was replaced by Fluidity+.
- **The data difference:** every field matches the base-game pairs except the skill ID itself. Base-game upgrades are always `SID_X` → `SID_X＋`, while mine were `SID_X（改）` / `SID_X（極）`.
- **Conclusion and fix:** ability upgrades seem to be matched by ID. All 36 upgrade IDs were renamed to that pattern in Skill.bin and Growth.bin. For example, `SID_業師（改）/（極）` became `SID_業師＋/＋＋`, and `SID_妙手（アンナ改）` became `SID_妙手（アンナ）＋`. The full list is in rename.json.
  - Murderous Intent's Lv 35 version became `SID_殺意＋＋`, because the base game already has `SID_殺意＋`.
- Helper skills keep their old internal IDs. The references to the renamed skills inside them were updated.
- **Save:** the renamed IDs were swapped in, and the lower tier was removed for the 14 units that had both (main save data and both snapshots).

## Anatolia's Blaze Arts restored to the base game's setup
- In the base game she has all four Dragon Strike sets and Celestial Flow 1–3 from the start (Growth level 0). Story flags `使用許可_流気功１/２/３` decide which set shows: each set has a required flag and a disabling flag.
- Earlier I had moved them to Lv 1/10/20/35, removed the flags and added learn priorities. With the flags gone, every set was visible at once, which is why the same arts showed up several times.
- Restored to the base game: learn priority, required flags and disabling flags for all 龍波/煌龍波/波動廻龍勁/七星天龍勁 skills, Grasp Truths (天柱) and Celestial Flow; and Growth levels back to 0 for those 8 rows.
- Kept:
  - Your Dragon Strike hit rates (75 / 90 / 100).
  - Variable.bin's default 1 for `使用許可_流気功１`. Your save already has flags 2 and 3 set by the story, but flag 1 isn't stored, and Grasp Truths needs it. Adding a flag to the save would mean resizing data the save tool can't safely resize.
- Save: added back the base-game skills she was missing (Dragon Strike sets 0, 1 and 七星回旋, plus Celestial Flow 1 and 2). With your flags, only the 七星遁甲 set is shown, and Celestial Flow 1–3 stack again (Avo+3 each).

## Personal-skill upgrades: hidden type so they actually work
- **What you saw in game:** the personal slot showed the plain skill with plain numbers, even with the "+" learned.
- **Explanation:** the personal slot holds the unit's first personal-type (種類 10) skill from Growth. A second personal-type skill learned later sits in the learned list but does nothing.
- **Fix:** every personal-type skill learned above Lv 1 is now type 0, a hidden skill that works automatically, like the base game's 同時習得 helpers.
  - The 13 personal "+"/"++" lines: Aurora, Aswan, Anna, Castor, Kalla, Creek, Klapka, Smyrnos, Centurio, Tahonia, Nathan, Fortuna, Mars.
  - Also Jurah's Goddess's Favor / +, Dietrich's Murderous Intent++, and Theodora's Elephant Rush.
- **No doubling:** each lower tier now lists the higher tiers in its 無効スキル (disable skills), so the base turns off once "+" is learned, and "+" turns off once "++" is learned.
- The personal slot still shows the plain name, since that comes from Lv 1. The numbers in combat come from the highest tier owned.

## Personal "+" in the personal slot (test build; replaces the hidden-type approach above)
- **Goal:** the personal slot should show and use the upgraded version.
- **Changes:**
  - The 14 personal upgrade lines are personal type (10) again, with no disable-skill links between tiers.
  - In each of those units' Growth lists, the tier rows are reordered highest level first (Lv 35, Lv 20, Lv 1), using the same row slots.
- **Theory:** the personal slot takes the first personal-type row the unit has reached, going down the list. Eshmel's first personal-type row is at Lv 10, which fits this.
  - At Lv 20+ the slot would then show and use "+", and at Lv 35+ "++".
  - If the game picks the lowest-level row instead, the slot just shows the plain skill with plain numbers, as before.
- **Kept as hidden type 0:** Jurah's Goddess's Favor line and Theodora's Elephant Rush. These units already have a different personal skill.

## Stat bonus cap raised (Variable.bin)
- `増強_限界_友軍` caps how much items and abilities can add to a stat on your side. It was 10 and is now 99, the same as the enemy-side cap `増強_限界_敵軍`.
- Divine +15 skills, stacked buffs and stat items now apply in full.
- Your saves don't store this value, so it takes effect immediately.

## Badhbh Cath gauntlets, Valkyrium swords (Job.bin)
- Badhbh Cath (`JID_バイヴ・カハ`, 巴伊波·卡哈): gauntlet proficiency went from ✗ to 1, and its gauntlet rank cap from 0 to 7.
- Valkyrium (`JID_ヴァルキュリウム`, 瓦尔基里姆): sword proficiency went from ✗ to 1, and its sword rank cap from 0 to 7.
- These are set the same way as Blacksmith's white magic. Blacksmith's white magic is still in place.
- Save: Loretta and Ursula were each given a Levin Sword+3 (`IID_サンダーソード＋３`, the highest forge level) as their first item. Catania already had one. The change was made in the main save data and in the snapshot inside the save.

## Nimble Avo (Shadow Seeker / Trickster)
- New class skill `SID_軽身回避＋２０` "Nimble Avo +20 / 轻身回避+20": Avo +20, no weapon requirement.
- Added to the class skill list (Job 所持スキル) of Shadow Seeker and Trickster. Text added to USen/CNzh Skill.msbt.

## Personal skill tiers no longer stack
- Every personal skill with +/++ tiers (Python Technique, Steady Hands, Dilute Magic, Sleight of Hand, Princess of Arrows,
  Warrior's Eyes, Windstorm, Murderous Intent, Fortune's Dance, Huntress's Grace, Headlong Rush, Blinking Star,
  Spirit of Silver, Sturdy Corundum): the lower tier, and any helper skill tied to it, is switched off (無効スキル) while a
  higher tier is learned. Totals now match each tier's description instead of adding up.
- Windstorm+/++ data set to Hit/Avo +20/+25; Fortune's Dance+/++ helpers give stats +15/+20 and heal 20/30 (matching text).

## Dante – Stage Directions uses Dante's own full Cha
- The trigger roll moved from the ally's buff helper (ally's Cha ÷ 2) onto Dante's personal skill itself (all tiers):
  Trigger % = Cha. Text updated (USen/CNzh).
- Lower-tier Stage Directions helpers switch off once Dramatic Effect / Dramatic Effect+ upgrades them (no double buffs).

## Guzran – Top Form / Top Form+ raise Hot-Headed to +20 / +30
- Hot-Headed+ (from Top Form) grants Hit/Avo/Crit +20; Hot-Headed++ (from Top Form+) grants +30. Base stays +10.
- The +10 / +20 helpers switch off once a higher tier is active (no stacking).

## Items
- Ugo's Bow (IID_ウゴウの弓 and its story copy) weight 50 → 10.
- Chinese item text (Msg/CNzh/Item.msbt): accessory trigger rates now use Chinese stat names instead of the English
  argument (Wander/Bolt/Conflagrant/Verdant/Scourge/Nullwind/Miracle Gems, Electron Agitator, Poisonbone Chain).

## Mars – Warrior's Eyes: sword Rng +1
- New hidden skill `SID_[e]戦神の眼[剣射程]` (effect 3 = Rng +1) active while Mars has any tier of Warrior's Eyes and
  is equipped with a sword; disabled by personal-skill seal like the personal itself. Added to Mars's forced skills (Person.bin).
- Warrior's Eyes description gains a line: "Grants Rng+1 when equipped with a sword." / 「装备剑时，射程+1。」

## Story-based unit skills: 68 hidden, always-on skills + 4 learnable arts
Hidden skills: new rows `SID_[e]FW_*` in Skill.bin (172 rows), no name or description, invisible (表示 4), attached to each
unit through Person.bin forced skills (強制スキル), so they need no slot and no save change. Full list with backstories is
in the review workbook, tab "Skill ideas".
- Partner bonuses, now two-way (both units get the bonus within 2 spaces of each other): Ursula–Talimun, Olympia–Leda,
  Buccar–Leda, Mikaela–Mu, Ultand–Aurora (both also heal +10 with healing magic), Peter–Cai, Castor–Cai, Dadao–Anatolia,
  Maxim–Bertrand, Centurio–Fianna; Diego–Orchel when adjacent (Orchel's side uses the unused `SID_オルヘル隣接` marker).
  Creek and Nathan keep their own matching pair (Creek AS/Hit, Nathan Atk/Prt). Each unit in a pair carries a marker
  `SID_[e]FW_mk_<name>`; the bonus rows are `SID_[e]FW_<unit>_with_<partner>`.
- Auras: Peppe (foe Hit halved; the roll is on Peppe's aura itself, Trigger % = Peppe's Cha, same method as Dante's
  Stage Directions), Aswan, Yang Jie (start-of-phase cleanse), Aurora (terrain cost −1), Credna (arts keep durability, 30%),
  Jurah (regen), Klapka (half gambit damage), Sirocco (random bonus), Tobias (adjacent allies take 80% damage),
  Talimun (Lck +5 to all allies).
- Fortuna – Weaver of Time: allies within 2 spaces survive a lethal hit with 1 HP (Trigger % = that ally's Lck ÷ 2);
  foes within 2 spaces get Spd −3.
- Hong Hua – Borrowed Heart: while Amplify Magic's Atk bonus is active, Hit +15 and her hits drain half the damage dealt.
- Goliath – Roar of the Arena: after defeating a foe he gets Atk +3 until his next phase, and while it lasts allies
  within 2 spaces get Atk +3.
- On hit: Anna (Numb, Lck%), Dante (Jinx, Cha%), Bonaventure (Foil, Dex%), Fabio (Def/Res Shift with magic),
  Tahonia (Immobilize with gauntlets, Str÷2%), Mu (Poison + immune), Ninae (max HP −5), Cai (cancels Underworld Boon, Dex%).
- Weapon-linked (a marker added to the weapon's equip skills in Item.bin): Bertrand + Bloodaxe (heal 5 on hit),
  Inyoni + Ugo's Bow (Rng +1, Crit +15, Avo −20), Nezha + Windfire Rings (Mov +1; AS +3 when attacking first).
- Others: Catania/Mars kill stacks, Loretta/Simon (HP ≤ 50%), Zarcone, Majide, Io, Esmeralda, Ludia, Jasmine, Benditz,
  Kiroc, Noctula, Tialla, Halvin, Sofia, Guzran, Seteth, Nydine, Alexandra, Orchel, Anatolia, Troy, Theodora, Smyrnos,
  Fianna, Gaitz, Leda, Sha Lan, Nuzzuo, Dietrich.
Learnable arts (Growth.bin, Lv 25; also added to the current save since everyone is past Lv 25):
- Lysander: Charge (`SID_突進（味方）`). Eshmel: Sol (`SID_太陽`).
- Lilian: Crackshot `SID_FW_神射` — Deadeye without its Hit −30 (new name label MSID_FW_Crackshot / 神射).
- Kalla: Hunting Chant `SID_FW_狩猟の歌` — once per map (new labels MSID_FW_HuntChant / 狩猎之歌, MSID_H_FW_HuntChant).
All of this is untested in game.

## Story skills, round 2
- Peppe (Unifier's Majesty): the roll now uses Peppe's own Cha (rolled on the aura itself, the same way as Dante's Stage
  Directions); Peppe's own copy rolls his Cha too.
- Credna (Divine Forge): two auras — one rolls Credna's Dex, the other rolls the ally's own Dex; either one keeps the
  weapon's durability.
- Partner bonuses now go to both units: each holder carries a marker (`SID_[e]FW_mk_<holder>`, Diego's is adjacent-only)
  and the partner gets a copy of the bonus (`SID_[e]FW_<partner>_with_<holder>`). Creek and Nathan each get both
  Twin Jewels bonuses when together; Cai can get Peter's and Castor's; Leda can get Olympia's and Buccar's.
- New hidden skills:
  - Fortuna "Time Weave": the ally she dances for also gets Mov +1 and AS +5 for that phase; foes within 2 spaces get AS −5.
  - Hong Hua "Two Hearts": at HP ≤ 50%, Mag +4 and her magic attacks restore HP equal to 50% of the damage.
  - Goliath "Rampage": after defeating a foe, he can act again (Trigger % = Str ÷ 2).
- Dante: Stage Directions and Dramatic Effect (all tiers) reach allies within 6 spaces instead of 2. Text updated
  (USen/CNzh "within 6 spaces" / 「周围6格内」).
Untested in game.

## Majide always wears his caped outfit (AssetTable.bin)
- His look comes from rows matched by conditions (`AID_マジーデ` + class/situation). Two of those rows set the
  cape-less body `CD_095(-A)`: the main one (all classes outside part 3) and the default-costume/hub/demo one. Both now
  use `CD_095`, the body of the "マント有り" (with cape) row. The four named preview rows (normal, axe, mount check,
  look check) were switched to `CD_095` as well. Nothing else in the file changed.
- Built on the AssetTable from the Nov 18 "Part 1 class looks" build (test packs A and B share it), so those looks and
  the Timeskip toggle are kept.

## Trigger-based hidden skills now flash when they fire
- 13 hidden skills with a Trigger % now show a name banner and icon on activation (表示 7, like the game's own hidden
  helpers such as Hidden Evilbreak); they still don't appear in the skill list. Names added as `MSID_FW_<unit>` (USen/CNzh).
- Peppe Unifier's Majesty / 统一者的威仪 (Intimidate icon), Credna Divine Forge / 神匠之炉 (Makeshift icon),
  Anna Hard Sell / 强行推销 (Distraction icon), Dante Scathing Review / 尖刻剧评 (Stage Directions icon),
  Bonaventure Counterplot / 反制之策 (Sage Advice icon), Tahonia Python Coil / 巨蟒缠身 (Python Technique icon),
  Cai Hell's-Eye / 地狱之眼 (Light of Salvation icon), Ludia Senghor Discipline / 桑戈尔军规 (Caretaker icon),
  Jasmine Palma Stand / 帕尔玛死守 (Expert Counter icon), Theodora Unbowed Queen / 不屈女王, Guzran Unkillable / 不死之身
  (Miracle icon), Yang Jie Drunken Sermon / 醉禅说法 (Pray for Safety icon), Goliath Rampage / 暴走.
- All icons are ones the game already uses.

## Guzran – Unkillable rolls on Str
- The hidden Miracle skill `SID_[e]FW_Guzran` now triggers on Str % (was Lck ÷ 2). The Crit +20 after it fires is unchanged.

## Fixes after first test
- Goliath "Rampage": the act-again effect doesn't work on the unit itself, so it is now: after defeating a foe he can
  move again up to 3 spaces and gets Atk +5 until his next phase. The "Rampage / 暴走" banner still shows when it fires.
  (Does not stack with another canto in the same action.)
- Dante: Stage Directions and Dramatic Effect range 6 → 5 (text "within 5 spaces" / 「周围5格内」).
- Eshmel: Light of Salvation (and the unused + tier) range set to 5 (was 2 / 3). Its text reads the number from the
  data, so it now says 5.
- Eshmel's Sol couldn't be equipped: `SID_太陽` is the weapon art of Solel's Radiant Spear (`IID_ソレルの輝槍`), and weapon
  arts have no equip-list slot (装備優先 0). Set 習得優先 1 / 装備優先 151 so it shows in her arts list like a learned art.
  Kalla's Hunting Chant copy had the same problem (装備優先 0) and now uses 121, like other support arts.
- Eshmel: the Sol art still couldn't be used, so it is now a hidden passive `SID_[e]FW_Eshmel_sol`: when her spear attack
  hits, she recovers HP equal to 50% of the damage (Trigger % = Cha); flashes "Sol / 太阳" (Scorching Sun icon).
  Her Lv 25 Growth entry points to the passive; `SID_太陽` (Solel's Radiant Spear's own art) is back to its original data.
- Nydine "Ornius Companion": Mov +1 (mounted) stays; the attack-first AS/Ddg part is replaced by Mag +2 for each foe she
  defeats, until the end of the map (max +10).
- Hong Hua: Wandering Wall and Glass Wheel moved from Lv 45 / 48 to Lv 30 in her level-up list (LID_コウカ). Spells added
  to the save while she was below their level disappeared when a battle started, so the game seems to check spells
  against her level-up list.
- Hong Hua: five more spells in her level-up list (LID_コウカ): Lv 42 Sword of Judgment (裁きの剣), Lv 44 Death Γ (デスΓ),
  Lv 46 Banshee Θ (バンシーΘ), Lv 48 Earth's Jaws (大地の顎), Lv 50 Agnea's Arrow (アグネアの矢).
- Hong Hua: no dark spells. Her level-up list is now Lv 42 Sword of Judgment (裁きの剣), Lv 44 Excalibur (エクスカリバー),
  Lv 46 Agnea's Arrow (アグネアの矢), Lv 48 Earth's Jaws (大地の顎), Lv 50 Fimbulvetr (フィンブルの夜).
  Death Γ and Banshee Θ removed.
- Hong Hua: no ice or wind spells either. Excalibur and Fimbulvetr removed; her added level-up spells are now
  Lv 42 Sword of Judgment (裁きの剣), Lv 46 Agnea's Arrow (アグネアの矢), Lv 48 Earth's Jaws (大地の顎).
- Smyrnos's Thunder Gauntlets (史米尔诺斯之雷甲, base and +1/+2/+3): still Str-based, plus Atk +1 for every 5 Mag
  while equipped (20 hidden tiers `SID_[e]FW_ThunderFist_mag5` … `mag100`, each "Mag ≥ N → Atk +1", always on).
  The Thoron Gauntlet art gets the same bonus. Chinese item help adds "魔力每5点，攻击+1。".

## Code patch (exefs)
- exefs/DB93B0125F4850601D61C3EDDE012F8EB2ECFE77000000000000000000000000.ips (IPS32, for game build ID DB93B012…FE77 only).
  Blessing selection limit 4 -> 7 (all gods):
  - 0x014927D4 `cmp w10,#4` -> `cmp w10,#7` in TempleMiracleMenuItem's "can select" check (selecting works while count < limit).
  - 0x01491B60 / 0x01491CE0 `mov w2,#4` -> `#7`: the number in "You can select N blessings".
  - 0x01490E98 `mov w2,#4` -> `#7`: the max shown next to the selected count.
  - 0x0188F37C `ccmp w25,#4` -> `#7`: the battle "Invoke Blessing" menu stopped adding entries after 4.
  Offsets in the file are memory addresses + 0x100 (NSO header), as Eden/yuzu expect.
  Mounts and battalions on any route (18 more records, each a `bl 0x827940` -> `mov w0,#1`):
  - In Part 3 the game only allows mounts if Cai's Part 2 route is cleared (`2部クリア_カイ篇`) and Cai is in the army,
    and battalions only if Theodora's is (`2部クリア_セオドラ篇` + Theodora). Outside Part 3 it allows them on the matching route only.
  - Every call of that check for Cai (route 1) or Theodora (route 3) now answers yes: the battle prep Mount/Battalion option
    (0x017E6EC8, 0x017E6F18), Auto/All-auto menus (0x017E16B0, 0x017E677C, 0x017E67BC), unit info page tab (0x01702228),
    battalion/mount info panels (0x01641A48, 0x015A42FC, 0x015A449C), item enable checks (0x015D1A28, 0x015D1B48,
    0x015D1C6C, 0x015D1D54), hub stable/barracks availability (0x00827A44, 0x00827A9C), barracks facility (0x00953BB0),
    Obelisk mount depository "needs Cai" (0x009E1318) and battalion depository "needs Theodora" (0x019D1EDC).
  - Not changed: Dietrich (route 2) and Leda (route 4) checks, Cai's own join check, and the story's `禁止_乗り物` /
    `禁止_軍団兵` flags (chapters that forbid mounts/battalions still do).
  Build from Strength: Str/4 instead of Str/5 (43 more records). Build = max(0, Str ÷ 4 + Build bonuses from skills/items),
  rounded down, e.g. Str 20 -> Bld 5 (was 4), Str 40 -> 10 (was 8). Each place the game works out Build had
  `mov wN,#0x6667; movk wN,#0x6666,lsl #16; smull; asr #33` (x/5); now `mov wN,#0; movk wN,#0x4000,lsl #16; ...; asr #32` (x/4):
  - attack-speed weight penalty in combat (0x006E0AE0..0x006E0AF4)
  - the two stat getters that return Build (0x006FF364.., 0x006FF6A8..)
  - status/forecast screens (0x017C190C.., 0x017C61C4.., 0x018C2EE8..) and the Build breakdown help (0x018DD9E4..0x018DDE08)
- Lysander's Charge: new copy `SID_FW_突進（騎馬）` (his Lv 25 Growth entry now points to it). Same as Charge, except he attacks
  with his own weapon (no forced Onslaught weapon) and the battle motion is 走 (AttackR, the running strike Vanguard Spear uses),
  because horse riders have no Onslaught animation. His weapon's Mt/Hit now count, so the flat bonus is Atk +10 / Hit +0
  (was Atk +25 / Hit +80 on a 0-Mt Onslaught weapon). Benditz and other chariot units keep the original Charge.

## Merged into the user's master mod folder (04007EF01F8AE000), 2026-11-22
- Mods/romfs/GameData: Skill.bin and Growth.bin replaced with this package's versions (only difference: Lysander's
  `SID_FW_突進（騎馬）` row and his Lv 25 Growth entry). AI.bin, GmapEvent.bin, JobIntro.bin and the other mod folders untouched.
- Code patches split into toggleable folders (same build ID file name in each): 7 Blessings (unchanged, 5 records),
  Mounts Battalions Any Route (18), Build Str per 4 (43), 8 Squads Part 3 (14). No address overlaps with FixedGrowths.
- 8 Squads Part 3: the story's "set squad count" command (main 0x008951B0 `bl 0x97F3E0`) now goes through a hook in two
  padding gaps (0x00899784, 0x0089AE64): if the new count is 1..7 and the current Part is 3 ([[0x220AB10]+0x3C] == 3), it
  becomes 8. 0 and every other Part are left as the story sets them.
- Saves (000/): Auto (live + both restart snapshots), Chapter_Ism_3_3, Chapter_Ism_3_2, Chapter_Ism_3_1, Part_Ism_3:
  Lysander's Charge `SID_突進（味方）` -> `SID_FW_突進（騎馬）` in his known/learned lists; `部隊編成_部隊数` set to 8 where the
  save already had it (Auto 3 -> 8, its snapshots 2 -> 8, Chapter_Ism_3_3 2 -> 8).

## Fix: Lysander's Charge (2026-11-22)
- `SID_FW_突進（騎馬）` did nothing in game. All four vanilla charge skills (効果 16) force-equip `IID_猛撃` and the copy had it
  removed. It is now identical to `SID_突進（味方）` (forced IID_猛撃, Atk +25, Hit +80) except 戦闘モーション = `Charge`:
  with the Onslaught weapon a horse rider uses its W0 animation row (e.g. AB_999MD_W0), whose only clip is `Charge`
  (no AttackR / Onslaught1 there). No save change needed (same SID).

## Squad icons 6-8 and Boons of Salvation EXP x10 (2026-11-22)
- Mods/romfs/Layout/Textures/Icon_System.arc.zst: the game's own archive (from the user's dump) with 12 textures added after
  the original 481 (unchanged, same order): IconUnitNum06/07/08_Num^q, _Leader^q, _Facility^q (70x70) and
  IconPageTab_UnitNum06/07/08^q (28x28), RGBA8 sRGB like their 05 counterparts. The game already had 01-05.
  Badge art: digit-free backgrounds rebuilt from the 1-5 badges; digits drawn in TeX Gyre Schola Bold, cream (255,237,209) with
  a 4 px dark (17,34,36) outline, matched to the existing digits. Even numbers use the blue frame, odd the tan one.
  Texture layout note: this BNTX's block-linear GOB order is x[0:4] | y0<<4 | y1<<5 | x4<<6 | y2<<7 | x5<<8.
- Boons of Salvation (Reward.bin 因果報酬, kind 1 "Increased Exp", operation 4): EXP = base * (100 + value) / 100 in
  main 0x9EC440. Code patch folder "Boons EXP x10" makes it base * (100 + 10*value) / 100 (0x9EC790/0x9EC794 + 3 padding words
  at 0x9EC814). Levels: +100/+200/+300/+400/+500%. Operation 4 is used only by the EXP boon. The menu still shows +10..50%;
  Achievement.msbt (CNzh, USen) help text for MATID_H_Reward_ExpUp now says the real bonus is 10x the shown %.

## Castor always uses body CD_348a (AssetTable.bin)
- Same approach as Majide: every row matched by `AID_カストール` that sets a body, plus his named rows, now uses `CD_348a`
  (the body of the game's own "カストール-騎士" preview row). 8 cells: main row (was CD_110), default costume/hub/demo
  (CD_110), no-waist-weapon variant (CD_110(-B)), knight variant (CD_348d), and named rows カストール, カストール-槍,
  ルック確認_カストール, CS_カストール (all CD_110). Head, hair, colours, material and footsteps unchanged.

## Timeskip folder made compatible (2026-11-22)
- "Timeskip looks in Part 1/Romfs/GameData/AssetTable.bin" replaced with the same combined AssetTable as Mods
  (timeskip looks in the toggle form + Part 1 class looks + Majide's cape + Castor CD_348a). Whichever folder the
  emulator lets win, the result is the same. The original timeskip file is no longer used.

## Fix: Icon_System.arc.zst broke every icon in it (2026-11-22)
- The first build's BNTX ended its texture data (BRTD) without padding, so the BRTD block size and the _RLT offset were not
  multiples of 0x1000. The game uses that block as one GPU memory pool, so the whole file failed and all icons from it
  (map, menu, status) went blank.
- New builder (icon144/bntx2.py) rebuilds the game's original file byte-for-byte when nothing is added. The new file adds the
  12 textures in their sorted slots (after IconPageTab_UnitNum05 and IconUnitNum05_Num), pads BRTD to 4 KB (data
  0x59000-0x938000, _RLT at 0x938000), keeps the original string-table order, and is zstd-compressed with a checksum like
  the original. All 481 original textures are byte-identical.

## Part 2 clear data: 11 units registered (saves)
- The Part 2 clear data is a 9-slot block in GameUserData (one roster per route: Cai, Dietrich, Theodora, Leda, Bertrand,
  Talimun, Orchel, Anatolia, Part 3). Theodora's roster was written once at the start of Part 2 Chapter 1 (61 units,
  each saved +5 levels) and never refreshed.
- The game skips any unit whose Person.bin `フラグ` has bit 0x08 (store function main 0x8F9644). Vanilla sets it on the gods,
  Anna, Klapka, Centurio and Aswan, so Anna, Aswan, Aurora, Centurio, Credna, Jurah, Kalla, Klapka, Mars, Smyrnos and
  Tahonia were never stored. Castor and Fortuna are in the roster.
- Auto and Chapter_Ism_3_3: those 11 records (copies of their current army records) appended to Theodora's roster,
  count byte (slot header +5) 61 -> 72. Army, mounts, battalions, convoy, flags and the rest of the clear data unchanged.
  Restart snapshots carry no roster. Part_Ism_3 / Chapter_Ism_3_1 / 3_2 not changed (their Chapter 2 join would import the
  roster on top of the units already added there).

## AssetTable rebuilt on the original timeskip file (2026-11-22, spell fix attempt)
- Earth's Jaws (Anatolia, Hong Hua) and Nosferatu (Sha Lan) stopped working at about the time the combined AssetTable
  (toggle + "Part 1 class looks", first shipped in the Majide cape update) replaced the original timeskip file.
- That build added up to 126 condition lines to 92 character rows (the original game's largest row has 29). Total condition
  terms went from about 17,000 to 67,000. Those extra lines only apply in class outfits, which the Person.bin lock
  never allows, so they do nothing you can see. Most likely they push the game past a limit when it reads the table.
- New AssetTable = the original "Timeskip looks in Part 1" file + the 12 body swaps for Majide's cape (CD_095) and
  Castor (CD_348a). Spell rows are untouched. Checked by simulation: 92 characters, their classes, Part 1 / Part 3 / hub,
  default outfit = identical looks to the previous build (0 differences in 51,000 cases).
- The same file is in Mods/romfs/GameData and in "Timeskip looks in Part 1/Romfs/GameData".
- Lost: only the class-outfit behaviour (Part 1 outfit in class outfits, Part 3 toggle), which the outfit lock already disables.
- Follow-up: the real cause was in the save. Anatolia had two spells equipped at once, and Sha Lan had a spear and
  Nosferatu equipped at once. Re-equipping in game fixed both. The rebuilt AssetTable stays: it gives the same looks
  with a much smaller table, but it was not the fix.

## Maria (玛娜 / Mahna) as a playable Dancer (2026-11-23)
- Skill.bin: three player copies of her Part 3 enemy songs, unchanged in effect, with learn priority 1 and equip
  priority 121 (support-art slot, like Hunting Chant) so they can be equipped as arts:
  `SID_FW_熱狂の歌（マーナ）` Song of Passion (Str/Mag ×1.5 to allies within 5), `SID_FW_冷狂の歌（マーナ）` Song of
  Icewater (Def/Res ×1.5 within 5), `SID_FW_狂騒の歌（マーナ）` Song of Madness (Confusion on foes within 5).
  No use limit, no HP cost, no Blaze needed. The enemy versions are untouched.
- Growth.bin: new level-up list `LID_マーナ` with the three songs at Lv 1.
- Person.bin `PID_マーナ` (her base entry; the enemy entries are separate and unchanged): flags 38 and rank 1 like
  Castor/Fortuna, class Dancer, lists `LID_汎用` + `LID_マーナ`, forced skills Underworld gauge (`SID_冥府値`) +
  her crown Diadem of Duality + her two markers, no longer in the Underworld Army, no enemy auto-growth.
  Bases HP 27 / Str 9 / Mag 6 / Dex 10 / Spd 12 / Lck 7 / Def 6 / Res 7 / Cha 10.
  Growths HP 50 / Str 45 / Mag 40 / Dex 65 / Spd 70 / Lck 40 / Def 35 / Res 45 / Cha 65 (dancer profile, close to Leda's).
- The Moonstone (`IID_天弦・月白`) is a normal accessory (same type as rings): Res +5 and Diadem of Duality.
- Save side (needs your latest save): Maria joins at Lv 50 as a Dancer with stat gains worked out from her growths
  + the Dancer modifiers (HP +29, Str +26, Mag +24, Dex +41, Spd +41, Lck +24, Def +17, Res +24, Cha +41),
  every class unlocked, all weapon masteries maxed, the three songs learned and equipped, Whirlwind Blade and
  Moonstone equipped, join/met flags set.
- Save side: every unit with more than one weapon/spell equipped keeps only the first one. In the save from earlier
  this was Cai, Anatolia, Hong Hua, Sirocco, Nydine, Sha Lan, Ultand and Ninae.

## Learnsets for Fortuna and Maria, Maria's alternate look (2026-11-23)
Growth.bin (built from the pre-Maria Growth.bin, so LID_マーナ is made once with everything in it):
- Rows follow the base game's pattern: (level, type, rank, skill). Types: 0 sword, 1 lance, 2 axe, 3 bow, 4 fist,
  5 black magic, 6 white magic, 8 infantry, 10 armor, 12 command; ranks 3/5/7/9(/11).
- `LID_フォトナ` (Fortuna): keeps Lv 20 Fortune's Dance+ / Lv 35 ++, plus 43 rows:
  Sword Haze Slice / Destreza / Gale Blow / Fateful Strike; Lance Flowing Spear / Jab / Graceful Blow / Brilliant Strike;
  Axe Half Spike / Discerning Blow / Lightning Axe / Focused Strike; Bow Warning Shot / Ward Arrow / Spirit Bow / Twin-Shot Flow;
  Fist Cautious Blow / Curtail Magic / Spirit Fist / Saving Fist; Black Wind / Thunder / Cutting Gale / Thoron / Excalibur;
  White Heal / Restore / Recover / Warp / Fortify; Command Draw Back / Lend Luck / Lend Luck+ / Swap / Lend Luck++;
  Infantry Evasion / Avoid Fatality / Evasion+ / Avoid Fatality+; Armor Resist Stance / Resistant Armor / Resistant Armor+ / Luck Fend.
- `LID_マーナ` (Maria, 46 rows): Lv 1 her three songs; Sword Sunder / Shadow Gambit / Mist Reaper / Dark Ray;
  Lance Flowing Spear / Defending Spear / Frozen Spear / Frozen-Spear Slice; Axe Smash / Magic Throw / Devilwind Flurry / Magic Breaker;
  Bow Vital Shot (急所撃ち) / Encloser / Sneaky Shot / Leaden Draw; Fist Deal Death / Fading Blow / Razor Fist / Assassin's Fist;
  Black Blizzard / Wind / Ice Blade / Cutting Gale / Luna Λ; White Heal / Silence / Freeze / Berserk / Fortify;
  Command Distraction / Rein / Distraction+ / Rein+ / Lend Dexterity++; Infantry Dodge / Surprise Attack / Dodge+ / Pass;
  Armor Crit Defense / Armored Leap / Armored Leap+ / Dexterity Fend.
- Every skill ID checked against Skill.bin; every spell's forced item exists. Table index, row indices (0..n per list),
  list name in every row and the list count in the instance record all checked. Earlier edits had left 17 rows in
  Anna, Mars, Jurah, Smyrnos, Credna and others sharing a global row ID with a neighbour; they now have unique IDs
  (the base game has none shared). No row content changed.
Person.bin: Fortuna's learn lists are now `LID_汎用` + `LID_フォトナ` (she had no generic list, so no weapon-rank
skills such as Swordfaire). Maria also carries a hidden marker `SID_[e]FW_mk_MariaLook`.
Skill.bin: `SID_[e]FW_mk_MariaLook`, a copy of the hidden marker `SID_マーナ本人` (no effect).
AssetTable.bin (both copies): the game's own "Martira" look row for Maria (body CD_105, head HD_104, hair HR_105,
accessory AC_105, face AF_105, expression AE_105F) now also applies when she has the marker. So playable Maria uses
that look and every enemy Maria keeps CD_104. Simulated: playable Maria → CD_105/HD_104/HR_105/AC_105; enemy Maria
(Ranger, Apsara) → CD_104/HD_104/HR_104/AC_104. Nothing else in the table changed.
Saves (Auto and Chapter_Ism_3_3 from the 2026-11-23 upload; the rest unchanged):
- Maria added (Lv 50 Dancer) with the learnset already learned (the generic list's top skills + her list, keeping only
  the top of each +/++ chain), her 10 spells, arts equipped: the three songs + Dark Ray + Encloser; skills equipped:
  Swordfaire, Bowfaire, Dodge+, Pass, Dexterity Fend.
- Fortuna: the generic list's top skills + her learnset added to her learned skills (54), and her 10 spells added.
- One weapon/spell equipped per unit. Auto had: Anatolia (Glass Wheel + Earth's Jaws), Hong Hua (Sword of Judgment +
  Earth's Jaws), Sha Lan (Guandao + Nosferatu), Cai (Shining Spear + Seraphim), Nydine (Thoron + Cutting Gale),
  Ninae (Silver Spear + Nosferatu), Sirocco (Levin Sword + Thoron), Ultand (Silver Spear + Aura). The first one stays equipped.

## Part 2 clear data: squad icons fixed, Maria added (2026-11-23, saves)
- Each unit record ends with the unit's army number (the byte the save editor reads as the unit number). The game
  writes 0 there in Part 2 clear data. The 10 units I copied in from the live army kept their numbers (Anna 59,
  Aswan 29, Aurora 60, Centurio 44, Jurah 64, Kalla 65, Klapka 41, Mars 62, Smyrnos 63, Tahonia 45). The clear-data
  screen matched those numbers against your current squads, so Aswan/Tahonia (squad 7) and Centurio/Aurora (squad 1)
  showed squad icons. All are now 0, like the game's own records.
- Maria added to the same route roster (Theodora's), copied from the live army with her number set to 0. Roster 72 -> 73.
- Done in Auto and Chapter_Ism_3_3 (main data; the snapshots inside have no Part 2 roster). Live army unchanged.

## Maria: no underworld look, white vihuela (2026-11-23, AssetTable.bin)
- Cause: Part 3's timeline switches on the look token `AID_マリア冥将` from "3部開始" onward (with the other Underworld
  Generals: Dagda, Shinra, Hyoshi, Baan-Baan, Breza). Row 2225 (`AID_マーナ` + that token) gives every Maria the
  underworld animation set `AB_104bFA` and the keyword `SID_冥界兵` (underworld eyes). Playable Maria shares
  `AID_マーナ`, so she got it too.
- Row 2225: the two `AID_マーナ` conditions now also need `!SID_[e]FW_mk_MariaLook`, so playable Maria is excluded.
  Enemy Maria in Part 3 still gets the underworld look.
- Row 2595 (cutscene vihuela: dark Moonstone `EV_007b` when the token is on): same exclusion, so she gets the white
  Moonstone `EV_007` there.
- Simulated: playable Maria → CD_105 / HR_105, normal animation set, no underworld keyword. Enemy Maria in Part 3 →
  AB_104bFA + SID_冥界兵, as before.
- Her Moonstone in the save is the white one (`IID_天弦・月白`). My insert script had written the wrong Item.bin row
  number into its equip bytes (767 instead of 771; the save editor's item list drifts from row 608 on). The game
  already corrected it in your save. Re-checked every unit with the right row numbers: no double equips, no wrong rows.

## Maria: hidden skill, song fix, build, growths (2026-11-23)
- Hidden skill "Improvised Encore / 即兴返场" (`SID_[e]FW_Maria_encore`, forced in Person.bin): after Song of Passion,
  Song of Icewater or Song of Madness she can still attack. It is a copy of Leda's Improviso (`SID_即興`) without the
  Overblaze requirement; her three song copies now name it as their continue-action condition (field 55, value 3 in
  field 56, exactly like Leda's songs). Untested.
- Song fix: in your save the game had dropped Icewater and Madness from her learned skills and kept only Passion. All
  three sat at Lv 1 in `LID_マーナ`; every base-game list has at most one art per level, so they are now Lv 1 / 2 / 3.
  Icewater and Madness are back in her learned skills in the save.
- Growths: every playable unit has its base-game growths +10 per stat. Her base-game spread (370 total) +10 would be
  460; my dancer spread was 455. Def 35 -> 40, so she is now HP 50 / Str 45 / Mag 40 / Dex 65 / Spd 70 / Lck 40 /
  Def 40 / Res 45 / Cha 65 = 460. Her Def gains in the save follow (17 -> 19).
- Build (save, Auto only): abilities Swordfaire, Divine Might, Divine Dexterity, Dexterity Fend, Lightning Reflexes;
  arts Song of Passion, Song of Icewater, Song of Madness, Mist Reaper, Leaden Draw (Dance is always there from the class).
  Inventory: Silver Sword +3 (equipped), Whirlwind Blade +3, Cleansing Blade +3, Silver Bow +3, Moonstone and
  Kalla's Needle (both equipped). Silver Sword +3, Silver Bow +3 and Kalla's Needle came from the convoy; her
  Levin Sword +3 went back into it. Every other unit unchanged.
- Note: Castor never got the +10 growths (still his base-game 55/50/30/55/45/35/45/30/50).

## Standalone mod: Maria Not Undead (2026-11-23)
- Separate folder with only the undead-look fix: the base game AssetTable.bin with rows 2225 and 2595 changed.
  Their AID conditions now also need "!青軍" (not player side) and "!SID_[e]FW_mk_MariaLook". No flags changed: the
  look comes from the Part 3 timeline token AID_マリア冥将. Replaces any other AssetTable.bin if installed with one.

## Castor: +10 growths (2026-11-23, Person.bin)
- PID_カストール growths 55/50/30/55/45/35/45/30/50 (395) -> 65/60/40/65/55/45/55/40/60 (485), like every other
  playable unit's base-game growths +10. Only his row changed. Applies to his future level-ups; his current stats in
  the save are what he already gained.

## Every unit reset to Lv 50 with recalculated stats (2026-11-23, save Auto)
- Gains = (personal growth + current class growth bonus + max-bond growth bonus of the assigned mount) x 49 level-ups,
  rounded down; the leftover goes into each stat's progress byte. Capped at the unit/class cap. Level 50, exp 4900,
  current HP = new max HP. Nothing else in any unit record changed; 73 units.
| Unit | Old Lv | Class | Mount | Old stats (HP Str Mag Dex Spd Lck Def Res Cha) | New stats |
|---|---|---|---|---|---|
| Eshmel | 64 | JID_ザ・トライデント | - | 100 64 58 57 57 58 62 61 60 | 89 54 48 47 47 48 52 51 50 |
| Anatolia | 50 | JID_覚者 | - | 76 34 60 43 49 46 31 50 48 | 75 32 62 44 48 49 31 49 49 |
| Hong Hua | 50 | JID_ドルイド | - | 75 29 59 48 46 36 36 50 41 | 75 29 60 48 46 36 36 50 41 |
| Yang Jie | 49 | JID_バトルモンク | - | 85 44 45 34 40 38 34 48 31 | 85 45 45 35 41 38 34 48 31 |
| Guzran | 51 | JID_ソードマスター | - | 83 56 22 54 57 46 38 22 39 | 83 55 21 53 56 45 37 21 37 |
| Sha Lan | 49 | JID_ホーリーランサー | - | 76 37 46 45 34 43 41 51 41 | 77 39 45 46 35 42 43 51 40 |
| Halvin | 49 | JID_バトルマスター | - | 79 50 27 54 43 40 40 27 38 | 80 51 26 54 43 40 41 26 39 |
| Bertrand | 49 | JID_バトルマスター | - | 90 63 18 49 41 32 48 22 48 | 92 65 18 50 42 32 50 21 50 |
| Cai | 49 | JID_カラドリオス | RID_赤羽のメガニウス | 85 52 46 47 44 40 40 37 39 | 86 54 48 47 44 41 41 37 40 |
| Theodora | 60 | JID_戦象兵 | - | 114 57 37 48 45 44 56 43 53 | 99 49 27 43 36 37 45 31 46 |
| Dietrich | 51 | JID_ソードマスター | - | 86 55 29 65 57 48 41 28 57 | 86 55 28 65 57 48 39 27 56 |
| Leda | 54 | JID_踊り子 | - | 77 44 38 59 68 36 32 38 69 | 75 41 37 57 65 35 30 36 65 |
| Orchel | 51 | JID_鍛冶師 | - | 73 67 52 34 19 27 56 58 53 | 72 68 51 35 18 25 56 57 52 |
| Talimun | 52 | JID_トリックスター | - | 86 44 54 49 52 61 33 46 48 | 85 44 52 47 53 60 33 44 46 |
| Dadao | 49 | JID_フォートレス | - | 94 61 21 37 31 28 61 25 33 | 95 61 20 37 30 28 61 26 34 |
| Nezha | 51 | JID_バトルマスター | - | 87 57 25 48 49 36 45 27 35 | 87 57 24 46 47 35 45 26 34 |
| Simon | 54 | JID_バトルマスター | - | 95 65 22 45 38 51 50 26 39 | 92 62 20 42 36 48 48 24 37 |
| Fianna | 54 | JID_バイヴ・カハ | RID_ダークペガサス | 74 34 70 46 45 36 30 53 44 | 71 33 69 44 45 31 29 49 40 |
| Nydine | 54 | JID_カラドリオス | RID_黒羽のマジニウス | 88 46 49 47 50 39 38 36 40 | 85 42 48 44 50 38 35 34 38 |
| Ursula | 55 | JID_踊り子 | - | 77 44 40 61 57 47 34 35 62 | 74 41 38 59 53 44 32 33 58 |
| Inyoni | 55 | JID_マスターアーチ | - | 83 61 25 57 44 46 42 32 35 | 80 57 23 55 40 43 39 30 34 |
| Ludia | 53 | JID_オリハルディア | RID_汗血馬 | 87 47 22 55 59 40 48 28 37 | 86 46 20 53 57 38 47 26 35 |
| Loretta | 51 | JID_聖天翼兵 | RID_レッドファルコン | 75 44 38 45 60 43 35 46 35 | 75 44 38 44 60 42 34 45 34 |
| Ninae | 50 | JID_ホーリーランサー | - | 87 49 35 46 35 49 46 52 40 | 87 49 36 45 36 49 46 52 39 |
| Creek | 50 | JID_オリハルディア | RID_汗血馬 | 87 55 17 54 56 39 49 31 39 | 88 56 17 55 57 39 50 30 39 |
| Nathan | 49 | JID_ドラゴンマスター | RID_レッドバウ | 90 68 19 61 36 32 48 25 36 | 91 70 19 63 37 33 50 26 36 |
| Diego | 51 | JID_シャドーシーカー | - | 83 48 22 63 56 41 34 26 35 | 83 47 21 61 57 42 33 26 35 |
| Seteth | 51 | JID_セーレ | RID_ユニコーン | 90 51 38 51 45 42 43 50 49 | 89 49 39 50 43 41 41 50 48 |
| Mu | 50 | JID_バトルマスター | - | 87 58 22 49 45 32 45 29 40 | 77 48 12 38 35 22 36 18 30 |
| Olympia | 49 | JID_ワイズマン | - | 72 32 56 37 38 50 29 49 44 | 72 31 59 36 37 52 30 52 43 |
| Buccar | 49 | JID_フォートレス | - | 95 57 20 40 27 28 59 24 36 | 96 58 20 41 28 28 60 25 37 |
| Sirocco | 52 | JID_ハイエピタフ | RID_ユニコーン | 83 49 51 56 51 48 40 45 45 | 82 50 50 54 51 45 40 44 44 |
| Mikaela | 54 | JID_バトルマスター | - | 93 62 27 42 41 37 49 27 46 | 90 59 24 39 38 34 47 25 44 |
| Jasmine | 54 | JID_フォートレス | - | 98 53 21 47 32 36 64 28 45 | 95 50 20 44 30 34 60 28 43 |
| Catania | 54 | JID_聖天翼兵 | RID_ペガサス | 79 42 40 53 64 50 36 52 48 | 77 40 38 50 63 47 34 51 45 |
| Nuzzuo | 51 | JID_シャドーシーカー | - | 86 53 18 52 64 36 27 26 37 | 86 52 18 52 64 36 26 26 37 |
| Io | 50 | JID_オリハルディア | RID_ロシナン | 90 48 23 53 43 44 53 34 39 | 90 48 23 53 43 43 53 33 38 |
| Noctula | 50 | JID_バトルマスター | - | 91 57 20 41 43 37 47 23 36 | 91 58 19 41 43 36 48 22 36 |
| Majide | 51 | JID_バトルマスター | - | 102 64 17 36 30 32 48 17 22 | 99 63 17 35 29 31 48 16 22 |
| Fabio | 50 | JID_ドルイド | - | 74 27 63 44 41 39 26 51 35 | 74 27 64 44 41 39 26 51 35 |
| Esmeralda | 50 | JID_ホーリーランサー | - | 92 58 28 38 39 42 51 35 36 | 92 58 28 37 36 41 52 36 35 |
| Tobias | 52 | JID_グレートナイト | RID_黒馬 | 100 72 19 43 36 39 58 26 39 | 99 70 18 41 35 37 56 25 38 |
| Lysander | 51 | JID_グレートナイト | RID_ユニコーン | 91 52 25 47 48 36 53 36 38 | 92 52 24 46 46 34 53 34 37 |
| Alexandra | 53 | JID_聖天翼兵 | RID_ブーケパラス | 74 43 38 47 64 57 35 56 52 | 73 42 37 45 63 55 34 54 50 |
| Troy | 53 | JID_バトルモンク | - | 88 60 46 42 57 36 45 46 36 | 86 58 44 40 54 35 44 44 35 |
| Bonaventure | 50 | JID_ヴァルキュリウム | RID_黒馬 | 79 42 55 50 45 40 38 45 47 | 79 37 55 50 47 44 37 46 48 |
| Sofia | 53 | JID_ワイズマン | - | 73 30 58 40 34 50 28 57 42 | 71 28 56 38 33 47 27 55 40 |
| Lilian | 55 | JID_ボウナイト | RID_馬 | 82 48 30 65 51 51 42 39 35 | 80 45 27 61 48 47 40 37 34 |
| Gaitz | 48 | JID_ドラゴンマスター | RID_バウ | 87 58 20 49 44 38 47 30 44 | 89 63 20 52 47 39 48 30 45 |
| Dante | 48 | JID_ドルイド | - | 69 28 58 43 44 44 22 47 35 | 69 28 60 44 46 45 22 49 35 |
| Tahonia | 49 | JID_ジ・エターナル | - | 97 63 10 47 34 27 52 31 40 | 98 66 10 49 35 27 55 32 41 |
| Aswan | 49 | JID_マスターアーチ | - | 76 47 14 64 41 36 34 21 29 | 77 48 14 65 42 37 35 21 30 |
| Peppe | 49 | JID_シャドーシーカー | - | 72 39 24 50 64 46 30 32 35 | 73 39 25 52 66 47 30 33 34 |
| Goliath | 50 | JID_フォートレス | - | 102 65 11 35 23 30 63 24 28 | 99 65 11 34 23 30 63 24 28 |
| Maxim | 49 | JID_バトルマスター | - | 82 50 19 47 54 39 39 26 43 | 84 52 19 46 52 39 42 25 44 |
| Castor | 49 | JID_バトルマスター | - | 86 55 20 45 39 31 47 23 43 | 91 60 25 50 44 36 52 28 49 |
| Centurio | 47 | JID_フォートレス | - | 89 51 21 45 36 27 62 28 35 | 92 53 22 47 37 28 65 31 37 |
| Peter | 49 | JID_ボウナイト | RID_馬 | 83 46 21 64 47 39 41 32 35 | 83 47 20 65 48 39 40 32 35 |
| Tialla | 49 | JID_ドルイド | - | 68 25 57 44 39 47 21 45 41 | 68 26 59 44 40 48 21 47 42 |
| Aurora | 49 | JID_ザ・トライデント | - | 77 56 46 36 37 55 62 53 52 | 78 57 47 37 38 56 63 54 53 |
| Ultand | 49 | JID_ホーリーランサー | - | 82 44 41 39 35 52 45 47 47 | 83 45 43 40 36 52 46 48 47 |
| Credna | 53 | JID_ジ・エターナル | - | 101 69 25 53 57 42 51 37 57 | 98 67 24 51 54 40 49 35 54 |
| Kiroc | 48 | JID_ボウナイト | RID_黒馬 | 90 49 17 57 57 38 38 24 32 | 92 51 18 60 60 39 39 25 33 |
| Anna | 48 | JID_トリックスター | - | 74 34 37 44 52 47 27 38 31 | 75 35 38 45 54 48 28 39 32 |
| Benditz | 47 | JID_戦車兵 | RID_汗血馬 | 88 47 20 56 33 30 44 24 34 | 88 47 20 57 34 32 43 25 34 |
| Zarcone | 47 | JID_ドラゴンマスター | RID_ブラックバウ | 82 47 20 56 46 35 38 29 26 | 83 50 20 58 51 35 39 31 28 |
| Jurah | 48 | JID_ジ・アヴァタール | - | 74 25 76 40 40 45 32 72 56 | 75 26 78 41 41 47 33 74 58 |
| Fortuna | 48 | JID_ジ・アプサラス | - | 76 48 48 58 63 55 46 50 67 | 77 49 50 59 65 57 47 51 69 |
| Mars | 48 | JID_ザ・ブレイド | - | 97 66 19 55 42 43 55 34 51 | 99 68 19 56 43 45 57 35 52 |
| Smyrnos | 46 | JID_ジ・アヴァタール | - | 73 21 74 41 40 47 32 69 55 | 75 22 79 43 42 50 34 74 58 |
| Klapka | 46 | JID_グレートナイト | RID_汗血馬 | 86 50 12 45 28 26 59 22 33 | 89 53 12 49 29 27 64 24 35 |
| Kalla | 46 | JID_ジ・アプサラス | - | 82 48 29 63 62 45 34 35 61 | 85 50 31 67 65 48 36 37 64 |
| Mahna | 50 | JID_踊り子 | - | 77 42 35 61 62 39 30 37 65 | 77 42 35 61 62 39 30 37 65 |

## Lv 50 reset — skill growth bonuses added (v2)
The first reset left out growth bonuses that come from skills. Recalculated with work153/lv50b.py from the pre-reset Auto save. Skills scanned: personal (forced), class skills (Job 所持スキル), learned skills in the save. Level-gated tiers are counted only for the level-ups where they apply.
- Mu: Growth Signs (SID_成長の兆し, +20 all stats, all 49 level-ups) → 87/58/22/48/44/32/46/28/40 (v1 had 77/48/12/38/35/22/36/18/30)
- Benditz (Chariot): Chariot's Path Lv35 tier ×10 level-ups + Lv45 tier ×5 → 90/48/21/58/34/32/45/25/35
- Theodora (War Elephant): Elephant's Path Lv45 tier ×5 → 99/50/27/44/36/37/46/32/46
No other unit has a growth-boosting skill. Only these three unit records differ from v1.

## Level-up quotes for units that had none
Msg/{CNzh,USen}/Levelup.msbt.zst (built by work155/build.py, lines in work155/lines.py).
The game picks lines by the unit's Person 識別子 + a variant digit (0 normally; some units have a 1 variant, e.g. Mu's Part 3 lines). Each unit has 9 lines: 3 level-up, great level-up (Max), poor level-up (Min), 3 skill level-up, skill mastered.
- New labels (digit 0 and 1): Credna (Cla), Jurah (Jun), Kalla (Car), Smyrnos (Smi), Mars (Mar), Fortuna (Fot), Maria/Mahna (Mna).
- Blank vanilla labels filled: Anna (Ann0, all 9 were empty), Aurora (Aur0, 6 empty; her 3 vanilla level-up lines kept).
- Original lines untouched; re-encoding vanilla reproduces it byte-for-byte.

## Level-up quotes v2: portraits, short voices, consistent voice
- Each line now carries the attributes the game uses to show who is talking: speaker (portrait) and expression, with the
  same speaker keys and expressions those characters use elsewhere (Maria uses the マリア portrait, the unmasked one).
- Each new line also gets a PartVoice clip (a short reaction such as Laughter, Delight, Thought1). Every clip chosen is one
  that character already uses somewhere in the game, so the sound file exists. Vanilla level-up lines are fully voiced
  and keep their own voices.
- First version copied Leda's attributes onto the new lines (would have shown Leda's face). Fixed.
- Lines rewritten to match each character's existing speech: Fortuna uses 吾/汝 and archaic English, Kalla 吾 and formal
  English, Mars no contractions, Smyrnos casual scholar, Anna's "Ahem!"/"Ohohoho", Maria's free-spirited traveller voice.
- Vanilla lines and their attributes are byte-identical (checked).

## Gods, Anna and Maria carried into Part 3 like normal recruits (Person.bin)
- Anna, Aurora, Mars, Credna, Jurah, Kalla, Smyrnos, Fortuna and Maria: フラグ -> 39 (0x27) and 3部前 -> 2, the values
  every normal Part 1/2 recruit has.
- Was 63 (gods, Anna) / 38 (Fortuna, Maria). Bit 0x08 makes the game skip the unit when it writes the Part 2 clear data,
  which is what Part 3 imports, so these units were dropped at the Part 3 join. Bit 0x10 (one extra deployment check) is
  also cleared, as on normal recruits. Bit 0x01 added for Fortuna and Maria.
- Nothing else in Person.bin changed (18 field changes, all listed above). Castor still 38; Klapka, Gradius, Tahonia,
  Aswan and Centurio still have bit 0x08.

## Maria portrait, Twin Jewels, Guiding Star, more Part 3 carry-over
- Maria's level-up lines: speaker マーナ with Looks マルティラ (MPID Maria). That look is AssetTable row 2226
  (CD_105 / HD_104 / HR_105 / AC_105), the same model as her unit. Previously speaker マリア, whose look is not tied to 105.
  Short voices switched to clips the マーナ speaker uses (Laughter, Praise, Thought1, Contempt).
- AssetTable row 2225 (underworld look): its Part 3 timeline alternative also needs `!AID_マルティラ`, so a Martila-look
  portrait never gets the underworld eyes in Part 3. Applied to the main mod (both copies) and the standalone
  "Maria Not Undead" mod. No other row changed (decoded compare).
- Twin Jewels: Nathan only keeps his own bonus (Atk/Prt +4 near Creek), Creek only his own (Hit +15, AS +3 near
  Nathan). Removed SID_[e]FW_Nathan_with_Creek / SID_[e]FW_Creek_with_Nathan from their forced skills.
- Aurora's Guiding Star (terrain cost −1 aura, SID_[e]FW_Aurora): range 1–2 -> 1–5.
- Klapka, Gradius, Tahonia, Aswan, Centurio, Castor: フラグ -> 39 and 3部前 -> 2, like normal recruits.

## Orchel's Devotee: Orchel's side gives Hit instead of Avo
- SID_[e]FW_Orchel_with_Diego (Orchel's copy, adjacent to Diego): Avo +20 -> Hit +20; Atk +4 unchanged.
  Diego's own side (SID_[e]FW_Diego) still Avo +20, Atk +4.

## Charge No Battle Scene (new toggleable code patch, untested)
- New folder `Charge No Battle Scene/exefs/DB93B012…0000.ips` (22 IPS32 records, offsets = address + 0x100).
- Where the game decides between a full battle scene and a map-only fight (function at main 0x007B3CE0, which then
  calls 0x007BAA40 with w1 = 1 for a battle scene / 0 for map only): hook at its first instruction
  (`mov w8,#0x59F8` -> `b 0x0070A344`). The hook runs in three padding gaps (0x0070A344, 0x0070E684, 0x00712244):
  it reads the skill this fight uses ([[x0+0xA8]+0x28] & 0xFFF, the same index the function already uses), looks it up
  in the skill table (0x022099F0), and if that skill's byte at +0x27A is 0xEE it calls 0x007BAA40 with w1 = 0, w2 = 0
  (map only). Any other fight runs the original code unchanged. Null pointers / no skill fall through to the original.
- Skill.bin: SID_FW_突進（騎馬） 配置確率 (offset 0x27A, unused for this kind of skill, 0 on every skill) = 0xEE as the marker.
  Without the patch folder the marker does nothing. Benditz's and the chariots' Charge are not marked.
- No overlap with any other patch folder (checked all IPS records).

## Lv 50 army copied into every chapter-start save (Theodora Part 1 & 2, Eshmel Part 3)
- Source: the Lv 50 Auto save (73 units, with the skill-growth fix). Script work160/army.py.
- Saves: Chapter_Seo_1_1..1_12, Chapter_Seo_2_1..2_6, Part_Seo_2, Chapter_Ism_3_1..3_3, Part_Ism_3. Auto, Route_Ism, Part 0 saves untouched.
- Every save now has all 73 units. Units already in a save were replaced in place by their Lv 50 record but keep that save's record ID and unit number; units the save didn't have were appended with a free unit number (no duplicates, checked).
- Units only: each save keeps its own convoy, stable and battalions. Mounts travel inside the unit record, so units keep their mount. Battalions the save doesn't have were removed from the units that carried them.
- Only the UnitPool block changed (plus the block-table pointer); all other blocks are byte-identical.
| Save | Units before | Added | Battalions dropped |
|---|---|---|---|
| Chapter_Seo_1_1 | 0 | 73 | Yang Jie, Guzran, Sha Lan, Halvin, Dadao, Nezha, Simon, Ursula, Inyoni, Ninae, Diego, Mu, Olympia, Buccar, Mikaela, Jasmine, Nuzzuo, Noctula, Majide, Fabio, Esmeralda, Sofia, Dante, Aswan, Peppe, Goliath, Maxim, Centurio, Tialla, Aurora, Ultand, Smyrnos |
| Chapter_Seo_1_2 | 3 | 70 | Yang Jie, Guzran, Sha Lan, Halvin, Dadao, Nezha, Simon, Ursula, Inyoni, Ninae, Diego, Mu, Olympia, Buccar, Mikaela, Jasmine, Nuzzuo, Noctula, Majide, Fabio, Esmeralda, Sofia, Dante, Aswan, Peppe, Goliath, Maxim, Centurio, Tialla, Aurora, Ultand, Smyrnos |
| Chapter_Seo_1_3 | 4 | 69 | Yang Jie, Guzran, Sha Lan, Halvin, Dadao, Nezha, Simon, Ursula, Inyoni, Ninae, Diego, Mu, Olympia, Buccar, Mikaela, Jasmine, Nuzzuo, Noctula, Majide, Fabio, Esmeralda, Sofia, Dante, Aswan, Peppe, Goliath, Maxim, Centurio, Tialla, Aurora, Ultand, Smyrnos |
| Chapter_Seo_1_4 | 3 | 70 | Yang Jie, Guzran, Sha Lan, Halvin, Dadao, Nezha, Simon, Ursula, Inyoni, Ninae, Diego, Mu, Olympia, Buccar, Mikaela, Jasmine, Nuzzuo, Noctula, Majide, Fabio, Esmeralda, Sofia, Dante, Aswan, Peppe, Goliath, Maxim, Centurio, Tialla, Aurora, Ultand, Smyrnos |
| Chapter_Seo_1_5 | 5 | 68 | Yang Jie, Guzran, Sha Lan, Halvin, Dadao, Nezha, Simon, Ursula, Inyoni, Ninae, Diego, Mu, Olympia, Buccar, Mikaela, Jasmine, Nuzzuo, Noctula, Majide, Fabio, Esmeralda, Sofia, Dante, Aswan, Peppe, Goliath, Maxim, Centurio, Tialla, Aurora, Ultand, Smyrnos |
| Chapter_Seo_1_6 | 28 | 45 | Yang Jie, Guzran, Halvin, Dadao, Nezha, Simon, Ninae, Mu, Mikaela, Noctula, Majide, Sofia, Dante, Goliath, Sha Lan, Ursula, Inyoni, Diego, Olympia, Buccar, Jasmine, Nuzzuo, Fabio, Esmeralda, Aswan, Peppe, Maxim, Centurio, Tialla, Aurora, Ultand, Smyrnos |
| Chapter_Seo_1_7 | 69 | 4 | Yang Jie, Guzran, Sha Lan, Halvin, Dadao, Nezha, Simon, Ursula, Ninae, Diego, Mu, Olympia, Mikaela, Jasmine, Nuzzuo, Noctula, Majide, Fabio, Esmeralda, Sofia, Dante, Aswan, Peppe, Goliath, Maxim, Centurio, Tialla, Aurora, Ultand, Smyrnos |
| Chapter_Seo_1_8 | 70 | 3 | Yang Jie, Guzran, Sha Lan, Halvin, Dadao, Nezha, Simon, Ursula, Ninae, Diego, Mu, Olympia, Mikaela, Jasmine, Nuzzuo, Noctula, Majide, Fabio, Esmeralda, Sofia, Dante, Aswan, Peppe, Goliath, Maxim, Centurio, Tialla, Aurora, Ultand, Smyrnos |
| Chapter_Seo_1_9 | 70 | 3 | Yang Jie, Guzran, Sha Lan, Halvin, Dadao, Nezha, Simon, Ursula, Ninae, Diego, Mu, Olympia, Mikaela, Jasmine, Nuzzuo, Noctula, Majide, Fabio, Esmeralda, Sofia, Dante, Aswan, Peppe, Goliath, Maxim, Centurio, Tialla, Aurora, Ultand, Smyrnos |
| Chapter_Seo_1_10 | 72 | 1 | - |
| Chapter_Seo_1_11 | 72 | 1 | - |
| Chapter_Seo_1_12 | 72 | 1 | - |
| Chapter_Seo_2_1 | 72 | 1 | - |
| Chapter_Seo_2_2 | 72 | 1 | - |
| Chapter_Seo_2_3 | 72 | 1 | - |
| Chapter_Seo_2_4 | 72 | 1 | - |
| Chapter_Seo_2_5 | 72 | 1 | - |
| Chapter_Seo_2_6 | 72 | 1 | - |
| Part_Seo_2 | 72 | 1 | - |
| Chapter_Ism_3_1 | 16 | 57 | Yang Jie, Sha Lan, Ninae, Noctula, Ultand |
| Chapter_Ism_3_2 | 24 | 49 | Yang Jie, Noctula |
| Chapter_Ism_3_3 | 73 | 0 | - |
| Part_Ism_3 | 16 | 57 | Yang Jie, Sha Lan, Ninae, Noctula, Ultand |

## Scripted guests replaced by your own units (Dispos, untested)
- Maps: Theodora Part 1 (SC13_*), side stories in that timeline (SCXX_*), Part 2 (SC30_*), Eshmel Part 3 (SC00_06..16).
- Every player-side map entry that used a scene-only copy of a playable character (e.g. PID_SC13_02_オルヘル, whose Person.bin オリジナル is PID_オルヘル) now names the real character, so the game deploys the unit from your army in that slot. Named entries are fixed deployments, so the unit is required. Flags, positions and everything else unchanged.
- 177 entries in 20 map files (Part 3 maps had none: they already use the real characters). Two NPC-ally entries in SC30_03 (Aswan, Tahonia, force 3) moved to the player side (force 0).
- Files: SC13_02.bin (7), SC13_04.bin (12), SC13_07.bin (1), SC13_13.bin (2), SC30_00.bin (8), SC30_01.bin (22), SC30_03.bin (24), SC30_05.bin (23), SC30_06.bin (23), SC30_07.bin (22), SC30_08.bin (22), SCXX_00.bin (3), SCXX_01.bin (1), SCXX_02.bin (1), SCXX_03.bin (1), SCXX_04.bin (1), SCXX_05.bin (1), SCXX_06.bin (1), SCXX_07.bin (1), SCXX_08.bin (1)
- Lost with the guest copies: their scene-only skills, e.g. SID_敗北対象 (defeat if this unit falls), so those units falling no longer ends the map.

## Dynamic enemy levels in story battles (untested)
- How the game sets enemy levels (main 0x0122FBC0): base = average level of your 10 highest-level units, then clamped to
  the chapter's range in BattleField.bin "レベル" (route / part / chapter -> 最小..最大). The clamp is skipped when 最小 is 0,
  which is how dungeons/free battles stay dynamic. Enemies with 相対成長 get base + that offset; enemies with 固定成長 ignore it.
- BattleField.bin: 最小 -> 0 on all 62 chapter rows, so every story chapter uses your top-10 average without a cap.
  (Example with your Lv 50 army: Part 1 enemies +6..+14, Part 2 +10..+15, Part 3 +13..+18 -> about Lv 56-68.)
- Person.bin: 104 fixed-level enemies changed to relative (固定成長 0, 相対成長 = old fixed level − reference):
  side stories SCXX_00..08 (reference = the map's recommended level from BattleField 絶対, e.g. 38 vs 28 -> +10) and the
  four route opening chapters SC11_01 / SC12_00 / SC13_00 / SC14_00 (reference 1).
- Left fixed: Part 0 prologue maps (SC00_00..05), the strongman duels DB_01..09 (a set 20→50 ladder) and SL_01.
- Strongman duels DB_01..09 now scale too: 固定成長 20/24/27/33/39/40/44/47/50 -> 相対成長 +0/+2/+4/+7/+10/+10/+12/+14/+15
  (the old 20→50 ladder squeezed to +0→+15 above your top-10 average, in line with the story offsets).

## Gentler Burst for Normal Units (new toggleable code patch, untested)
- How the Burst max-HP penalty works (main 0x006DF0C8..): penalty % = 汚染_バースト減衰率 (30, Variable.bin) × the unit's
  Burst count (unit +0x1F4, capped by 汚染_バースト最大数 = 3), so 30% / 60% / 90% of max HP. Units with
  SID_増強無効_バースト take no penalty. Applies to every unit with the Underworld Blaze type, leaders and normal units alike.
- Patch (folder `Gentler Burst for Normal Units`, 19 IPS32 records): hook at 0x006DF100 (`mul w23,w8,w24` -> branch) into
  padding gaps 0x00712EE4, 0x00717CC4, 0x00719964. After the original multiply it checks whether the unit has
  SID_ブレイズ可能 (the game's own cached skill handle at 0x0221987C, same bit test the game uses); if not, the penalty is
  divided by 3: 10% / 20% / 30% per 1 / 2 / 3 Bursts. The 9 Overblaze units keep 30 / 60 / 90%.
- No overlap with any other patch folder.

## Stat caps raised from 99 to 255
- Person.bin: stat caps (fields 98-106, HP..Cha) set to 255 for all 73 of your units (Lv 50 army).
  Job.bin: class caps (fields 45-53) set to 255 for all 137 classes. The game uses the lower of the two, and
  the engine already clamps any stat at 255, so 255 is the real ceiling (vanilla already does this for the
  Balor dragon class and one character).
- Enemies keep their own 99 caps on the Person side, so enemy stats are unchanged.
- Lv 50 army recomputed without the 99 ceiling: Theodora HP 99 -> 107, Goliath 99 -> 102, Majide 99 -> 101,
  Benditz small gains. Every other unit was under 99 already. Copied again into all 23 chapter-start saves.
- Stats above 99 may not fit the status screen's two-digit boxes; check in game.

## Maria's songs fill the Blaze gauge (2026-11-23)
- Skill.bin: SID_FW_熱狂の歌（マーナ）, SID_FW_冷狂の歌（マーナ）, SID_FW_狂騒の歌（マーナ） 汚染値 0 -> 2, the same
  as the standard dancer songs. Each song she plays adds +2 to her gauge.
- Moonstone (IID_天弦・月白) unchanged: 汚染値 1, which the game adds per hit she lands in combat (main 0x6CD880:
  gauge = used skill's 汚染値 + item 汚染値 × hits).
- She has no Overblaze (no SID_ブレイズ可能), so a full gauge can Burst her; the gentler Burst patch applies to her.

## Maria's songs need the Moonstone (2026-11-23)
- Skill.bin: new marker SID_[e]FW_Moonstone所持 (copy of the game's own "carrying Answerer" marker SID_アンスウェラー所持).
- Item.bin: Moonstone IID_天弦・月白 (and the dark version IID_闇弦・月白) grant that marker through 所持スキル, so it
  counts while the item is anywhere in her inventory, equipped or not.
- Skill.bin: her three songs (SID_FW_熱狂/冷狂/狂騒の歌（マーナ）) 必要スキル = the marker, so they can't be used unless
  she carries a Moonstone. Gauge +2 per song kept.

## Charioteer growths raised to 80 (2026-11-23)
- Job.bin JID_戦車兵 and JID_戦車兵下馬 growth modifiers HP/Str/Mag/Dex/Spd/Lck/Def/Res/Cha
  10/10/0/15/0/5/10/0/10 (60) -> 15/15/0/15/5/5/15/0/10 (80), the same total as the advanced classes.
- Benditz recomputed at Lv 50: 90/48/21/58/34/32/45/25/35 -> 92/51/21/58/37/32/48/25/35. Copied into all 23 chapter saves.

## Anna's base stats raised to the army average (2026-11-23)
- Person.bin PID_アンナ bases HP/Str/Mag/Dex/Spd/Lck/Def/Res/Cha 22/3/2/8/10/5/4/4/2 (60) -> 25/6/6/9/11/8/5/6/4 (80);
  the 73-unit average is 79.5.
- Lv 50: 75/35/38/45/54/48/28/39/32 -> 78/38/42/46/55/51/29/41/34 (her saved level-up gains are unchanged; current HP
  topped up to the new max in all 23 chapter saves).

## Majide's Fear Nothing gets Hit (2026-11-23)
- Skill.bin SID_恐れ知らず (Lv 20): Atk+3, Avo-30 -> Atk+3, Hit+15, Avo-30 when attacking first.
  SID_恐れ知らず＋ (Lv 35): Atk+6, Avo-30 -> Atk+6, Hit+30, Avo-30. 命中 field set, third text argument added.
- Msg CNzh/USen Skill.msbt MSID_H_Fearless (shared by both): text now lists Hit
  (EN "grants Atk{0}, Hit{2} at cost of Avo{1}"; CN "攻击力{0}，命中{2}，回避{1}").

## Command tags: Anna's Sleight of Hand fix, Maxim's Blink of an Eye buff (2026-11-23)
- Why Sleight of Hand fired without Foul Play: a skill's 必要スキル is checked against the unit's own skills plus
  the skills of the action being used (the game's own 業師＋ helper mixes both). Anna owns Foul Play as a
  mastery skill, so "requires SID_トリック" was always true and the buff came after any assist-type command
  (Swap, Shove, Draw Back, etc.). Maxim's vanilla Swap check and Sha Lan's helper had the same weakness.
- Fix: new hidden per-action tags, added to each command's 同時習得 list (the same way combat arts carry
  SID_戦技[補]/[攻]): SID_[e]FW_tag_Trick on Foul Play, SID_[e]FW_tag_Swap on Swap, SID_[e]FW_tag_Attract on Draw Back.
  - Anna's three [付与] helpers now require tag_Trick + her tier.
  - Maxim SID_[e]瞬転[付与] now requires tag_Swap OR tag_Trick; SID_[e]瞬転[効果] Avo 10 -> 50 (Def+5 kept).
    Text MSID_H_Flickering (CN/EN) updated: "After using Swap or Foul Play, grants Def+5, Avo+50".
  - Sha Lan SID_[e]FW_ShaLan now requires tag_Swap OR tag_Attract.
- Untested; relies on command 同時習得 tags only counting during that command (as the art tags do).

## Dante – Stage Directions rolls once per combat again (2026-11-23)
- The Cha roll sat on Dante's aura skill (timing 14), which the game re-checks constantly, so it was on almost always.
- Moved back to the per-combat helpers SID_[e]戦場の作劇[付与] / ＋[付与] / ＋＋[付与] (same slot as the base game),
  using the receiving ally's full Cha (roll code 1016) instead of the base game's Cha ÷ 2 (1017). Aura skills
  SID_戦場の作劇 / ＋ / ＋＋ no longer roll.
- Text MSID_H_StageProduction: "Trigger % = that ally's Cha." / 「根据（该名我方的魅力）%几率发动。」

## Mars – sword Rng +1 fixed (2026-11-23)
- The game adds range skills (effect 3) in main 0x6E020C: weapon/art max range + the sum from 0x855760, which checks
  each range skill's 必要スキル against the tags of the weapon or art being used. `SID_[e]戦神の眼[剣射程]` also
  required SID_戦神の眼 (a skill Mars owns, not a weapon tag), so the check never passed.
- 必要スキル is now just [['SID_剣']], like the game's own range skills (Darkwisp bracelet: SID_魔法[全]). The skill sits
  only in Mars's forced list, so nobody else gets it.

## Charge No Battle Scene: second hook (2026-11-23)
- The first hook (0x007B3CE0) only covers normal fights. Skill commands go through a sibling function (0x007B4100):
  any skill command that isn't a swap (effect 30) ends at 0x007B4244 with `mov w1,#1; mov w2,#1; b 0x007BAA40`,
  i.e. a forced battle scene, so Lysander's Charge never reached the first hook.
- New hook at 0x007B4244 -> padding gaps 0x00706944, 0x00707604, 0x0070A5E4, 0x00710B24: same check as the first
  hook (the used skill's byte +0x27A == 0xEE) -> 0x007BAA40 with w1 = 0, w2 = 0 (map only); otherwise the original
  w1 = 1, w2 = 1. Folder now has 46 records (the 22 old ones unchanged). No overlap with other patch folders.
- Needs the "Charge No Battle Scene" folder enabled in Eden. Untested.

## Chapter saves rebuilt so story joins don't reset units (2026-11-23)
- Problem: replaying Theodora Part 1 Chapter 1 reset Theodora to Lv 1 while enemies were Lv 46. The original
  Chapter_Seo_1_1 save holds no units; the chapter's opening adds Theodora fresh, replacing the Lv 50 copy, while the
  other 72 pre-placed Lv 50 units pushed the enemy level (average of the top 10) to 46.
- Rule now: a chapter save only gets Lv 50 copies of units that save already had, plus (only in saves that already
  had 20+ units) units the story never adds later on that route (Maria). Units the story adds in a later chapter are
  no longer pre-placed, so they join exactly as in the base game.
  - Chapter_Seo_1_1: original (empty) save restored.
  - Chapter_Seo_1_2..1_5: their 3-5 original units at Lv 50. 1_6..2_6 and Part_Seo_2: original units at Lv 50 (+ Maria).
  - Part_Ism_3, Chapter_Ism_3_1..3_3: their original 16/16/24/73 units at Lv 50.
- Auto (the live progress save, Lv 50 army) unchanged.

## Charge item marker, Mars ranged sword clip, flame lords formally joined (2026-11-23)
- Lysander's Charge still played the scene: Charge acts through its forced item (IID_猛撃), so the action has no
  skill index and the first two hook checks never saw the marked skill.
  - Item.bin: new IID_FW_猛撃騎馬 (copy of IID_猛撃) with 味 (+0x5F, unused for this item) = 0xEE.
  - Skill.bin: SID_FW_突進（騎馬） 強制装備 IID_猛撃 -> IID_FW_猛撃騎馬. Benditz/chariots keep IID_猛撃 and their scene.
  - Charge No Battle Scene: hook 2 (0x007B4244) rebuilt to check the skill marker, then the action item's +0x5F == 0xEE;
    extra gap 0x00711FA4. 58 records.
- Mars at range 2 with a normal sword used the Levin Sword ranged swing. AnimSet.bin (battle): AttackR = "&Attack1"
  (the set's own melee clip) for ザ・ブレイド男剣/女剣 and マーズの熱剣 男/女 歩兵剣/騎馬剣. These rows had AttackR empty
  (inherited the generic ranged clip).
- Part 3: Variable.bin 初期値 0 -> 1 for 正式加入_<lord> and 正式加入_第二部正式クリア_<lord> for all 8 flame lords
  (Theodora's were already on in your saves). The save only stores variables that differ from the default, so the
  other seven now read as formally joined / Part 2 cleared. These are the flags that decide main-lord joining and
  which Underworld General (冥将) versions appear. Also on from the start of a new game.

## Chapter 1 replay: what happened, and your army put back (2026-11-23)
- The Auto saved after replaying Theodora Chapter 1 has 0 units: starting a route replay empties the unit pool
  (by design), so the pre-placed chapter saves were never the cause. The story then adds a fresh Lv 1 Theodora.
- Theodora_Ch1_replay_Auto.zip: that same replay Auto with all 73 Lv 50 units added (Theodora Lv 50). When the opening
  adds Theodora, the game sees she's already in your army and keeps yours (join is skipped for existing units).
- 000_updated.zip: chapter saves back to the full 73-unit versions (the restricted rebuild is withdrawn).

## Enemy levels count guest units (2026-11-23)
- Theodora Ch2 soldiers came out Lv 12 = base 2 + their +10, with Lv 50 units in the army. The averaging loop
  (main 0x0122F8E0) skips every unit that has SID_ゲスト (Guest). Units carried into a route replay count as guests,
  so only the fresh route units (Lv 1-3) were averaged.
- New exefs folder "Enemy Levels Include Guests": 0x0122F988 `tbz w0,#0,…` -> `b 0x0122F9B0`, so guests are averaged
  too (forces 0 and 4, top 10 levels). 1 record.
- Didn't help (Ch2 soldiers still Lv 12; the map has 3 slots and no guests). Folder replaced by
  "Enemy Levels Whole Army": also 0x0122F908 `mov w8,#0x11` -> `mov w8,#0xF1`, so the average reads every force the
  game treats as yours (0, 4, 5, 6, 7 - the same set it uses to check "is this character in your army"), not just
  the on-map force and force 4. Benched units in a 3-slot chapter should now count. 2 records.
- Still Lv 12 (Ch3 12-22) with code patches confirmed loading. Ch2 base 2 and Ch3 base 2-4 match the chapter's
  最大 (2 / 4), so story battles also cap the base at the chapter's 最大 even when 最小 is 0.
  BattleField.bin レベル: 最大 -> 99 on all 62 rows. With 最小 0 and 最大 99 the base is just your army average.
  ("Enemy Levels Whole Army" kept: it makes benched units count in 3-slot chapters.)

## Blaze Arts in early Part 1 replays (2026-11-23)
- Orchel couldn't Blaze in Theodora Ch3: the replay save has 禁止_汚染 ("Blaze banned") = 1, which early Part 1
  chapters set until the story unlocks Blaze. The game reads it from 24 places (menus, gauge gain, Blaze commands).
- New exefs folder "Blaze Never Banned": renames the variable the code reads (rodata 0x01AE93D2 '_' -> '-', so it looks
  up 禁止-汚染, which nothing sets) -> Blaze is never banned. Story scripts still set the old name harmlessly. 1 record.
- Variable.bin: オーバーブレイズ許可_<lord> defaults -> 1 for all 8 lords and Eshmel (already 1 in your saves).
- Still low after that. The base is only recalculated when you enter a new Part (main 0x00718380: skips unless the
  Part number changed) and is kept in the game state (+0x44) for the rest of that Part. Your Part 1 replay got its
  base at the route start, from the wiped Lv 1-2 army, and kept it.
  "Enemy Levels Whole Army" now also NOPs 0x00718694 (`tbnz w24,#0,…`), so the base is recalculated at the start of
  every chapter. 3 records.

## Large deployment spot on Part 1 maps (2026-11-23)
- Dispos SC11_*/SC12_*/SC13_*/SC14_* (44 maps): each player deployment group gets one 2x2 spot (サイズ = 2, anchor = top-left
  tile, as in the base game's SC00 maps). Theodora's forced spot becomes the large one where she has one; otherwise an
  empty spot. The footprint goes on tiles your units already stand on where possible; any small spots it covered
  were moved next to the group. Spot count unchanged. Part 2 (SC00_07-15) already has large spots.
- Groups with no room (only named units, or the edge of the map): SC11_01 Hero, SC11_01 Friends, SC11_03 Player, SC11_13 PlGest, SC11_13 PlGestGol, SC11_13 PlGestGol02, SC12_00 Player, SC13_00 Player_Retainers, SC13_02 Player2_Seo, SC13_02 Player2_Orh, SC13_13 Reinforcement_Player, SC13_13 Reinforcement_Anhatolyah, SC14_00 Player
- Least certain (only 1 of 4 tiles known walkable): SC11_07 Player, SC12_01 Player, SC13_06 Player, SC13_13 Player1, SC14_03 Player

## Mars ranged sword clip (2nd try), Lysander art-style camera (2026-11-23)
- AttackR alone didn't change Mars's range-2 swing. AnimSet.bin: the magic-sword slots AttackM1/M2/M3/MC and SpecialMC
  -> "&Attack1"/"&Attack2"/"&Attack3"/"&AttackC"/"&SpecialC" on the same 6 rows (ザ・ブレイド 男/女剣, マーズの熱剣 x4).
- Lysander's Charge: 戦闘モーション "Charge" -> "強" (the strong-strike combat art motion), so the short cut-in before the
  charge plays a combat-art character shot instead of the chariot charge shot. 表示 left at 7. Experimental: if the
  charge stops working, set it back to "Charge".

## Battalions re-assigned for all 50 infantry units (2026-11-23)
- Both Auto saves (your progress save and the Theodora Ch1 replay save): every unmounted unit (Theodora excluded,
  elephant) gets its own battalion picked for army, background and class (list in Battalions.txt). Each gets its own
  pool entry (several units used to share one battalion's id); old entries they held are freed. Free pool entries
  of the right type are reused, otherwise new ones are added (progress save +11, replay save +50 since its pool was
  empty). Credna's record (non-standard tail) handled by hand.
- Chapter-start saves not changed.

## Large deployment spots: Part 2 + SCXX maps
- Part 2 maps (SC30_00-08, incl. Theodora Part 2 Ch4 = SC30_05) and SCXX_00-07 now have a 2x2 large spot in every player deployment group. Only サイズ/配置X/配置Z changed (90 rows across 16 files).

## Battalions on every chapter-start save
- The infantry battalion assignment is applied to all Chapter_*/Part_* saves (Part 1 Ch1-12, Part 2 Ch1-6, Part 3 Ch1-3, Part starts).

## Revert: Lysander's Charge camera (2026-11-23)
- The "強" motion gave an odd camera angle. SID_FW_突進（騎馬） 戦闘モーション is back to "Charge" (Skill.bin is now
  byte-identical to the version before that change; only that 2-byte string reference differed).

## Charge fully reverted to the 2026-11-22 working version (2026-11-23)
- Removed the "Charge No Battle Scene" code patch folder (delete it from your Eden mod list too).
- Skill.bin SID_FW_突進（騎馬）: 強制装備 back to IID_猛撃, 戦闘モーション "Charge", marker byte 0x27A back to 0.
  The row now matches SID_突進（味方） except 戦闘モーション, exactly as after the original fix.
  (IID_FW_猛撃騎馬 still exists in Item.bin but nothing uses it.)

## Lords and retainers never hostile (Anatolia/Sha Lan as Underworld enemies) (2026-11-23)
- Cause: 敵対_<lord> (Variable.bin) makes a lord appear as an enemy in Part 3 (and Kai/Dietrich/Leda/Talimun also in
  Part 2) unless that lord's side story or previous-Part route was cleared. Anatolia's was on in your saves, and
  敵対_サラン follows it. The 正式加入 flags don't control this.
- Variable.bin: 条件 of 敵対_ for all 8 lords -> [3部 AND !3部] (always false). Their retainers' 敵対_ flags
  (Sha Lan, Tialla, Fabio, Bonaparte, Tobias, Buccar, Gates, Ursula, Diego) follow and become false too.
- Saves: the stored 敵対_アナトリア / 敵対_サラン = 1 entries are removed from Auto, the replay Auto and every chapter save.

## Maria's songs kept, clear-data squad icons, your new Auto (2026-11-23)
- Cause of the lost songs: 習得優先 (Skill.bin field 12) is the upgrade tier (1 = base, 2 = +, 3 = ++). Her three songs
  were all tier 1, and the game removed two of them from her learned and equipped skills during play (your save:
  only Song of Passion left). Skill.bin: the three songs' 習得優先 1 -> 0, like Dance and personal arts, which the
  game never prunes. Untested.
- Your uploaded Auto: Song of Icewater and Song of Madness put back into her learned skills and equipped arts, right after
  Song of Passion. Her record is in the second unit list (Part 3 squads), which the save editor doesn't list.
- Clear data: my earlier number fix never made it into the later saves. In your Auto, the 10 units copied into the Part 2
  clear roster (Anna, Aswan, Aurora, Centurio, Jurah, Kalla, Klapka, Mars, Smyrnos, Tahonia) had unit number and
  battalion owner = their live army number. Both are now 0, like the game's own clear records. Also in Chapter_Ism_3_3.

## Lysander's Charge: every animation change undone (2026-11-23)
- Skill.bin SID_FW_突進（騎馬） is now field-for-field identical to the game's own SID_突進（味方） (Benditz's Charge):
  戦闘モーション "Charge" -> empty (the vanilla value). "Charge" was the clip I picked on 2026-11-22; with it his
  battle scene played the horse "Charge" clip, which is the 1-second odd camera.
- Item.bin back to the version before IID_FW_猛撃騎馬 was added (that row was the only difference).
- Code patch folder already removed. Nothing else in the mod touches his charge.

## Lysander's Charge: real attack animation (2026-11-23, from your 999MD files)
- Why it was black: a Charge with no motion plays the "Onslaught1" clip. Chariots and war elephants have one; the
  heavy-cavalry sets (999MD/999FD) don't (your files have no Onslaught clip), so the scene fell back to the empty
  default = black screen. Setting the motion to "Charge" played the short charge-up clip with no camera of its own
  (the odd 1-second shot); "強" had no clip on this set (off-centre shot).
- Skill.bin SID_FW_突進（騎馬） 戦闘モーション -> "AttackC" (critical hit; it uses the centred critical close-up camera).
- AnimSet.bin rows 汎用男/女重装騎馬素手 (the set he uses while the Charge weapon is in hand): AttackC was empty -> 
  AB_999MD_W1_AttackC / AB_999FD_W1_AttackC, the heavy-cavalry lance critical (exists in your files). Only unarmed
  heavy cavalry use these rows, so nobody else changes. Untested.

## Lysander's Charge back to vanilla; Maxim acts again after Swap / Foul Play (2026-11-23)
- The AttackC attempt still gave a black screen. Undone: Skill.bin 戦闘モーション empty again (identical to
  SID_突進（味方）) and AnimSet.bin back to the version before (rows 45/46 untouched; Mars's rows kept).
- Maxim: new hidden skill SID_[e]FW_Maxim_encore (copy of Maria's Improvised Encore), forced in Person.bin PID_マクシム.
  Swap (SID_入れ替え) and Foul Play (SID_トリック): 継続行動条件 = that skill, 攻撃 (follow-up actions) = 3, the same as
  Maria's and Leda's songs. Only units with the hidden skill (Maxim) get the follow-up; everyone else's Swap / Foul
  Play is unchanged. Draw Back keeps its own Cooler Heads follow-up. Untested.

## Maria's personal ability "Moonlit Refrain"; Lysander's Charge via the chariot slot (2026-11-23)
- Moonlit Refrain / 月下余韵 (SID_FW_月下の余韻), built like Maxim's Blink of an Eye: after playing a song, grants
  Atk+5, Hit+15, Avo+30 until her next phase. Pairs with Improvised Encore (she can still attack after the song).
  - Skill.bin: SID_FW_月下の余韻 (personal) -> [付与] (needs the new tag SID_[e]FW_tag_Song) -> [完了付与] -> [効果]
    (物攻/魔攻 +5, 命中 +15, 回避 +30). Her three songs now also grant SID_[e]FW_tag_Song when used.
  - Growth.bin LID_マーナ: Lv 1 row for it (personal abilities come from the Lv 1 row, like Maxim's).
  - Msg USen/CNzh Skill.msbt: name and description.
  - Saves: added to her learned skills in your fixed Auto and in my Auto.
- Lysander: a vanilla Charge plays the "Onslaught1" clip. Chariots/elephants have one; heavy cavalry had none -> black
  screen. AnimSet.bin rows 汎用男/女重装騎馬素手: Onslaught1 = AB_999MD_W1_AttackC / AB_999FD_W1_AttackC (heavy-cavalry
  lance critical). Skill unchanged (identical to the vanilla Charge). Untested.
- Your 999MH files: the chariot Onslaught1 animates a two-horse rig (Jnt_LH_*/Jnt_RH_*, wheels) and a standing
  driver, so it can't be played on a single horse and seated rider. Not used.

## Maria's personal ability replaced: Underworld Echo (2026-11-23)
- Moonlit Refrain removed (you didn't like it). Same skill ID SID_FW_月下の余韻 (so your save needs no change), now
  "Underworld Echo / 冥府回响": foes within 2 spaces suffer Hit-15, Avo-15.
- Built like Fortuna's slowing aura: SID_[e]FW_冥響 (aura on foes at range 1-2, copy of SID_[e]FW_Fortuna_slow) ->
  SID_[e]FW_冥響[効果] (命中 -15, 回避 -15). Her songs no longer grant the song tag. The Moonlit Refrain helper rows
  stay in Skill.bin unused. New text labels MSID_FW_UnderEcho / MSID_H_FW_UnderEcho. Untested.

## Moonlit Refrain / Moonlit Refrain+ as Maria's level-up abilities; icons (2026-11-24)
- Skill.bin: SID_FW_月下の余韻曲 (Moonlit Refrain, equippable ability, learn tier 1) and SID_FW_月下の余韻曲＋ (tier 2,
  shown with "+"; learning it replaces the base one like the game's own + abilities). Built on Safeguard Prayer's
  ability rows. After playing a song: base Atk+3, Hit+10, Avo+20; + Atk+5, Hit+15, Avo+30, until her next phase.
  The songs grant SID_[e]FW_tag_Song again. + uses the earlier Moonlit Refrain helper rows; the base has its own copies.
- Icons (field 表示アイコン; without it the game looks for an icon named after the skill ID, which new skills don't
  have): Moonlit Refrain / + and their buff = IconSkill_SID_暗月 (moon). Underworld Echo and its debuff on foes =
  IconSkill_SID_闇呼び. Both icons exist in the game's Icon_Skill archive.
- Growth.bin LID_マーナ: Lv 10 Moonlit Refrain, Lv 30 Moonlit Refrain+.
- Msg: new description MSID_H_FW_MoonRefrain0 (base); + reuses MSID_H_FW_MoonRefrain.
- Saves (your Auto in Auto_fixed.zip, and my Auto): Moonlit Refrain+ added to her learned abilities (she is past Lv 30).
  Not equipped: her 5 ability slots are full, so equip it in the Skills menu.

## Loadouts: Maria and Maxim, every chapter save and the clear data (2026-11-24, saves)
- Maria: Moonlit Refrain+ equipped in place of Dexterity Fend (abilities: Swordfaire, Divine Might, Divine Dexterity,
  Moonlit Refrain+, Lightning Reflexes). Learned list in every save also has her three songs, Underworld Echo and
  Moonlit Refrain+; songs equipped as arts.
- Maxim: Foul Play equipped in place of Haze Slice (arts: Falling Shadow Blade, Foul Play, Destreza, Fateful Strike,
  Swap, Astra). Swap and Foul Play learned.
- Done in your Auto (now the Auto in 000_updated.zip) and in all chapter/Part start saves (Part 1 Ch1-12, Part 2 Ch1-6,
  Part 2 start, Part 3 Ch1-3, Part 3 start). The prologue saves don't have them.
- Clear data (route rosters in the saves): Maxim's copy updated the same way. Maria was missing from the clear roster
  in your Auto and the Part 2/3 saves (my earlier addition had been lost with the number fix), so she was added again
  from the live army, with the new loadout and unit number 0. Part 1 saves and the Part 2 start have no clear roster.
  Clear-data unit numbers re-zeroed in my Auto too.

## Skill text punctuation (2026-11-24, Msg Skill.msbt)
- CNzh: Moonlit Refrain / + and Underworld Echo descriptions now end with 。, use ， between stats and the game's own
  duration wording （持续到自己的下一个行动阶段）, like the other mod skills. Underworld Echo: 周围2格内的敌人\n命中-15，回避-15。
- USen: Underworld Echo reworded to the game's pattern: "Inflicts Hit-15, Avo-15 on foes within\n2 spaces."
- All other mod skill descriptions checked: they already end with a period in both languages.

## Maria's songs: high gauge cost (2026-11-24)
- Skill.bin: Song of Passion / Icewater / Madness (her copies) 汚染値 2 -> 6, so one song fills her gauge.

## 10 squads in Part 3, squad icons 9-10 (2026-11-24)
- Code patch folder renamed "8 Squads Part 3" -> "10 Squads Part 3" (delete the old folder in Eden). Same hook at
  0x0089AE6C: cmp w0,#8 / mov w0,#8 -> cmp w0,#10 / mov w0,#10. When Part 3's story sets a squad count of 1-9, it
  becomes 10. Untested past 8: if the game has a fixed 8-slot table somewhere, squads 9-10 may misbehave.
- Icon_System.arc.zst: 8 more textures (493 -> 501): IconUnitNum09/10 _Num, _Leader, _Facility (70x70) and
  IconPageTab_UnitNum09/10 (28x28), same style as 6-8 (9 tan frame, 10 blue; "10" drawn smaller to fit the diamond).
  Every existing texture byte-identical.
- Your Auto doesn't store a squad count right now (the game cleared it with all squads at the Dagsion gate), so
  nothing to change there; the next time the story sets the count it becomes 10.

## Part 2: lootboxes instead of the per-chapter weapons (2026-11-24)
- Part 2 adds its units again at every chapter from per-chapter entries (PID_SC30_<map>_<name>), each with starting
  items (Iron Sword+3, Iron Lance+3 + Javelin+2, Concoction...). Your units already exist, so the join is skipped but
  those items pile up in their inventories.
- Person.bin: the 61 entries for units you have (Gaitz, Goliath, Theodora, Talimun, Dante, Dietrich, Tobias, Bertrand,
  Bonaventure, Lysander, Lilian; not the 替 stand-ins, not the guest Jester) now start with one weapon box instead:
  Ch (map 00/01) Quality, (03/05) Luxury, (06) Skilled, (07) Skilled Iron, (08) Da Mina weapon box.
- They still go to the unit's inventory (the game's join puts starting items there; the convoy would need a code
  patch). Note: a unit that really joins fresh in Part 2 (not already in your army) would arrive with only the box.

## Part 3 Dagsion recruit talks (2026-11-24) — new: script editing
- The game's hub/battle scripts (romfs/Script/*.bin.zst) are AngelScript 2.35 saved bytecode behind an 8 KB "ASF"
  header (32 include slots of 256 bytes). New tool /home/claude/asf/asf.py reads and re-writes them; all 38 hub scripts
  without global variables round-trip byte-identically (dis.py disassembles).
- How a hub recruit works (Centurio's vanilla join): HubDispos/Hub_000.bin group キャラISM_A1_3部 places the character
  with conditions (!既読済 <talk>), アクセススクリプト <talk> (runs the script function of that name) and ふきだし
  (balloon). Hub_000_Part3 has the function: EventStart, TalkWindow(<talk>), fade out, JoinPersonCreate(<person key>),
  ReloadImmediate, fade in, EventEnd.
- Added 13 recruitable characters at Dagsion in Part 3 (A1): Maria, Castor, Anna, Aswan, Aurora, Centurio, Credna,
  Jurah, Kalla, Klapka, Mars, Smyrnos, Tahonia. The last 11 are the units not in the Part 2 clear data, so the Part 3
  start drops them; Maria and Castor are a safety net. Each row shows only while that unit is NOT in your army
  (!加入中 <key>) and its talk hasn't been read; talking plays a short scene and the unit joins.
  - Script/hub/Hub_000_Part3.bin.zst: 13 new functions MID_LGV_3ISM_FWJoin_<Name>_m01 (Centurio's join minus its
    fixed player/camera placement), 17 new string constants.
  - GameData/HubDispos/Hub_000.bin: 13 rows appended to キャラISM_A1_3部 (20 -> 33). Spots: Maria and Castor at their
    own Part 1 Dagsion spots, the rest at walkable plaza spots used by named characters in Part 1, ≥4 apart from
    everything placed in Part 3. Every other byte/pointer of the file checked unchanged.
  - Msg USen/CNzh LG_3ISM_cAssist.msbt: balloon + header + 2-3 lines each, written for this mod; speaker and talk-start
    attributes copied from Centurio's lines with the character swapped.
  - They join from the game's Person data (base level/items), not from a save. Untested.
- Part_Ism_3 save: the Part 2 clear-roster copies (what Part 3 imports) overwritten with your units from the latest Auto
  (inventory, skills, levels), unit numbers 0. 47 of 62 synced; the 15 out with the active squad at the gate
  (Theodora, Fortuna, Olympia, Ursula, Jasmine, Orchel, Leda, Maxim, Peppe, Esmeralda, Catania, Dante, Yang Jie,
  Noctula, Bertrand) carry an extra map-state block in your Auto and were kept as they were.

## Part 3 start: the 11 dropped units now come in with your saved loadout (2026-11-24, save)
- Part_Ism_3: Anna, Aswan, Aurora, Centurio, Credna, Jurah, Kalla, Klapka, Mars, Smyrnos and Tahonia added to the Part 2
  clear roster (62 -> 73, count byte updated), copied from your latest Auto (levels, items, skills, arts), unit number
  and battalion owner 0. Part 3's own import now brings all 73 units over.
- The Dagsion recruit talks stay in the mod as a fallback: each one only appears while that unit is NOT in your army,
  and none of them has a subquest requirement (only "not joined" and "talk not read yet"; Centurio's vanilla
  rescue-subquest flag isn't used). Spots: ≥20 apart from each other, ≥7 from any other Part 3 Dagsion character.
- Io/Guzran-style scouting (Reliance.bin スカウト table) only has Part 1 route entries, so the talk join (what Part 3
  uses) was kept.
- Follow-up: the 15 squad units' clear-roster copies in Part_Ism_3 now come from Chapter_Ism_3_3 (Part 3 Ch3 start save,
  where they're stored normally). That copy predates your play since then (it has the loadout/battalion edits, not
  levels or items gained after Ch3 started).

## Part 3 Dagsion: missing units appear like the normal clear-data recruits (2026-11-24)
- Removed my custom talk-recruit setup (Script/hub/Hub_000_Part3.bin.zst, the 13 キャラISM_A1_3部 rows, the
  LG_3ISM_cAssist.msbt additions): those characters would otherwise stand in Dagsion twice next to the game's own
  clear-data recruit. HubDispos/Hub_000.bin is rebuilt from the vanilla file.
- The game's Dagsion recruits come from the Part 2 clear data and stand at the free-roam spots in
  ロケータ_A1_V自由行動_3部 (64 spots, tag キャラ). With all 73 units in your clear data and only the 8 lords joining at
  the Dagda battle, 65 candidates were competing for 64 spots. Added 9 spots (64 -> 73), at the walkable positions
  picked earlier, each ≥4 from every existing spot (the other 4 earlier positions were too close and were dropped).
  Every other byte/pointer of the file unchanged.
- The units themselves already have the normal-recruit Person data from earlier changes (フラグ 39, 3部前 2 — bit 0x08,
  which kept them out of the clear data, is off), and your Part_Ism_3 save has all of them in the clear data with your
  saved loadouts. Untested.

## 2026-11-24 — All 8 flame lords join as main lords in Part 3
- Cause: 正式加入_<lord> (formally joined = main lord) is recalculated from 2部クリア_<lord>篇 AND 加入_<lord>.
  Your saves only had Theodora's Part 2 route marked cleared, so the other lords recalculated to 0 (sub-lord, no
  Part 3 cutscenes), overriding the earlier default change.
- Variable.bin: 条件 of 正式加入_<lord> and 正式加入_第二部正式クリア_<lord> -> [加入_<lord>] for all 8 lords.
- Saves (Part_Ism_3, Route_Ism, Chapter_Ism_3_1..3_3, Auto): added 2部クリア_<lord>篇 and 2部正式クリア_<lord>篇
  = 1 for all 8 lords, and アナトリア外伝_クリア = 3 (the other lords already had their side-story flag).
  Chapter_Ism_0_2/0_3 are pre-Part-2 saves and were left untouched.
- Anatolia / Sha Lan as Underworld enemies at Shenlo: already fixed by the 2026-11-23 敵対 change (after your
  previous run). Confirmed still in place: 敵対_<lord> = [3部 AND !3部] (always false), 敵対_サラン follows Anatolia.
- Note: a Part 3 run already past the Dagda battle keeps the join status it had. Start from Part_Ism_3 for the
  lords to join as main lords.

## Battalions in the Part 3 clear data and in Auto (2026-11-24, saves)
- Cause: my battalion assignment only covered each save's live army. Part 3 builds your army from the Part 2 clear
  data, whose unit copies still had your old battalions (shared, wrong, stale ids from other saves, or none).
- Part_Ism_3: the clear-data copies of all 50 infantry units now carry their planned battalion (Battalions.txt), each
  its own entry in the clear data's battalion list (14 entries added), owner 0. Credna's clear copy also had her live
  unit number (66): now 0 like the others.
- Auto (live Part 3 army): 17 units fixed the same way (Leda had Ursula's battalion, Noctula/Dante had none, etc.),
  owner = unit number, 11 entries added to the army's battalion pool.
- Chapter-start saves' live armies were already right and are unchanged. Chapter_Ism_3_1..3_3 and Auto still carry the old
  clear-data copies, but those saves are past the Part 3 import, so they don't matter.

## Gentler Burst: normal units now lose 20% / 40% / 60% max HP (2026-11-24)
- Patch folder `Gentler Burst for Normal Units` rebuilt (20 IPS32 records): for units without Overblaze the
  penalty is now ×2 ÷3 instead of ÷3, so 1 / 2 / 3 Bursts = 20% / 40% / 60% max HP (was 10 / 20 / 30%).
  One extra instruction at 0x00719970 (padding); the return branch moved to 0x00719974. No overlap with other folders.
- The 9 Overblaze units keep 30 / 60 / 90%.

## Part 1: lords, gods and more recruitable by talking to them in Dagsion (2026-11-24, untested)
How Part 1 recruiting works: a character standing in the Dagsion hub as a free-roam NPC (自由行動 + 月会話) offers to
join when Reliance.bin's スカウト table has a row for your route and that row's flags are on; the talk checks the row's
Renown level and the lord's support level with that character.
- Reliance.bin (new in the mod) スカウト: 214 -> 513 rows.
  - 27 new recruits, each with rows for routes 1-9, type 0 (plain join, no item/gold/negotiation), unlocked by the
    game's date flag 同期_日付_スカウト可能_メインPC:
    Renown 12: Fortuna*, Mars, Smyrnos, Credna, Jurah, Kalla, Aurora, Eshmel*, Bertrand, Theodora, Mahna (Maria)
    Renown 11: Dietrich, Talimun, Castor, Anatolia, Centurio, Cai, Leda, Orchel
    Renown 10: Creek, Nathan, Tahonia, Troy, Hong Hua, Anna, Klapka, Aswan
    *Fortuna and Eshmel also need support level 5 (the maximum) between your current lord and them.
  - Route restriction removed: Tialla, Ursula, Gaitz, Peppe, Fabio, Sha Lan, Buccar, Diego, Bonaventure and Tobias get
    rows for every route 1-9 (missing routes copy their route-9 row). Bonaventure and Tobias: Renown 10 on all routes,
    and the "only if the other hasn't joined" lock is removed so you can have both.
- Variable.bin: paralogue requirement removed. The unlock flags for Tialla, Fabio, Bonaventure, Tobias, Buccar, Gaitz,
  Ursula, Diego and Sha Lan no longer need "<lord>'s paralogue cleared" and "<lord> lost at the Grand Tourney" — only
  the normal date flag. Peppe's no longer needs Bertrand's paralogue.
  These units keep their own special recruitment talks (they're written as standalone conversations).
- HubDispos/Hub_000.bin: 28 new free-roam rows in キャラ_A1_1部 (Part 1 Dagsion) so everyone can be found:
  Mon Fortuna, Eshmel, Centurio, Aswan | Tue Mars, Tahonia, Bertrand, Ursula | Wed Smyrnos, Troy, Hong Hua, Tialla |
  Thu Credna, Bonaventure, Mahna, Peppe | Fri Jurah, Tobias, Anna, Fabio | Sat Kalla, Castor, Klapka, Diego |
  Sun Aurora, Anatolia, Orchel, Sha Lan.
  Each spot is a walkable upper-city position ≥3 from every Part 1 Dagsion placement. Rows skip themselves if that
  character is already placed elsewhere that day, and Bertrand/Orchel/Anatolia skip on their own route.
  Already in Dagsion in vanilla (no new row): Dietrich (Tue), Creek, Talimun, Nathan (Wed), Cai (Sat), Leda (Sat
  night), Theodora (Sun), Gaitz (1st of each month), Buccar (with Leda's Saturday performance).
- Msg USen/CNzh Scout.msbt: 324 new lines — a recruit conversation for each of the 27 (pitch, joins, you decline,
  requirements not met), in the same shape as Noctula's; speaker/expression set per character.
  ScoutInfo.msbt: profile text for the 9 that had none (Fortuna, Mars, Smyrnos, Credna, Jurah, Kalla, Eshmel, Castor,
  Mahna).
- Person.bin: units recruited this way are built from Person data, so the ones with no class got their god class
  (Mars The Blade, Smyrnos/Jurah The Avatar, Credna The Eternal, Kalla The Apsaras, Aurora The Trident) and signature
  starting items (Mars' sword, Smyrnos' gauntlet, Credna's hammer, Jurah's shield + Heal, Kalla's bow, Aurora's spear);
  Fortuna gets an Iron Sword, Mahna the Moonstone + Iron Sword. The lords keep the game's own "None" starting class,
  same as every Part 1 lord (class trials give them real classes).
- Risk: lords and story characters recruited in Part 1 still appear in story scenes and battles (those use separate
  scene/enemy person IDs), so you may see them in your army and in a cutscene at once.

## Part 1 recruits follow-up (2026-11-24)
- Hub_000.bin: Fortuna now stands in Dagsion on Sundays and Aurora on Mondays (swapped).
- Person.bin: Fortuna starts with a Levin Sword (IID_サンダーソード) instead of an Iron Sword; Mahna starts with the
  Moonstone + Hedagg's Bow (IID_ヘダグの弓, the normal one, not the Dark Bow) instead of the Iron Sword.
- Saves: in every save that has her (all chapter-start saves, Part_Seo_2, Part_Ism_3, Auto), Mahna's Silver Sword+3
  is replaced by Hedagg's Bow+3, in both the live army and the clear-data copy — 37 records in 24 saves.
  Chapter_Ism_0_2/0_3 and Route_Ism don't contain her.
- Not done: "gods need blessing level 3". The game keeps blessing levels as experience inside the save and exposes no
  flag for them; the recruit table, hub conditions and hub scripts can only test on/off flags, so this needs a
  code patch.

## Fortuna: gold recruit (2026-11-24)
- Reliance.bin スカウト: Fortuna is now a paid recruit (type 2, like Dante/Io) costing 65,535G on every route, Renown 12;
  her support-level-5 requirement is gone. 65,535 is the most the table's price field can hold (16-bit), so 99,999G
  isn't possible. Eshmel keeps support level 5.
- Scout.msbt (USen/CNzh): Fortuna's paid-recruit lines added the way the game does them (Dante's set as template):
  m05 pitch naming her price, m06 pays and joins, m07 you decline, m08 not enough gold. Her "not ready" line (m04)
  now only mentions renown.

## Recruits: gods at their temples, Aswan, Centurio, dialogue polish (2026-11-24)
- Hub_000.bin (キャラ_A1_1部 rows added for Part 1 recruiting):
  - Each god now stands just outside their own temple door on that temple's Holy Day (Facility.bin 吉曜, 1 = Monday):
    Aurora Mon, Mars Tue, Smyrnos Wed, Jurah Thu, Kalla Fri, Credna Sat. Fortuna has no Part 1 temple, so she stands
    outside the Yu Phas temple on Sundays. Positions: 2–3.5 units out from the door and 2–3 to the side, facing the street.
  - The audience inside each temple is untouched: those rows live in the temple's own area (A102/A110/A120/A130/A150/
    A161) with force-display, and vanilla already shows the same character outside and inside at once (Kalla, Leda
    ch4), so the outside copy doesn't hide the inside one.
  - Aswan stands by the sewer door (A60) on Mondays. Centurio's row uses his vanilla plaza spot (77.2, 44, 29.6),
    where he stands on Cai's route.
- Scout.msbt (USen/CNzh):
  - Portrait expressions now change line to line like vanilla (hopeful → agreeing → happy agreeing on the pitch;
    happy/joyful on joining; sad-agreeing or agreeing when you decline; agreeing then refusing on "not yet"), using only
    expressions each character already uses elsewhere. Mahna uses scheming/malice/exasperation.
  - Credna no longer says her name: in Part 1 she is masked and anonymous (クレール仮面, IsClairHide).
- Reference doc of every recruit's lines (vanilla and new) with a consistency review:
  https://claude.ai/artifact/NQ6JzBcyRpKWWJcCcT2z5Q

## Sewer and arena underground on every route; Castor/Bertrand in their cells; Aurora in her room; dialogue in character (2026-11-24)
- Hub_000.bin:
  - Sewer access for every route. In vanilla each of these is Cai-only (主人公 KAI); each now has a copy for every
    other route (!主人公 KAI), so Cai's own story gating is untouched:
    - Dagsion → sewer entrance (A1 "A60へ"; the copy drops the Cai chapter 2 scene requirement, keeps "during free roam").
    - Arena underground → sewer (A50 "A60-闘技場地下区画側へ"). Sewer → arena underground had no route lock.
    - The two sewer doors (toward Aurora's room A100 and toward the dungeon cells): lock/unlock interactions, with new
      narration lines instead of Cai's ("The door is locked. It looks like it can be opened from the other side." /
      "The door is unlocked now..."), added to Msg USen/CNzh LG_Common.msbt.
    - Fast-travel points for the sewer and the arena underground.
  - Castor and Bertrand no longer roam Dagsion; they're recruited in their cells in the arena underground (A50):
    - Castor: his vanilla cell rows (in the cell from 1449/2/5 to 11/27; sitting on Wed/Fri until 10/1) now open his
      recruit talk through the bars, using the access point the game uses for his cell talks on Cai's route.
    - Bertrand: new row in his cell, every route except his own, skipped when the game already places him there.
  - Aurora no longer stands outside; she's recruited in her private room behind the temple (A100), at her two vanilla
    spots (Mon/Thu/Sun and Tue/Wed/Fri/Sat), skipped on days the game places her itself (Cai's route chapters).
- Scout.msbt (USen/CNzh): all 27 new recruits' lines rewritten in each character's own voice, based on their lines
  across the whole game (e.g. Troy is a gentle elder who calls people "child"; Anna is a temple priest who runs the
  Heroic Games; Aswan is a polite royal; Fortuna speaks archaically; Smyrnos is a cheerful researcher; Credna is
  anxious and stays anonymous; Castor and Bertrand speak from their cells; Aurora from the room she can't leave).
  Fortuna's paid-recruit lines match. ScoutInfo profile cards for Credna, Smyrnos and Kalla adjusted to match.

## New item: Solel's Permission (2026-11-24)
- Item.bin: IID_FW_ソレルの許可 "Solel's Permission" / 索雷尔的许可 (cloned from the Advanced License row; key item,
  use type 25, can't be sold, quest icon IconItem_クエスト). Item.msbt USen/CNzh: name and description ("A writ bearing
  Solel's seal. It can pardon a prisoner held by the temples or grant Aurora leave from her temple.").
- SideStory.bin (new in the mod): Anna's paralogue (SSID_ソレル外伝, Solel's side story) reward is now Orichalcum + 3×
  Solel's Permission (one for each of Aurora, Bertrand and Castor), plus its usual 20,000G and 150 Renown.
- Reliance.bin スカウト: Aurora, Bertrand and Castor are now item recruits (type 1, like Lysander/Mu): they require
  1× Solel's Permission (handed over and used up on joining), Renown requirement removed (level 1), every route.
- Scout.msbt USen/CNzh: their item-request lines added the way the game does it (m05 asks for the item, m06 you hand
  it over and they join, m07 you decline, m08 you don't have it), in each character's voice.

## Gifts, bonds and dining for the new recruits (2026-11-24)
- SideStory.bin: Anna's paralogue reward back to 1× Solel's Permission (plus Orichalcum, 20,000G, 150 Renown).
- Reliance.bin 支援一覧 (bond affinity table): Fortuna, Castor and Mahna added (73 -> 76 rows; the table stays square and
  upper-triangular, every pair set). New pairs use the usual affinity 1; Eshmel's pairs 4 like all of his;
  Castor–Cai 3, Castor–Aurora 3, Castor–Centurio 2. The original 73×73 block is unchanged and the new rows sit at the
  end, so existing bond indices don't move.
  (Tooling note: p1rec/build_scout.py rebuilds from vanilla Reliance; run p1rec/build_social.py afterwards.)
- Person.bin 支援関係 (bond link): Fortuna, Castor, Mahna, and the five gods (Mars, Smyrnos, Credna, Jurah, Kalla —
  their bond rows existed in vanilla but weren't linked).
- Profile.bin (new in the mod): Fortuna gets her facility-talk code (Fot) and tastes (sweets, delicacies; likes jewels,
  luxury goods, art, flowers, drinks); Castor (meat, spicy; likes blades, drink, combat, training) and Mahna (sweet,
  bitter; likes music, art, jewels, luxury goods) get gift likes/dislikes.
- GiftReaction.msbt USen/CNzh: gift reactions (birthday / small / normal / big gift) for Fortuna, Eshmel, Castor and
  Mahna, the four new recruits that had none.
- Meal.msbt USen/CNzh: dining lines (loves it / it's fine / dislikes it, 2 lines each) for Fortuna, Mars, Smyrnos,
  Credna, Jurah, Kalla, Tahonia, Mahna, Anna and Klapka. Every other new recruit already had them; Aurora and Castor
  are left without, as asked (Bertrand keeps his vanilla lines).
- Follow-up: Meal.msbt USen/CNzh dining lines added for Aurora and Castor too, written for when they're free (Castor:
  "Beats anything they fed me in that hole"). Bertrand keeps his vanilla lines. They dine like anyone else once
  they're in your army, i.e. after Solel's Permission in Part 1 and in Part 3.

## Freed recruits roam Dagsion (2026-11-24)
- Hub_000.bin: once Aurora, Castor or Bertrand has joined (加入中), they leave their cell/room and get a free-roam spot
  in Dagsion (Part 1 hub, every day):
  - Aurora: on the shopping street between the tool shop and the weapon shop (55.7, 39, 66.7).
  - Castor: on the plaza (-21.6, 44, 27.9).  Bertrand: near the arena (24.2, 47, 30.1).
  - The cell and room rows now check "not joined yet": Castor's two cell rows (his Wed/Fri row stands instead of
    sitting, to make room for the check), Bertrand's cell row and the game's own "Bertrand in the dungeon" row, and
    Aurora's two room rows.
