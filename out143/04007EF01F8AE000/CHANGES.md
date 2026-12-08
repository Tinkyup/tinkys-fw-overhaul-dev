# Tinky's FW Overhaul: change log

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

## Gift option check for the new recruits (2026-11-24)
- Checked the game code that decides whether "Gift" (and with it "Recruit") shows when you talk to someone. It needs:
  the gift feature unlocked (tutorial), a bond link (Person.bin 支援関係), and — only for characters with Person.bin
  フラグ bit 0x10 — that the unit is already in your army pool. Maxim alone also checks a story flag.
- Every new recruit has a bond link, a Profile entry and gift reaction lines (Cai/Tialla use their vanilla
  Kai0/Kai1 and Tia0/Tia1 lines).
- Person.bin フラグ 55 -> 39 (bit 0x10 cleared) for Hong Hua, Troy, Nathan and Creek. In vanilla that bit hid Gift
  until they had joined, which would have hidden Recruit too. Nothing else in the game reads that bit.

## Part 3 Dagda battle: the flame lords make their scripted entrance even if already in your army (2026-11-24)
- New file Script/bmap/SC00_06.bin.zst (the Part 3 Dagda battle script). The battle's lord entrances (Cai, Theodora,
  Bertrand / Leda, Dietrich, Anatolia / Orchel, Talimun, after Dagda gets serious) only run for lords whose force is
  "Away" (held off-map). A lord who was already a normal army member is "Absent" instead, so the entrance was skipped.
- Startup now first moves each of the 8 lords who is in your army but not on the map from Absent to Away (one block
  per lord, copied from the script's own end-of-battle code that does the reverse; at the end of the battle any lord
  still Away goes back to Absent as before). Lords you deployed yourself at the start stay where they are.
  Everything else in the script is byte-identical.
- The entrance also requires 限定参戦_<lord> to be off (= !2部クリア_<lord>篇 AND <lord>外伝_クリア); your saves have
  2部クリア_<lord>篇 set for all 8, so it is off.
- Takes effect when the battle starts: replay it from Part_Ism_3 or the chapter save before the Dagda battle.

## Added units start with their unique weapons / Arc accessories (2026-11-24)
- Person.bin 初期アイテム (starting items) additions:
  Fortuna: Fortuna's Wand. Mars: Mars's Kneepads. Smyrnos: Shield of Zephyrus (named as his in Dietrich Ch6).
  Kalla: Kalla's Needle. Aurora: Cloth of Aurora. Esmeralda: Grasitha (her Hero's Relic; she has the Blood Seal skill
  it needs). Theodora: Mahadu's Spear. Bertrand: Bloodaxe (the Arago royal axe; Zalmoxis is its upgraded form).
- Already had theirs: Credna (mallet), Jurah (ice mirror), Dietrich (Answerer), Troy (Zerberus), Aswan (Idah's Bow),
  Anatolia / Sha Lan (Salamander), Maria (Moonstone + Hedagg's Bow), Mars / Smyrnos / Kalla / Aurora's weapons.
- Lords' personal accessories (Red Jewel, Ink-Black Wen, Mahadu's Right Arm, Obsidian, Bloodaxe Curse / Blood Pattern,
  Dhaba's Compass, Orchel's Forms, Seven-Star Engine) are not inventory items: the game shows them in their own slot
  once Overblaze is unlocked, so they were left as they are.
- Saves are not changed (starting gear is a game-data change only; your saves keep the loadouts you gave them).

## Recruits join at level 1 / 0 EXP with their latest-join weapon ranks and gear (2026-11-24)
- Person.bin, every recruit (the 75 base characters with a bond link, Eshmel excluded as the Part 3 hero):
  - Join level: 固定成長 = 1, 相対成長 / 最低成長 / 固定経験 / 相対経験 = 0 -> always level 1, 0 EXP, no auto-levelling
    (before: e.g. Nathan / Creek fixed 40, Centurio / Aswan / Klapka at least 45, Io 20, others by army level).
  - Weapon ranks: each skill flagged for auto-growth (自動成長適用技能) is raised to what auto-levelling would give at the
    latest possible join (level 1 -> 50, 21 skill EXP per level per Growth.bin = +1029 EXP), e.g. D+ -> B+, B+ -> A+,
    A+ -> S. Unflagged skills unchanged.
  - Starting items: the auto-growth tier item for that rank for each flagged weapon type (Da Mina +1 at B and up,
    Magic Staff / Healing Staff for black / white magic) added to 初期アイテム; existing items kept, no duplicates.
  - Flame lords also get their auto-growth lord items + Concoction: Cai Star Spear, Dietrich Answerer, Theodora Mahadu's
    Spear, Bertrand Zalmoxis, Talimun Long-Night Katara + Aaron's Rod, Anatolia Salamander (Leda / Orchel: Concoction).
- Not covered: the Command-rank battalion auto-growth hands out (no Person.bin field for a starting battalion).
- Game data only; saves untouched. Backup: p1rec/Person.before_latestjoin.bin.
- Leda's starting items: only Mini Bow and Lakshashi's Iron Fan (her lord weapon); everything else removed (game data only).
- Follow-up, starting items rebuilt from each recruit's vanilla growth list (Growth.bin 成長リスト = what auto-levelling
  hands out by level; each row is one slot where a later entry replaces the earlier one): every recruit gets the final
  entry of each slot (latest join), e.g. Noctula: Da Mina Gauntlets, Counter Gauntlets, Ursa's Right Claw, Elixir.
  Generic weapons (Wooden / Bronze / Iron / Da Mina / Silver, any +N): one per weapon type, the highest tier only,
  and at least the tier the unit's current rank earns. Healing items: only the best (Vulnerary < Concoction < Elixir).
  Unique / lord weapons and special weapons are always kept. Recruits without growth-list gear get the rank tier
  weapon per flagged weapon type. Leda unchanged (Mini Bow + Lakshashi's Iron Fan).

## Late-recruit level-up penalty removed; gods keep only their god gear (2026-11-24)
- Found in the level-up code (0x6d6be0): after rolling growths, if fewer stats rose than the person's Person.bin 3部前
  value, the game raises extra stats (highest growths first) until that many rose. Regular recruits have 2 (every
  level-up gives at least 2 stats); the vanilla late recruits had 0, so their level-ups could be empty for the whole game.
  Person.bin 3部前 0 -> 2 for Hong Hua, Troy, Cleobulus, Myson, Nathan and Creek (the others were already 2 from earlier
  changes). Eshmel (the Part 3 hero) unchanged. 3部後 (used instead in Part 3) is 0 for everyone in vanilla, unchanged.
- The other known late-recruit handicap (off-screen auto-levelling at join gives weaker stats) no longer applies:
  every recruit joins at level 1, so nothing is auto-levelled.
- Gods' starting items back to their god weapons / accessories only (tier weapons, staffs and Elixir removed):
  Fortuna Levin Sword + Fortuna's Wand; Mars Smoldering Sword + Mars's Kneepads; Smyrnos Smyrnos's Channels + Shield of
  Zephyrus; Credna Credna's Mallet; Jurah Jurah's Ice Mirror + Healing Staff; Kalla Kalla's Bow + Kalla's Needle;
  Aurora Star Spear + Cloth of Aurora.
- Follow-up: the auto-levelling growth-rate multiplier (level-up code: growth x variable x 0.01) set to 100% in
  Variable.bin (初期値): 自成_スカウト_成長率倍率 80 -> 100 (scout join), 自成_3部加入_成長率倍率 80 -> 100 (Part 3 join),
  自成_3部合流_主人公_成長率倍率 70 -> 100 (Flame Lords at the Part 3 merge), 自成_3部合流後加入_成長率倍率 80 -> 100
  (joins after the merge). Not stored in saves, so it applies to existing saves too.
- Follow-up: units whose starting items include a unique weapon (Item.bin flags it unique: Arcs, hero relics, dark
  weapons, personal weapons) or a lord weapon no longer get generic weapons (Wooden / Bronze / Iron / Da Mina / Silver):
  Cai, Bertrand, Dietrich, Esmeralda, Seteth, Theodora, Talimun, Anatolia, Nezha, Troy, Maria, Noctula, Aswan, Gladius.
  Other items (staves, Short Spear, Counter Gauntlets, healing items) kept.
- Follow-up: the same for units whose starting items include any other non-generic weapon (growth-list specials such
  as Levin Sword, Flyssa, Ridersbane, Short Spear / Short Axe, Bardiche, Tempest Bow, Longbow, Killing Edge, Counter
  Gauntlets, and forged starters Halberd, Ji +2, Bardiche +2, Whirlwind Blade +2): generic weapons removed for 32 units.

## Centurio recruitable wherever he stands (2026-11-24)
- Hub_000.bin: his recruit spot in Dagsion (セントリオン_FW, his Cai Ch3 position 77.2, 44, 29.6) now shows on every
  free-time day (the Mondays-only check is removed) whenever the game hasn't placed him somewhere else.
- Cai's route, his vanilla free-time spots (Ch3 / Ch4 in Dagsion, Ch5 in the temple area, Ch6-12 as the guide to
  Aurora's chambers): the first talk still plays that chapter's line; after it has been read, the same spot gives the
  normal talk menu (Talk / Gift / Recruit), and the Aurora's-chambers warp option stays on the guide rows. Done by
  adding "!read" to each story row and a copy with "read" + talk menu. His vanilla rows otherwise unchanged; his
  restricted-scene rows (Ch2, Ch6, Ch9, Ch11 events) and Part 3 rows untouched.
- Follow-up: off Cai's route Centurio's recruit spot is in Aurora's temple area (A102, his vanilla "guide to Aurora's
  chambers" position 56.3, 2.6, 14.7), every free-time day (new row in キャラ_A102_1部, !主人公 KAI). The Dagsion
  recruit spot (77.2, 44, 29.6) now only applies on Cai's route, when the game hasn't placed him elsewhere.

## Recruit permissions (timelines) and Seteth on Dietrich's route (2026-11-24)
- Timeline_Com.bin (new in the mod): the "main recruiting allowed" block (メインスカウト許可, called by every Part 1
  route) now also allows the 27 added recruits (Fortuna, the five gods, Aurora, Eshmel, Dietrich, Creek, Talimun,
  Nathan, Tahonia, Troy, Castor, Anatolia, Centurio, Bertrand, Theodora, Hong Hua, Cai, Maria, Anna, Leda, Klapka, Orchel,
  Aswan), the same command the vanilla recruits get. Seteth removed from Dietrich's route ban list.
- Timeline_Part3_Ism.bin (new in the mod): the Part 3 call that turned off sub recruiting (Io, Pepe, Noctula, Guzran ...)
  removed, so they stay recruitable in Part 3.
- Variable.bin: ローカル_第一部_スカウト可能_セテス no longer excludes Dietrich's route.
- Hub_000.bin: Seteth's Dietrich-route Dagsion spots (Ch6-12): first talk plays his chapter line, then the same spot
  gives the talk menu (Talk / Gift / Recruit), like Centurio on Cai's route.
- Timeline rows are only added / removed in their own sections; every other section is byte-for-byte unchanged.

## Supports restored; flame lords no longer limited in Part 3 (2026-11-24)
- Cause of the lost supports: the save stores support points as a list in bond-table order (row by row, one entry per
  pair, key = FNV-1 32 of "RID_<A>_RID_<B>"). Adding Fortuna, Castor and Maria to the bond table (73 -> 76) earlier today
  inserted new pairs into every row, so old saves no longer lined up and the game dropped their supports.
- Saves (all 28; backup p1rec/savebak_supports): support list rebuilt for 76 characters in the new order, 2628 -> 2850
  entries. Every existing pair keeps its points by key; the 222 new pairs start at 0.
- Cause of "limited participation" in Part 3: the saves store 限定参戦_<lord> = 1 (set in Part 1/2: side story cleared,
  Part 2 route not cleared) and the game doesn't recalculate it on load, so the Part 2 clear flags added earlier didn't
  take effect. Saves: 限定参戦_<lord> -> 0 wherever it was 1 (all lords except Theodora / Anatolia, which were already 0).
- Variable.bin: 限定参戦_<lord> condition -> [3部 AND !3部] (always false) for all 8 lords, so no lord is ever limited.

## Maria's 105 look in the hub, more Part 3 Dagsion spots, timeline rows kept in place (2026-11-24)
- AssetTable.bin (both copies): dining and the hub don't check Maria's look marker skill, so they used her underworld
  104 rows. Her "Martira" 105 row (body CD_105, hair HR_105, face 105) now also applies in the hub (拠点) and scenes (デモ);
  the underworld row (104b) no longer applies there. Battle unchanged (marker rule: playable Maria 105, enemy Maria 104).
- Hub_000.bin: Part 3 Dagsion free-roam spots ロケータ_A1_V自由行動_3部 73 -> 93. Your roster now fills every spot, so the
  last units placed (Theodora, Maria) were left out. The 20 new spots are Part 1 Dagsion free-roam spots at least 4
  from every existing Part 3 spot and from each other. Rest of the file unchanged.
- Timeline_Part3_Ism.bin: instead of deleting the Part 3 "sub recruiting off" call (which shifted the positions of every
  later row), the row stays and now calls an empty block, so the timeline keeps its row count.
- Timeline_Com.bin: Seteth's Dietrich-route ban row is kept and turned into an "allow" row (type 25 -> 24) instead of
  being deleted. The 27 added recruits stay in the main recruiting block.

## Supports: every copy in the saves converted (2026-11-24, second fix)
- The first support fix only rebuilt the first support list in each save. Saves with snapshots (Auto, Auto - Copy,
  Part_Ism_3, Part_Seo_2, Route_Ism) hold 2-5 copies, and the game was still reading an old-layout copy.
- Redone for all 28 saves from the pre-fix backup (p1rec/savebak_supports): every copy rebuilt for 76 characters (2850
  entries, new order), each pair keeping its points; every entry then rewritten in place, because the save library had
  shifted one pair key it mistook for a pointer. Verified: no old-layout list left; every copy matches the expected keys.
  Limited-participation flags cleared again. The bond table (Reliance.bin) is unchanged from vanilla layout + 3 rows.
- Follow-up: cutscenes left as vanilla. Maria's 105 row applies in the hub (拠点) only, not in scenes (デモ); the underworld row is only kept out of the hub.

## Supports: real cause found and fixed; Maria option 2 (2026-11-24)
- Root cause: Reliance.bin's data section ended 4 bytes short of an 8-byte boundary (the last added bond row, Maria's,
  is 76 bytes and was not padded). Every other table, and vanilla, is 8-byte aligned. The game rejected the whole
  file, so the bond table loaded empty: no support pairs existed at all, and your game wrote a save with an empty
  support list. No code patch needed. Reliance.bin padded to alignment; contents unchanged (still 76 rows).
  The table tool now pads every table on save so this can't recur.
- Your uploaded Auto: all 3 support lists (live + 2 snapshots) were empty; restored from the last converted Auto
  (2850 entries, same points). It replaces Auto in the save package; the previous Auto is kept in p1rec/savebak_align.
- AssetTable.bin (both copies), option 2: Maria uses the 105 look in the hub and in scenes (dining included), except
  scenes where she appears as the underworld general (PID_冥将_マリア), which keep the 104 look. Battle unchanged.
- Follow-up (Maria): her 105 row no longer sets a body model. She keeps the 105 head look (face animation AF_105,
  hair HR_105, accessory AC_105; vanilla 105 already uses head model HD_104) with her normal 104 body: the 104 outfit
  in the hub, scenes and default outfit, and her class outfit in battle. Both AssetTable copies.
- Fix (Maria): leaving the body empty made the game ignore her 105 row (it builds the look from the last matching row
  that sets a body), so she showed the full 104 look. Her 105 row now sets body CD_104 explicitly: 105 face, hair and
  accessory on the 104 body, everywhere her 105 row applies (battle included, regardless of class).
- Fix (Dagsion, Part 3): the 29 extra free-roam spots (20 from today plus 9 from an earlier edit) had a blank spot tag.
  The game only uses spots tagged キャラ, so just the vanilla 64 were in use and Theodora and Maria didn't fit. All 93
  spots now tagged キャラ.

## Maria's look (third try), Dagsion, meal lines (2026-11-24)
- AssetTable.bin (both copies): conditional rows (skill marker, hub, scenes) didn't take effect for Maria, so the 105
  head pieces now sit in her base row (AID_マーナ, always applies): hair HR_105, face AF_105, accessory AC_105, face
  set AE_105F, appearance マルティラ, with head model HD_104 (vanilla 105 uses it too). The underworld row now applies
  only to the enemy underworld general (PID_冥将_マリア) and carries the full 104 head/hair/face/accessory itself.
  Body unchanged: 104 outfit in hub/scenes/default outfit, CD_104 from her 105 row.
- LikesDislikes.msbt (USen, CNzh): added MID_Likes_<unit>_m01-m04 for the 12 new meal units (Fortuna, Mars, Smirnos,
  Claire, Jura, Kara, Tahounia, Maria, Anna, Krapka, Aurora, Castor). These are the short lines said when the food
  arrives, from "hate it" (m01) to "love it" (m04); the new units had none.
- Meal.msbt (USen, CNzh): 48 meal lines now reuse a short voiced clip from the same character's own dialogue (the
  voice-reuse attribute vanilla uses for shared lines): a cheerful clip for liked food, a "hmm" for so-so, a sigh or
  grumble for disliked. Smirnos and Jura have no short voiced lines in the game, so their meal lines stay silent;
  Mars, Kara, Anna and Krapka only have clips for some reactions.
- Hub_000.bin: the random free-roam placement skips units with roster number (通し番号) 0. Maria, Castor and Fortuna
  have 0, which is why the mod gives them their own free-roam rows in Part 1; Part 3 had none for Maria or Castor,
  so they never appeared. Added Part 3 Dagsion rows (キャラ_A1_3部, any route) for both, while they're in the army,
  at their Part 1 spots: Maria by the upper-town market, Castor in the alley behind the fountain near the arena.
  Fortuna was left alone because she already has Part 3 story rows.
- Maria: back to the full 105 look, outfit included. Her own-outfit row (no class / default outfit / hub / scenes)
  and her 105 row now use body CD_105; the 105 head pieces stay in her base row. In a class outfit she wears that
  class's outfit, as vanilla. The enemy underworld general keeps the full 104 underworld look (her row now sets body CD_104 too).
- Meal voices: Smirnos and Jura now reuse short clips from their audience dialogue, and Mars and Kara got audience
  clips for the reactions they were missing. 66 of the 72 new meal lines are voiced; Anna (so-so food) and Krapka
  (so-so and disliked food) have no suitable clips, so those lines stay silent.
- Meal voices, last gaps filled: Anna so-so food -> "Understood." / "Tough crowd... Ahem."; Krapka so-so -> "Not as
  bad as I feared." (class change line); Krapka disliked -> "I'm supposed to be better." / "What did you say?".
  All 72 new meal lines are now voiced.
- Monthly quotes (LG_3_M02-M06.msbt, USen + CNzh): Maria and Castor had no Part 3 monthly lines, so they showed no
  speech bubble and had no talk. Added a bubble line and a two-line talk for each month, in each character's voice
  (the first talk line reuses a short voiced clip of theirs). Builder: p1rec/build_month_quotes.py.
- System_Facility.msbt (USen + CNzh): added Maria's people-tab blurb MID_FT_CharacterHelp_Mna ("A former general of
  the underworld."), which her profile points to but didn't exist. Castor already had one.
- Monthly quotes, Parts 1 and 2 (LG_1_M02-M12, LG_2_M01-M04; USen + CNzh): Maria and Castor now have a bubble line
  and a two-line talk for every month of the game, Part 3 included. Builder: p1rec/build_month_quotes12.py.
- Teleport fix attempt: units placed by hand-written hub rows don't get the link the people tab needs; only the
  game's random free-roam placement provides it. Maria, Castor and Fortuna are the only units with roster number
  (Person 通し番号) 0, and the only ones the random placement never picks, so Maria -> 76 and Castor -> 77 (unused
  numbers inside vanilla's range, below the maximum of 105). Their hand-written Part 3 rows were removed so the
  random placement handles them. Part 1 recruit/free-roam rows are unchanged. Fortuna unchanged.
- Character info profiles (Profile.bin; Roster/ScoutInfo/System_Facility.msbt, USen + CNzh; builder p1rec/build_profiles.py):
  - The description paragraph comes from the scout intro text (スカウト紹介文); Maria and Castor had none. Added
    MID_ScoutInfo_Characteristic_Mna / _Cas and linked them in their profiles.
  - Jurah, Smyrnos, Credna and Kara had blank title, hobby, likes and dislikes texts (blank in vanilla too). Written.
  - Fortuna had an empty profile. Added title, description, career line, hobby, likes, dislikes and people-tab
    blurb, and linked them.
- People-tab teleport (Variable.bin): the tab only lists units whose ファストトラベル_<name> flag is on, and for
  everyone else that flag switches on once they've been met (面識_<name>). Castor's flag had no such rule, so it
  never switched on, and Maria had no flag at all. Castor now uses the same rule; added ファストトラベル_マーナ.
- Hub_000.bin: Maria's fixed Part 3 Dagsion spot is back (by the upper-town market; guarded so she can't appear twice).
- Hub_000.bin: removed 7 of the 29 extra Part 3 free-roam spots: one inside the three war elephants of the "Hungry
  War Elephant" side quest on the upper temple road (outside Mars's temple), six within 2 m of fixed townsfolk.
  86 spots remain.

## 9 squads in Part 3 (2026-11-24)
- Squad 10 couldn't move after forming, so the game evidently only handles 9 squads. Code patch folder renamed
  "10 Squads Part 3" -> "9 Squads Part 3" (delete the old folder in Eden): hook at 0x0089AE6C now cmp w0,#9 /
  mov w0,#9, so Part 3's squad count becomes 9. Squad icons 9-10 stay in Icon_System.arc (10 is unused).
- Saves: Auto's 部隊編成_部隊数 10 -> 9. Chapter_Ism_3_3 stays at 8 (it becomes 9 the next time the story sets it).
- Saves, clear data (Theodora's Part 2 roster) rebuilt earlier today: unit numbers are 0 in every record, so the
  clear-data screen shows no squad icons.
- Saves, battalions (2026-11-24, late): the 11 planned battalions for Mars, Tahonia, Castor, Eshmel, Tialla, Dietrich,
  Noctula, Diego, Majide, Guzran and Dante were all generic Legion.bin rows 1-30 (Warden Troop, Torrent Troop, ...).
  Part 3 has no battalions from those rows at all (your own game save holds only rows 31+), and the game dropped
  them. Replaced with owned battalions of the same troop type (rows 31+), taking an unassigned copy from the
  convoy where there was one and adding a copy to the battalion list otherwise (in Part 3 using the battalion's
  existing ID from the in-save store, as the game does): Mars/Guzran/Dietrich Twin Jewel Fans, Tahonia Fists of
  Black Smoke, Castor Elite Hunters, Eshmel Aegina Monks, Tialla Uplifted Hexers, Noctula Lyoshan Bandits, Diego
  Yaaman Alliance, Majide Alecto Morningstars, Dante Hundun Squad. Every save; Theodora's clear roster too.
  Part 3 saves: every rows-1-30 entry my scripts had added is removed from both battalion lists.

## Route2_Seo save added
- This save wasn't in any of the uploaded save zips. It's now patched like the others: supports converted, limited-participation flags cleared, Nuzzuo has Fragarach (no Dark Angela), and the planned battalions are assigned to every unit (including Credna) and registered in inventory.


## Part 3 skirmish levels follow your army (2026-11-25, untested)
- Why skirmishes showed Lv 43: skirmish enemies, the region level on the world map in Part 3, and story enemies all use one
  stored base level (game state +0x44) plus their offset. The game only recomputes it at certain story points, and the
  value is kept in the save. Your saves still had 42 (vanilla Part 3 Chapter 2's cap), so skirmishes came out 42 + 1.
- Fix, in the "Enemy Levels Whole Army" folder (now 58 records, no overlap with any other folder): the game's own
  "recompute enemy level" routine (main 0x71ACE0, which a story script command also calls) now runs first thing in
  - the skirmish enemy level setup (0x1364AA0),
  - the world-map region level display (0x16AF5E0),
  - the four story/reinforcement enemy creation functions (0x6D2FF0, 0x6D8AD0, 0x6D8D30, 0x6D9C40) and 0x13658A0.
  Each hook is a 5-instruction stub (saves the return address, calls a shared routine that saves x0-x8, runs the
  recompute, restores) placed in unused padding. So the base is always your current top-10 average (Lv 50 army -> 50),
  and Part 3 skirmishes come out at about Lv 51.
- Part 1 skirmishes keep the base game's per-region level range. Only Part 3 was asked for.

## Starting classes match your army (Person.bin, 2026-11-25)
- Person.bin `兵種` (the class a unit has when it joins) set to the class that unit has in your army (Auto save), for all
  73 units. 64 changed; the others already matched. Game-side only: no save was touched.
  - Eshmel: JID_ガーディアン -> JID_ザ・トライデント (The Trident)
  - Cai: JID_ザ・キャバリアー下馬 -> JID_カラドリオス (Caladrius)
  - Sofia: JID_呪い師 -> JID_ワイズマン (Wiseman)
  - Lilian: JID_猟兵 -> JID_ボウナイト (Bow Knight)
  - Theodora: JID_無職 -> JID_戦象兵 (Elephant Rider)
  - Alexandra: JID_天翼兵 -> JID_聖天翼兵 (Celestial Trooper)
  - Tobias: JID_無職 -> JID_グレートナイト (Great Knight)
  - Lysander: JID_飛駝兵 -> JID_グレートナイト (Great Knight)
  - Bonaventure: JID_無職 -> JID_ヴァルキュリウム (Valkyrium)
  - Kiroc: JID_猟兵 -> JID_ボウナイト (Bow Knight)
  - Anna: JID_戦象兵 -> JID_トリックスター (Trickster)
  - Tialla: JID_無職 -> JID_ドルイド (Druid)
  - Castor: JID_ガーディアン -> JID_バトルマスター (Battlemaster)
  - Nathan: JID_バーディンガー -> JID_ドラゴンマスター (Bau Lord)
  - Peter: JID_無職 -> JID_ボウナイト (Bow Knight)
  - Creek: JID_バーディンガー -> JID_オリハルディア (Orichaldia)
  - Bertrand: JID_無職 -> JID_バトルマスター (Battlemaster)
  - Anatolia: JID_無職 -> JID_覚者 (Awakened)
  - Leda: JID_無職 -> JID_踊り子 (Dancer)
  - Dietrich: JID_無職 -> JID_ソードマスター (Swordmaster)
  - Hong Hua: JID_ウァテス -> JID_ドルイド (Druid)
  - Talimun: JID_無職 -> JID_トリックスター (Trickster)
  - Orchel: JID_無職 -> JID_鍛冶師 (Blacksmith)
  - Ursula: JID_無職 -> JID_踊り子 (Dancer)
  - Yang Jie: JID_呪い師 -> JID_バトルモンク (War Monk)
  - Halvin: JID_無職 -> JID_バトルマスター (Battlemaster)
  - Mu: JID_無職 -> JID_バトルマスター (Battlemaster)
  - Mikaela: JID_闘士 -> JID_バトルマスター (Battlemaster)
  - Jasmine: JID_重装歩兵 -> JID_フォートレス (Castle Knight)
  - Noctula: JID_闘士 -> JID_バトルマスター (Battlemaster)
  - Diego: JID_無職 -> JID_シャドーシーカー (Shadow Seeker)
  - Majide: JID_闘士 -> JID_バトルマスター (Battlemaster)
  - Fianna: JID_無職 -> JID_バイヴ・カハ (Badhbh Cath)
  - Loretta: JID_無職 -> JID_聖天翼兵 (Celestial Trooper)
  - Peppe: JID_猟兵 -> JID_シャドーシーカー (Shadow Seeker)
  - Ludia: JID_無職 -> JID_オリハルディア (Orichaldia)
  - Gaitz: JID_兵士 -> JID_ドラゴンマスター (Bau Lord)
  - Sirocco: JID_無職 -> JID_ハイエピタフ (High Savant)
  - Io: JID_兵士 -> JID_オリハルディア (Orichaldia)
  - Inyoni: JID_アーチャー -> JID_マスターアーチ (Bow Adept)
  - Olympia: JID_呪い師 -> JID_ワイズマン (Wiseman)
  - Buccar: JID_無職 -> JID_フォートレス (Castle Knight)
  - Guzran: JID_闘士 -> JID_ソードマスター (Swordmaster)
  - Maxim: JID_闘士 -> JID_バトルマスター (Battlemaster)
  - Zarcone: JID_闘士 -> JID_ドラゴンマスター (Bau Lord)
  - Nezha: JID_無職 -> JID_バトルマスター (Battlemaster)
  - Goliath: JID_兵士 -> JID_フォートレス (Castle Knight)
  - Nydine: JID_飛駝兵 -> JID_カラドリオス (Caladrius)
  - Sha Lan: JID_無職 -> JID_ホーリーランサー (Sentinel)
  - Catania: JID_兵士 -> JID_聖天翼兵 (Celestial Trooper)
  - Dadao: JID_無職 -> JID_フォートレス (Castle Knight)
  - Ultand: JID_呪い師 -> JID_ホーリーランサー (Sentinel)
  - Ninae: JID_兵士 -> JID_ホーリーランサー (Sentinel)
  - Dante: JID_呪い師 -> JID_ドルイド (Druid)
  - Fabio: JID_無職 -> JID_ドルイド (Druid)
  - Esmeralda: JID_無職 -> JID_ホーリーランサー (Sentinel)
  - Seteth: JID_無職 -> JID_セーレ (Seere)
  - Nuzzuo: JID_ローグ -> JID_シャドーシーカー (Shadow Seeker)
  - Simon: JID_無職 -> JID_バトルマスター (Battlemaster)
  - Fortuna: JID_無職 -> JID_ジ・アプサラス (The Apsara)
  - Tahonia: JID_バトルマスター -> JID_ジ・エターナル (The Eternal)
  - Aswan: JID_スナイパー -> JID_マスターアーチ (Bow Adept)
  - Klapka: JID_ガーディアン -> JID_グレートナイト (Great Knight)
  - Centurio: JID_ヘヴィアーマー -> JID_フォートレス (Castle Knight)


## Part 1 skirmishes follow your army too (2026-11-25, untested)
- Skirmish enemies: the per-region level range (GmapEvent 敵レベル_最低/最高) is no longer applied in Part 1
  (0x01364B40 `ldrb w9,[x8,#0xA3]` -> `mov w9,#0`, so the "max is 0 = no clamp" path is taken). Enemies are now your
  current top-10 average + 1 in every part, like Part 3.
- World-map region level display: always shows that same live level (0x016AF7C4 `b.ne` -> `nop`; before, only Part 3
  did). The region table values are now unused.
- Both records in the "Enemy Levels Whole Army" folder (now 63 records, no overlap with other folders).

## Starting mounts match your army (Person.bin, 2026-11-25)
- Person.bin `自動騎乗` (the mount a unit brings when it joins; the base game only uses it for Io's Rocinante and
  Alexandra's Bucephalus) set for every unit whose army class is mounted, to the mount it has in your Auto save.
  20 changed; Io and Alexandra already had theirs. Theodora (Elephant Rider) has no mount in your army, so none was set.
  Game-side only: no save was touched.
  - Cai: RID_赤羽のメガニウス
  - Lilian: RID_馬
  - Tobias: RID_黒馬
  - Lysander: RID_ユニコーン
  - Bonaventure: RID_黒馬
  - Kiroc: RID_黒馬
  - Nathan: RID_レッドバウ
  - Peter: RID_馬
  - Creek: RID_汗血馬
  - Fianna: RID_ダークペガサス
  - Benditz: RID_汗血馬
  - Loretta: RID_レッドファルコン
  - Ludia: RID_汗血馬
  - Gaitz: RID_バウ
  - Sirocco: RID_ユニコーン
  - Zarcone: RID_ブラックバウ
  - Nydine: RID_黒羽のマジニウス
  - Catania: RID_ペガサス
  - Seteth: RID_ユニコーン
  - Klapka: RID_汗血馬

## Hard enemy buff raised, hidden Hit +30 removed (Skill.bin, 2026-11-25)
- `SID_難易度_強化` (Hard enemy buff, also in every class's enemy skill list): HP ×1.3 -> ×1.5; Str/Mag/Def/Res
  ×1.15 -> ×1.25; Dex/Spd ×1.1 -> ×1.2. Lck/Cha/Mov stay ×1. Enemy level bonus still +10.
- Its learn-with skill `SID_内部命中＋３０` (hidden Hit +30, from the base game) removed, so enemies no longer get it.
- Nothing else in Skill.bin changed.

## Theodora's starting mount (Person.bin, 2026-11-25)
- Theodora `自動騎乗` -> `RID_ダグザンゾウ` (Dagda's war elephant, the one she has in your Auto save). The first pass
  missed her because her save record has a non-standard tail. A full scan of all 73 records found no other misses.

## Standalone pack: Playable Maria (2026-11-25, Playable_Maria.zip)
- Separate folder "Playable Maria" built from the base-game files plus only Maria's changes (builders:
  p1rec/build_maria_pack.py, p1rec/build_maria_msgs.py). For players without the full mod; don't use it with the full mod.
- GameData: Person PID_マーナ (class, items, lists, forced skills, bases/growths, flags 39, 3部前 2, roster no. 76; base-game
  default-class lists, stat caps and no bond link), Profile PRF_マーナ, Item (both Moonstones), Skill (18 rows), Growth
  LID_マーナ (49 rows), AssetTable rows 2223-2226 and 2595, Reliance 1 scout row, Variable ファストトラベル_マーナ, Hub_000
  (Part 1 Thursday spot, Part 3 Dagsion spot).
- Msg USen/CNzh: 28 files, only her entries added (skill names/descriptions, level-up, meals, scout talk, profile,
  People tab, gifts, monthly quotes). Every other entry and table row checked equal to the base game.
- Not included: bond-table row (would shift existing saves' support lists), save edits.

## Army units that appear as enemies can't be deployed (2026-11-25, code patch, untested; revised)
- Patch folder "Enemy Copies Not Deployable" (208 IPS32 records, no overlap with other folders).
- Uses the game's own unused unit status NeverSortie (unit+0x1A0 bit 0x100; script constant unit::status::NeverSortie).
  The deploy menu greys a unit with it out and won't add it (main 0x15EAC80 / 0x15EA9C0); vanilla scripts never set it.
- When it runs: at the start of the deploy/prep sequence (hook on ProcMapSeqSortie start, main 0x876070), i.e. after
  the map's opening script has decided which enemy groups spawn. The battle scripts make those choices themselves:
  e.g. "if Mu has joined, spawn Enemy_Reservoir_Of_Moo instead of Enemy_Moo", and Part 3's possessed lords only spawn
  when 敵対_<lord> is on (this mod keeps those flags off, so Leda etc. never appear as enemies in Part 3).
- What counts as "shows up as an enemy" for an army unit (force Player 0 / Absent 4), compared by person name (MPID),
  so scene copies like PID_SC14_09_マリア count as Maria:
  1. a unit on the map in force Enemy 1 or Third 2 when prep starts, or
  2. a row in one of the groups a script always spawns later in the battle, whatever your army looks like (found by
     reading the battle scripts): Reinforcement_Gate7_マリア (Part 3 gate battle SC00_15, Maria), 増援1 (SC12_03 turn 2,
     Anatolia's clan), Enemy_Boss (SC13_00, Diego), Enemy_Buccaneer (SC14_12 betrayal, Buccar), Enemy_ReinforcementN
     (SC30_03, Nathan). Groups are identified by the FNV-1 64 hash of their name (the key of the game's group table).
- Matching units get NeverSortie; everyone else in the army has it cleared. A matching unit the game had already
  pre-deployed is sent back to the bench like removing it in the deploy menu (0x6C6290 to Absent + 0x73FC60), unless
  the map requires it (MustSortie).
- Examples with your army: Castor in Cai's route Ch14 (SC11_14, in the map's main enemy group); Maria in Theodora's
  route (SC14_09, SC14_14) and at gate 7 in Part 3; Cai/Dietrich/Leda/Theodora in SC00_05 (Eshmel summons them in the
  opening no matter what). Not blocked: Part 3 lords in their possessed chapters / at the gates (flags off), and clan
  members the scripts replace once they've joined (Mu, Olympia, Lilian, Lysander, Dante, Goliath, Maxim, Peter...).
- Switched off after the battle: a second hook at the start of the battle-result sequence (ProcMapSeqResult, main
  0x8CC420, the victory/EXP/bond screen) clears NeverSortie on every unit, so nothing stays greyed out in the hub or
  the next map. Battles without a prep phase and resumed suspends aren't rechecked.

## Overblaze low-HP boosts for each Flame Lord (Skill.bin + Person.bin, 2026-11-25, untested)
- On top of the shared Overblaze +3 to all stats (SID_ブレイズ強化), each lord now has a hidden personal skill that is
  active only while Overblazed (needs SID_ブレイズ中, like Orchel's Maiden of Divinium) AND their HP < 50% of max
  (condition self, 1012 HP, compare 5 "<", 1014 half of max HP; the game's own Predicament Avoid uses ≤ with code 3).
  | Lord | Skill | Effect |
  |---|---|---|
  | Cai | SID_[e]FW_OB_Cai | Mag ×1.5, Spd ×1.5 |
  | Theodora | SID_[e]FW_OB_Theodora | Str ×1.5, Def ×1.5 |
  | Bertrand | SID_[e]FW_OB_Bertrand + _combat | Str ×1.5; Hit +50 in combat |
  | Orchel | SID_[e]FW_OB_Orchel + _combat | Mag ×1.5; Hit +50 in combat |
  | Leda | SID_[e]FW_OB_Leda + _combat | Cha ×1.5; Avo +50 in combat |
  | Talimun | SID_[e]FW_OB_Talimun | Mag ×1.5, Lck ×1.5 |
  | Anatolia | SID_[e]FW_OB_Anatolia | Mag ×1.5, Res ×1.5 |
  | Dietrich | SID_[e]FW_OB_Dietrich | Dex ×1.5, Spd ×1.5 |
- Stat skills are copies of SID_[e]FW_Orchel (always-on stat timing, multipliers in the ×stat fields); the Hit/Avo
  ones are copies of SID_[e]FW_Anatolia (in-combat timing). All hidden. Added to each lord's forced skills
  (Person.bin 強制スキル), so every save picks them up from game data; no save edits.
- Whether the game applies the ×1.5 before or after the flat +3 hasn't been checked in game.

## Flame Lords ignore Underworld Boon in Overblaze (Skill.bin, 2026-11-25, untested)
- SID_冥府の加護 and SID_冥府の加護＋ (Underworld Boon, damage cut on underworld foes) already switch off when the
  opponent has one of the skills in their opponent-side "invalid if" list (field 34: effective-damage markers). Added
  8 entries, each "SID_ブレイズ中 AND SID_ブレイズ可能_<lord>" (inner list = all of, outer = any of, same format as
  e.g. SID_共なる浄化's "mounted AND poisoned"), so the boon doesn't apply in a fight against Cai, Theodora, Bertrand,
  Orchel, Leda, Talimun, Anatolia or Dietrich while that lord is in Overblaze. Eshmel isn't included.

## Leda's summoned beast much stronger (2026-11-25, untested)
- Only the pieces her Blaze Art Song of Resentment (SID_怨嗟の歌) summons are changed: PID_レダ召喚_魔獣, its claw and
  the ally version of its gambit. The class (shared with enemy beasts) is untouched.
- Person PID_レダ召喚_魔獣: personal bases HP+30 Str+15 Dex+12 Spd+10 Lck+8 Def+15 Res+12 Cha+6 (were 0); personal
  growths HP 60 Str 50 Mag 20 Dex 40 Spd 30 Lck 30 Def 45 Res 40 Cha 20 (were 0, on top of the class growths);
  forced skill SID_[e]FW_LedaBeast (new, hidden, always on): HP/Str/Def/Res ×1.5, Dex/Spd ×1.3.
- Item IID_レダ召喚魔獣_物攻 (Dark Sharp Claw): Mt 12 -> 24, Hit 85 -> 100, Crit 10 -> 25.
- Skill SID_大回転_レダ魔獣 (its ally Giant Slalom gambit): Mt 14 -> 24.
- Still lasts 3 turns.
- Offset Curse (冥咒相杀, SID_[e]冥府の加護[効果]: 20% chance the boon holder takes 0 damage) got the same 8
  "SID_ブレイズ中 AND SID_ブレイズ可能_<lord>" entries in its opponent-side "invalid if" list (field 34, was empty).
  Its other conditions are unchanged. So a Flame Lord in Overblaze bypasses the whole Underworld Boon.

## Mounted gauntlets: ranged ones only, always the ranged throw (Item.bin + AnimSet.bin, 2026-11-25, untested)
- Only mounted class that can use gauntlets: Badhbh Cath (`JID_バイヴ・カハ`). Its dismounted version can't use them.
- Item.bin: the 64 melee gauntlets (種類 4, 外射程 1) got 禁止スキル = `SID_乗り降り` (the mount/dismount command, held only
  by mounted classes and their dismounted versions, none of which can use gauntlets except Badhbh Cath). The equip check
  (main 0x6EEEC0, shared by weapons and items) refuses an item when the unit has any of its forbidden skills.
  Still usable when mounted (range 1–2): Qiankun Circle, Windfire Rings, Salamander, Cerberus and their + versions (19 items).
- AnimSet.bin (battle): new row `AB_999FE_W5` 汎用女天馬格闘. Badhbh Cath picks `AB_999FE_W#`, and the game had no pegasus
  gauntlet row (W5), which is why flying with gauntlets broke the animation. Every attack, critical, art and magic slot
  = `AB_999FE_W2_AttackR` (the pegasus lance throw, its ranged attack), at any range. Idle/guard/damage/run/win clips come
  from the pegasus black-magic set (empty hands). Map-mode attack slots left empty like the other pegasus rows.
- Saves: Fianna (the only Badhbh Cath) carries no gauntlets, so nothing changed.
- AssetTable.bin follow-up: rows 853 (`AID_サラマンダー` + 女) and 858 (`AID_ツェルベロス` + 女) swap in the infantry gun clips
  (AB_995FA_W5 / AB_994FA_W5 / AB_W16FA_W5) for any woman holding them, with no infantry check, so on a pegasus they
  would override the new row. Both got `!飛行移動` (not flying), the same token the pegasus rows use. Infantry users
  (Anatolia etc.) unchanged. There are no gun-firing or ring-throwing clips for a mounted rider in the game files, so the
  mounted version plays the pegasus lance throw; whether the gun's shot effect or the ring's flight shows is unknown.

## Maria in Dagsion, Fortuna's monthly lines, class-change lines (2026-11-25, untested)
- Maria, Part 1 Dagsion: her roster number (Person 通し番号) had been set to 76 for the people-tab fix, which let the game's
  random free-roam placement pick her: it could put her anywhere in the city, and that also blocked her own row
  ("already placed"). Roster number back to 0 (random placement skips her again, like Fortuna). Hub_000.bin
  キャラ_A1_1部: her Thursday row now only applies while she hasn't joined (!加入中 マーナ, still the recruit spot);
  new row マーナ_FW自由 at the same spot (upper-town market) every day once she has joined.
- Maria, Part 3: her street row in キャラ_A1_3部 removed; new row in the tavern (キャラ_A70_3部, label マーナ_FW3部酒場)
  on the stage at (0, 1.0, -12.0) facing the room, the spot Part 1's tavern performers use, every day while she's in
  your army. Skipped in Part 3 chapter 4, when the stage is crowded with workers (vanilla rows there).
  Possible side effect of roster number 0: the people-tab teleport may not find her again (needs a check in game).
- Fortuna: monthly hub lines for Parts 1 and 2 (LG_1_M02-M12, LG_2_M01-M04; USen + CNzh): speech bubble + two-line talk
  each month, archaic voice (吾/汝 in Chinese). Each first line opens with the words of one of her own short voiced
  clips, which it reuses. Builder: p1rec/build_month_quotes12.py (Maria's and Castor's lines regenerated identically).
- Fortuna's missing Gift on Leda's route: not a data problem in her rows. Checked in code (Gift check 0xEB0380, talk
  menu 0xEB3740): she has a bond link, no 0x10 flag, scout rows for every route the game uses (1-4, 9), and the
  recruit date flag turns on 1449/1/31. The menu drops both Gift and Recruit when a per-character story flag is on
  (recruit status 2, 0x911A00); which flag that is on Leda's route needs that save to check.
- Class-change lines (Classchange.msbt, USen + CNzh; builder p1rec/build_classchange.py): three lines each, variants 0
  and 1, for Fortuna, Mars, Smyrnos, Credna, Jurah, Kalla and Maria (none before); Anna's three blank lines filled.
  Speaker portrait, an expression and a PartVoice clip (short voiced reaction) each character already uses, same
  method as the level-up lines; Maria uses her 105 look. Eshmel: plain Ism0/Ism1 copies of his vanilla gendered
  lines, reusing their voice. The class exam uses the same lines. Vanilla entries unchanged (checked).

## Fresh route: chapter 1 enemies Lv 43 with a Lv 1 party (2026-11-25, untested)
- Your fresh Cai save holds only 6 units (Cai 6, Tialla 5, Peter 2, three gods 1), so the saved army wasn't the cause.
  The averaging loop (0x0122F8E0) walks forces 0 and 4 and normally skips units with the Guest skill. My earlier
  "count guests" change (for route replays, where your carried-over army counts as guests) also counted the Part 0
  prologue leftovers that sit in force 4 as guests for the rest of that session (Eshmel's Lv 20-40 battle copies,
  the Lv 50 SC00_05 lords and others; none of them get saved). That pushed the base to about 33, +10 on Hard = 43.
- Fix in "Enemy Levels Whole Army": 0x0122F988 now counts a guest only if its Person has flag bit 0 (set on every roster
  character, 39 = 0b100111, including Maria and Fortuna; 0 on all prologue copies and temporary units, which also
  carry 一時参加). Non-guests count as before. 6 instructions, same spot as the old record.
- 0x0122F908 back to vanilla (`mov w8,#0x11`): that mask only chooses the first unit the loop starts from, so widening
  it did nothing useful. Folder now 62 records.
- Follow-up: Eshmel (roster character, Lv 40) was still counted, as you saw. The guest check now also skips a guest whose
  Person roster number (+0x30) is 39 (only Eshmel has it). He still counts whenever he's a regular member of your army
  (not a guest); in route replays the rest of your Lv 50 army fills the top 10 anyway. 9 instructions at 0x0122F988.

## Pegasus gun animations: Salamander / Cerberus spliced onto the pegasus rider (2026-11-25, untested)
- New battle clips (romfs/Animation/AB/995FE/W5 and 994FE/W5, 3 each: AttackM1, AttackM2, AttackMC). Guns attack through
  the magic slots (they deal magic damage), so the base is the pegasus rider's magic-cast clip (AB_999FE_W6_*), which
  also carries the pegasus mount animation (AB_999RE_W6_*) and the events. For 67 rider upper-body bones (spine, neck,
  head, both arms, hands, fingers, weapon/shield locators, cape, shoulder armor) the bone animation is replaced with
  the infantry gun clip's (AB_995FA_W5_* Salamander / AB_994FA_W5_* Cerberus). Hips, legs, skirt, root, camera
  locators and the whole pegasus animation stay the pegasus clip's (checked identical).
- Timing: the gun motion is time-warped through matching events (Chant -> Shoot -> B_Cancel) so the trigger pull lands
  on the pegasus clip's Shoot frame (e.g. gun 46 -> 41.7), where the game fires the projectile; the pegasus events
  (wing flaps, sounds, shot height from the saddle) are kept. The magic hand glow particle is removed from the normal
  attacks; the criticals get the gun's own charge/muzzle particles at the warped frames, plus the pegasus crit smoke.
- Tooling (p1rec/animtool): BFRES v9 FSKA reader/splicer; new data goes in before the string table, every pointer is
  shifted via the relocation table, which is rebuilt; curve count and baked size (curves x 4 x even(frames+8))
  recomputed. Checked: all pointers in range and relocated, frame arrays ordered, JSON valid, and a self-splice of the
  base clip reproduces it exactly.
- AnimSet.bin: rows AB_995FE_W5 / AB_994FE_W5 (AttackM1/M2/MC = the new clips, M3 = M1), layered over AB_999FE_W5.
- AssetTable.bin: two rows appended (after the Badhbh Cath class row): [AID_サラマンダー, 女, 飛行移動] -> AB_995FE_W5 and
  [AID_ツェルベロス, 女, 飛行移動] -> AB_994FE_W5 (the infantry rows 853/858 keep !飛行移動).
- Not spliced yet: idle / guard / run (still the pegasus empty-hand poses) and the rings (Qiankun Circle, Windfire
  Rings: still the pegasus lance throw).
- "Timeskip looks in Part 1" carries its own AssetTable.bin: the same edits applied there (rows 853/858 !飛行移動, the
  two flying gun rows), so turning that option on doesn't undo the mounted-gauntlet animation fix.
- Fix after first test (pegasus flew into close range, no shot): the game never reached the spliced clips. Vanilla gun
  rows (AB_995FA_W5 / AB_994FA_W5) set Attack1-3, AttackC, AttackR and AttackS1-3/SC to 'null', which is what sends a
  gun to its magic attack slots; my rows left them empty, so they fell through to AB_999FE_W5 (the lance throw, a
  physical attack). AB_995FE_W5 / AB_994FE_W5 now null the same 9 slots, and set BmapArtsM / BmapArtsS like vanilla.
- Fix after second test (gun motion played but out of sync, no projectile). Two problems in the clips:
  - The event JSON's m_pUserData holds one flag per signal, in order (checked on all 193 clips: always equal counts;
    mounted clips mark the mount's own signals, like wing flaps, with 2). Removing the hand-glow particle had shifted
    every later signal onto its neighbour's flag, so Shoot inherited a mount flag. The splicer now drops/inserts the
    flag together with its signal (added gun particles get 0, the rider's) and rewrites m_UserDataSize.
  - Only the rider animation had been renamed. The file also names the mount animation (AB_999RE_W6_*) and its event
    file (AB_999FE_W6_*.json) after the clip; all three now follow the new name (AB_995FE_W5_* / AB_995RE_W5_* /
    AB_995FE_W5_*.json, same for 994), matching how every vanilla mounted clip pairs FE/RE names.
- After third test (attacks + laser work; crit a bit off center), 2026-11-25:
  - Why the crit was off: measured with a simple forward-kinematics pass over the clips. The Salamander infantry crit
    tumbles (the body flips 90-160 degrees around shifting axes mid-shot), which a seated torso can't follow, so the arms
    aimed off to the side. The Cerberus crit is a clean twist (about 38 degrees at the shot). The torso of every splice
    stays within about 20 degrees of the pegasus rider's own seated torso.
  - Salamander crit (AB_995FE_W5_AttackMC) now uses the Cerberus crit's arm motion, with Salamander's own crit
    particles (AttackMC_Start, Aura_Charge) at their warped frames. Cerberus crit unchanged.
  - New poses, same splice method (gun upper body on the pegasus W6 clip, stretched to the pegasus clip's length so
    loops stay seamless): IdleStart, IdleLoop, IdleDStart, IdleDLoop, GuardStart/GuardLoop (no gun guard exists in
    the game, vanilla guns borrow the fist guard; the gun's ready stance IdleDStart/IdleDLoop is used), WinNStart,
    WinNLoop and Charge. Cerberus uses Salamander's victory and charge, as vanilla does.
  - AnimSet AB_995FE_W5 / AB_994FE_W5: those slots now point at the new clips (WinP* = WinN*). 21 clips in total,
    all passing the same checks (relocation, frames, event flags aligned, names consistent, mount untouched).
  - Loops are sped up to fit the pegasus loop: idle 120 -> 60 frames, ready stance 120-160 -> 60-70, victory loop
    180 -> 60 (3x).
- After fourth test (2026-11-25): idle back to the original pegasus poses; jump-off crit; Breidablik.
  - Correction to my own analysis tool: curve targets 0x10-0x18 are translation and 0x20-0x28 rotation (Euler XYZ,
    radians); the base pose is stored scale, rotation, translation. The clip files were never affected (raw copies),
    but the earlier "tumble" measurements were wrong. With the fix: Y up, Z forward; standing gunner hip 0.94,
    seated rider hip 1.84.
  - Idle: AB_995FE_W5 / AB_994FE_W5 no longer override IdleStart/IdleLoop/IdleDStart/IdleDLoop (back to the pegasus
    empty-hand idles from AB_999FE_W5); the 8 idle clips removed. Guard, victory and charge stay spliced.
  - Salamander crit (AB_995FE_W5_AttackMC, also used by Breidablik): the rider now leaps off the saddle. Every rider
    bone (102; camera and centre locators stay the pegasus clip's) is baked per frame: seated pegasus crit pose
    cross-faded (rotations via quaternion slerp, Euler continuity kept) into the full infantry Salamander crit
    (crouch, leap, back-flip, mid-air shot at the pegasus Shoot frame 162.3), root lifted 0.90 to saddle height and
    its 4.06 backward drift bent so she lands back on the saddle, then cross-faded back to seated (take-off blend
    frames 23.5-32.8, sit-down 179.2-194.5, before the pegasus B_Cancel at 198.5). Peak about 2 units above the
    saddle. The pegasus animation, camera locators and events stay the pegasus crit's, plus Salamander's crit
    particles. 306 curves, 319 KB. Cape bones snap per frame in the infantry source too (left as is).
  - Breidablik (add-on gun, data in AssetTable_P0.bin, range 1-2, uses the Salamander animations): new
    Mods/romfs/GameData/AssetTable_P0.bin from the base file with row 5 [AID_ブレイザブリク, 女] -> +!飛行移動 and an
    appended row [AID_ブレイザブリク, 女, 飛行移動] -> AB_995FE_W5, so a flying unit gets the pegasus Salamander set.
- Jump crit clipped into the pegasus (fifth test): the pegasus itself rises during its crit (its body goes from 1.56
  to 3.19 high, frames 36-144, and drops back at 156), and the jump had been measured from the ground. Rebuilt:
  the rider's lift now follows the moving saddle (seated hip height each frame minus a standing hip of 0.94), plus
  an extra 2.0 units in mid-air (eased in over the first and out over the last fifth of the jump). Take-off blend
  moved after the gunner's crouch (frames 29.1-34.7) and the sit-down blend before the landing crouch
  (178.4-184.0), so she never sinks into the saddle. Checked per frame: seated frames are the pegasus pose itself;
  from take-off to landing her lowest point (feet) stays above the saddle, about 3.3 units above it mid-air.
- "Looked like nothing changed" (sixth test): the lift had been put on the root bone's translation (Loc_C_Trans),
  which the game evidently discards for the rider (root translation is root motion; the gunner's 4.5-unit backward
  drift lives there too). With root translation ignored, both earlier builds peak at hip height ~2.9, under the
  risen saddle (3.6) -> clipping. Now the root translation is 0 and the donor root's translation, the drift
  correction, the saddle-following lift and the extra 2.0 are all carried by Jnt_C_Hip (converted into the root's
  rotated frame), so the world positions are the same whether or not the game uses the root: peak hip 7.4, feet
  ~3.3 above the saddle mid-air.
- Seventh test: jump worked but went out of frame. Extra mid-air height 2.0 -> -0.5 (relative to the gunner's own
  jump on top of the moving saddle): peak hip about 1.7 above the saddle (was ~3.8), feet still at least ~0.6 above
  it throughout the air phase (checked per frame).

## Starting class and gear back to vanilla; Anna unlocks War Elephant; two pack versions (2026-11-25)
- Person.bin 兵種 / 自動騎乗 / 初期アイテム back to vanilla for every unit (67 units, 145 fields) except the gods
  (Mars, Smyrnos, Jurah, Credna, Kalla, Aurora), Fortuna and Mahna (Maria; vanilla has no class or items for her).
  Undone: "starting classes match your army", the automatic mounts (incl. Theodora's Dagda elephant), the tier/lord/unique
  items added to 初期アイテム, Leda's reduced items, Ishmar/Tahonia god classes.
- Kept: join at level 1 (固定成長 1, others 0), the raised weapon ranks, Part 2's weapon boxes (PID_SC30_*).
- Anna: vanilla class is War Elephant (JID_戦象兵). 初期アイテム = Elephant Rider certification (IID_戦象兵資格手形, the item
  the class change needs). Variable.bin 共有_兵種解放_戦象兵: 更新 3 / 変化 1 / 条件 [[加入_アンナ]] -> turns on (and stays on)
  once Anna has joined, same rule shape as the vanilla ファストトラベル_アンナ row.
- Anna in Part 1: scout row (Reliance.bin スカウト, Renown 10, date flag), Dagsion free-roam spot on Fridays, bond link
  RID_アンナ, Person フラグ 39 (no 0x10 army-only bit) -> recruit and Gift show once the gift feature is unlocked.
- Game data only; saves untouched. Backups: p1rec/Person.before_gearreset.bin, p1rec/Variable.before_elephant.bin.
- Two packs from now on (p1rec/make_exclude.py builds the second from the first):
  - with outfits = as before (Timeskip folder + Person.bin outfit lock).
  - no outfits = no "Timeskip looks in Part 1" folder; AssetTable.bin = vanilla + the 19 edited rows (Majide cape,
    Castor, Maria looks, flying gun rows) + the 2 appended Breidablik/gauntlet rows; Person.bin 前期/後期デフォルト兵種
    back to vanilla (Fortuna: Unemployed + The Apsaras so her god class keeps her own look).

## Lysander's Charge: War Elephant Staggering Blow animation on his horse (2026-11-25)
- New clip Mods/romfs/Animation/AB/999MD/W0/AB_999MD_W0_Onslaught1.bfres.zst (male heavy cavalry, 260 frames), built by
  animtool/lysander_onslaught.py + bake_clip.py (both animations fully baked, one key per frame):
  - rider: upper body, root and camera locators from the elephant rider's Onslaught1 (AB_999MI_W0_Onslaught1);
    hip, legs and skirt from the horse timeline, so he stays in the saddle.
  - horse: stands (0-44), rears and stomps on the elephant's beats (horse AttackR time-warped: peak at 72, held to ~106,
    landing on the elephant's stomp/quake at 122.5), then gallops (RunLoop, 30-frame cycle, blended in 128-142).
    Horse root moves forward exactly like the elephant's (14.2 by frame ~240), rider root too.
  - events = the elephant clip's (smoke/bark particles, radial blur, quake, ground particle, fade at 194, RootMoved
    13.56, length 260), with the elephant's trumpet and armour sounds swapped for horse neigh/harness sounds.
- AnimSet.bin AB_999MD_W0 (汎用男重装騎馬素手, the set used with the Charge item in hand): Onslaught1 AB_999MD_W1_AttackC -> &
  (= the new clip). Female row unchanged (no 999FD horse files here). Backup: p1rec/AnimSet.before_lysonslaught.bin.
- Applies to male heavy cavalry (Great Knight etc.) using Charge; Lysander is the only unit with Charge. Untested.

## No-outfits pack: Maria and Castor change look at the timeskip; dining check (2026-11-25)
- No-outfits pack only (built by p1rec/make_exclude.py), AssetTable.bin:
  - Part 1/2: Maria's rows 2223/2224/2226 and Castor's 2241/2242/2244 (+ his viewer/cutscene rows 3723/5550/5635/5889)
    stay vanilla: Maria fully 104 (HD/HR/AF/AC_104, CD_104), Castor in his own clothes (CD_110, CD_110(-B) without the
    waist weapon).
  - Part 3: 4 rows appended, built like the game's own '3部' rows for Cai and the other recruits whose look changes
    after the timeskip (copies of the with-outfits rows with '3部' added to each condition):
    Maria [AID_マーナ, 3部, SID_[e]FW_mk_MariaLook] -> 105 hair, face, accessory, look name; same + JID_無職 / デフォルト衣装
    / デモ / 拠点 -> CD_105 body. The marker skill is only on playable Maria, so the enemy underworld general keeps 104.
    Castor [AID_カストール, 3部, JID_無職 / デフォルト衣装 / デモ / 拠点] -> armour CD_348a; [3部, 腰の武器なし] -> CD_348a.
  - Class outfits still apply in battle when a class outfit is chosen (no outfit lock in this pack), as for everyone.
- Dining (both packs): the game shows diners with the 拠点 (hub) flag on plus 食堂 (vanilla rows for Goliath, Jasmine and
  Centurio use [拠点, 食堂]). Maria's and Castor's body/head rows all include the 拠点 condition, so the dining table
  uses the same rows as the hub: with-outfits = Maria 105 / Castor CD_348a in every part; no-outfits = 104 / CD_110
  in Parts 1-2 and 105 / CD_348a in Part 3. No extra rows needed. Untested.

## Paralogue weapons, faster supports, Part 1 shops, gifts, Part 3 monthly lines (2026-11-25, untested)
- SideStory.bin (paralogue rewards, existing gold/Renown/items kept, weapon added): Cai Aurora's Star Spear, Theodora
  Mahadu's Spear, Leda Lakshashi's Iron Fan, Bertrand Zalmoxis, Talimun Long-Night Katara + Aaron's Rod, Orchel Da Mina
  Axe. Dietrich (Answerer) and Anatolia (Salamander) already start with theirs: unchanged. Only the 8 lords (and Anna's
  Solel paralogue) have paralogues in this game. Backup: p1rec/SideStory.before_lordweapons.bin.
- Variable.bin, support points x2: the game's own support-gain constants doubled (55 values): battle placement
  (支援_通常戦/遭遇戦_N位), talk choices (+ only), gifts (birthday/best/normal), commands (combat/link/support), dining
  (拠点_食堂_支援_*, 饗宴_支援_加算), training, temple service, perch, bath, theatre, fortune teller, 支援_上昇値_*,
  支援_スコア_会話. Maximums raised to 1000 where the doubled value went over. Negative choice values, gift-reaction
  thresholds and link costs unchanged. Backup: p1rec/Variable.before_supportx2.bin.
- Item.bin shops (Dagsion weapon shop / tool shop, Part 1): Bronze, Iron, hand axe/spear, short axe/spear available from
  the start of Part 1 (were chapter 4-10); Da Mina sword/lance/axe/bow/gauntlets (the game's tier above Iron), Magic Staff
  and Healing Staff added for Part 1 (repurposed duplicate Iron rows); iron shield from the start, Da Mina shield added.
  Duplicate rows hidden (condition 1部+3部). Silver stays Part 3 (Part 2 has no shops). Other towns unchanged.
  Backup: p1rec/Item.before_shops.bin.
- Profile.bin: favourite / disliked gifts for Fortuna (fancy ring, blue roses, finest tea / ruin finds), Maria (vihuela
  care kit, flashy bracelet, black silk / red roses) and Castor (rugged blade, aged gouche, training weights / poetry).
  They were the only added units without any. Backup: p1rec/Profile.before_gifts.bin.
- Msg USen/CNzh LG_3_M02-M06 (p1rec/build_p3_months.py): Part 3 monthly hub lines (balloon + 2-3 lines, unvoiced like
  these units' own Part 3 lines) for Klapka (Feb-Apr), Tahonia and Aswan (Feb-Mar), Gladius (Feb-Mar new; Apr-Jun were
  blank entries in the game and are now written). Every other entry unchanged. Backups: p1rec/msgbak_p3/.

## Part 3 fixed hub spots; Hard bosses get a personal skill (2026-11-25, untested)
- HubDispos/Hub_000.bin: 14 units get a fixed Dagsion spot in Part 3 (キャラ_A1_3部, label <name>_FW3部定位置, every day while
  in your army, with monthly talk, built like Maria's tavern row): Fortuna, Castor, Mars, Smyrnos, Jurah, Credna, Kalla,
  Aurora, Anna, Klapka, Tahonia, Aswan, Centurio, Gladius. Their spots are 14 of the Part 3 random free-roam spots
  (ロケータ_A1_V自由行動_3部, 86 -> 72), picked on the city levels at least 33 apart, so nobody else lands there.
- Person.bin 通し番号 (roster number) -> 0 for those 13 that had one (Fortuna already 0): the random free-roam placement
  skips roster number 0 (as for Maria, whose people-tab teleport you confirmed still works). Side effect: they no longer
  appear at random spots in the Part 1 hub after joining; the gods, Castor, Anna, Klapka, Tahonia, Aswan and Centurio
  still have their own Part 1 rows; Gladius has none there.
  Backups: p1rec/Hub_000.before_p3fixed.bin, p1rec/Person.before_p3fixed.bin.
- Person.bin 難易度差分 (difficulty rows; 3 slots, the game has Normal/Hard, slot 1 = Normal): every chapter boss
  (SID_撃破対象, 71 persons in human classes) gets one skill in slots 2 and 3 only (Hard, plus the unused 3rd slot):
  sword/axe/fist/rogue -> Relentless Pursuit (絶対追撃); cavalry/fliers -> Crit Defense (必殺守備[敵]); archers -> Great
  Sniper Evasion; armour -> Def+5 potential; mages -> Hit+20 potential; god classes -> All Effects Null.
  6 new rows DID_FW_Hard_<type> for bosses that had none; the 17 bosses with their own rows had the skill appended there.
  Monsters and dragons unchanged. Backup: p1rec/Person.before_hardboss.bin.
- Class tweaks: proposal for all 75 recruits in the review Sheet (tab "Class tweaks"), nothing built yet.

## Top weapon crates hold all gear, including unobtainable items (2026-11-25, untested)
- Item.bin 抽選 (crate draw tables): ダ・ミナの武具箱 (Da Mina Crate, 6 -> 178 entries) and 技巧ダ・ミナの武具箱 (Da Mina
  Smithy Box, 5 -> 183) keep their own entries and add every piece of gear, weight 1 each: all base swords, spears,
  axes, bows, gauntlets, shields, staves, masks and accessories, including lord/god weapons and the enemy-only dark
  relics (遺骸 group: Fragarach, Angela, Veroquine, Muen, Onoa, Vendetta, Velheit, Gundogya, Whirling Claw, Azaga's /
  Ugo's Bow, Dondebok, Zagreia, Ursa's claws, Gleipnir, the "Dark" underworld copies, ...). Full list: review Sheet,
  tab "All gear".
- Left out: +N forged copies, per-map and tutorial copies, monster attacks (Twin Blades, Giant Sword, Merciful Axe),
  ballistae, and the mount amulets/charms (they have their own friendship tables). New sub-rows get fresh row ids.
- The game's largest table before this had 120 entries (Gift Box). Other crates, shops and items unchanged (checked).
  Backup: p1rec/Item.before_lootall.bin.
- Note on Fragarach: no Person row owns it; it only appears on Burn-Burn's map entries (SC13_07, SC00_09, SC00_15),
  and the "unique weapon" flag used for the paralogue pass is set on only four weapons. Not assigned to a paralogue.

## Part 3 fixed spots: only the five gods (2026-11-25)
- Hub_000.bin rebuilt from p1rec/Hub_000.before_p3fixed.bin: fixed キャラ_A1_3部 rows only for Mars, Smyrnos, Jurah,
  Credna and Kalla (5 free-roam locators removed, 86 -> 81). Fortuna, Castor, Aurora, Anna, Klapka, Tahonia, Aswan,
  Centurio and Gladius roam again: their fixed rows are gone and their roster numbers are back (Castor 77, Aurora 105,
  Anna 72, Klapka 74, Tahonia 75, Aswan 66, Centurio 65, Gladius 73; Fortuna was always 0). The five gods keep 0.

## Class abilities for each unit's designated class (2026-11-25, untested)
- Designated class = the class each unit has in your save (the 兵種 values taken from the save on 2026-11-24, kept in
  p1rec/Person.before_gearreset.bin): 76 units (75 recruits + Eshmel) across 32 classes.
- Skill.bin: 32 class-type skills SID_FW_cls_<class> (種類 11 = class skill, copies of Nimble Avo with their own flat
  bonuses) and 30 hidden marker skills SID_[e]FW_job_<class> (copies of 戦象兵専用; Elephant Rider and Charioteer use the
  game's own 専用 markers). Each ability's 必要スキル = its class marker.
- Job.bin: the marker added to 所持スキル of each designated class and its dismounted form.
- Person.bin: each unit's ability appended to 強制スキル (only the designated units have it, and it only works while
  they are in that class). Starting class (兵種) is not changed.
- Abilities: Battlemaster Warrior's Momentum Str+2 Crit+10 | Castle Knight Bulwark HP+5 Def+3 | Druid Dark Insight
  Mag+3 Hit+10 | Sentinel Sacred Vigil Def+2 Res+3 | Bow Knight Mounted Archery Spd+2 Hit+10 | Bau Lord Dragon's
  Descent Str+3 Def+2 | Shadow Seeker Unseen Step Avo+15 Crit+10 | Celestial Trooper Skyward Grace Spd+2 Res+2 Avo+10 |
  Great Knight Iron Charge Str+2 Def+3 | Dancer Encore Step Cha+3 Avo+15 | Orichaldia Orichalcum Drive Str+2 Spd+2 |
  Caladrius Healing Wings Mag+2 Res+2 Avo+10 | Swordmaster Edge Mastery Spd+2 Crit+15 | Trickster Quick Fingers Lck+5
  Hit+10 Avo+10 | Wiseman Sage's Grace Mag+2 Res+3 | The Trident Trident's Aegis Def+3 Res+3 | War Monk Iron Body Str+2
  Res+2 Avo+10 | The Apsara Celestial Rhythm Spd+2 Cha+3 Avo+15 | The Avatar Divine Channel Mag+3 Res+3 | The Eternal
  Undying Might HP+10 Str+3 | Bow Adept Deadeye Dex+3 Hit+15 Crit+5 | Ovate Curse Weaver Mag+2 Hit+10 | Blacksmith
  Forge-Hardened Str+2 Def+3 | Seere Blessed Flight Res+3 Avo+10 | Elephant Rider Trampling March HP+10 Def+3 |
  Valkyrium Rune Blade Mag+2 Spd+2 | Badhbh Cath Raven's Hex Mag+2 Avo+10 | High Savant Arcane Saddle Mag+2 Dex+2 |
  Awakened Enlightened Flow Mag+2 Spd+2 Res+2 | The Blade Blade God's Edge Str+3 Crit+15 | Charioteer Wheel Fury Str+2
  Def+2 Hit+10 | Shido Ever Ready Spd+2 Crit+10.
- Msg USen/CNzh Skill.msbt: name + description for each (MSID_FW_Cls_* / MSID_H_FW_Cls_*). Icon: the Brawl Avo icon for
  all (the one custom icon name known to work). Builder: p1rec/build_class_abilities.py.
  Backups: p1rec/Skill|Job|Person.before_clsabil.bin, p1rec/msgbak_cls/.

## Class ability icons; Long as a recruit; thermae and theatre lines; saves (2026-11-25, untested)
- Class abilities: each of the 32 now uses an existing game icon that fits it (Skill.bin 表示アイコン, names taken from
  the base game's own skills), e.g. Swordmaster IconSkill_Sword, Castle Knight IconSkill_SID_猛盾, Bau Lord IconDragon,
  Dancer IconSkill_Dance, Awakened IconSkill_FlowQigong, Shido IconSkill_SID_臨戦態勢.
- Long (PID_ロン, the game's unused playable entry; builder p1rec/build_long_data.py, build_long_msgs.py):
  - Person.bin: flags 39, 3部前 2, roster no. 78, join level 1, bond link RID_ロン, growths +10 each
    (60/55/60/70/60/40/50/50/50), caps 255, ranks Brawl 7 / White 5 / Black 3 with auto-growth, lists LID_汎用 + LID_ロン,
    forced skills: Underworld gauge, Qi Gong, War Monk class ability. Starting class/items unchanged (Cestus; Bronze
    Gauntlets, Salamander).
  - Skill.bin: Qi Gong SID_FW_気功 (personal; copy of Healing Armor's trigger): attacking with gauntlets (not guns),
    Trigger % = Mag -> grants 魔法攻撃効果 + 魔法防御効果 (attack counts as magical) + 強制追撃効果 (guaranteed follow-up).
    A true 60/60 physical+magical split has no data field, so this is the agreed fallback; the game applies the
    magical treatment to that combat's strikes, not only the follow-up.
    Reversing Palm SID_FW_逆掌 (Lv 20; gauntlet hit, Trigger % = Mag, inflicts Str/Mag Shift 攻転 on the foe) and
    Reversing Palm+ SID_FW_逆掌＋ (Lv 35; every hit), built on the mod's on-hit pattern (SID_[e]FW_Fabio).
    Yin-Yang Reversal SID_FW_陰陽転 (support art, copy of Clear Mind: Str/Mag Shift on self), Brawl rank D+.
    SID_FW_内息 teaches the spell Qi Circulation.
  - Item.bin: IID_FW_内息 Qi Circulation = Heal with range 0-1 (can target the caster; Torch is the game's other
    range-0 spell). He also learns Harmonic Soul+ (heals himself when healing an ally) in case range 0 is not selectable.
  - Growth.bin LID_ロン (46 rows, based on Yang Jie's list): Lv 1 Qi Mastery, Lv 20/35 Reversing Palm/+; Brawl arts
    Mighty Fist, Yin-Yang Reversal, Spirit Fist, Assassin's Fist, Battle Rush; black magic Wind, Thunder, Cutting Gale,
    Thoron; white magic Qi Circulation, Nosferatu, Physic, Recover, Aura; Harmonic Soul+ at Infantry A.
  - Reliance.bin: bond table 76 -> 77 (RID_ロン last; Anatolia 3, Sha Lan / Dadao / Halvin / Nezha 2, Eshmel 4, others 1);
    9 scout rows (routes 1-9, Renown 10, date flag) copied from Anna's.
  - Profile.bin PRF_ロン: scout text, tastes (vegetables 3, fish 2, bitter 2, sweets 0), likes training / travel /
    animals / farming / vegetables, dislikes sweets / luxury; favourite gifts training weights, old master's teachings,
    training pillar; disliked Box of Treats.
  - Hub_000.bin: Part 1 Dagsion row ロン_FW, Tuesdays, at Anna's Friday spot. Part 3: roams via the free-roam spots.
  - Msg USen/CNzh (242 entries): skill and spell names, scout talk (4 parts), scout info, gift reactions, meal lines,
    likes, monthly lines for Parts 1-3 (20 months). Cloned from Castor's entries with the speaker swapped; voice fields
    point at Long's own level-up clips; expressions limited to the ones he has. His level-up, class-change, death and
    roster texts already existed in the game.
- Thermae.msbt (new in the mod, USen/CNzh, p1rec/build_thermae.py): 5 bath lines each for Fortuna, Maria, Castor, Long,
  Mars, Smyrnos, Credna, Jurah, Kalla, Aurora, Anna, Klapka, Tahonia, Gladius (414 -> 484). No added unit carries the
  bath-ban skill (only Orchel has it), so they could already enter; the lines were what was missing.
- Stage_Act.msbt / Stage_Watch.msbt (new in the mod, p1rec/build_stage.py): 4 after-performance and 3 after-watching
  lines for the same 14 units (276 -> 332, 207 -> 249).
- Saves (p1rec/fix_supports4.py, save_long.py; backups p1rec/savebak_long/):
  - Support points converted to the 77-unit bond table in every save (2850 -> 2926 pairs, values kept by pair), incl.
    the fresh Cai save.
  - Long added to the army as a Lv 50 War Monk built from that save's Yang Jie record: gains 36/34/36/34/36/22/26/36/26
    ((personal + War Monk growth) x 49), own record id and unit number, no battalion. Arts: Yin-Yang Reversal,
    Assassin's Fist, Spirit Fist, Mighty Fist. Abilities: Fistfaire, White-Magic Mastery, Reversing Palm+, Divine Fate
    (神命), Harmonic Soul+. Items: Silver Gauntlets+3, Counter Gauntlets+3, Jamadhars+3, Goddess Ring, Healing Staff,
    Concoction + spells. Also appended to the Part 2 clear roster where the save has one.
    Not added: Chapter_Ism_0_2 / 0_3 and Route_Ism (no Yang Jie record to build from), fresh Cai save (left as is).
  - Fianna: Zerberus +3 added in the army and in the clear roster of every save that has her.

## Class abilities are now unique per unit (2026-11-26, untested)
- Each of the 77 units has its own class ability instead of sharing one per class. Each is a copy of an existing game
  skill, so it uses that skill's real effect (conditions, trigger %, helper effect skills), not flat stat bonuses.
- Skill.bin: 77 new rows SID_FW_ucls_<person> (種類 11 class skill, 表示 12). 必要スキル = the source skill's own
  requirement AND the unit's designated-class marker (SID_[e]FW_job_<class>, or the 専用 marker for Elephant Rider /
  Charioteer), so it stops working on reclass. 無効スキル entries pointing at the source skill's own tiers removed.
  Only source skills without co-learned helpers (同時習得スキル) were used, because a forced skill may not grant them.
  Numbers raised on four: Catania Avo 10 -> 30, Bonaventure Crit 5 -> 15, Sirocco Hit 10 -> 20, Maria Avo 10 -> 20.
- Person.bin 強制スキル: SID_FW_cls_<class> replaced by the unit's SID_FW_ucls_<person>. The 32 old shared rows stay in
  Skill.bin unused. Saves untouched (forced skills are game-side).
- Skill.msbt USen/CNzh: MSID_FW_UCls_<id> / MSID_H_FW_UCls_<id>. Description = the source skill's own text (its number
  placeholders still resolve) plus the class restriction, kept to 3 lines (the game's maximum): as a new line when the
  text had 2 lines, otherwise appended to the last line as "(<Class> only)" / "（仅限<职业>）".
- Icons: 表示アイコン set per ability from the game's existing icon names.
- Builder: p1rec/build_unit_class_abilities.py, spec p1rec/ucls_spec.py; backups p1rec/*.before_ucls.*
- List (unit, class: name = source skill):
  - Bertrand, Battlemaster: Headsman's Finish = Ravaging Arts
  - Maxim, Battlemaster: Duelist's Read = Perception+
  - Mikaela, Battlemaster: Redblade's Glare = Threaten+
  - Simon, Battlemaster: Gambler's Edge = Seize the Chance+
  - Mu, Battlemaster: Venom Fist = Amplify Poison
  - Nezha, Battlemaster: Blazing Advance = Headlong Rush+
  - Halvin, Battlemaster: Tumbler's Exit = Infantry Canto
  - Noctula, Battlemaster: Crowd's Roar = Continuum+
  - Majide, Battlemaster: Berserker's Feast = Corpse Eater
  - Castor, Battlemaster: Veteran's Banner = Attack Formation+
  - Goliath, Castle Knight: Colossus Smash = Heavy Break+
  - Buccar, Castle Knight: Shield Captain = Resolute Stance
  - Dadao, Castle Knight: Immovable Blade = Absolute Defense+
  - Jasmine, Castle Knight: Palma Bulwark = Defense Fend
  - Centurio, Castle Knight: Legion Shield = Pavise
  - Tialla, Druid: Counter-Hex Doctrine = Counter Mages+
  - Dante, Druid: Scene-Stealer = Distraction+
  - Fabio, Druid: Anatomist's Cut = Dark Moon
  - Hong Hua, Druid: Crimson Requiem = Magic Burial
  - Ultand, Sentinel: Shepherd's Mercy = Gift of Faith+
  - Esmeralda, Sentinel: Harpoon Drag = Halt Advance+
  - Ninae, Sentinel: Spirit Ward = Aegis
  - Sha Lan, Sentinel: Elder Sister's Ward = Barrier
  - Peter, Bow Knight: Zeroed In = Upper Hand+
  - Lilian, Bow Knight: Unseen Arrow = Blindside
  - Kiroc, Bow Knight: Raider's Cruelty = Vulgar Conduct+
  - Gaitz, Bau Lord: Cliffside Fang = Ambush
  - Zarcone, Bau Lord: Vulture's Dive = Soar+
  - Nathan, Bau Lord: Red Bau's Dive = Flitting Flier+
  - Diego, Shadow Seeker: Shadow Mark = Menace
  - Peppe, Shadow Seeker: King's Road = Infantry Move+
  - Nuzzuo, Shadow Seeker: Desert Ghost = Surprise Attack
  - Loretta, Celestial Trooper: Featherguard = Paired Resilience+
  - Catania, Celestial Trooper: Tailwind = Paired Tempest
  - Alexandra, Celestial Trooper: Silver Wingspan = Large Wingspan
  - Tobias, Great Knight: Ironclad Vanguard = Vanguard+
  - Lysander, Great Knight: Unicorn's Horn = Mounted Push+
  - Klapka, Great Knight: Marshal's Composure = Narrow Defense
  - Ursula, Dancer: Merchant's Vanish = In Shadow
  - Leda, Dancer: Castanet Counter = Flickering Edge+
  - Maria (Mahna), Dancer: Stage Poise = Steadfast
  - Ludia, Orichaldia: Golden Flurry = Follow-Up Effect+
  - Io, Orichaldia: Rocinan's Courage = Sense Threat
  - Creek, Orichaldia: Sure-Footed Steed = At a Gallop+
  - Cai, Caladrius: Red-Wing Mercy = Healing Knowledge
  - Nydine, Caladrius: Ornius Momentum = Amplify Magic+
  - Dietrich, Swordmaster: Beast's Second Fang = Sen No Sen
  - Guzran, Swordmaster: Desert Bloodlust = Murderous Intent
  - Talimun, Trickster: Hero's Fortune = Evasion+
  - Anna, Trickster: Profit Margin = Devil's Luck+
  - Olympia, Wiseman: Quickened Verse = Fast Magic
  - Sofia, Wiseman: Bottomless Satchel = Graceful Light
  - Eshmel, The Trident: Trident's Reach = Go No Sen
  - Aurora, The Trident: Starlit Guard = Guardian's Duty
  - Troy, War Monk: Forest Fist = Combat Advantage
  - Yang Jie, War Monk: Drunken Vigor = Blessed Armor
  - Long, War Monk: Flowing Stance = Dodge+
  - Fortuna, The Apsara: Wheel of Fortune = Duke's Ambition
  - Kalla, The Apsara: Huntress's Arrowhead = No Mercy+
  - Jurah, The Avatar: Goddess's Embrace = Patch Up
  - Smyrnos, The Avatar: Sovereign Spell = Ardent Nosferatu+
  - Credna, The Eternal: Smith's Precision = Arts Effect+
  - Tahonia, The Eternal: Serpent's Recoil = Attack, Get Back
  - Inyoni, Bow Adept: Long-Range Duel = Sniper Evasion+
  - Aswan, Bow Adept: Royal Decree = King's Majesty+
  - Cleobulus, Ovate: Withering Words = Bind Resistance
  - Myson, Ovate: Leaden Hex = Bind Speed
  - Orchel, Blacksmith: Field Repairs = Makeshift
  - Seteth, Seere: Bishop's Aegis = Paired Protection
  - Theodora, Elephant Rider: Queen's Howdah = Elephant Vanguard
  - Bonaventure, Valkyrium: Strategist's Spark = Paired Magic-Sight
  - Fianna, Badhbh Cath: Raven's Omen = Predictive Sense+
  - Sirocco, High Savant: Muse's Aim = Paired Magic-Focus
  - Anatolia, Awakened: Flowing Meridian = Peak Form+
  - Mars, The Blade: War God's Tempo = Requiem Style
  - Benditz, Charioteer: Scythed Wheels = Counter Cavalry+
  - Gladius, Shido: Stand Ready = Great Counter

## Class abilities redesigned from the effect table (2026-11-26, untested) - replaces the section above
- The copies of existing skills from the previous section are gone. Each of the 77 abilities is now its own design,
  put together from what a Skill.bin row can do: the 効果 ids (3 range, 4 magic uses, 5 art slots, 9 fixed heal,
  10 regeneration, 21 Bld, 22 absorb, 23 survive at 1 HP, 25 damage multiplier dealt/taken, 26 minimum damage,
  27 terrain cost, 29 weight, 32 move after combat, 39 gambit uses, 40 Staggering Blow uses, 41 bonus EXP, 50 flat
  damage), granted combat effects (guaranteed follow-up, follow-up before counter, attack first, no counter, no
  durability / magic cost), status on hit (Slow, Poison, Silence, Confusion), ally / foe auras with their own stat
  block, the condition slots (HP, range, AS gap, hit %, initiative, follow-up, terrain, effectiveness) and Trigger % by
  stat, plus a stat block chosen per unit.
- Shown as class abilities: 種類 11 (class) with 表示 12, the same values the game's own class skills use (e.g. Sword
  Crit +7), visible with name, icon and description - not hidden helper skills. Forced on one unit each (Person
  強制スキル); 必要スキル includes the designated-class marker, so it only works in that class.
- Each row starts as a copy of a game row that already uses the same effect id / timing (so 有効行動, 対象, timing are
  valid), then 値, trigger slot, conditions, 必要スキル, 付与効果スキル and stat fields are rewritten. Auras and Halvin's
  move-after-combat use their own helper rows SID_[e]FW_ucls_<person> (8 rows). No co-learned helpers are needed.
- Text: own descriptions in USen/CNzh, max 3 lines. Builder p1rec/build_unit_class_abilities2.py, spec ucls2_spec.py.
- List (unit, class: name - effect [what it is built on]):
  - Bertrand, Battlemaster: Headsman's Finish - If unit makes a critical, deals +20 damage. [effect 50 (flat damage on critical)]
  - Maxim, Battlemaster: Duelist's Read - If unit can make a follow-up, grants Avo+15, Crit+15 during combat. [condition: can follow up + stat block]
  - Mikaela, Battlemaster: Red Harvest - Unit recovers HP equal to a third of the damage dealt when attacking. Trigger % = Str. [effect 22 (absorb 33% of damage)]
  - Simon, Battlemaster: Gambler's Edge - Multiplies damage by 2 when attacking. Trigger % = Lck ÷ 2. [effect 25 (damage x2)]
  - Mu, Battlemaster: Signs of Mastery - Grants +30 EXP when defeating a foe. [effect 41 (bonus EXP on kill)]
  - Nezha, Battlemaster: Blazing Advance - If unit attacks first, grants AS+6, Atk+4 during combat. [condition: attacks first + stat block]
  - Halvin, Battlemaster: Tumbler's Exit - [Infantry] After combat, unit can move up to 3 spaces. [effect 32 (move after combat, 3 spaces)]
  - Noctula, Battlemaster: Crowd's Roar - When unit avoids an attack, restores 15 HP to unit. [effect 9 (heal 15) on dodge]
  - Majide, Battlemaster: Berserker's Feast - If unit's attack hits, restores 8 HP to unit. [effect 9 (heal 8) on hit]
  - Castor, Battlemaster: Veteran's Banner - Grants Atk+3, Hit+10 to allies within 2 spaces. [ally aura with its own stat block]
  - Goliath, Castle Knight: Colossus Smash - Unit's attacks deal at least 10 damage. [effect 26 (minimum damage 10)]
  - Buccar, Castle Knight: Shield Captain - Grants Shld+4, Ddg+10 to allies within 2 spaces. [ally aura with its own stat block]
  - Dadao, Castle Knight: Immovable Blade - Reduces damage to 70% when attacked with a physical attack. [effect 25 (damage taken x0.7, physical)]
  - Jasmine, Castle Knight: Palma Bulwark - After combat, restores 20 HP to unit. Trigger % = Def. [effect 9 (heal 20) after combat, Def %]
  - Centurio, Castle Knight: Legion Shield - If unit's HP ≥ 2 and damage would reduce it to 0, leaves unit with 1 HP. Trigger % = Def. [effect 23 (survive at 1 HP), Def %]
  - Tialla, Druid: Field Tactician - Grants +1 use to gambits. Grants Mag+2. [effect 39 (gambit uses) + stat]
  - Dante, Druid: Scene-Stealer - Inflicts Hit-10, Crit-10 on foes within 2 spaces. [foe aura with its own stat block]
  - Fabio, Druid: Anatomist's Cut - If unit's magic attack hits, inflicts Slow on foe. Trigger % = Mag ÷ 2. [status on hit: Slow]
  - Hong Hua, Druid: Crimson Requiem - Multiplies damage by 1.3 when attacking with magic. Trigger % = Mag. [effect 25 (damage x1.3, magic)]
  - Ultand, Sentinel: Shepherd's Mercy - Grants Rng+1 to healing magic. Grants Res+2. [effect 3 (range +1, healing) + stat]
  - Esmeralda, Sentinel: Harpoon Drag - Grants Atk+4, Hit+15 during combat with a foe 2+ spaces away. [condition: foe 2+ spaces away + stat block]
  - Ninae, Sentinel: Spirit Ward - Reduces damage to 60% when attacked with a magical attack. [effect 25 (damage taken x0.6, magic)]
  - Sha Lan, Sentinel: Elder Sister's Ward - Grants Def+2, Res+4 to allies within 2 spaces. [ally aura with its own stat block]
  - Peter, Bow Knight: Zeroed In - Grants Rng+1 to bows. [effect 3 (range +1, bows)]
  - Lilian, Bow Knight: Unseen Arrow - If unit attacks first, cannot be countered during combat. Trigger % = Dex. [granted effect: no counter, Dex %]
  - Kiroc, Bow Knight: Raider's Cruelty - If foe's HP ≤ 50%, grants Atk+5, Crit+20 during combat. [condition: foe HP <= 50% + stat block]
  - Gaitz, Bau Lord: Wyvern Scales - Unit takes half damage when attacked. Trigger % = Dex ÷ 2. [effect 25 (damage taken x0.5), Dex/2 %]
  - Zarcone, Bau Lord: Vulture's Dive - If foe is damaged, grants Atk+5, Hit+20 during combat. [condition: foe damaged + stat block]
  - Nathan, Bau Lord: Red Bau's Dive - Multiplies damage by 1.5 when attacking with a spear. Trigger % = Str ÷ 2. [effect 25 (damage x1.5, spear)]
  - Diego, Shadow Seeker: Envenomed Bolt - If unit's attack hits, inflicts Poison on foe. Trigger % = Dex. [status on hit: Poison]
  - Peppe, Shadow Seeker: King's Road - [Infantry] Applies -3 to movement cost for terrain (cannot be reduced below 1). [effect 27 (terrain cost -3)]
  - Nuzzuo, Shadow Seeker: Desert Ghost - If foe cannot counter, grants Atk+5, Crit+15 to unit during combat. [condition: foe cannot counter + stat block]
  - Loretta, Celestial Trooper: Sky Drill - Unit can equip +2 combat arts. [effect 5 (combat art slots +2)]
  - Catania, Celestial Trooper: Tailwind - If AS ≥ foe's AS+5, grants Atk+4, Crit+15 during combat. [condition: AS >= foe AS+5 + stat block]
  - Alexandra, Celestial Trooper: Silver Wingspan - After combat, restores 12 HP to unit. [effect 9 (heal 12) after combat]
  - Tobias, Great Knight: Ironclad Vanguard - Reduces Wt of unit's equipment to 50%. [effect 29 (equipment weight 50%)]
  - Lysander, Great Knight: Unicorn's Horn - If unit attacks first, grants Atk+3, Shld+5 during combat. [condition: attacks first + stat block]
  - Klapka, Great Knight: Marshal's Composure - Reduces damage to 75% when attacked. [effect 25 (damage taken x0.75)]
  - Ursula, Dancer: Shrewd Bargain - If unit's hit % ≥ 80, grants Atk+4 when attacking. [condition: hit % >= 80 + stat]
  - Leda, Dancer: Castanet Counter - Grants Hit/Crit+15 when making a follow-up. [condition: follow-up attack + stat block]
  - Maria (Mahna), Dancer: Stage Poise - If unit's HP ≥ 50%, grants Avo+20, Crit+10 during combat. [condition: own HP >= 50% + stat block]
  - Ludia, Orichaldia: Golden Flurry - Multiplies damage by 1.3 when attacking. Trigger % = Spd. [effect 25 (damage x1.3), Spd %]
  - Io, Orichaldia: Rocinan's Courage - If foe is effective against unit, grants Shld+6, Avo+20 to unit during combat. [condition: foe is effective + stat block]
  - Creek, Orichaldia: Sure-Footed Steed - [Cavalry] Applies -2 to movement cost for terrain. Grants Ddg+15. [effect 27 (terrain cost -2) + stat]
  - Cai, Caladrius: Red-Wing Vanguard - Grants Spd+2, Avo+10 to allies within 2 spaces. [ally aura with its own stat block]
  - Nydine, Caladrius: Twin Tomes - Multiplies white magic uses by 2. [effect 4 (white magic uses x2)]
  - Dietrich, Swordmaster: Beast's Second Fang - If unit attacks first, unit's follow-up occurs before foe's counter. Trigger % = Spd. [granted effect: follow-up before counter, Spd %]
  - Guzran, Swordmaster: Desert Bloodlust - Grants Atk+4, Crit+15 during combat against an adjacent foe. [condition: adjacent foe + stat block]
  - Talimun, Trickster: Hero's Fortune - After defeating a foe, restores 15 HP to unit. [effect 9 (heal 15) on kill]
  - Anna, Trickster: Thrifty Trader - During combat, reduces weapon durability cost to 0. Trigger % = Lck. [granted effect: no durability cost, Lck %]
  - Olympia, Wiseman: Stolen Voice - If unit's magic attack hits, inflicts Silence on foe. Trigger % = Lck ÷ 2. [status on hit: Silence]
  - Sofia, Wiseman: Bottomless Satchel - When healing an ally with magic, reduces magic cost to 0. Trigger % = Res. [granted effect: no magic cost, Res %]
  - Eshmel, The Trident: Trident's Reach - In enemy's phase, unit attacks first during combat. Trigger % = Cha. [granted effect: attack first on enemy phase, Cha %]
  - Aurora, The Trident: Starlit Riposte - If foe attacks first, unit makes a follow-up regardless of AS. Trigger % = Lck. [granted effect: guaranteed follow-up, Lck %]
  - Troy, War Monk: Forest Fist - [Infantry] If unit is on favorable terrain, grants Atk+6, Avo+20 during combat. [condition: favourable terrain + stat block]
  - Yang Jie, War Monk: Drunken Vigor - When attacking with gauntlets, unit recovers HP equal to half the damage dealt. Trigger % = Lck. [effect 22 (absorb 50%), gauntlets]
  - Long, War Monk: Flowing Stance - [Infantry] If foe uses a bow or magic, grants Avo+20, Shld+4 to unit during combat. [condition: foe uses bow or magic + stat block]
  - Fortuna, The Apsara: Wheel of Fortune - Halves foe's Hit during combat. Trigger % = Cha. [foe stat multiplier (Hit x0.5), Cha %]
  - Kalla, The Apsara: Huntress's Arrowhead - Multiplies damage by 1.5 when attacking with a bow. Trigger % = Dex ÷ 2. [effect 25 (damage x1.5, bow)]
  - Jurah, The Avatar: Frozen Veil - Unit takes half damage when attacked with a physical attack. Trigger % = Res. [effect 25 (damage taken x0.5, physical), Res %]
  - Smyrnos, The Avatar: Sovereign Spell - When attacking with magic, unit makes a follow-up regardless of AS. Trigger % = Mag ÷ 2. [granted effect: guaranteed follow-up, magic]
  - Credna, The Eternal: Smith's Precision - Grants Atk+5, Crit+10 when attacking with a combat art. [condition: using a combat art + stat block]
  - Tahonia, The Eternal: Python Frame - Grants Bld+6, Str+2. [effect 21 (Bld +6) + stat]
  - Inyoni, Bow Adept: Long-Range Duel - [Infantry] Grants Atk+4, Avo+20 during combat against a foe 3+ spaces away. [condition: foe 3+ spaces away + stat block]
  - Aswan, Bow Adept: Royal Decree - If unit and foe cannot make a follow-up, grants Atk+6, Crit+10 to unit during combat. [condition: nobody can follow up + stat block]
  - Cleobulus, Ovate: Withering Words - Inflicts Res-5, Avo-10 on foes within 2 spaces. [foe aura with its own stat block]
  - Myson, Ovate: Leaden Hex - Inflicts Spd-4, Hit-10 on foes within 2 spaces. [foe aura with its own stat block]
  - Orchel, Blacksmith: Tempered Plating - Unit takes half damage when attacked with a magical attack. Trigger % = Def. [effect 25 (damage taken x0.5, magic), Def %]
  - Seteth, Seere: Bishop's Blessing - When healing an ally with magic, restores +15 HP. [effect 9 (healing +15)]
  - Theodora, Elephant Rider: Queen's Howdah - [Cavalry] If unit is an elephant rider, grants +2 uses to Staggering Blows. [effect 40 (Staggering Blow uses +2)]
  - Bonaventure, Valkyrium: Strategist's Spark - Multiplies black magic and white magic uses by 2. [effect 4 (all magic uses x2)]
  - Fianna, Badhbh Cath: Raven's Omen - If unit's magic attack hits, inflicts Confusion on foe. Trigger % = Mag ÷ 2. [status on hit: Confusion]
  - Sirocco, High Savant: Muse's Aim - When attacking with magic, grants Hit+15, Avo+15 during combat. [condition: using magic + stat block]
  - Anatolia, Awakened: Meridian Breath - At start of unit's phase, restores a little HP to unit. [effect 10 (regeneration at phase start)]
  - Mars, The Blade: War God's Tempo - If unit's HP = 100%, grants Atk+6, Crit+15 during combat. [condition: own HP = 100% + stat block]
  - Benditz, Charioteer: Scythed Wheels - If unit is effective against foe, grants Atk+5, Hit+20 during combat. [condition: unit is effective + stat block]
  - Gladius, Shido: Stand Ready - If foe attacks first, grants Atk+4, Crit+15 to unit during combat. [condition: foe attacks first + stat block]

## Class abilities: 22 redone, no EXP skill (2026-11-26, untested)
- Checked every class ability against that unit's own personal, level-up and hidden skills (Skill ideas tab). 21 repeated
  an effect or condition the unit already had (e.g. Theodora +Staggering Blow uses vs Elephant Rush, Nezha attacks-first
  AS vs Wind-Fire Wheels, Troy favourable terrain vs Sage of the Forests, Fabio status on magic hit vs Vivisection) and
  were replaced; Mu's bonus-EXP ability was removed on request. Rebuilt from the pre-ability backups with the revised spec.
- New ones:
  - Mu, Battlemaster: Venom Fist - If foe is Poisoned, grants Atk+5, Crit+15 during combat. [condition: foe is Poisoned + stat block]
  - Nezha, Battlemaster: Blazing Pursuit - If foe is damaged, grants Atk+4, Avo+15 during combat. [condition: foe damaged + stat block]
  - Tialla, Druid: Field Tactician - Unit can equip +3 combat arts. [effect 5 (combat art slots +3)]
  - Dante, Druid: Endless Script - When using magic, reduces magic cost to 0 during combat. Trigger % = Cha. [granted effect: no magic cost, Cha %]
  - Fabio, Druid: Anatomist's Cut - When attacking with magic, unit recovers HP equal to half the damage dealt. Trigger % = Mag ÷ 2. [effect 22 (absorb 50%), magic]
  - Esmeralda, Sentinel: Sea-Tyrant's Might - Multiplies damage by 1.3 when attacking. Trigger % = Str. [effect 25 (damage x1.3), Str %]
  - Ninae, Sentinel: Spirit Breath - At start of unit's phase, restores a little HP to unit. [effect 10 (regeneration at phase start)]
  - Sha Lan, Sentinel: Elder Sister's Ward - Reduces damage to 60% when attacked with a magical attack. [effect 25 (damage taken x0.6, magic)]
  - Peter, Bow Knight: Zeroed In - If unit attacks first, grants Atk+4, Crit+10 during combat. [condition: attacks first + stat block]
  - Kiroc, Bow Knight: Raider's Snare - If unit's attack hits, inflicts Slow on foe. Trigger % = Dex ÷ 2. [status on hit: Slow]
  - Gaitz, Bau Lord: Cliffside Fang - If foe's HP ≤ 50%, grants Atk+5, Crit+20 during combat. [condition: foe HP <= 50% + stat block]
  - Zarcone, Bau Lord: Vulture's Dive - Multiplies damage by 1.5 when attacking with an axe. Trigger % = Str ÷ 2. [effect 25 (damage x1.5, axe)]
  - Catania, Celestial Trooper: Tailwind - If foe uses a bow, grants Avo+30, Ddg+20 to unit during combat. [condition: foe uses a bow + stat block]
  - Lysander, Great Knight: Unicorn's Horn - Attacks are effective vs. cavalry. [effect 1 (effective vs cavalry)]
  - Troy, War Monk: Hawk-Breaker Fist - If unit is effective against foe, grants Hit+20, Crit+15 during combat. [condition: unit is effective + stat block]
  - Yang Jie, War Monk: Drunken Sway - [Infantry] If foe uses a bow or magic, grants Avo+25, Crit+10 to unit during combat. [condition: foe uses bow or magic + stat block]
  - Long, War Monk: Master's Guidance - Grants Hit+10, Avo+10 to allies within 2 spaces. [ally aura with its own stat block]
  - Jurah, The Avatar: Frozen Veil - If unit's magic attack hits, inflicts Immobilize on foe. Trigger % = Mag ÷ 2. [status on hit: Immobilize]
  - Theodora, Elephant Rider: Queen's Presence - Grants Crit+10, Ddg+10 to allies within 2 spaces. [ally aura with its own stat block]
  - Sirocco, High Savant: Muse's Aim - When attacking with magic, grants Hit+15, Crit+10 during combat. [condition: using magic + stat block]
  - Anatolia, Awakened: Meridian Strike - Multiplies damage by 1.5 when attacking with gauntlets. Trigger % = Spd ÷ 2. [effect 25 (damage x1.5, gauntlets)]
  - Benditz, Charioteer: Scythed Wheels - Grants Avo+15, Crit+15 during combat with a foe 2+ spaces away. [condition: foe 2+ spaces away + stat block]

## Class abilities v3: two-part, no shared pairs (2026-11-26, untested) - replaces the two sections above
- Each of the 77 class abilities now combines two different mechanics; no two units have the same pair, none is a plain
  stat bonus, none gives EXP. 53 mechanics are in use (effect ids 1/3/4/5/9/10/21/22/23/25/26/27/29/32/39/50, granted
  effects: guaranteed follow-up, follow-up before counter, attack first, no counter, foe cannot follow up, foe cannot
  crit, sure hit, sure dodge, ignore terrain, counter at any range, no durability, no magic cost; status on hit: Slow,
  Silence, Confusion; timed buffs: on kill / after combat, for the map / until next phase / next combat; ally and foe auras).
- Parts were checked against each unit's own personal, level-up and hidden skills (and Gladius / Cleobulus / Myson
  learnsets) so a part does not repeat a mechanic the unit already has.
- Skill.bin: per unit SID_FW_ucls_<person> (part A; 種類 11, 表示 12 = visible class skill with name, icon, description of
  both parts) + SID_[e]FW_ucls_<person> (part B engine row; 種類 0, 表示 4 like the game's [非表示] rows) + '[h]' helper rows
  for auras / timed buffs / move-after-combat (176 rows in all). Both rows are in Person 強制スキル and both require the
  designated-class marker. Built from the pre-ability backups: p1rec/build_unit_class_abilities3.py, spec ucls3_spec.py.
- List:
  - Bertrand, Battlemaster: Headsman's Finish - Criticals deal +15 damage. Attacks are effective vs. armored.
  - Maxim, Battlemaster: Duelist's Read - Restores 10 HP on avoiding an attack. Attacking first, foe cannot counter (Spd %).
  - Mikaela, Battlemaster: Red Harvest - Recovers a third of damage dealt (Str %). Defeating a foe grants Atk+6 for the next combat.
  - Simon, Battlemaster: Gambler's Edge - Damage x2 when attacking (Lck ÷ 2 %). Restores 10 HP after defeating a foe.
  - Mu, Battlemaster: Beast Tamer's Grit - Attacks are effective vs. beasts. Defeating a foe grants Def+2 for the map (max +10).
  - Nezha, Battlemaster: Blazing Pursuit - Ignores foe's terrain bonuses. Attacks always hit (Spd ÷ 2 %).
  - Halvin, Battlemaster: Tumbler's Exit - [Infantry] Can move 3 spaces after combat. Defeating a foe grants Crit+20 for the next combat.
  - Noctula, Battlemaster: Crowd's Roar - Can counter at any range (Spd %). Restores 5 HP when unit's attack hits.
  - Majide, Battlemaster: Berserker's Feast - Bld+6. Restores 6 HP when unit's attack hits.
  - Castor, Battlemaster: Veteran's Banner - Allies within 2 spaces get Atk+3. Attacks first on enemy phase (Spd %).
  - Goliath, Castle Knight: Colossus Smash - Attacks deal at least 10 damage. Foe cannot make a follow-up (Def %).
  - Buccar, Castle Knight: Shield Captain - After combat, Shld+5 until next phase. Allies within 2 spaces get Ddg+15.
  - Dadao, Castle Knight: Immovable Blade - Physical damage taken reduced to 70%. Restores 12 HP after defeating a foe.
  - Jasmine, Castle Knight: Palma Bulwark - Restores 15 HP after combat (Def %). Foe cannot make a critical.
  - Centurio, Castle Knight: Legion Shield - Survives a lethal hit with 1 HP (Def %). Gambit uses +1.
  - Tialla, Druid: Field Tactician - Foes within 2 spaces get Res-4. Can equip +2 combat arts.
  - Dante, Druid: Endless Script - Halves foe's Hit (Cha %). Restores a little HP at start of phase.
  - Fabio, Druid: Anatomist's Cut - Recovers half of magic damage dealt (Mag ÷ 2 %). Criticals deal +10 damage.
  - Hong Hua, Druid: Crimson Requiem - Magic hits inflict Slow (Mag ÷ 2 %). Magic damage taken reduced to 70%.
  - Ultand, Sentinel: Shepherd's Mercy - Healing magic Rng+1. Restores a little HP at start of phase.
  - Esmeralda, Sentinel: Sea-Tyrant's Might - After combat, Str+1 for the map (max +5). Attacks are effective vs. flying.
  - Ninae, Sentinel: Spirit Breath - Attacks are effective vs. undead. Restores 10 HP after combat.
  - Sha Lan, Sentinel: Elder Sister's Ward - Magic damage taken reduced to 60%. Healing magic restores +10 HP.
  - Peter, Bow Knight: Zeroed In - Attacks always hit (Dex ÷ 2 %). Criticals deal +10 damage.
  - Lilian, Bow Knight: Unseen Arrow - Attacking first, foe cannot counter (Dex %). Hits inflict Slow (Dex ÷ 2 %).
  - Kiroc, Bow Knight: Raider's Snare - Hits inflict Slow (Dex ÷ 2 %). Physical damage taken reduced to 80%.
  - Gaitz, Bau Lord: Cliffside Fang - Attacks are effective vs. dragons. Defeating a foe grants Atk+5 for the next combat.
  - Zarcone, Bau Lord: Vulture's Dive - Defeating a foe grants Dex+2 for the map (max +10). Attacks are effective vs. flying.
  - Nathan, Bau Lord: Red Bau's Dive - Damage x1.5 when attacking with a spear (Str ÷ 2 %). Attacks are effective vs. cavalry.
  - Diego, Shadow Seeker: Shadow Feint - Hits inflict Confusion (Dex ÷ 2 %). Ignores foe's terrain bonuses.
  - Peppe, Shadow Seeker: King's Road - Terrain movement cost -2. Foe's attacks always miss (Lck ÷ 2 %).
  - Nuzzuo, Shadow Seeker: Desert Ghost - Weapon durability is not used (Lck %). Criticals deal +12 damage.
  - Loretta, Celestial Trooper: Sky Drill - Can equip +2 combat arts. Restores 8 HP on avoiding an attack.
  - Catania, Celestial Trooper: Tailwind - Attacks always hit (Spd ÷ 2 %). Magic damage taken reduced to 80%.
  - Alexandra, Celestial Trooper: Silver Wingspan - Attacks first on enemy phase (Spd %). Restores a little HP at start of phase.
  - Tobias, Great Knight: Ironclad Vanguard - Equipment Wt reduced to 50%. Attacks deal at least 8 damage.
  - Lysander, Great Knight: Unicorn's Horn - Attacks are effective vs. cavalry. Foe cannot make a follow-up (Def %).
  - Klapka, Great Knight: Marshal's Composure - Gambit uses +2. Foe cannot make a critical.
  - Ursula, Dancer: Shrewd Bargain - Defeating a foe grants Crit+25 for the next combat. Weapon durability is not used (Lck %).
  - Leda, Dancer: Castanet Counter - Restores 10 HP on avoiding an attack. Can counter at any range (Spd %).
  - Maria (Mahna), Dancer: Stage Poise - After combat, Avo+15 until next phase. Hits inflict Silence (Cha ÷ 2 %).
  - Ludia, Orichaldia: Golden Flurry - Damage x1.3 when attacking (Spd %). Terrain movement cost -2.
  - Io, Orichaldia: Rocinan's Courage - Survives a lethal hit with 1 HP (Lck %). Attacks are effective vs. dragons.
  - Creek, Orichaldia: Sure-Footed Steed - Mov+1. After combat, Spd+1 for the map (max +5).
  - Cai, Caladrius: Red-Wing Vanguard - Allies within 2 spaces get Spd+2. Healing magic restores +8 HP.
  - Nydine, Caladrius: Twin Tomes - White magic uses x2. Healing magic Rng+1.
  - Dietrich, Swordmaster: Beast's Second Fang - Attacking first, follows up before the counter (Spd %). Restores 5 HP when unit's attack hits.
  - Guzran, Swordmaster: Desert Bloodlust - Damage x1.5 when attacking with a sword (Str ÷ 2 %). Ignores foe's terrain bonuses.
  - Talimun, Trickster: Hero's Fortune - Restores 15 HP after defeating a foe. Halves foe's Hit (Lck %).
  - Anna, Trickster: Thrifty Trader - Weapon durability is not used (Lck %). Terrain movement cost -1.
  - Olympia, Wiseman: Stolen Voice - Magic hits inflict Silence (Lck ÷ 2 %). Restores 8 HP after combat.
  - Sofia, Wiseman: Bottomless Satchel - Healing magic uses are not spent (Res %). Survives a lethal hit with 1 HP (Lck %).
  - Eshmel, The Trident: Trident's Reach - Attacks first on enemy phase (Cha %). Defeating a foe grants Cha+2 for the map (max +10).
  - Aurora, The Trident: Starlit Riposte - Can counter at any range (Lck %). Foe cannot make a follow-up (Def %).
  - Troy, War Monk: Hawk-Breaker Fist - Guaranteed follow-up with gauntlets (Spd ÷ 2 %). Healing magic restores +8 HP.
  - Yang Jie, War Monk: Drunken Sway - Healing magic uses are not spent (Lck %). Bld+4.
  - Long, War Monk: Master's Guidance - Allies within 2 spaces get Hit+10. Restores a little HP at start of phase.
  - Fortuna, The Apsara: Wheel of Fortune - Foe's attacks always miss (Lck ÷ 2 %). Restores 10 HP after combat.
  - Kalla, The Apsara: Huntress's Arrowhead - Bow Rng+1. After combat, Dex+1 for the map (max +5).
  - Jurah, The Avatar: Frozen Veil - Healing magic uses are not spent (Res %). Foes within 2 spaces get Spd-3.
  - Smyrnos, The Avatar: Sovereign Spell - Guaranteed follow-up with magic (Mag ÷ 2 %). Foes within 2 spaces get Res-3.
  - Credna, The Eternal: Smith's Precision - Attacks deal at least 8 damage. Attacks are effective vs. armored.
  - Tahonia, The Eternal: Python Frame - Bld+6. After combat, Shld+4 until next phase.
  - Inyoni, Bow Adept: Long-Range Duel - Attacks are effective vs. armored. Attacks always hit (Dex ÷ 2 %).
  - Aswan, Bow Adept: Royal Decree - Attacks are effective vs. dragons. Attacking first, foe cannot counter (Dex %).
  - Cleobulus, Ovate: Withering Words - Magic hits inflict Silence (Mag ÷ 2 %). Survives a lethal hit with 1 HP (Lck %).
  - Myson, Ovate: Leaden Hex - Magic hits inflict Confusion (Mag ÷ 2 %). Restores 8 HP after defeating a foe.
  - Orchel, Blacksmith: Tempered Plating - Foe cannot make a critical. Weapon durability is not used (Def %).
  - Seteth, Seere: Bishop's Blessing - Healing magic restores +12 HP. Attacks are effective vs. undead.
  - Theodora, Elephant Rider: Queen's Presence - Max HP+15. Attacks are effective vs. cavalry.
  - Bonaventure, Valkyrium: Strategist's Spark - Black and white magic uses x2. Gambit uses +1.
  - Fianna, Badhbh Cath: Raven's Omen - Magic hits inflict Confusion (Mag ÷ 2 %). Restores 8 HP on avoiding an attack.
  - Sirocco, High Savant: Muse's Aim - Attacking first, follows up before the counter (Spd %). Ignores foe's terrain bonuses.
  - Anatolia, Awakened: Meridian Strike - Damage x1.5 when attacking with gauntlets (Spd ÷ 2 %). Magic damage taken reduced to 70%.
  - Mars, The Blade: War God's Tempo - Can counter at any range (Dex %). Physical damage taken reduced to 80%.
  - Benditz, Charioteer: Scythed Wheels - Attacks are effective vs. cavalry. Attacks always hit (Dex ÷ 2 %).
  - Gladius, Shido: Stand Ready - Foe cannot make a follow-up (Def %). After combat, Atk+4 until next phase.

## Class abilities v4: pairs approved one by one by the user (2026-11-26, untested) - replaces the v3 list above
- Same build as v3 (two-part: visible class row + engine row, both gated by the designated-class marker), but every pair
  was reviewed with the user unit by unit; 60 of 77 were changed, many to character-themed pairs. Names updated to match.
- New part: Anatolia gains 1 extra Blaze Gauge when attacking (Mag %) - a copy of SID_天門 (効果 33 adds to the gauge;
  効果 34 sets it) with a Trigger % slot. Correction to an older note: adding to the gauge IS possible via 効果 33.
- Dante and Anna both pair 'halve foe's Hit' with 'stat on kill for the map' (Cha vs Lck) - both chosen by the user.
- List:
  - Bertrand, Battlemaster: Headsman's Finish - Criticals deal +15 damage. Attacks are effective vs. armored.
  - Maxim, Battlemaster: Duelist's Read - Defeating a foe grants Avo+30 for the next combat. Attacking first, foe cannot counter (Spd %).
  - Mikaela, Battlemaster: Red Harvest - Recovers a third of damage dealt (Str %). Attacks deal at least 8 damage.
  - Simon, Battlemaster: Gambler's Edge - Damage x2 when attacking (Lck ÷ 2 %). Weapon durability is not used (Lck %).
  - Mu, Battlemaster: Beast Tamer's Grit - Attacks are effective vs. beasts. Can counter at any range (Spd %).
  - Nezha, Battlemaster: Blazing Pursuit - Ignores foe's terrain bonuses. Terrain movement cost -2.
  - Halvin, Battlemaster: Tumbler's Exit - [Infantry] Can move 3 spaces after combat. Defeating a foe grants Crit+20 for the next combat.
  - Noctula, Battlemaster: Crowd's Roar - Hits inflict Confusion (Spd ÷ 2 %). Foe's attacks always miss (Spd ÷ 2 %).
  - Majide, Battlemaster: Berserker's Feast - Bld+6. Restores 6 HP when unit's attack hits.
  - Castor, Battlemaster: Veteran's Banner - Allies within 2 spaces get Atk+3. Survives a lethal hit with 1 HP (Def %).
  - Goliath, Castle Knight: Colossus Smash - Attacks deal at least 10 damage. Foe cannot make a critical.
  - Buccar, Castle Knight: Shield Captain - After combat, Shld+5 until next phase. Allies within 2 spaces get Ddg+15.
  - Dadao, Castle Knight: Immovable Blade - Allies within 2 spaces get Shld+3. Attacks always hit (Str ÷ 2 %).
  - Jasmine, Castle Knight: Palma Bulwark - Restores 15 HP after combat (Def %). Attacks are effective vs. cavalry.
  - Centurio, Castle Knight: Legion Shield - Magic damage taken reduced to 70%. Gambit uses +1.
  - Tialla, Druid: Field Tactician - Foes within 2 spaces get Res-4. Gambit uses +1.
  - Dante, Druid: Endless Script - Halves foe's Hit (Cha %). Defeating a foe grants Cha+2 for the map (max +10).
  - Fabio, Druid: Anatomist's Cut - Attacks deal at least 8 damage. Criticals deal +10 damage.
  - Hong Hua, Druid: Crimson Requiem - Magic hits inflict Slow (Mag ÷ 2 %). Survives a lethal hit with 1 HP (Lck %).
  - Ultand, Sentinel: Shepherd's Mercy - Healing magic Rng+1. Restores a little HP at start of phase.
  - Esmeralda, Sentinel: Sea-Tyrant's Might - Restores 12 HP after defeating a foe. Attacks are effective vs. flying.
  - Ninae, Sentinel: Spirit Breath - Attacks are effective vs. undead. Healing magic restores +10 HP.
  - Sha Lan, Sentinel: Elder Sister's Ward - Healing magic uses are not spent (Res %). Foe cannot make a follow-up (Def %).
  - Peter, Bow Knight: Piercing Shot - Attacks are effective vs. armored. Weapon durability is not used (Dex %).
  - Lilian, Bow Knight: Unseen Arrow - Attacking first, foe cannot counter (Dex %). Hits inflict Slow (Dex ÷ 2 %).
  - Kiroc, Bow Knight: Raider's Advance - Ignores foe's terrain bonuses. Physical damage taken reduced to 80%.
  - Gaitz, Bau Lord: Cliffside Fang - Attacks are effective vs. dragons. Defeating a foe grants Atk+5 for the next combat.
  - Zarcone, Bau Lord: Vulture's Dive - Damage x1.5 when attacking with an axe (Str ÷ 2 %). Attacks are effective vs. flying.
  - Nathan, Bau Lord: Red Bau's Dive - Attacks are effective vs. cavalry. Foe cannot make a follow-up (Def %).
  - Diego, Shadow Seeker: Shadow Feint - Hits inflict Confusion (Dex ÷ 2 %). Attacking first, follows up before the counter (Spd %).
  - Peppe, Shadow Seeker: King's Road - Terrain movement cost -2. Foe's attacks always miss (Lck ÷ 2 %).
  - Nuzzuo, Shadow Seeker: Desert Ghost - Hits inflict Silence (Spd ÷ 2 %). Terrain movement cost -2.
  - Loretta, Celestial Trooper: Sky Drill - Can equip +2 combat arts. Restores a little HP at start of phase.
  - Catania, Celestial Trooper: Gathering Gale - After combat, Spd+1 for the map (max +5). Mov+1.
  - Alexandra, Celestial Trooper: Bucephalus's Charge - Attacking first, foe cannot counter (Spd %). Restores 10 HP after combat.
  - Tobias, Great Knight: Arts Master - Can equip +2 combat arts. Weapon durability is not used (Str %).
  - Lysander, Great Knight: Unstoppable - Attacks always hit (Spd ÷ 2 %). Foe cannot make a critical.
  - Klapka, Great Knight: Field Marshal - Gambit uses +2. Allies within 2 spaces get Hit+10.
  - Ursula, Dancer: Quartermaster - Weapon durability is not used (Lck %). Equipment Wt reduced to 50%.
  - Leda, Dancer: Crowd's Darling - Defeating a foe grants Cha+2 for the map (max +10). Hits inflict Confusion (Cha ÷ 2 %).
  - Maria (Mahna), Dancer: Diva - Can equip +2 combat arts. Foe's attacks always miss (Cha ÷ 2 %).
  - Ludia, Orichaldia: Golden Flurry - Damage x1.3 when attacking (Spd %). Terrain movement cost -2.
  - Io, Orichaldia: Fool's Luck - Foe's attacks always miss (Lck ÷ 2 %). Attacks always hit (Lck ÷ 2 %).
  - Creek, Orichaldia: Sure-Footed Steed - Terrain movement cost -2. Foe cannot make a critical.
  - Cai, Caladrius: Flame Warden - Attacks are effective vs. undead. Magic damage taken reduced to 70%.
  - Nydine, Caladrius: Twin Tomes - Attacks always hit (Mag %). White magic uses x2.
  - Dietrich, Swordmaster: Lone Wolf - Can counter at any range (Dex %). Foe's attacks always miss (Spd ÷ 2 %).
  - Guzran, Swordmaster: On a Roll - Criticals deal +15 damage. Defeating a foe grants Atk+6 for the next combat.
  - Talimun, Trickster: Trick up the Sleeve - Hits inflict Silence (Lck ÷ 2 %). Weapon durability is not used (Lck %).
  - Anna, Trickster: Profit Margin - Defeating a foe grants Lck+2 for the map (max +10). Halves foe's Hit (Lck %).
  - Olympia, Wiseman: Upstage - Magic hits inflict Confusion (Cha ÷ 2 %). Survives a lethal hit with 1 HP (Cha %).
  - Sofia, Wiseman: Careful Nurse - Healing magic uses are not spent (Res %). Foe cannot make a critical.
  - Eshmel, The Trident: Radiance - Attacks first on enemy phase (Cha %). Allies within 2 spaces get Res+3.
  - Aurora, The Trident: Star Shield - Physical damage taken reduced to 80%. Restores a little HP at start of phase.
  - Troy, War Monk: Forest Hermit - Terrain movement cost -2. Healing magic restores +8 HP.
  - Yang Jie, War Monk: Drunken Fist - Healing magic uses are not spent (Lck %). Foe's attacks always miss (Lck ÷ 2 %).
  - Long, War Monk: Iron Palm - Attacks deal at least 8 damage. Foe cannot make a follow-up (Spd %).
  - Fortuna, The Apsara: Time Slip - Attacks first on enemy phase (Spd %). Attacking first, follows up before the counter (Spd %).
  - Kalla, The Apsara: Huntress's Arrowhead - Bow Rng+1. After combat, Dex+1 for the map (max +5).
  - Jurah, The Avatar: Glacier - Foes within 2 spaces get Spd-3. Foe cannot make a follow-up (Res %).
  - Smyrnos, The Avatar: Archmage - Attacks first on enemy phase (Mag %). Guaranteed follow-up with magic (Mag ÷ 2 %).
  - Credna, The Eternal: Forge Hammer - Attacks are effective vs. armored. Equipment Wt reduced to 50%.
  - Tahonia, The Eternal: Coiled Strike - Can counter at any range (Str %). Criticals deal +12 damage.
  - Inyoni, Bow Adept: Heavy Draw - Damage x1.5 when attacking with a bow (Str ÷ 2 %). Attacks deal at least 8 damage.
  - Aswan, Bow Adept: Queen's Command - Gambit uses +1. Attacking first, foe cannot counter (Dex %).
  - Cleobulus, Ovate: Stern Lecture - Magic hits inflict Silence (Mag ÷ 2 %). Foe cannot make a critical.
  - Myson, Ovate: Sage's Riddle - Magic hits inflict Confusion (Mag ÷ 2 %). Halves foe's Hit (Mag %).
  - Orchel, Blacksmith: Divinium Plating - Physical damage taken reduced to 80%. Magic damage taken reduced to 80%.
  - Seteth, Seere: Bishop's Blessing - Healing magic restores +12 HP. Healing magic Rng+1.
  - Theodora, Elephant Rider: Elephant's Weight - Attacks first on enemy phase (Def %). Bld+5.
  - Bonaventure, Valkyrium: Supply Line - Black and white magic uses x2. Restores a little HP at start of phase.
  - Fianna, Badhbh Cath: Raven's Shadow - Halves foe's Hit (Mag %). Restores 8 HP on avoiding an attack.
  - Sirocco, High Savant: Whirlwind - Guaranteed follow-up with magic (Mag ÷ 2 %). Ignores foe's terrain bonuses.
  - Anatolia, Awakened: Meridian Flame - When attacking, gains 1 extra Blaze Gauge (Mag %). Allies within 2 spaces get Avo+10.
  - Mars, The Blade: War God's Tempo - Can counter at any range (Dex %). Physical damage taken reduced to 80%.
  - Benditz, Charioteer: Rolling Fortress - Foe cannot make a critical. Can counter at any range (Dex %).
  - Gladius, Shido: Gladiator's Finish - Criticals deal +12 damage. Restores 10 HP after defeating a foe.

## Counter at any range: melee swing at any distance (AnimSet.bin, 2026-11-26, untested)
- For the melee units with the "can counter at any range" class part (Dietrich, Mu, Tahonia; Mars already had sword
  range 1-2), the ranged attack slot now points at the range-1 clip, so a counter from 2+ spaces plays the normal swing /
  punch. Benditz (bow) untouched.
  - AB_019MA_W1 (Dietrich's own sword row): AttackR = AB_019MA_W1_Attack1; AttackM1/M2/M3/MC = his Attack1/2/3/C clips
    (so a magic sword in his hands also plays the melee swing).
  - AB_414FA_W5 (The Eternal, female gauntlets = Tahonia) and AB_378FA_W5 (Battlemaster, female gauntlets = Mu, also
    Noctula): AttackR = AB_999FA_W5_Attack3 (the advanced-class punch). Magic slots left alone. Side effect: thrown-ring
    gauntlets on these rows punch instead of throwing; gun gauntlets keep their own rows.
- Correction to the Mars range-2 fix of 2026-11-23: those rows had AttackR / AttackM* = "&Attack1" etc., which means
  "<row>_Attack1"; class and weapon rows have no clip of their own under that name (they inherit the generic ones), so
  the reference may have pointed at nothing. Now explicit clip names: AB_420MA/FA_W1 and AB_W20MA/FA/MC/FC_W1 ->
  AB_998<body>_W1_Attack1/Attack2, AB_999<body>_W1 third hit, the row's own or the 998 AttackC; AB_420 SpecialMC cleared.
- Which slot the game uses for a counter granted by SID_射程無視 at 2+ spaces is not known (AttackR assumed).
- Backup: p1rec/AnimSet.before_anyrange.bin

## Counter at any range, correction: ring gauntlets keep their throw (2026-11-26, untested)
- Reverted: AB_414FA_W5 and AB_378FA_W5 AttackR (class-wide rows) are back to empty, so thrown rings (Qiankun Circle,
  Windfire Rings) throw again for everyone, Mu, Tahonia and Noctula included.
- Instead, unit-only: new AnimSet row AB_993FA_W5 (only AttackR = AB_999FA_W5_Attack3) and two AssetTable rows appended
  (both copies; the no-outfits pack gets them through make_exclude):
  [AID_ムウ, JID_バトルマスター, 格闘, !AID_乾坤圏, !AID_風火輪, !AID_サラマンダー, !AID_ツェルベロス, !AID_ブレイザブリク] and
  [AID_タホウニア, JID_ジ・エターナル, 格闘, same exclusions] -> AB_993FA_W5.
  So only Mu / Tahonia in their designated class with a non-ring, non-gun gauntlet punch on a ranged counter.
- Dietrich (own sword row) and Mars unchanged from the entry above.
- Backups: p1rec/AssetTable.before_anyrange.bin, p1rec/AssetTable_timeskip.before_anyrange.bin

## Tahonia's Part 1 Dagsion spot moved out of the tent (2026-11-26, untested)
- Hub_000.bin, キャラ_A1_1部 row タホウニア_FW (Tuesdays): (48.7, 44, 34.1), a Part 3 crowd position where Part 1 has a tent
  (right of the arena), -> (-13.7, 46, 93.1, facing 48.4) = Nathan's vanilla Wednesday spot. Nathan is only there on
  Wednesdays, and no other Part 1 placement (any route, chapter, month, side quest or free-roam spot) is within 5 of
  it; the nearest is Kiroc's Wednesday spot 2.0 away. Only those 16 bytes changed.
- A first attempt moved Bertrand's post-recruit spot instead (wrong unit); that was undone, he is back at
  (24.2, 47, 30.1).
- Backup: p1rec/Hub_000.before_bertent.bin

## Part 1 Dagsion: added recruits stand on the game's own character spots (2026-11-26, untested)
- Hub_000.bin, キャラ_A1_1部: 18 of my day rows now use the position + facing of a vanilla Part 1 named-character row
  that is tied to another weekday (copied 16 bytes each; nothing else changed):
  - Nathan's Wed spot (-13.7, 46, 93.1): Aswan Mon, Ursula Tue, Fabio Fri
  - Kiroc's Wed spot (-11.7, 46, 92.8): Bonaventure Thu, Anna Fri
  - Sirocco's Fri-night spot (124.3, 44, 36.1): Eshmel Mon, Hong Hua Wed, Klapka Sat
  - Alexandra's Fri-night spot (129.5, 44, 47.6): Long Tue, Troy Wed
  - Daitoh's Thu spot (124.9, 44, -1.9): Tahonia Tue, Sha Lan Sun
  - Sirocco's Wed-night spot (-118.3, 57, -40.4): Tobias Fri, Diego Sat
  - Dietrich's Tue spot (-36.5, 73, -188.5): Tialla Wed, Anatolia Sun
  - Theodora's Sun spot (-12.9, 59, -90.8): Peppe Thu.   Dante's Sat spot (-88.9, 56, -61.6): Orchel Sun
- Check run on the result: no added row is within 0.8 of any other Part 1 Dagsion character row (any route, chapter,
  month, side quest) unless both are limited to different weekdays. Cai's Saturday spot was rejected (his paralogue
  row stands there with no weekday limit).
- Not moved: the gods outside their temples, Centurio (already his vanilla spot), and the every-day rows (Maria,
  and Aurora / Castor / Bertrand after joining), which can't share a weekday-bound spot.
- Backup: p1rec/Hub_000.before_origspots.bin

## Weapon ranks back to the earliest state; Eshmel's hood back (2026-11-26, untested)
- Person.bin weapon / movement / command ranks (剣 … 指揮, 13 fields): every value raised by the "latest-join weapon
  ranks" step of 2026-11-24 is back to what it was before that step (= the game's base value for the unit): 134 values
  on 70 units, e.g. Cai Lance 7 -> 3, White 7 -> 2, Cavalry 7 -> 2; Nathan Lance 9 -> 7. Nothing else in the file changed.
  Not touched: Fortuna (her ranks were set before that step), Long (Brawl 7 / White 5 / Black 3 are his recruit design;
  the game's own Long has only Brawl 3), Eshmel. Still joining at level 1. Game data only, saves untouched.
  Backup: p1rec/Person.before_earlyranks.bin
- Variable.bin: AID_イシュマールフード and 進行_容姿変化_同期_イシュマールがフードの姿 conditions back to vanilla
  ([[0部, !3章, !…フードを脱ぐ], [1部], [2部]]): Eshmel is hooded in Parts 1 and 2 (and the prologue) and unhooded in Part 3.
  Same file in both packs. AssetTable hood rows were never changed. Backup: p1rec/Variable.before_hoodback.bin

## Eshmel gets the clear-data skip flag (2026-11-26, untested, at the user's request)
- Person.bin PID_イシュマール フラグ 39 -> 47 (bit 0x08): the clear-data store routine (main 0x8F9644) skips him, so a
  Part 1/2 army never writes him into its route roster and the Part 3 import can't bring in a second Eshmel.
- Not verified: the flag applies to every clear-data slot, including the Part 3 one. If the game relies on a stored
  Eshmel record anywhere (Part 3 start, clear-data screen, carry-over), he would be missing there. To undo: フラグ 39.
- Units with bit 0x08 now: Eshmel, Cleobulus, Myson (both vanilla). Cleared by earlier changes: the six gods,
  Centurio, Aswan, Anna, Gladius, Klapka, Tahonia.
- Backup: p1rec/Person.before_eshskip.bin

## Support x2 is now an optional folder (2026-11-26, untested)
- Mods/romfs/GameData/Variable.bin: the 55 support-gain values doubled on 2026-11-25 are back to the game's values
  (and their maximums back to 100 where they had been raised).
- New optional folder "Supports x2/Romfs/GameData/Variable.bin": the same Variable.bin with those 55 values doubled
  (a data patch like "Timeskip looks in Part 1", not an exefs code patch: the values are data the game reads in many
  places). Install it over the main Variable.bin to turn the feature on; leave it out to keep normal speed.
- The folder's file is regenerated from the main Variable.bin on every build (p1rec/build_support_folder.py, table in
  p1rec/supportx2.json, called by make_exclude.py), so it always carries every other Variable.bin change.
- Backup: p1rec/Variable.before_supportfolder.bin

## Weapon durability and Hard +10 levels are now optional folders (2026-11-26, untested)
- Asked for as exefs code patches; not practical: the game reads an item's durability inline in 222 places, and the Hard
  level bonus is a Variable.bin value (難易度_強化_レベル差) whose reader I could not locate. Both are optional data
  folders instead (same toggle, like "Supports x2").
- Mods/romfs/GameData/Item.bin: 耐久 of the 342 enhanced-weapon rows back to the game's values.
  "Weapons Last Longer/Romfs/GameData/Item.bin" = the same Item.bin with the raised values.
- Mods/romfs/GameData/Variable.bin: 難易度_強化_レベル差 10 -> 5 (the game's value).
  "Hard Enemies +10 Levels/Romfs/GameData/Variable.bin" = +10. Because "Supports x2" replaces the same file, there is
  also "Supports x2 + Hard Enemies +10 Levels" with both.
- All four option files are regenerated from the main files on every build (p1rec/build_support_folder.py; tables
  p1rec/supportx2.json, p1rec/durability_plus.json).
- Backups: p1rec/Item.before_durfolder.bin, p1rec/Variable.before_hardfolder.bin

## Four more deployment spots on every map; spots on impassable tiles repaired (2026-11-26, untested)
- Dispos (97 files: 68 maps + 29 *_Display twins): every player deployment group gets 4 extra normal (1x1) spots, appended
  to the group (copies of one of its empty spots with a new position). 83 groups on 68 maps. Skipped: guest-lord
  groups (PlGest*), single-spot groups (SC00_16, SC30_00 Player_Seo), and maps without deployment spots (route openings,
  prologue SC00_00-04/06, strongman duels, SL_01, random encounter maps).
- How a tile is checked (p1rec/../deploy/build.py): the map's terrain grid (Terrains/<name>.txt, limited to the chapter's
  submap rectangle, with its overrides) and Terrain.bin costs. A new spot must be ground every movement type can enter
  (plain, forest, desert, deep forest, shallows, rough), with nothing on the upper layer, not used by any unit row in the
  file (any army, any phase, large spots counted as 4 tiles), reachable on foot within 6 steps of the group's own spots,
  and no closer to an enemy than the group already is (capped at 4 tiles).
- Check of the existing data with the same grid: 5153 unit positions, all vanilla ones on valid ground except a few
  relative-offset rows. My earlier large-spot edits (2026-11-23) had moved spots onto impassable tiles; repaired:
  - SC11_04: Player: small spot (28, 7) (on TID_障害物) -> (29, 5)
  - SC11_06: Player_Kai: large spot (1, 17) (on TID_エリア外) -> (1, 14), Player_Kai: small spot (2, 19) (on TID_エリア外) -> (5, 19)
  - SC11_06: Player_Dit: large spot (1, 17) (on TID_エリア外) -> (6, 18), Player_Dit: small spot (2, 19) (on TID_エリア外) -> (6, 17)
  - SC11_06: Player_Anh: large spot (1, 17) (on TID_エリア外) -> (1, 11), Player_Anh: small spot (2, 19) (on TID_エリア外) -> (2, 18)
  - SC11_07: Player: large spot (16, 23) (on TID_低い壁) -> (17, 22)
  - SC11_09: Player_Kai: small spot (8, 18) (on TID_低い障害物) -> (6, 18)
  - SC11_09: Player_Tal: small spot (8, 18) (on TID_低い障害物) -> (10, 16)
  - SC11_09: Player_Led: small spot (8, 18) (on TID_低い障害物) -> (11, 19)
  - SC12_15: Player: small spot (1, 18) (on TID_エリア外) -> (1, 15)
  - SC13_09: Player: small spot (16, 2) (on TID_崖) -> (14, 2), Player: small spot (16, 1) (on TID_崖) -> (15, 1)
  - SC13_12: Player: small spot (10, 19) (on TID_制御装置_SC13_12) -> (8, 19)
  - SC14_06: Player_Led: small spot (4, 16) (on TID_構造物_軍神の雄姿) -> (1, 16), Player_Led: small spot (5, 16) (on TID_構造物_軍神の雄姿) -> (6, 17)
  - SC14_06: Player_Orh: small spot (4, 16) (on TID_構造物_軍神の雄姿) -> (3, 14), Player_Orh: small spot (5, 16) (on TID_構造物_軍神の雄姿) -> (4, 14), Player_Orh: small spot (4, 15) (on TID_構造物_軍神の雄姿) -> (4, 13)
  - SC14_06: Player_Anh: small spot (4, 16) (on TID_構造物_軍神の雄姿) -> (5, 19), Player_Anh: small spot (5, 16) (on TID_構造物_軍神の雄姿) -> (6, 18), Player_Anh: small spot (4, 15) (on TID_構造物_軍神の雄姿) -> (6, 19)
  - SC14_12: Player: small spot (10, 0) (on TID_エリア外) -> (8, 1), Player: small spot (11, 0) (on TID_エリア外) -> (11, 3), Player: small spot (9, 0) (on TID_エリア外) -> (7, 1)
  - SC14_13: Player: small spot (10, 19) (on TID_壁) -> (9, 18), Player: small spot (10, 18) (on TID_壁) -> (8, 18)
  - SC30_03: PlGestBel_Bel: large spot (28, 16) (on TID_低い障害物) -> (29, 17)
  - SC30_03: Pl02: small spot (28, 7) (on TID_低い障害物) -> (29, 9), Pl02: small spot (28, 8) (on TID_低い障害物) -> (28, 11)
  - SC30_07: Pl01: small spot (11, 18) (on TID_瓦礫) -> (8, 18)
  - SCXX_00: Player: large spot (24, 24) (on TID_建物) -> (25, 23)
  - SCXX_06: Player: small spot (19, 16) (on TID_海) -> (19, 15)
- *_Display files (not in the mod before) now carry the same empty-spot layout as their map.
- Not known: whether a map also caps the number of deployed units somewhere else (squad count, chapter data).
- Backup: p1rec/Dispos.before_extraspots/

## Undone: weapon durability and Hard +10 levels are built in again (2026-11-26)
- The optional folders "Weapons Last Longer", "Hard Enemies +10 Levels" and "Supports x2 + Hard Enemies +10 Levels"
  are removed. Mods/romfs/GameData/Item.bin and Variable.bin are byte-identical to the files from before that change
  (p1rec/Item.before_durfolder.bin, p1rec/Variable.before_hardfolder.bin): enhanced-weapon durability raised and Hard
  enemies +10 levels, always on.
- "Supports x2" stays an optional folder (separate, earlier request); its file now also carries Hard +10.

## "Supports x2" is now a real exefs code patch (2026-11-26, untested)
- Every support gain goes through one routine, the bond entry's add-points method (main 0x8EC500, vtable 0x1FE86C8 slot 2;
  found from the gift path 0x1026230 -> lookup 0x8EB480 -> virtual call). Patch: 0x8EC538 `mov w20,w1` -> branch to a
  stub in unused padding at 0x9FE404: `cmp w1,#0 ; lsl w20,w1,#1 ; csel w20,w20,w1,gt ; b 0x8EC53C`, i.e. the points
  are doubled when positive and left alone when negative. 5 records, no overlap with any other folder's records.
- "Supports x2" folder: now exefs/<build id>.ips (the Romfs/Variable.bin copy is gone). Mods/romfs Variable.bin keeps
  the game's support values. make_exclude.py no longer rebuilds an option file.
- Difference from the data version: it doubles every gain at the source, including any the 55 edited values did not
  cover; rank thresholds and the gift-reaction checks still use the undoubled numbers.

## Hard enemies +10 levels is now an exefs code patch (2026-11-26, untested)
- Mods/romfs/GameData/Variable.bin: 難易度_強化_レベル差 10 -> 5 (the game's value). Only that value changed.
- New folder "Hard Enemies +10 Levels/exefs": the two places that read that variable (index 43 of the variable table,
  via 0x9B0840: main 0x6D8520 in 0x6D8460 and 0x6D93C0 in 0x6D9300) get +5 added to the value just read: the branch
  after `ldr w1,[x0,#0x20]` (0x6D8544 -> 0x6D85D0, 0x6D93E4 -> 0x6D9470) goes through a stub `add w1,w1,#5 ; b <same
  target>` in unused padding. 6 records, no overlap with any other folder.
- Without the folder Hard enemies are +5 levels; with it +10. The Hard stat boost (Skill.bin) is unchanged, always on.
- Backup: p1rec/Variable.before_hardpatch.bin

## Ten small code patches from the variable scan (2026-11-26, untested)
- Method: the game looks its settings up by name (hash of the name, lookup 0x65CD00, value at +0x20). Each patch
  replaces the instruction that loads the value with a constant (`ldr wN,[x0,#0x20]` -> `mov wN,#value`), at every place
  the code reads that setting. One folder per feature, exefs/<build id>.ips, no overlap with any other folder.
  Tools: exefs/varpatch.py (site finder), exefs/build_varpatches.py.
  - Squads of 10: 部隊編成_人数 8 -> 10, 5 reads (0x97F4F4, 0x14DE750, 0x1556AB4, 0x175EDFC, 0x175F630).
  - World Map Move 5: Gmap_基本移動力 3 -> 5, 9 reads (two are `ldrsw x8` -> `mov x8,#5`).
  - Blade Power Pool 200: Gmap_刃鳴り_パワー_最大値 100 -> 200, 7 reads (three load it as a float:
    `ldr s0 ; scvtf s8,s0` -> `mov w16,#200 ; scvtf s8,w16`).
  - Blade Power Recharge 10: Gmap_刃鳴り_パワー_回復量_ターン 4 -> 10, 1 read (0x14E6598).
  - More Idle Events: Gmap_待機イベント_発生率 15 -> 40, 1 read (0x14F2D98).
  - Better Exploration Finds (0x154DB00): the roll is 0-99; below Bad = Bad, below Bad+Good = Good, else Perfect (the
    Perfect value itself is not used). Bad 25 -> 5 (0x154DBF0), Good 70 -> 55 (0x154DC2C) => Perfect 40%.
  - Bath Always Succeeds: the roll call at 0x1436EEC (`bl 0x6FCC90`, probability = 拠点_風呂_成功率) -> `mov w0,#1`.
  - Better Training Odds (0x94B040, weighted pick): best 10 -> 50 (0x94B15C), good 30 -> 35 (0x94B260), normal 60 -> 15
    (0x94B388). The separate "worst result" roll (0x94CB54) is untouched.
  - More Skirmishes: Gmap_勢力出現_最大 50 -> 80, 1 read (0x155F3EC).
  - Cheaper Merges: 費用_ユニットマージ因果値 300 -> 100, 6 reads (0x9E31A4, 0x9E3638, 0x9E3E20, 0x9E41C8, 0x9E4D70,
    0x9E5004).
- Not built: "skip deadlines". 期限スキップ is not a setting; the game sets it to 1 while it is fast-forwarding to
  the deadline (0x6665E0) and back to 0 afterwards, so the sheet's "no deadlines" label was wrong.
- Not built yet: "always allow outfits" (衣装_着せ替え無効). One screen (0x143B660) turns it on while it runs and off
  again; while on, units ignore their chosen outfit (0x7EFFA0). Waiting for the user's decision.

## Boons of Salvation: no clear-count gate, double bonus (two code patches, 2026-11-26, untested)
- Boons are Reward.bin 因果報酬 rows: 効果 kind (+0x38), 演算 operation (+0x39), 値 value (+0x3A), クリア数 clears needed
  (+0x3B), 因果値 cost (+0x3C).
- "Boons Not Gated": the can-buy check (main 0x9ECC60) and the buy routine (0x9ECD60) load the row's クリア数 and, if it is
  not 0, compare it with the clear counter. `ldrb w21,[x19,#0x3B]` -> `mov w21,wzr` (0x9ECCC0) and `ldrb w22,...` ->
  `mov w22,wzr` (0x9ECDC0): every row counts as needing 0 clears. Cost and level order still apply. The menu may still
  print the clear requirement.
- "Boons Double Bonus": the apply routine (0x9EC440) reads 値 in five places, one per operation; each now uses 2 x 値:
  0x9EC758 (set) and 0x9EC78C (EXP ratio, operation 4) through 3-word stubs in padding (ldrb ; lsl #1 ; b back),
  0x9EC774 `sub w19,w19,w8` -> `sub w19,w19,w8,lsl #1`, 0x9EC7B0 (discount) `sub w8,w8,w9` -> `...,w9,lsl #1`,
  0x9EC7CC `add w19,w8,w19` -> `add w19,w19,w8,lsl #1`. It sits before the "Boons EXP x10" records (0x9EC790/794), so
  with both on the EXP boon is 20 x the listed %. Discounts double too (50% cost-down boons become free).
- No overlap with any other folder.

## Blade recharge 24, bath 50%, boon menus follow the patches (2026-11-26, untested)
- "Blade Power Recharge 10" -> "Blade Power Recharge 24": same single read (0x14E6598), `mov w20,#24`. The routine
  (0x14E6540) does power = min(maximum, power + this value) once per turn.
- "Bath Always Succeeds" -> "Bath Success 50": the roll helper (0x6FCC90) takes a setting name and succeeds that
  percent of the time. The bath now passes the name of a setting whose value is 50 (拠点_訓練_割引日_割引率, the training
  discount-day rate) instead of its own 拠点_風呂_成功率 (10): `adrp/add x0` at 0x1436EC4/C8 -> string 0x1AE19BD.
  It follows that other setting if it is ever changed.
- "Boons Not Gated": four menu checks of the clear requirement added (0x19628BC, 0x1962BEC, 0x1962D9C, 0x1964C84),
  same change as the two buy checks, so the menu no longer treats a level as locked by clears. 6 records.
- "Boons Double Bonus": the seven places the menu prints a boon's value (0x9ECAE0, 0x1963AE4, 0x19645F0, 0x19647C8,
  0x19647F8, 0x1964890, 0x1964964) and the plain value getter (0x9EC2E4, used by 0x956700, 0xE44814, 0x10E4EE0) now
  use 2 x the value too, through 3-word stubs in padding. 43 records. The "Boons EXP x10" factor is still not shown
  in the menu (only its help text mentions it).

## "Boons EXP x10" removed; blade recharge 25 (2026-11-26)
- The "Boons EXP x10" code patch folder is gone from both packs, and with it the mod's Msg/USen and Msg/CNzh
  Achievement.msbt (their only change was the EXP boon help line saying the real bonus is 10x). The EXP boon is the
  game's own again, or doubled with "Boons Double Bonus".
- "Blade Power Recharge 24" -> "Blade Power Recharge 25" (`mov w20,#25` at 0x14E6598).

## Long: Recruit and Gift were missing in Part 1 (Timeline_Com.bin, 2026-11-26, untested)
- Cause: the "main recruiting allowed" block (メインスカウト許可, run by every Part 1 route) lists each recruitable
  character with a type-24 "allow" row. The 27 recruits added on 2026-11-24 were put in; Long was added a day later and
  never got his row, so the talk menu offered him neither Recruit nor Gift.
- Fix: one row appended to that block, a copy of Aswan's with the name ロン (57 -> 58 rows). Every other block
  unchanged. Backup: p1rec/Timeline_Com.before_long.bin
- The block is applied when a route's timeline runs it, so a save already past that point may need the next chapter
  (or a new route) before it takes effect.

## Dining: units that can't be invited (code patch "Dining Invite Anyone", 2026-11-26, untested)
- Finding: the dining unit menu (main 0x14282A0) lists every facility entry whose flag word (+0x30) has bit 0x20
  clear. The flags are built in 0x148E480 from the unit's force: force 6 -> 0x20 (0x148E764), force 8 -> 0x40 or 2,
  force 4 beyond the squad limit -> 0x100. So a unit is left out of dining because it sits in force 6, not because of
  its Profile, meal lines or tastes (those are complete for Long, Klapka and the other added units).
- What force 6 is has not been confirmed (the recruit-status routine 0x911A00 also treats it as its own state).
- Optional folder "Dining Invite Anyone": 0x1428404 `tst w8,#0x20` -> `cmp w8,w8`, so the menu no longer skips those
  entries. Dining only; the flag itself and the other facilities are untouched. Whether the meal scene and support
  gain work for such a unit is untested.

# ===== Version 1.1 released 2026-11-26 (everything above this line) =====

## 1.2: the two Blade Power folders merged into "Bladering Power Boost" (2026-11-26)
- "Blade Power Pool 200" and "Blade Power Recharge 25" removed; their records (10 + 1) are now one IPS in "Bladering Power Boost". No code change.

## 1.2: deployment spots moved off the map's outer ring (2026-11-26, untested)
- Report: Cai Part 1 chapter 3 (Goliath, Dispos SC11_04) deployed a unit inside a wall.
- Cause: three of the four spots added on that map were on x=31, the last column of the map rectangle
  (Tr002x / SC11_04: x 9-31, z 2-14). The terrain grid lists that column as plain, but the outermost ring of every
  map rectangle is outside the playable field: across all vanilla Dispos files no unit stands on it (0 of ~5150).
  The validity check in deploy/build.py did not exclude it.
- Fix (deploy/edgefix.py): every empty player spot on the ring, or with a 2x2 footprint touching it, moved to the
  nearest free valid tile inside: 47 spots on 19 maps (SC00_07/10/11/12/13, SC11_04, SC11_13, SC12_03, SC12_08, SC13_07,
  SC30_00/01/03/05/06/08, SCXX_02/03/06), _Display twins kept in step. SC11_04: (31,7) (31,6) (31,8) -> (30,5) (30,4)
  (30,10). SC13_07 Player1: the large spot at (9,16) is a normal spot again (as in the game).
  SCXX_03: (9,13) placed by hand at (12,12). Backup: p1rec/Dispos.before_edgefix/.

## 1.2: Part 1 enemy level gap cut down (Person.bin, 2026-11-26, untested, user's numbers)
- Report: Cai chapter 3 enemies about Lv 21 against a Lv 9 squad. Enemy level = army average + the person's 相対成長;
  Part 1 offsets were +6..+21 (Goliath map +11 soldiers / +14 boss; the guest copy of Ultand +13).
- New 相対成長 on every Part 1 map person (PID_SC11/12/13/14_*, all routes; builder deploy/p1gap.py): bosses (SID_撃破対象)
  +5; everyone else +1..+4, scaled per map from the old spread (lowest old offset -> +1, highest -> +4; a map with one
  value -> +2). Guest copies on your side follow the same scale, so they stay level with the enemies as before.
  Never raised (SC11_01 boss stays +3). 451 persons: 44 bosses, 363 enemies, 44 guest copies.
- Parts 0, 2, 3, paralogues and skirmishes unchanged. The Hard bonus (+5, or +10 with the optional folder) still adds on top.
  Backup: p1rec/Person.before_p1gap.bin.

## 1.2: Hong Hua is Lv 40 again in the prologue (Dispos/SC00_04.bin, 2026-11-26, untested)
- Prologue map SC00_04 places the real PID_コウカ, whose join level the mod set to 1 (recruits join at Lv 1), so she
  appeared at Lv 1 next to a Lv 40 Eshmel.
- Fix: SC00_04.bin (new in the mod, otherwise the game's file) sets the row's own レベル field to 40 for PID_コウカ.
  The game's graphics-test maps use that field the same way to force a level on real characters; no story map does,
  so whether story maps honour it is untested. Person.bin unchanged: she still joins at Lv 1 in Part 1.
- Fallback if she is still Lv 1: a prologue-only Person copy at Lv 40, as the game does for Eshmel on SC00_00-03.

## 1.2: Hong Hua prologue level fix withdrawn (2026-11-26)
- Crash report (eden_log): null-pointer crash ~1 min after loading, "at the start of prologue chapter 2". BattleField.bin
  gives SC00_00-03 one chapter title and SC00_04 its own, so prologue chapter 2 = SC00_04, the map whose Dispos row
  for PID_コウカ had just been given レベル 40. The same map ran without a crash before that edit (Hong Hua at Lv 1).
  Not proven from the log (no code address), but the edit is the only change on that map.
- Dispos/SC00_04.bin removed from the mod (the game's own file is used again; Hong Hua is Lv 1 there as in 1.1).
  The edited file is kept at p1rec/SC00_04.levelfield40.bin. The レベル field should not be used on story maps.

## 1.2: optional code patch "Prologue Original Levels" (2026-11-26, untested)
- Why: recruits join at Lv 1 (Person 固定成長 1), and the prologue creates the real PID_コウカ / PID_トロイア, so they
  were Lv 1 beside a Lv 40 Eshmel. The Dispos レベル field did not help (TEST Prologue Levels: still Lv 1 on an existing
  save; never shown to work) and is not used.
- Patch: all 64 reads of Person.固定成長 (`ldrb wT,[xP,#0x1ba]`, in the 27 functions that also read 相対成長) call a stub:
  if the game state's Part ([0x220AB10]+0x3C) is 0 and the person's 通し番号 (+0x30) is 40 (Hong Hua) -> 40, 41 (Troy)
  -> 45; otherwise the stored value. BattleField.bin's level table gives the prologue route 0 / part 0, Part 1 part 1.
  257 records (stubs in 47 padding gaps, x16/x17 scratch). Builder: exefs/prologue_levels.py.
- No overlap with the other folders, RuntimePatcher's IPS or the QoL mod's 29 signature sites.
- Limits: a unit's level is stored in the save once it has joined, so this only shows on a playthrough from before
  Hong Hua joins. Depends on the mod's Person serials (40/41).

## 1.2: Eshmel's clear-data skip flag removed again (Person.bin, 2026-11-26, crash fix, untested)
- Two crash logs (another user's and the owner's, the second without RuntimePatcher) show the same thing right after
  the Katarina cutscene in the prologue: a null object read at +0xB0/+0x68/+0x20 (three 0x48-byte entries), then a
  runaway loop. The owner also froze on arriving at the Dagsion bridge.
- Those are SC00_04 and SC00_05, the first maps that place the real PID_イシュマール (SC00_00-03 use copies). The one change
  to him in 1.1 was フラグ 39 -> 47 (bit 0x08). In the game's data that bit is only on characters who first exist in
  Part 3 (gods, Centurio, Aswan, ...), so it evidently does more than skip the clear-data store.
- PID_イシュマール フラグ back to 39. Not proven from the logs (no code address); to be confirmed in game.
- Consequence: Eshmel is stored in clear data again, so the "two Eshmels in Part 3" question from before is open again.
  Backup: p1rec/Person.before_eshunskip.bin.

## 1.2: prologue hang narrowed to the optional code patches; Eshmel's skip flag restored (2026-11-26)
- Third log: same crash with フラグ 39, so the skip flag was not the cause. PID_イシュマール フラグ back to 47 (as requested
  earlier).
- Owner's test: with only `Mods` enabled the save loads past the Katarina cutscene. So one of the optional exefs
  folders causes it. The hang is on entering the world map (Katarina dungeon, Dagsion bridge); the folders that change
  world-map code are all new in 1.1: World Map Move 5, Bladering Power Boost, More Idle Events, Better Exploration
  Finds, More Skirmishes. Not yet narrowed further.
- Note on More Skirmishes: its one site (0x155F3EC) is in a generic "random between two variables held by this object"
  routine (0x155F380, names at +0x138/+0x148), so the constant 80 may apply to more than the force count.

## 1.2: "Enemy Levels Whole Army" no longer re-runs the Part-change setup every chapter (crash fix, 2026-11-26, untested)
- Owner's bisect: the prologue hang (after the Katarina cutscene / before the Dagsion gate battle) goes away with this
  folder off. Same crash in all three logs.
- Cause (most likely): the record that NOPed 0x718694 (`tbnz w24,#0,0x7187B8`). That branch skips a whole block when the
  Part has not changed. The block does recompute the base level (0x7186AC..C0), which is what the NOP was for, but it
  also runs the game's new-Part setup (0x127F220, 0x127AD40 per entry, 0x1329680, 0x1230DE0, 0xDCFA80, 0x13877B0).
  With the NOP that setup ran at every chapter start; in the prologue it crashes.
- Fix: 0x718694 now branches to a stub (17 words in 3 padding gaps): Part changed -> the game's own block as before;
  Part unchanged -> only the base-level refresh (0x122F8E0 on the timeline, store to state+0x44 when >= 1), then on to
  0x7187B8. Folder now 79 records; no overlap with other folders or RuntimePatcher. Builder: exefs/wholearmy_fix.py,
  previous IPS: p1rec/EnemyLevelsWholeArmy.before_prologuefix.ips.
- Side effect worth knowing: in 1.1 and earlier builds that new-Part setup also re-ran at every Part 1 / Part 3 chapter
  start. If anything was being reset at chapter starts, this stops it.
- If the prologue still hangs with this folder on, the remaining suspects in it are the seven "recompute first" hooks.

## 1.2: "Prologue Original Levels" second attempt (2026-11-26, untested)
- Owner's test of the first version on a brand-new game: Hong Hua still joined at Lv 1.
- Why (most likely): the first version only acted while the game state's Part was 0. A new game's state starts as
  Part 1 / Chapter 1 with route 0 (constructor 0x719360) and only becomes Part 0 when the prologue timeline is entered
  (saves from the prologue read route 9 = Eshmel, Part 0). If she is created before that point the test failed.
- Now: acts when Part is 0 or 1 AND the route byte (state+0x0F) is 0 (not chosen yet) or 9 (Eshmel). Part 1 routes are
  1-4, so recruits there still join at Lv 1. Same 64 sites; 338 records in 56 padding gaps. No overlaps.

## Dining: "Dining Invite Anyone" does not fix Long / Klapka (finding, nothing changed)
- Owner: they are listed but greyed out; the gods can be invited. So the menu's bit-0x20 skip was not the reason.
- The greyed state comes from the per-unit facility flags built in 0x148E480 (bits 1, 4, 8, 0x10, 0x100) or from data
  stored on the unit in the save. Checked and equal for Long/Klapka vs units that work: Person flags, Profile, meal
  lines, support table (Reliance 支援一覧, all pairs present), name-order table. Cause not found yet.

## 1.2: Long's "met" link (Variable.bin, 2026-11-26, untested)
- Context: the user's player has NOT recruited Long (Cai route, Part 1); he is a town character there. The game's
  acquaintance step (TalkSelectGiftSeqProc, main 0x1026070): giving a gift sets the person's 面識_<name> state and, the
  first time, opens the "new bond" notice (0x13A7210) that announces dining/facility invitations and scouting.
- The one data difference between Long and every other town recruit: ファストトラベル_ロン was still the vanilla NPC row
  (更新 0, 変化 0, no condition). All others (Maria, Castor, Klapka, ...) have 更新 3, 変化 1, 条件 [面識_<name>], i.e. the
  flag switches on once the character has been met. Long's row now matches (条件 [面識_ロン]).
- Not established: that the dining list depends on this flag. Klapka already had the normal row and is also greyed,
  so his case is not explained by it. "Dining Invite Anyone" only un-hides such characters (greyed), it is not a fix.
  Backup: p1rec/Variable.before_longknown.bin.

## 1.2: skirmishes field 12 enemies (Gmap.bin + 44 encounter maps, 2026-11-26, untested)
- How a skirmish is built: a world-map force (Gmap.bin 勢力, 種類 1) lists its メンバー (4-6 in the game; the Part 3
  forces have 4), and the encounter map (Dispos TrNNNE_n) has two enemy slot groups, Enemy1 / Enemy2, 6 slots each.
- Gmap.bin (new in the mod): all 189 forces of 種類 1 now list 12 members: the original list first (leader first),
  then the same members again in order, skipping the leader (150 forces had 6, 22 had 5, 17 had 4).
  メンバー_ショートバトル and the animal / mummy extras (増員) are unchanged.
- Dispos: 44 encounter maps (new in the mod) have Enemy1 and Enemy2 extended 6 -> 12 slots. New slots are on valid,
  free tiles inside the field, next to the group's own slots, no closer to the player slots than the group already
  was. Tr022E_2 and Tr022E_4 keep 6 (no terrain data found for those two layouts to validate against).
- Unknown: whether the game's skirmish setup has its own cap on enemies or slots; and what happens with 12 members on
  the two maps that still have 6 slots. Builder: deploy/skirmish12.py; backup p1rec/Dispos.before_skirmish12/.

## 1.2: class abilities are listed only in the designated class (Skill/Person/Job.bin, 2026-11-26, untested)
- Owner's report: after reclassing, a unit's class ability no longer works (correct) but is still listed on the status
  page, the ability equip menu and the class change screen. Cause: the rows sat in Person 強制スキル, which every screen
  lists regardless of the class requirement.
- Rebuilt with the game's own class-skill mechanisms (builder p1rec/ucls_to_job.py):
  - Job.bin: each designated class (42 job rows incl. dismounted forms) now carries its units' ability rows in
    味方スキル (ally-only class skills; the game uses it for The Blade's Sword Crit+10), so enemies of that class do not get
    them.
  - Skill.bin: 77 new hidden per-unit markers SID_[e]FW_pm_<unit>; every ability row's 必要スキル now names its owner's
    marker instead of the class marker, so the row only works for its owner.
  - Person.bin: 強制スキル holds the hidden marker instead of the ability rows; 除外スキル lists every other unit's ability
    rows (152 entries), the same field the game uses to strip class skills from prologue copies. So a unit in a class
    with several designated units gets only its own row, and a unit reclassed elsewhere gets none.
- Depends on 味方スキル and 除外スキル behaving as they do in the game's own data; neither has been tried in this mod before.
  A player-side guest (non-roster) of a designated class would see that class's rows listed but inactive.
  Backups: p1rec/Skill|Person|Job.before_uclsjob.bin.

## 1.2: "Squads of 10" removed (2026-11-26)
- Owner's test: the squad screen will not take more than 8. 8 is the game's own value (部隊編成_人数) and the form-squad
  screen is laid out for 8 slots; the patch only changed the number the code reads, not the screen. Folder removed from
  both packs (kept in p1rec/removed_folders/).

## 1.2: class abilities, second layout (Job/Person.bin, 2026-11-26, untested)
- Owner's test of the first layout: the abilities no longer showed under class abilities at all, in or out of the
  designated class. So 味方スキル is not what the class-ability list (or the player's units) uses.
- Now (p1rec/ucls_to_job2.py): the 154 ability rows are in each designated class's 所持スキル (the normal class-skill
  list); 味方スキル is back to the game's content. Because 所持スキル applies to every unit of the class, all 2846 other
  Person rows (enemies, guests, story copies) now exclude the rows through 除外スキル: 2768 share one list, 78 that
  already had exclusions got it merged. The 77 owners exclude everyone's rows but their own, as before.
- Still unproven: that 除外スキル removes the rows for non-owners (the game uses it that way on its prologue copies).
  If it does not, units of a class would list every ability of that class (inactive except their own).

## 1.2: bath effects buffed (Skill.bin, 2026-11-26, untested)
- The 34 bath effect skills with flat bonuses (SID_*の効能 / ＋): every positive bonus x3 (stats +1/+2 -> +3/+6;
  Hit/Avo/Crit +3/+5 -> +9/+15; follow-up and art damage +2/+3 -> +6/+9; art Hit +5/+10 -> +15/+30; Cha +3/+4 -> +9/+12;
  HP +1/+2 -> +3/+6; magic weight -3 -> -9). Movement +1/+2 -> +2/+3, Vision +1 -> +2. Penalties (the -20 Avo / Hit on
  Reckless / Furious) unchanged. Description numbers follow (引数0 updated).
- Not changed (effect values, not flat bonuses): healing / great healing, build, recovery, calm, absorb, hyperactive,
  the resistances, immovable, art focus. Builder p1rec/bath_buff.py; backup p1rec/Skill.before_bathbuff.bin.

## 1.2: class abilities listed first in the class's skill list (Job.bin, 2026-11-26, untested)
- Owner's test of the second layout: the abilities show, but only Druid, Dancer and Blacksmith list them under class
  abilities; in most other classes they appear under equipped abilities. Those three have 2 class-type (種類 11) skills
  of their own; the rest have 3. So only the first 3 class-type skills of a class's 所持スキル go to the class panel and
  later ones are shown with the equipped abilities.
- 42 job rows reordered: the unit ability rows first, then the class's own visible bonuses, then its hidden ones
  (combat-art slots, mount/dismount, magic study) and the marker. An owner now has its ability in the first three;
  what moves past the third place is one of the class's hidden skills. Other units ignore the ability rows, so their
  three are the class's own, as in the game. Backup p1rec/Job.before_uclsorder.bin.

## 1.2: class abilities back on the character + code patch "Class Abilities Follow Class" (2026-11-26, untested)
- Owner: wants the abilities attached to the character (the game then adds them to the class section on top of the
  class's own three), removed while the unit is in another class, and no class ability of the game displaced.
  The class-list layouts above could not do that (the class panel takes only the first three class-type skills of a
  class's list), so Person.bin and Job.bin are back to the layout before those attempts (abilities in 強制スキル, class
  marker in the class's 所持スキル). Skill.bin restored likewise and the bath buff re-applied. The class-list files are
  kept in p1rec/joblayout_backup/.
- How the game builds a unit's skills (main 0x6C6CC0): the character's own skills are added by
  0x853CE0(set, character, exclusion set) at 0x6C7014; the exclusion set is the character's 除外スキル bit set; the unit's
  job row is in x23 there.
- Patch (69 records, stub in 10 padding gaps; no overlap with other folders): 0x6C7014 calls a stub first. For every
  character skill whose 表示 has bit 15 set, it reads the first skill of the first 必要スキル group (the class marker) and
  checks the current class's skill bit set: marker present -> clears that skill's bit in the exclusion set, absent ->
  sets it. Then the game's own routine runs and leaves excluded skills out. Unmarked skills are untouched.
- Data for it: Skill.bin - 表示 bit 15 (unused by the game) on the 154 ability rows; in 35 rows the class marker moved to
  the front of its 必要スキル group(s) (same condition, order only); new last row SID_[e]FW_zz_exclpad. Person.bin - the 77
  owners list that row in 除外スキル so their exclusion bit set is long enough to hold the ability rows' bits.
- Unknowns: that the skill number in the low 12 bits follows table order (the pad row must have the highest number);
  if not, the stub cannot set the bit and the ability simply stays listed, as before. 0x6C6CC0 runs for every unit,
  so a fault here would show at once on any status page or battle start.

## 1.2: fourth class-ability row on the Stats page (layout + code, 2026-11-26, untested)
- Owner's screenshots: with a unit-attached class ability the unit has 4 class-type skills; the Stats page has 3 class
  rows, so the 4th was drawn over the first equipped row (Spearfaire hidden on Eshmel) and the Abilities menu dropped it.
- Cause (main 0x163EC40, page update): equipped skills fill rows at page+0x538.. (5), then the class callback
  0x1644590 writes row [page+0x520+8*n] with no bound, so n=3 lands on page+0x538.
- Layout: Mods/romfs/Layout/Common.arc.zst (owner's dump). blyt/Common_UnitInfoFull_Page00.bflyt gets a copy of the
  L_Job02 part pane (+ its usd1) named L_Job03 at y -289; L_Info_EquipSkill, L_Equip01-05, L_Info_SkillRide, L_Ride00
  move down 48. The changed file is appended to the archive and its SFAT entry repointed; every other file is
  byte-identical. Builder p1rec/mklayout.py.
- Code: Mods/exefs/<build id>.ips (always on, because the layout needs it; 87 records, 13 padding gaps, no overlap).
  Builder p1rec/slot4.py.
  - init 0x163C2E0: row 3 allocated 0x50 instead of 0x48; a stub at 0x163CA48 builds a row object for L_Job03 with the
    game's own calls and stores it at row3+0x48 (the page object has no spare field).
  - callback 0x16445BC: 4th and later class skill -> the extra row.
  - blanking loop 0x16400B4/F0/F8: runs to index 3 and uses the extra row, so it is emptied for units with <= 3.
  - destructor 0x163BD14: deletes the extra row before row 3.
- Not done: the Abilities menu (Common_Skillinfo, code 0x160BEA0) and the class change panel still list 3 class
  abilities; the battle unit window caps class skills at 3 by itself.

## 1.2: Abilities menu lists a 4th class ability (code, 2026-11-26, untested)
- Menu (SkillUnitMenu, main 0x15EC920) is a scrolling list built from a section table (0x22995B0: kind, label, cap).
  The class section's cap 3 -> 4 (0x15EFDDC). A stub at 0x15ECBF0 keeps the blank-row padding of that section at 3, so
  units with <= 3 class abilities show 10 rows as before; a unit with 4 shows 11 and the list scrolls one row.
  In Mods/exefs (same IPS as the Stats page row; now 98 records, 15 gaps). Builder p1rec/slot4.py.

## 1.2: supports for the added bond units (Reliance.bin + saves, 2026-11-26, untested)
- Pattern in the game: 特殊支援 has one row per close pair with a single bonus (+1 Atk/Mag-Atk/Prt/Rsl/AS or +5
  Hit/Avo/Crit/Ddg), and those pairs have affinity 2+ in the bond table. Castor (8 rows) and Long (6 rows) already
  had rows in the game's own table; Fortuna and Maria had none.
- Bond table: Castor with Bertrand / Tialla / Peter / Goliath 1 -> 2 (the game's bonus rows for them existed already).
- New bonus rows (314 -> 325), new pairs at affinity 2 (Eshmel's stay 4):
  Fortuna: Eshmel Ddg+5, Jurah Rsl+1, Mars Atk+1, Smyrnos Hit+5, Credna Mag-Atk+1, Kalla Avo+5.
  Maria: Eshmel Avo+5, Theodora Hit+5, Leda Avo+5, Noctula Crit+5, Dante AS+1.
  Partner choice is mine (fellow gods for Fortuna; her route lord and the performers for Maria).
  Builder p1rec/added_special_supports.py; backup p1rec/Reliance.before_addedspecial.bin. No rows added to the bond
  table, so save support lists keep their order.
- Saves (p1rec/max_added_supports.py; backup p1rec/savebak_addedsupports/): support points 3200 (the value every
  other pair already has) for all 298 pairs involving Fortuna, Castor, Maria or Long, in every copy of the list
  (28 saves; Auto and Part_Seo_2 have 3 copies, the Route/Part saves 2). Only those values changed.

## 1.2: class ability icons, second pass (Skill.bin, 2026-11-26, untested)
- Owner: the status-badge icons (OnMap_IconBadStatus_*) look out of place among ability icons; Bucephalus's Charge had
  an archer icon, Unstoppable a paper icon, Archmage also wrong.
- 表示アイコン of 11 rows SID_FW_ucls_<unit>, all taken from icon names the game's own skills use:
  Noctula Crowd's Roar -> Stage Directions (舞台演出家); Hong Hua Crimson Requiem -> Bind Speed (速さの呪縛);
  Diego Shadow Feint -> Distraction (陽動); Nuzzuo Desert Ghost -> In Shadow (影晦まし); Talimun Trick up the Sleeve ->
  One Chance (一発勝負); Olympia Upstage -> Dramatic Effect (至高の閃き); Cleobulus Stern Lecture -> Sage Advice (入れ知恵);
  Myson Sage's Riddle -> Additional Intel+ (補足説明＋); Alexandra Bucephalus's Charge -> Charger (突撃体勢);
  Lysander Unstoppable -> Never Stop (俺は止まらねぇ); Smyrnos Archmage -> Amplify Magic+ (魔力増幅＋).
- Chosen by icon name; the skill icon textures are not among the files I have, so I could not look at them.
  Backup p1rec/Skill.before_icons2.bin.

## 1.2: Stats page 4th class row can be selected with the help cursor (code, 2026-11-26, untested)
- Owner's test: the 4th row shows, but the help cursor skips it.
- Cause: the cursor does not discover rows by itself. The page gives it explicit columns of pane paths (main 0x16474A0):
  the right column is L_Page00/L_Person00, L_Job00-02, L_Equip01-05, L_Ride00, added one by one with 0x1639D60 into a
  buffer allocated for exactly 10 entries (0x3C0 = 10 x 0x60).
- Patch (same IPS in Mods/exefs, now 114 records, 18 gaps): buffer 0x3C0 -> 0x420 (0x1647E54, 0x1647E6C); a stub at
  0x1647EC8 adds "L_Page00/L_Job03" right after L_Job02 (the path string is stored in a padding gap at 0x79C044,
  since the game has no such string). Builder p1rec/slot4.py.

## 1.2: + / ++ ability audit; lower tiers removed from saves (Skill.bin + saves, 2026-11-26, untested)
- Owner: Dietrich has both Bestial Impulse and Bestial Impulse+.
- How the game handles tiers: no data link between X and X＋. When a unit learns X＋ on level-up, the game drops X
  (pairs share 名前, X＋ has a higher 習得優先 and 引数 MID_Plus). Nothing removes X afterwards, so a unit whose save
  record was written with both keeps both. That was the case in the save pack: the learned pool (unit section 6) held
  several tiers for 17 units.
- Audit of the 38 + / ++ rows the mod added (same 名前 as base, same kind, rising 習得優先, learned after the base):
  all consistent except SID_FW_逆掌＋ (Long's Reversing Palm+): own name id and 習得優先 1, so it would not have replaced
  Reversing Palm at Lv 35. Now 名前 MSID_FW_RevPalm + 引数 MID_Plus, 習得優先 2, 装備優先 210 (help text unchanged).
  Backup p1rec/Skill.before_revpalm.bin.
  Unused rows (in no learnset): SID_夜光＋ / ＋＋, SID_直撃＋＋. Left as they are.
- Saves (p1rec/dedupe_tiers.py; backup p1rec/savebak_tiers/; log dedupe_tiers_log.json): in every copy of every unit
  (army, snapshots, rosters) each line X / X＋ / X＋＋ keeps only the highest tier owned, in the learned pool and the
  equipped lists (an equipped lower tier is swapped for the higher one). Only rows with 習得優先 > 0 count, so
  burst-only versions (e.g. SID_殺意＋) and weapon variants of arts are untouched.
  17 units: Aurora, Aswan, Anna, Kalla, Creek, Klapka, Credna, Smyrnos, Theodora, Centurio, Tahonia, Talimun,
  Dietrich, Nathan, Fortuna, Mars, Long. 26 of 28 saves changed (the two prologue saves had nothing to fix).

## 1.2: Predictive Sense line for Orchel, Direct Hit++ for Theodora (Growth.bin + saves, 2026-11-26, untested)
- Growth.bin: LID_オルヘル + SID_夜光＋ (Lv 20) and SID_夜光＋＋ (Lv 35); she already learns Predictive Sense at Lv 1.
  LID_セオドラ + SID_直撃＋＋ (Lv 35), after Direct Hit (Lv 5) and Direct Hit+ (Lv 20). 55 -> 57 and 53 -> 54 rows.
  Builder p1rec/add_tier_rows.py; backup p1rec/Growth.before_orchel_theo.bin.
- Effects (rows existed already): Predictive Sense magic Hit+20 when attacking first / + Hit+30 / ++ Hit+30, Atk+3.
  Direct Hit Blaze Art damage +10 / +15 / +20, Trigger % = Str.
- Saves (p1rec/give_tiers_saves.py; backup p1rec/savebak_givetiers/): in every copy of the unit the line is raised to
  the tier its level has reached (Lv 35+ -> ++, Lv 20-34 -> +), in the learned pool and the equipped list. 26 saves.
  Helper effect skills (同時習得) are not stored in saves (the game grants them from the owned skill), so none added.

# ===== Version 1.2 released 2026-11-26 (everything above this line) =====

## 1.3: Cai and Theodora ride into the Part 3 Dagda battle (saves only, 2026-11-26, untested)
- In the Part 3 saves every lord's unit record still has its mount equipped (Cai: Red-Wing Meganius, unit no. 9,
  mount serial 1; Theodora: Dagzanzo, unit no. 28, serial 19), carried over from the Part 2 clear data. But the party's
  mount list (RidePool) holds only the mounts of units that have formally joined (Klapka's horse at that point); the
  rest sit in the clear data's mount list with owner 0. The two lords enter the Dagda battle by script before they are
  formally joined, so their mount is not in the party list and they fight on foot. The saves after the battle
  (Chapter_Ism_3_2, 3_3, Auto) have both mounts in the list.
- Saves Part_Ism_3 and Chapter_Ism_3_1: the two mounts added to the party mount list, same record as in the unit
  (owner = unit number), the way Klapka's joined mount is stored. p1rec/lord_mounts_pool.py; backup
  p1rec/savebak_lordmounts/. The restart snapshot inside Part_Ism_3 is not changed.
- Game data unchanged, so a Part 3 start made from other saves still has the lords on foot in that battle.
- Unknown: whether the game adds the same mount again when the lords formally join after the battle.

## 1.3: Dagda battle - Cai and Theodora enter on their own mounts (Dispos/SC00_06.bin, 2026-11-26, untested)
- Owner's test of the save-side attempt above: still the class's default mount, and the lords are already in the army,
  so it is game side. The save change is withdrawn (Part_Ism_3 and Chapter_Ism_3_1 restored from the backup).
- Cause: the lords enter through the map's own placement rows (Dispos SC00_06, groups Pl_01 .. Pl_03_02, one row per
  lord, army 0). The row's 乗り物 (mount) field is empty, and an empty field means "the class's default mount"
  (Job.bin 乗り物, e.g. RID_デフォルト駝鳥), which replaces what the unit had equipped. The game uses the same field to
  put a specific mount on a placed unit (e.g. the SC11_03 boss on RID_赤羽のメガニウス).
- New file Dispos/SC00_06.bin (vanilla + 2 cells): Pl_01 PID_カイ 乗り物 = RID_赤羽のメガニウス (Red-Wing Meganius),
  Pl_01_02 PID_セオドラ 乗り物 = RID_ダグザンゾウ (Dagzanzo). These are the mounts both have equipped in the saves.
  The other six lords have no mount equipped and are unchanged.
- Limits: the field names a fixed mount, it cannot read "whatever was equipped". Unknown: behaviour if the lord's
  current class cannot ride that mount.

## 1.3: code patch "Keep Own Mount"; the Dispos mount names withdrawn (2026-11-26, untested)
- Owner: the mount must be the one the lord had equipped (with its support), not a new one of the same kind.
- Dispos/SC00_06.bin removed from the mod again: the 乗り物 field only names a mount kind.
- What the game does: when a unit is set up for a map (main 0x6D3200 and 0x6DE600; class change 0x1051820 does the
  same) it calls Ride::Create (0x93CB50) on the unit's mount slot (unit+0x758) with the class's default mount data
  ([job+0x70]). Ride::Create wipes the slot (name, companions list), writes the mount kind, rolls a new random serial:
  a brand-new animal. That is why the lords arrive on the class default with no support.
- Patch (new folder "Keep Own Mount", 30 records, 6 padding gaps, no overlap): the three calls at 0x6D33B0, 0x6D3654
  and 0x6DE7B4 go through a stub that returns without calling Ride::Create when the unit already has a mount
  (first byte of the slot != 0) and the class being set is the unit's current class. New units (empty slot) and class
  changes behave as before; 0x1051820 (class change) is not touched. Builder p1rec/keep_mount.py.
- Unknown: which of the three call sites the Dagda entrance uses (all three are patched), and whether anything relies
  on the reset for units that are re-set-up with a mount (e.g. guest units reused between maps).

## 1.3: Keep Own Mount, owner's first test (2026-11-26)
- Result: the lords now enter with no mount (before the patch: the class default). So the patched call is on the
  entrance path and the new default mount is no longer created, but the kept mount is not shown/used.
- Working theory: the unit's mount slot is kept, but that mount is not in the party's mount list (RidePool) until the
  lord formally joins after the battle (Part_Ism_3: the list holds only Klapka's horse), so the game treats the unit as
  unmounted. Not confirmed.
- Test set-up for the next try: the save-side change from earlier re-applied (Part_Ism_3, Chapter_Ism_3_1: Cai's and
  Theodora's equipped mounts added to the party mount list), to be used together with the Keep Own Mount folder.

## 1.3: Dagda battle mounts - what the owner's saves show (2026-11-26, open)
- Owner: with Keep Own Mount on, the lords still enter on the class default mount (earlier "no mount" was a misreading).
- Uploaded saves: Chapter_Ism_3_1 is the pack save with the two mounts in the party list; "Part_Ism_3" is a game-written
  save from after the battle (route 9, part 3, chapter 3). In it Cai's record still has Red-Wing Meganius, same serial
  (1), same companion data and counter as before the battle; Theodora's still has Dagzanzo (serial 19). So the battle
  does not overwrite the mount in the lord's record: the default mount is only what is used during that battle.
  The mount list there has Cai's Meganius twice (owner 9 from my list edit, and owner 0 from the game's hand-over of
  stock) - the duplicate predicted earlier. The save-side list edit is withdrawn again for that reason.
- Not found yet: why the battle shows the class default while the record keeps the own mount. Keep Own Mount does not
  affect it (its skip needs the unit's class to be already set when the mount is created; it may never trigger).

## 1.3: Dagda battle mounts - owner's theory: the mounts are in the carried-over convoy (2026-11-26, open)
- Owner: the mounts sit in Theodora's convoy, which is only handed over after this battle.
- Fits the data: before the battle the party's mount list holds only Klapka's horse; the lords' mounts are in the
  clear data's mount list (owner 0) and reach the party list after the battle. The battle keeps the lords' records
  untouched (same mount, same companion data afterwards).
- No script command hands the convoy over (checked the command list); it is done in code at/after the lords' formal
  join. Not located.
- Save-side equivalent re-applied for a clean test of the theory: Part_Ism_3 and Chapter_Ism_3_1 have Cai's and
  Theodora's mounts in the party mount list before the battle (p1rec/lord_mounts_pool.py). It is not known whether
  the owner's first test of this edit was made from these saves.

## 1.3: Keep Own Mount rebuilt at the real cause (2026-11-26, untested)
- Owner's pointer: the mod's own Dagda fix (start-up moves each lord Absent -> Away so the scripted entrance runs)
  is what drops the mounts.
- Confirmed in code. Script Transfer -> Unit::SetForce (0x6C6290) -> mount list sync (0x9480E0) when the unit goes
  to a non-army force. The sync looks the unit up in the list's owner map; if missing it searches the list for the
  same mount (0x9484A0) and claims it (0x948C60); if that fails too it calls Unit::SetRide(unit, empty mount) at
  0x9482D4. At that point of Part 3 the lords' mounts are still in the clear data's stock, not in the party list,
  so the slot is emptied and a mounted class then shows its default mount.
- Patch: 0x9482D4 `bl 0x6D4650` -> nop (1 record). The unit keeps the mount in its slot when the list has no entry
  for it. The earlier 3-site version of this folder (30 records) is gone: it patched unit creation, which is not
  involved.
- Saves: the mount-list edit is withdrawn again (Part_Ism_3, Chapter_Ism_3_1 back to the backup), so the patch is
  tested on its own and no duplicate mount is created by the edit.
- Unknown: whether the kept mount is fully usable in that battle while it has no list entry; whether the same sync
  for battalions (0x942AF0) drops the lords' battalions the same way (not looked at).

## 1.3: Keep Own Mount, second drop site (2026-11-26, untested)
- Owner: still the class default.
- The mount list sync has two branches that empty a unit's mount slot, and which one runs depends on the save:
  a) unit joins the army side and its mount is not in the list and no free match exists -> 0x9482D4 (patched before);
  b) unit leaves the army side and the list has an entry owned by it -> release (0x948FE0): owner cleared, and
     0x949114 Unit::SetRide(unit, empty). This is the branch the Dagda start-up (Absent -> Away) takes when the save
     already has the lord's mount in the list - i.e. with the saves that carry my mount-list edit, which is what the
     owner uploaded (Chapter_Ism_3_1 with both mounts listed). After that the entrance finds an empty slot.
- Patch now 2 records: 0x9482D4 and 0x949114 -> nop. With b) the mount goes back to stock in the list but stays in
  the lord's slot; when the lord re-enters, the sync finds the free matching mount and claims it (0x9484A0/0x948C60).
- Side effect to know: a unit that leaves the army keeps a copy of its mount in its record while the mount is free in
  the list. If someone else is given that mount and the unit later returns, both have it.

## 1.3: Keep Own Mount, third version: the unit set-up path (2026-11-27, untested)
- Owner: still the class default; everything else on the lords (level, weapons, abilities) is theirs. So the game uses
  the lord's own unit and only the mount is rebuilt.
- Found in the placement set-up (main 0x6D3200): besides the Ride::Create calls, a block at 0x6D38A4..0x6D3AA8 clears
  the mount slot outright (`str xzr,[unit+0x758]`) and builds a new mount from the placement row's 乗り物 or the class
  default (random serial), or sets the empty mount (0x6D3914). The first version of this folder skipped only the
  Create calls, and only when the class was already set, so it never triggered.
- Owned mounts are told apart by the owner byte in the slot (unit+0x75B = owner's unit number; 0 on a class-default
  mount, see 0x12E9B48 and Ride::Create).
- Patch (30 records, 5 padding gaps): Ride::Create at 0x6D33B0 / 0x6D3654 / 0x6DE7B4 and the block (entries 0x6D38A4,
  0x6D38DC -> exit 0x6D3AAC) are skipped when the owner byte is non-zero; the two mount-list sync drops
  (0x9482D4, 0x949114) stay removed. Builder p1rec/keep_mount.py.
- Unknown: whether unit objects are always reset before reuse (a stale owner byte would make a new unit keep an old
  mount); whether a placement row that names a mount (three enemy rows in the game) still applies to units with an
  owned mount (it will not - by design of this patch).

## 1.3: Keep Own Mount confirmed; back to the 2-record version (2026-11-27)
- Owner: the previous pack (2 records: 0x9482D4 and 0x949114 -> nop) worked: the lords enter the Dagda battle on
  their own mounts. The "still doesn't work" report was about an earlier build.
- The third version (set-up path skips, 30 records) was never needed and is removed; the folder is the confirmed
  2-record patch again. The set-up analysis in the previous section stays as a note only.

## 1.3: Keep Own Mount - a departing unit's mount no longer goes to stock (2026-11-27, untested)
- Owner: fix the side effect (unit leaves, mount is free in stock, someone else takes it, unit returns -> two copies).
- Release (0x948FE0) used to clear the list entry's owner byte, empty the unit's slot (0x949114, already removed) and
  erase the owner-map entry (0x946720). Now 0x9490D4 `tbnz w19,#31,exit` -> `b exit`: once the entry is found the
  routine does nothing, so the mount stays owned by that unit in the list and the unit keeps its slot. When the unit
  comes back, the sync finds it through the owner map and refreshes the slot from the list as usual.
- Folder is now 3 records. The first two were confirmed in game by the owner; this third one is not tested.
- Consequence: a unit that leaves for good keeps its mount (it is not returned to stock).

## Saves: battalions dropped by the game, squad badges outside Part 3 (2026-11-27, saves only)
- Report: Part 3 start / Part 3 Ch1 saves still lose battalions for some units; units show a squad number in the Part 2
  clear data.
- Battalions, cause: the game identifies a battalion by fnv1_64 of its LID name (checked: all 66 catalog entries the game
  wrote match). Entries my earlier scripts added carried made-up ids; the game strips those on load. Owner's game-written
  Part 3 Ch3 save shows it: Orchel, Tahonia (Fists of Black Smoke), Ultand (Children of Tristan), Ninae (Antiquity
  Seekers) had none left. Part_Ism_3 had 37 army units with such ids.
- Fix (p1rec/fix_squad_bat.py, backup p1rec/savebak_squadbat/): every battalion id in every save = the name hash
  (battalion lists, catalog, every unit copy). Catalog rows 94/95/99 kept with the right ids (added to Part 2 saves'
  catalog too; Part 1 saves have an empty catalog and stay that way).
- Long had no battalion anywhere: Aegina Monks (row 89, same as Eshmel / Yang Jie), army + clear-data copy, own list
  entry. Route2_Seo clear data: Anna, Jurah, Kalla, Mars, Tahonia get the battalion their army copy has.
- p1rec/tidy_pool_owners.py: list entries still marked as owned by a unit that no longer holds them (or marked twice)
  set back to unowned.
- Squad badge, cause: unit record byte +8, bits 0x10 (in a squad) / 0x08. Game-written Part 1/2 armies and every
  game-written clear-data record have 0 there. My copies of the Part 3 Auto units carried the bits into every save.
  Cleared on all clear-data copies in all saves, and on the armies of every save without squads (Part 1, Part 2,
  Part 3 start, Part 3 Ch1, Ch2). Chapter_Ism_3_3 army: bits put back to the original save's (16 units). Auto army
  untouched (live squads).
- Clear-data copies also: unit number 0 (Theodora 28, Credna 66 were left), mount owner 0 (game writes 0), battalion
  owner 0, map tag cleared (Route2_Seo, 5 units).
- Not changed: Maria in Chapter_Ism_3_3 (unit number 0, as before); Route_Ism's 3-unit army has no battalions (as in
  the original).
- Untested in game.

## New optional code patch: Part 3 Trio From Clear Data (2026-11-27, untested)
- Request: at the beginning of Part 3, replace Eshmel, Hong Hua and Troy with their Part 2 clear-data versions, only if
  they are recorded.
- Found: the game's clear-data merge is 0x6E47A0(unit, record, mode). Mode 0 is what the Obelisk "inherit unit" uses
  (0x9CC0B8: stats max, levels, learned skills); mode 1 is what the clear-data store (0x8F9644) uses when a record
  already exists and also takes class (if not lower tier), mount, battalion and the item block. Roster of route slot n:
  [[0x220AB10]+0xB0] + n*0xD8 + 0x100, lookup by character 0x8FD4E0. Unit pool: [[0x220A350]+0x38], 255 x 0x8B0.
- Patch (63 records, builder p1rec/trio_cleardata.py): hook at 0x718690 in the chapter-change routine (0x718380), just
  before the "Part unchanged" test, so it does not touch 0x718694 (Enemy Levels Whole Army). When the new Part is 3 and
  the old one was not: every pool unit whose character serial (Person 通し番号) is 39/40/41 is merged (mode 1) with the
  first record found for it in route slots 0-7.
- Limits: depends on the serials 39 (Eshmel), 40 (Hong Hua), 41 (Troy) of the mod's Person.bin. Eshmel has the
  clear-data skip flag (フラグ 47) in the mod, so on a fresh run the game never records him and only Hong Hua and Troy
  can be taken over; the owner's edited saves do have an Eshmel record. If several routes hold a record, the lowest
  route slot wins. Mount/battalion taken over this way are not added to the party lists by the patch.
- Owner's saves from Part_Ism_3 on already hold the clear-data versions in the army, so this only shows on a run that
  passes from the prologue into Part 3.

## Bertrand in his cell on Leda's route too (2026-11-27, untested)
- Report: Bertrand not in his cell in some Part 1 chapters. Found: on Leda's route the game's own row
  (キャラ_A50_1部, label ベルトラン, condition 主人公 LED) stands him at (-2.4, 8.3, 84.0) for all of Part 1, and the
  mod's cell row (ベルトラン_FW) steps aside when a row labelled ベルトラン is placed.
- Hub_000.bin (backup p1rec/Hub_000.before_ledacell.bin): the game's Leda-route row now also needs 加入中 ベルトラン,
  so before he joins the cell row applies (same recruit talk through the bars as on the other routes). After he
  joins on Leda's route he stands at the game's own Leda-route spot; the mod's free-roam row near the arena got
  !主人公 LED so there can't be two of him.
- Other routes unchanged. Cai's route chapters 4/5/11 story rows untouched.

## Ten stat juices at the Dagsion drinks stand (2026-11-27, untested)
- Request: new juice recipes that do what the permanent stat boosters do.
- Found: juices come from shop table 帝都ダグシオン_飲み物係 in Item.bin (item exchanged for ingredients, stock 5, +5 per
  chapter; the leaf recipes need Leda-route tavern sub-quest flags). Boosters are items with 用途 15, 対象 = stat,
  威力 = amount.
- Item.bin (backup p1rec/Item.before_statjuice.bin, builder p1rec/stat_juices.py): 10 new items IID_FW_Juice_<stat>,
  each a clone of its booster (same use type, target, amount, help text, guests can't use) with a juice icon and the
  juice price (1000 / sells for 10). 1358 -> 1368 items, old rows unchanged.
  Vitality (HP+4), Strength, Magic, Dexterity, Speed, Luck, Defense, Resistance, Charm (+2 each), Swiftfoot (Mov+1).
- 10 new rows in the drinks stand, no unlock condition, stock 1, +1 per chapter:
  fruit x5 + Wonder Leaves x3 (Swiftfoot: Zang x8 + Wonder Leaves x5). Fruit per stat: HP Ginji, Str Paya, Mag Bakul,
  Dex Linaria, Spd Dates, Lck Wun Fruit, Def Miranilla, Res Sweet Leaves, Cha Pongo, Mov Zang.
- Item.msbt USen/CNzh: 10 names (backups p1rec/Item.msbt.zst.before_statjuice.*).
- Counts, stock and unlock are my defaults; not tuned against how fast the ingredients come in.
- Stat juices, same day: stock set to unlimited (在庫数 0 / 章補給 0, the same values the weapon shop uses for wooden
  weapons). Wonder Leaves sources in the data: world-map exploration at マハリパの園 (50%, marked first-time; other
  results Bitter Leaves 25, Obroma 15, Baquatti 10), Leda-route tavern show rewards (5 shows), nothing in shops.
- Wonder Leaves on sale (p1rec/sell_wonder_leaves.py, backup p1rec/Item.before_wonderleaf.bin): one new row in
  帝都ダグシオン_市場, no condition (Part 1 and Part 3), 500 G, unlimited stock. Recipes unchanged.
- Wonder Leaves market row withdrawn on request (Item.bin back to p1rec/Item.before_wonderleaf.bin: stat juices with
  unlimited stock stay, recipes unchanged).
- Request logged, not built yet: 12 Part 3 shopkeeper units (Cai mounts, Theodora battalions, Dietrich magic echo
  stones, Fabio dark tomes, Esmeralda fish, Leda leaves, Talimun crates, Anatolia gun forging, Tialla command arts for
  book gifts, Credna metals, Majide meats, Mu plants). Findings so far: item shops are rows in Item.bin 店 opened from
  a hub row (施設アクセス可拡張 / 施設開始拡張 ['<talk>','Shop','<shop>']); shop row conditions only know part /
  chapter / route / flags, so a weekday rotation has to be done with one hub row per weekday (曜日指定 is used in
  Part 3 hub rows) pointing at different shop lists; stock is a fixed number, no random. Battalions come from
  GmapCommand 軍団テーブル (per location, by guild stage) through the LegionShop facility; mounts are Job.bin 乗り物
  with the StableBlock facility - neither is an item shop. Army units in Part 3 Dagsion use the random free-roam
  spots; a shopkeeper needs a fixed row.

## Part 3 unit shops in the wealthy district (2026-11-27, untested)
- Request: twelve units sell things in Part 3 (list in the previous entry). Built: eleven; Cai's mounts not built
  (mounts are not shop items and nothing in the game sells them).
- Item.bin (backup p1rec/Item.before_unitshops.bin, builder p1rec/unit_shops_items.py):
  - 46 new shop lists (店 114 -> 160), 775 rows. Weekday lists FW_<unit>_<月..日> for Esmeralda (29 fish), Leda (4 leaves),
    Talimun (22 crates), Credna (19 forging metals), Majide (12 meats), Mu (62 plants, no leaves): about two thirds of
    the items each day (Leda: all four), stock 1-5 by a fixed pattern (1 + (3*item + 5*day) % 5), restocked to the same
    number each chapter. Price = the item's own price; items with price 0 get a default (metals 1000, crates 3000,
    food 100, leaves 300).
  - FW_Dietrich: Magic Echo Shard + the four Magic Echo Stones, 2000 G, unlimited. FW_Fabio: the seven dark tomes
    (Archives, Agnea Tome, Fimbulvetr Tome), stock 1 per chapter.
  - FW_Anatolia (items for items, unlimited): Salamander = Sunstone x2 + Smithing Stone x3; Salamander +5 = Sunstone x6
    + Warrior's Soulstone x1 + Orichalcum x1; Zerberos = Agarthium x2 + Smithing Stone x3; Zerberos +3 = Agarthium x3 +
    Warrior's Soulstone x1 (the +N costs are the sums of the game's own forging chain).
  - FW_Tialla: 61 new items IID_FW_Manual_NN ("Manual: <art>"), clones of Archive B (用途 16) with 付与スキル = one
    command ability from the learnsets (all tiers); each costs one book gift (19 books, assigned in turn), stock 1.
    Item.msbt USen/CNzh: 61 names + one help line (backups p1rec/Item.msbt.zst.before_unitshops.*).
- Hub_000.bin (backup p1rec/Hub_000.before_unitshops.bin, builder p1rec/unit_shops_hub.py): 47 rows in キャラ_A30_3部
  (wealthy district, around Anna's shop at 79.6/0/224.8), each 加入中 <unit>, shop opens after the monthly talk like
  Anna's Part 3 row; rotating sellers have one row per weekday (曜日指定). Spots are positions Part 1 characters use in
  A30, >= 5.5 apart: Theodora 85.9/226.4, Dietrich 84.5/220.3, Fabio 73.0/222.4, Anatolia 77.7/216.4, Tialla 70.5/228.5,
  Esmeralda 88.6/216.0, Leda 65.6/223.1, Talimun 93.6/227.3, Credna 93.6/221.2, Majide 78.3/206.0, Mu 58.3/223.5.
  Theodora opens the mercenary guild (LegionShop) - the guild's own stock, no rotation.
- Unknowns to test: whether a seller also shows up at a random free-roam spot in A1; whether 用途 16 teaches a
  non-magic ability; a three-item exchange row; LegionShop opened with 月会話; shop title shows "Market".
- Unit shop prices by rarity (p1rec/unit_shop_prices.py, backup p1rec/Item.before_rarityprice.bin). レア度 is 0 on every
  item sold, so tier = max(価値, グレード). Fish / meat 150 / 500 / 1500; plants 100 / 400 / 1200; leaves 300 (Wonder
  Leaves 1500); crates 1000 / 3000 / 8000; metals 300 / 1000 / 3000 / 10000 / 30000; Magic Echo Shard 1000, Stones 5000;
  tomes 10000 / 30000. Anatolia's and Tialla's trades unchanged.

## Cai sells mounts: deeds + code patch "Mount Deeds" (2026-11-27, untested)
- Found: the game gives the party new mounts through 0x89A8E8(RideData** begin, end) (per entry: new mount object with
  a random serial byte, added to the party mount list by 0x9484A0). RideData lookup by 64-bit key = fnv1_64 of the RID
  name (map at [0x22099E8], lookup body inside 0x937700). No script function adds a mount; shops only sell items.
- Item.bin (backup p1rec/Item.before_caimounts.bin, builder p1rec/cai_mounts.py): 27 deed items IID_FW_Mount_NN (one
  per mount except "none"), clones of Magic Echo Shard; the mount key sits in the four unused bonus fields 物理攻撃 /
  魔法攻撃 / 物理防御 / 魔法防御 (+0x6C..+0x73; 0 on every other kind-14 item). 7 shop lists FW_Cai_<weekday>:
  about half the mounts each day, stock 1-2. Price by tier: default mounts 2000, wild 4000, bred / coloured 8000,
  Monoceros / Red Meganius / Black Magonius / Red Falicorn 15000, Rocinan / Bucephalus 30000.
  Item.msbt USen/CNzh: 27 names "Mount Deed: <mount>" (English mount names in both, no Chinese Ride text on hand) + help.
- Hub_000.bin (backup p1rec/Hub_000.before_caimounts.bin): 7 weekday rows for Cai in キャラ_A30_3部 at 54.3/3.0/206.7.
- Code patch folder "Mount Deeds" (35 records, builder p1rec/mount_deeds.py): hook at 0x8B6AE4 in 0x8B6AD0 (the routine
  every item passes when it is sorted into convoy / inventory). Kind 14 + non-zero key -> item slot emptied, RideData
  looked up, 0x89A8E8 called with that one entry, routine returns 0.
- Unknowns: whether the shop's buy path goes through 0x8B6AD0 at all, and whether the game calls it more than once for
  one purchase (which would give more than one mount) or shows an error because the item "could not be stored".

## Unit shops: why only four sellers stood at their shop (2026-11-27)
- Owner's test: only Esmeralda, Majide, Talimun and Mu were at their shop; the others were elsewhere with no shop.
- Cause: a hub row is skipped when the unit is already placed. Army units with a roster number (Person 通し番号 > 0)
  are placed by the game's random free-roam in A1 first; whoever was not picked that day stood at the shop row.
  Credna (roster number 0) was held by her own fixed A1 row クレール_FW3部定位置. The lords also have the game's
  one-time event rows in キャラISM_A1_3部.
- Done now: Credna's fixed A1 row removed (backup p1rec/Hub_000.before_crednashop.bin), so her seven shop rows apply.
- Open: the other eleven need a decision (roster number 0 as for the five gods / stand-in sellers / script change).
- Five gods wander again (owner's request): Person.bin 通し番号 back to the game's own values (Jurah 100, Mars 101,
  Smyrnos 102, Credna 103, Kalla 104; backup p1rec/Person.before_godsroam.bin); the four remaining fixed Part 3 rows
  <name>_FW3部定位置 removed from キャラ_A1_3部 (Credna's went earlier today; backup p1rec/Hub_000.before_godsroam.bin).
  The five free-roam locators taken out for those spots were not put back (81 spots for 75 units).
  Credna's shop rows stay; like the other sellers she stands there only on days the game does not pick her to wander.

## Wandering sellers open their shop (script, 2026-11-27, untested - risky)
- Owner's choice: the wandering unit itself opens the shop.
- Found: hub keywords are AngelScript functions in Script/hub/HubXml_Character. 月会話 = RegisterTalkMonth, which
  registers BasicTalk(hash, "月会話"); BasicTalk calls BasicTalkAccess. 施設開始拡張 = TalkFacilityArg: talk, then
  RunStartFacility(type, arg) between PlayTalkStop / PlayTalkRestart. Weekday test in scripts:
  hub::schedule::IsWeekString(string) (signature copied from Hub_000_Common).
- New file Script/hub/HubXml_Character.bin.zst (built from the game's own file, builder p1rec/roam_shops.py,
  158 -> 179 functions, re-read and re-written identically):
  - BasicTalk: after BasicTalkAccess it calls FWShop(hash).
  - FWShop(hash): returns at once unless a character labelled 道具屋 (the Part 3 Dagsion tool-shop clerk) exists.
    Then for each seller label (カイ, セオドラ, ディートリヒ, ファビオ, エスメラルダ, レダ, タリムーン, アナトリア, ティアラ, クレール,
    マジーデ, ムウ): if a character with that label exists and its hash equals the one talked to, opens the shop
    (Theodora: LegionShop; rotating sellers: FW_<unit>_<weekday> chosen with FWDay0..6) and returns.
  - Helpers FWH<n>() (label -> hash, variable layout copied from GroupTalk) and FWDay<k>() (layout from IsAnhFortune).
- Assumption not verified: a wandering unit's label is its person key (カイ ...). If it is something else, nothing
  happens. The fixed shop rows in the wealthy district stay for days a seller is not wandering.
- Every ordinary hub talk now runs this code. If any talk freezes or crashes, delete
  romfs/Script/hub/HubXml_Character.bin.zst to get the original behaviour back.

## Fixes after the seller test; Theodora sells battalions (2026-11-27, untested)
- Tialla's shop froze: 36 of the 61 manual names (each language) carried a cut-off text tag. The skill names they were
  copied from end in a 7-byte tag (0E 01 00 00 00 00 00); my copy stopped at its first zero byte and left "0E 01" behind,
  which the text renderer cannot finish. Tags removed from MIID_FW_Manual_NN in Item.msbt USen/CNzh; builder
  p1rec/unit_shops_items.py now cuts the name at the tag. No other mod text has a cut tag (all Msg files scanned).
- Cai: his seven shop rows moved from 54.3/3.0/206.7 (height 3.0, the only seller not on the plaza floor) to
  83.5/0/211.0, between Majide, Esmeralda and Anatolia (backup p1rec/Hub_000.before_caimove.bin). Not a game spot:
  chosen inside the triangle of three working seller spots.
- Gods: the five rows <name>_FW3部定位置 (加入中 + !キャラ配置済 + 自由行動 + 月会話) are back in キャラ_A1_3部, identical to
  the rows in p1rec/Hub_000.before_crednashop.bin. Roster numbers stay 100-104, so the game still lets them wander; the
  row only applies on days the game has not placed them. Credna's wealthy-district shop rows stay; her shop also opens
  through the talk script wherever she stands.
- Theodora: 99 items IID_FW_Legion_NN (every Legion.bin row with a gambit and a head count; clones of a mount deed with
  the mount key zeroed, Legion.bin row number in 命中 at +0x74), names "Contract: <battalion>" (USen/CNzh from
  Legion.msbt), price by 価値 1000/2000/4000/8000/15000. Seven shops FW_Theodora_<day>, 39 contracts each, stock 1-2,
  every battalion on sale at least two days a week. Hub: her guild row replaced by seven weekday rows at the same spot
  (backups p1rec/Item.before_legiondeeds.bin, Hub_000.before_legiondeeds.bin, Item.msbt.zst.before_legiondeeds.*).
  Talk script (p1rec/roam_shops.py): Theodora now opens FW_Theodora_<day> instead of LegionShop.
  Builder p1rec/theodora_legions.py.
- Code patch folder "Battalion Contracts" (34 records, builder p1rec/legion_deeds.py): hook at 0x8B6AE0 (one
  instruction before the Mount Deeds hook, so both can be installed). Kind 14 item with 命中 1..255 -> slot emptied,
  0x89AA88 (the game's "give these battalions to the party", sibling of the mount routine; reads only the row byte at
  +0x10 of each entry) called with one stand-in entry holding the row number.
- Same unknowns as Mount Deeds: whether a shop purchase passes through 0x8B6AD0, and whether more than once.

## Mount Deeds / Battalion Contracts moved to the stock-add routine (2026-11-27, untested)
- Owner's test: bought mount deeds stayed in the material bag, no mounts. Cause: v1 hooked 0x8B6AD0, which only
  classifies an item for the "who receives it" screen; a material bought in a shop goes from the buy dialog
  (ShopMenuItem_Buy::OnDialogYes, 0x18A4570) straight to 0x8A25C0(store, item, count, result), the routine that puts
  an item into the convoy / material stock (also used by the item-gain path 0x8B6C80 and by scripts).
- Mount Deeds v2 (46 records, p1rec/mount_deeds.py; v1 kept as mount_deeds_v1.py): hook at 0x8A25E8. Deed -> `count`
  mounts (max 20) through the 0x937700 lookup body + 0x89A8E8, then the routine returns its "nothing stored" result.
- Battalion Contracts v2 (47 records, p1rec/legion_deeds.py; v1 kept as legion_deeds_v1.py): hook at 0x8A25E4, same
  scheme with 0x89AA88. Code placed in free gaps 0x800000-0x900000 (the 0x600000-0x800000 gaps are nearly used up).
- The old hooks at 0x8B6AE0 / 0x8B6AE4 are gone. Deeds already sitting in the bag are not converted.
- Unknown: how the shop reacts to the "nothing stored" result (it may show a message or not play the usual sound).

## Deed patches charge gold and stock; Credna's shop rows moved to A1 (2026-11-27, untested)
- Owner's test of the v2 patches: mounts arrive, but gold is not taken and the shop stock does not drop. Cause: the
  shop (0x189DDC0 / 0x189EC84) skips payment and stock when the result index of 0x8A25C0 is negative, and the patches
  returned through the "nothing stored" exit. Both patches now leave through the routine's success exit 0x8A2DB4 with
  result index 0 (w23). Mount Deeds 46 records, Battalion Contracts 46 records.
- Credna still not found while the other four gods roam. The only thing she has that they do not is seven shop rows
  in the wealthy district (A30) at 93.6/0/221.2, a spot nobody has been seen standing on; Cai's first A30 spot was
  also a Part 1 spot that did not show him. Those seven rows are removed. Her A1 fallback row is replaced by seven
  weekday rows クレール_FW店A1_<day> at the same A1 position (where she stood before the shops): 曜日指定, 加入中,
  !キャラ配置済, shop FW_Credna_<day>. Backup p1rec/Hub_000.before_crednaA1shop.bin. Cause not proven.
- Free-roam capacity: 81 spots in ロケータ_A1_V自由行動_3部 for 75 units with a roster number.

## Credna's Part 3 whereabouts; Tialla and Anatolia use the exchange menu (2026-11-27, untested)
- Owner's test: Credna is not in the People tab at the start of Part 3 section 3 while the other gods roam.
- Found in the game's GameData/Situation.bin (per-unit whereabouts by date; not in the mod until now): Credna's last
  dated entry is 1449/12/14 行方不明 ("whereabouts unknown") with 区分 1 - the only entry in the file with 区分 1 - and
  her Part 2 / Part 3 entries name no place. Every other god's last place is 帝都ダグシオン.
- New file GameData/Situation.bin (copy of the game's, one cell changed): Credna's 3部 entry (1454/1/1) 滞在場所 ->
  帝都ダグシオン. 635 other rows identical. Not proven to be what the People tab reads.
- Tialla and Anatolia: hub rows ティアラ_FW店 / アナトリア_FW店 and the talk script now open facility 'Firm' (the
  Vandal Company exchange menu) with shop FW_Tialla / FW_Anatolia instead of 'Shop'. Backup p1rec/Hub_000.before_firm.bin.

## Tialla's manuals become carried items (2026-11-27, untested)
- Owner's test: the manuals cannot be used. Cause: use 16 (用途 16, the dark-magic archives) does not teach a skill;
  0x1604E00 / 0x160D3A0 turn the item into the spell item linked to the skill (Skill data +0x240). Authority arts have
  no linked item, so there is nothing to give and the game greys the item out.
- Item.bin (backup p1rec/Item.before_manualcarry.bin): the 61 IID_FW_Manual_NN are now carry items built like the
  game's "Pirate's Riches" / "Magic Orb" (種類 14, 用途 25, カテゴリ 59) with the authority art in 所持スキル (skill active
  while the item is carried); 付与スキル and 禁止スキル cleared. Help text MIID_H_FW_Manual rewritten (USen/CNzh).
  p1rec/unit_shops_items.py still builds the old use-16 form; this edit was applied on top.
- Not the same as learning: the art is available only to the unit holding the manual, and it takes an item slot.
  Permanent learning needs a code patch (the game's "add private skill" routine is 0x6CC220(unit, &skill id)), plus a
  usable-item path to hang it on; not built.
- Unknown: whether a command ability granted through 所持スキル shows up in the unit's command list.

## Credna exempted from the hub's whereabouts filter (2026-11-27, untested)
- Owner's test (1454/2/16 Thu): still not in Dagsion after the Situation.bin edit.
- Her whereabouts on that date in the game's Situation.bin: 行方不明 since 1449/12/14 (区分 1); the 2部 (1450/1/1) and
  3部 (1454/1/1) entries name no place. The mod's edit put 帝都ダグシオン on the 3部 entry; that did not bring her back
  (the 3部 entry may not be read for the place, or the result is kept in the save).
- The hub uses this table: scripts call hub::IsEnableSituation, and Script/hub/Hub_000 Initialize exempts PID_アンナ
  and PID_ミワイ with hub::PushSituationIgnorePerson. Anna is 行方不明 in Part 3 too and still stands in the hub.
- New file Script/hub/Hub_000.bin.zst (builder p1rec/credna_situation.py): Initialize gets a third call,
  PushSituationIgnorePerson("PID_クレール"). Nothing else in the script changed; reload round-trips.
- Same table, same pattern (last place 行方不明, no Part 3 place): Hong Hua, Aswan, Nathan, Creek, Cleobulus.

## Tialla's manuals: use to learn, through the game's tome routine (2026-11-27, untested)
- Correction to the earlier entry: a use-16 item does teach a skill. Its effect (functor at 0x8BACC0) calls
  0x6CC220(unit, skill) = add private skill (unit +0x550; the third skill list in the save, so it is kept). What
  blocked the manuals is the test before it, 0x84A3A0, whose last step requires the skill to have a linked spell item
  (skill data +0x240). The spell-item hand-over read earlier (0x1604E00 / 0x160D3A0) is a different path.
- Item.bin: the 61 manuals are back to 用途 16 + 付与スキル (identical to the build before the carried-item change;
  backup p1rec/Item.before_manuallearn.bin). Help text rewritten.
- Code patch folder "Authority Manuals" (1 record, builder p1rec/manual_learn.py): 0x84A4AC cset w0, ne -> mov w0, #1.
  0x84A3A0 is called only by the use-16 can-use test and the use-16 effect.
- Use 16 is allowed in the hub and in battle (mode byte 2, 4, 5, 6 in 0x6EAC70).
- The art lands in the private list, not the learned list: it is always on for that unit and needs no art slot.
  Unknown: whether a private-list authority art shows in the command list, and whether the use animation or
  message expects a spell.

## Credna back to the setup she had when she appeared (2026-11-27, untested)
- Owner: Credna appeared in Dagsion fine before the vendor work. What changed for her today, in order: fixed A1 row
  removed (so the shop rows would apply); roster number 0 -> 103 with the other gods ("make them wander"); fixed row
  put back / replaced by weekday shop rows at the same A1 position.
- The one difference left between "appeared" and "missing" is the roster number. Reading: a unit with a roster number
  is subject to the game's whereabouts table (Situation.bin), where Credna is 行方不明 from 1449/12/14; with roster
  number 0 (as from 2026-11-25 until today) she is not, and her hub row places her. The other four gods have
  帝都ダグシオン in that table, which is why they can wander and she cannot.
- Person.bin: PID_クレール 通し番号 103 -> 0 (backup p1rec/Person.before_crednaserial0.bin). Jurah, Mars, Smyrnos,
  Kalla keep 100-104 and keep wandering.
- Her seven A1 weekday shop rows (same position as the old fixed row) stay: she stands there every day and sells.
- Taken out again, both were guesses that did not help: GameData/Situation.bin and Script/hub/Hub_000.bin.zst
  (kept in p1rec/removed_credna/).

## Credna: vendor role removed, original hub row restored (2026-11-27, untested)
- Owner's test: still missing with roster number 0 + weekday shop rows. Owner's request: restore her to before, same
  hub details as the other gods, no selling.
- Hub_000.bin (backup p1rec/Hub_000.before_crednarestore.bin): the seven rows クレール_FW店A1_<day> removed; row
  クレール_FW3部定位置 restored, identical cell for cell to the row in p1rec/Hub_000.before_crednashop.bin and the same
  form as the other four gods' rows (加入中, !キャラ配置済, 自由行動, 月会話). She has no shop row anywhere now.
- Talk script HubXml_Character (p1rec/roam_shops.py): Credna removed from the seller list (178 functions).
- Person.bin: her roster number stays 0, the value it had while she appeared (the other gods have 100-104).
- Item.bin: the seven shop lists FW_Credna_<day> remain in the file, unused.
- Not in the pack: GameData/Situation.bin, Script/hub/Hub_000.bin.zst.
- Still unexplained if she stays missing. Game's own Part 3 row for her: キャラISM_A161_3部 (her temple) with flag
  神殿_転移_クレール神殿 and the event Init_MID_LGV_3ISM_c02_Cla_m01.

## Credna was at her temple (story); shop restored (2026-11-27, untested)
- Owner confirmed: at 1454/2/16 Credna stands in her temple. That is the game's own row キャラISM_A161_3部 (flag
  神殿_転移_クレール神殿, event Init_MID_LGV_3ISM_c02_Cla_m01), not a mod fault. None of today's Credna changes
  (roster number, Situation.bin, Hub_000 script, row swaps) were the cause or the cure.
- Shop back: Hub_000.bin restored from p1rec/Hub_000.before_crednarestore.bin (seven rows クレール_FW店A1_<day> at her
  old A1 position, with !キャラ配置済; backup of the vendor-less state p1rec/Hub_000.before_crednashopback.bin);
  talk script lists her again (FW_Credna_<day>, 179 functions).
- Person.bin: roster number 0 -> 103, the game's value, so she wanders like the other four gods once she is in Dagsion.
- She does not sell while she stands in her temple (that row is the game's event row and was left alone).

## Chinese text for Cai's deeds and the three patch help lines (2026-11-27)
- Owner: English names showed in Chinese. Item.msbt CNzh: the 27 MIID_FW_Mount_NN names used the English mount name
  ("坐骑契约：Horse"); now taken from the game's CNzh Ride.msbt by each mount's own name label ("坐骑契约：马").
  Help lines MIID_H_FW_Mount / MIID_H_FW_Legion / MIID_H_FW_Manual named the option folders in English; now Chinese.
- Checked every mod-added entry (label containing FW) in every CNzh file for Latin words: none left besides "HP".
  Theodora's 99 contract names were already Chinese in the file (from CNzh Legion.msbt).
- p1rec/cai_mounts.py still writes the English mount names for CNzh; this fix was applied on top of its output.

## Crash after buying a deed: Mount Deeds / Battalion Contracts rebuilt (2026-11-27, untested)
- Owner's crash log (ObeliskChamber 0.3.2, a recompiling runtime): guest trap in the shop buy routine 0x189D620 at
  0x189D724 (`blr x8` with x8 = 0), x19 = 0x61. That routine keeps its menu object in x19 and adds 0x60 just before
  the call, so x19 was 1 when it should have been a pointer. The frame chain still holds a frame whose return
  address is 0x189DDC0 - the return address of the shop's call to 0x8A25C0, the routine both deed patches hook.
  Last voice files opened: Cai's lines. So: a deed purchase, after which the shop routine's saved registers were
  wrong. 1 is the purchase count, which the previous build copied into x19 (`mov w19, w2`).
- What the previous build (v3) did that the build the owner ran without a crash (v2) did not: it left the hooked
  routine through a different exit (branch to 0x8A2DB4, the success exit) instead of resuming right after the hook.
  Both builds used x19/x20 as scratch and relied on the routine's epilogue to put them back. On hardware that is
  correct; on this runtime the registers evidently did not come back after the v3 exit. Not proven further.
- v4 (Mount Deeds 58 records, Battalion Contracts 56 records; v3 kept as p1rec/mount_deeds_v3.py /
  legion_deeds_v3.py): no saved register (x19-x28) is written - count, key and result pointer live on the patch's own
  stack; the only exits are back to the instruction after the hook (0x8A25EC / 0x8A25E8), as in v2. The "stored"
  result (type byte from 0x1B90F41, slot 0) is written to the caller's result by the patch; the routine then takes
  its plain early exit (item index 0) with its result pointer aimed at scratch space in its own frame (sp+0x10).
  Checked by disassembly: branches leave the patches only to 0x8A25EC / 0x8A25E8, 0x937734, 0x89A8E8, 0x89AA88.
- Freeze log (no frame for 10 s, frame count 0): main thread inside engine start-up (0x180FE60 -> 0x6325E0) waiting
  in the runtime before the first frame. Nothing in it points at mod code or a mod file; cause unknown.

## Perch (bird) lines for 23 army units (2026-11-28, untested)
- How the perch works (read from the game): a unit's label code is the profile's 施設会話用識別子 (Profile row +0xA0;
  0x1621C10). Greeting MID_SV_Bird_<code>_m01_01 (first time) / _m01_02 (again), one of ten lines
  _m02_01..10 picked at random, goodbyes _m03_01 / _m04_01. GameData/Facility.bin table 止まり木質問 holds, per person,
  the ten liked replies (正答1..10, names from 止まり木回答); the line number picks the reply.
- State before: 48 army units complete. Greeting/goodbye only, no m02 lines although a question row exists: Maxim,
  Centurio, Hong Hua, Nathan, Creek, Troy, Aswan. Row exists but all four lines empty: Cleobulus, Myson. No row and
  no lines: Castor, Klapka, Mahna (Maria), Anna, Aurora, Long, Fortuna, Kalla, Jurah, Smyrnos, Credna, Tahonia, Mars,
  Gladius. Eshmel has none and gets none (the player is the bird).
- New file Msg/USen/Bird.msbt.zst and Msg/CNzh/Bird.msbt.zst (game's file + 286 new entries, 8 empty ones filled,
  827 game lines untouched): 294 lines per language, text in p1rec/bird_data.py, builder p1rec/bird_build.py.
  Written for the mod from each unit's roster profile (career, hobby, likes, dislikes) and story lines; Chinese uses
  the game's own names for people and places. Longest line 56 (English) / 22 (Chinese) characters, as in the game.
- New file GameData/Facility.bin (game's file + 14 rows in 止まり木質問, cloned from Cleobulus's row; byte compare:
  outside the new rows only the row count differs). For the nine units with an existing row the lines were written
  to fit the game's liked replies.
- New entries copy the attribute record of an entry without speaker strings (Cle_m01_01), or the unit's own
  greeting where one exists. No voice files exist for the new lines (V_PTV_<code>_Bird).

## Text sizes and names made consistent with the game (2026-11-28, untested)
- Audit (p1rec/text_consistency.py + the checks in this session): every entry the mod added or changed in every
  Msg file, English and Chinese (2210 / 2269 entries), compared per label family with the game's own longest line
  and line count. Character counts, not pixel widths.
- English, over the game's size: only Item.msbt. 102 item names longer than the game's longest (23): the deed,
  contract and manual prefixes pushed them to 32. One help text had 58-character lines (game max 48).
- Chinese, over the game's size: 31 item names (game max 9), 2 item helps, 5 skill helps, 1 door line, 2 level-up lines.
- Fix, names: "Mount Deed: X" / "Contract: X" / "Manual: X" (坐骑契约：/契约：/教本：) are now just X - the mount,
  battalion or art name as the game writes it (187 names per language). The help line says what the item is.
- Fix, help: MIID_H_FW_Mount / _Legion / _Manual / _SolelPermission rewritten to the game's line length
  (English <= 46, Chinese <= 17, three lines at most). Chinese MiracleJewel help, door line, five class-ability
  helps: same words, line breaks moved. Smyrnos's Chinese level-up line shortened by two characters.
- Chinese names: 55 mod lines used spellings the game does not (Scout, monthly talk, meal, roster, item help).
  Replaced with the game's: 赛奥朵拉, 欧若拉, 爱娜特莉亚, 盛托利翁, 齐利科, 柯雷尔, 鞑古扎大帝, 茱拉, 蕾达, 史米尔诺斯,
  塔霍尼雅, 伊修玛尔, 欧露赫露, 特洛伊亚, 库拉普卡, 贝特兰, 卡拉, 谭利穆恩, 芙托娜, 马兹, 亚丝望, 凯伊; places and
  terms 鞑古席翁, 莫札, 亚拉格, 萨拉弥斯, 大剑斗祭, 琵冬流格斗术, 昆仑之乡, 剑斗士. Lines identical to the game's
  were not touched. Backups p1rec/msgbak_textfix/.
- After the fix: 0 entries over the game's size in either language; 0 name mismatches left in the name check.
- The builders (cai_mounts.py, theodora_legions.py, unit_shops_items.py) still write the prefixed names;
  text_consistency.py must be run after them.

## Wording made the game's own; perch voices and reactions (1.3 wip)
- Skill help: the 109 class-ability helps (MSID_H_FW_Cls_* / MSID_H_FW_UCls_*) rewritten in English and Chinese
  with the game's own sentences for each effect (p1rec/skill_style.py, backups p1rec/msgbak_style/). Class
  restriction is now a bracket prefix like the game's [Infantry] / 【步兵】 ("[Bow Adept] ..."), chances are the
  game's "Trigger % = Dex." / "根据技巧%几率发动。", bonuses "Grants Dex+3, Hit+15". Effects and numbers unchanged.
- Fix, Chinese class names: 21 class names in those helps were not the game's (e.g. 剑圣 -> 刀剑将领,
  圣枪兵 -> 圣枪师, 飞天 -> 神乐神将, 铁匠 -> 锻造师). Now taken from the game's Job text.
- Chinese: MSID_H_FW_RevPalm / _QiGong trigger line now the game's form; MSID_H_FW_HuntChant split to 3 lines.
  Audit after: 0 mod skill helps over 55x3 (English) or 24x3 (Chinese).
- Perch lines: every added line in Bird.msbt now carries a voice clip number, so a short voice clip of the
  speaker plays with the text (the game's own lines work the same way). Units the game gave bird lines use the
  same clip numbers as their game lines; the 16 added units use clips 2-18 only.
- New GameData/FacilityScene.bin: 14 rows added to 施設_キャラ反応 (Castor, Mahna, Anna, Aurora, Long, Fortuna,
  Kalla, Jurah, Smyrnos, Credna, Mars, Gladius, Cleobulus, Myson) so each has an own expression when watched at
  the perch instead of the shared default (p1rec/perch_react.py).
- New option folder `Perch Voices` (p1rec/perch_voice.py, 93 records): units without a V_PTV_<voice>_Bird clip
  play V_PTV_<voice>_16 / _17 / _08 / _07 (first that exists). Written as an ordinary called function with its
  own frame; returns to the instruction after the call only.
- Not tested in game. Which numbered clips each added unit really has was not checked against the sound files;
  a missing clip means that line is silent, nothing else.

## Screen space reflections switch (1.3 wip)
- New option folder `Screen Space Reflections` (p1rec/ssr_on.py, 1 record): 0xBAC3E0 `tbz w9,#0,0xbac4a0` -> nop in
  the post-process setup, so the game's own SSR pass (gfxa::TaskSSR) is always scheduled instead of only when
  gfxa::SSRSetting 'Enabled' is true (its constructor default is false). The setting's null check stays; the other
  SSR parameters (resolution, ray count, bias) are whatever the game loads.
- Not tested. The game's scene setting files were not available here, so it is not known whether any scene already
  turns SSR on, or how materials not prepared for it will look.

## SSR quality (1.3 wip)
- New option folder `Screen Space Reflections Max Quality` (p1rec/ssr_max.py, 2 records), for use with
  `Screen Space Reflections`: RenderResolution forced to 3 (100%; code accepts 0..3, default 1 = 50%) at 0xBAC480;
  RaySamplingCount forced to 64 (default 32) at 0xBACAA4. The code has no limit for the ray count, so 64 is a
  doubling, not a maximum. Other SSR parameters untouched. Not tested.

## Dietrich: hidden combat art scrolls and gifts for shards, exchange menu (1.3 wip, untested)
- Request: Dietrich trades hidden combat art scrolls for Magic Echo Shards; his shard shop is removed; he takes any
  gift for 100 shards in the same menu; built like Tialla's exchange.
- Item.bin (p1rec/dietrich_exchange.py, backup p1rec/Item.before_dietrichex.bin):
  - 9 new items IID_FW_Scroll_00..08 = clones of Archive B (用途 16) with 付与スキル = the game's nine Hidden arts
    (Soulrend, Birdbane, Flowform, Giantsbane, Windpierce, Twinblade, Truesnipe, Evilbreak, Bladerule). Name = the
    art's name; help "Use to learn this hidden combat art." (EN/CN, same form as the manuals).
  - New item IID_FW_EchoBundle "Magic Echo Boulder" / 魔响石·巨大 = clone of the Part 3 Magic Echo Rock with 変換数 100
    (help shows "Magic Echo Shards×100" through the game's own text).
  - List FW_Dietrich rebuilt, 5 -> 136 rows, all item-for-item, unlimited stock: 9 scroll rows costing the art's own
    teaching cost in shards (伝授素材 / 素材数: 30, 30, 50, 50, 50, 50, 70, 70, 70), each with the art's own
    必要フラグ (使用許可_秘伝・*) as sale condition, so a scroll appears once Dietrich has that secret; 127 rows
    "1 gift -> 1 Magic Echo Boulder", one per gift item (用途 19). The old gold rows (shard + four stones) are no longer
    referenced by anything.
- Hub_000.bin (backup p1rec/Hub_000.before_dietrichex.bin): row ディートリヒ_FW店 opens 'Firm' instead of 'Shop' (2
  cells). Script/hub/HubXml_Character (p1rec/roam_shops.py): his wandering talk opens 'Firm' too.
- New option folder `Echo Bundles` (p1rec/echo_bundle.py, 37 records): the three purchase calls to 0x8A25C0
  (0x189DDBC, 0x189EC80, 0x18A4700) go through a small ordinary function that swaps a use-23 item with 変換先 for
  count x 変換数 of the target, the conversion the game's gain routine 0x8B75A0 does and purchases skip.
- Not known: whether a sale condition accepts the 使用許可 flags (if not, the scroll rows never show); whether a
  hidden art learned from a scroll can be equipped (it lands in the unit's third skill list like a tome spell);
  whether the exchange menu buys through one of the three patched calls. Scrolls need `Authority Manuals`, which the
  owner reported as still greyed out for the manuals - unresolved.

## Dietrich's scrolls always listed; Authority Manuals confirmed (1.3 wip)
- Owner: the Authority Manuals patch works now (manuals usable).
- Owner does not want the scrolls tied to the secrets Dietrich has: the sale condition (使用許可_秘伝・*) is removed
  from the nine scroll rows of FW_Dietrich (backup p1rec/Item.before_scrollcond.bin). All nine are always listed.
- The arts themselves still carry their 必要フラグ in Skill.bin (unchanged). Not known whether an art learned from a
  scroll can be used before the story sets that flag.

## Dietrich: one gift line, gift of the day (1.3 wip, untested)
- Owner: scrolls work as intended. The gift trade must be ONE line selling Magic Echo Shards×100, not one line per
  gift, and no "large stone" product. Owner's choice for the price: a different gift each day, from his likes.
- Item.bin (p1rec/dietrich_daily.py, backup p1rec/Item.before_dietrichday.bin): seven lists FW_Dietrich_<月..日>, each
  the nine scrolls + one line; FW_Dietrich itself cut from 136 to Monday's 10 rows (unused). Price of the line by
  weekday, from Profile.bin (贈り物_好 and 分類_好 チェス / 動物 / 甘味 / 戦闘): Mon Kitten Figurine, Tue Ebony Game
  Board, Wed Box of Treats (his three favourite gifts), Thu Training Weights, Fri Saraminian Sweets, Sat Board-Game
  Tactics, Sun Mane Ornament.
- The product item IID_FW_EchoBundle is renamed "Magic Echo Shards×100" / 魔响石×100 (same icon as the shard). It is
  still the carrier the `Echo Bundles` patch turns into 100 real shards at purchase - a shop line can only hand over
  one item.
- Hub_000.bin (backup p1rec/Hub_000.before_dietrichday.bin): his row becomes seven weekday rows ディートリヒ_FW店_<day>
  (曜日指定, same spot, 'Firm', FW_Dietrich_<day>). Talk script: his wandering talk opens the day's list with 'Firm'.
- Looked for a way to take any gift in one line: the exchange item class is ShopMenuItem_Trade (vtable 0x20E2580);
  its price check / payment code was not located, so no "any gift" patch was built.

## Mount Deeds v5: lookup done inline (crash on Buy at Cai's shop) (1.3 wip)
- Owner's crash log (ObeliskChamber 0.3.2): guest trap right after Buy at Cai's mount shop, fault outside lifted code.
  The runtime's author: the patch set x30 by hand (adr) and jumped into the middle of the mount lookup (b 0x937734),
  which a recompiled build cannot follow.
- p1rec/mount_deeds.py v5 (v4 kept as mount_deeds_v4.py), 81 records: the lookup of the mount by its 64-bit key is now
  done inside the patch (same hash-map walk as the body of 0x937700: map at [0x22099E8], bucket = key mod count,
  chain compare, value at node +0x18). No adr, no hand-set return address, no jump into the game's lookup. What the
  patch still does outside itself: one ordinary call `bl 0x89A8E8` (the game's mount grant) and the return
  `b 0x8A25EC` to the instruction after the hook - both as in the build that gave mounts before.
- Battalion Contracts never used that construction (it calls 0x89AA88 with the row directly): unchanged.
- Not tested.

## Echo Bundles: "inventory full" on the shard line (1.3 wip, untested)
- Owner: Dietrich's Magic Echo Shards×100 line says the inventory is maxed, even after spending shards on scrolls.
- Cause: the line's availability test asks 0x8A4680(item) "is there room" about the carrier item. That routine sorts
  items by use: uses 13/14/18/19/20/22 stack (room while the stack is under 999); every other use, including 23 (the
  rock the carrier is cloned from), needs a free slot in the item store ([store+0x54] against [store+0x48]). The
  owner's item store is full, so the line was refused whatever the shard count.
- p1rec/echo_bundle.py, now 77 records: the seven shop-side calls to 0x8A4680 (0x8AA6A8, 0x189CEC0, 0x189D134,
  0x189DC34, 0x189E77C, 0x189F82C, 0x189F9C4) go through a second small ordinary function that asks the question
  about the 変換先 item (the shard) when the item is a use-23 carrier. So the line is available while shards are
  under 999. The purchase wrapper is unchanged.

## Echo Bundles: the exchange menu's own purchase call (1.3 wip, untested)
- Owner: buying Magic Echo Shards×100 from Dietrich does not work (the line is now selectable).
- Cause: the exchange menu does not buy through the three shop calls the patch wrapped. ShopMenuItem_Trade's decide
  (0x1733C70 / 0x1733EA0) calls 0x8AA800, which puts the product in the bag with its own `bl 0x8a25c0` at 0x8AAAD0.
  That call now goes through the same conversion function (78 records). So the carrier bought from Dietrich was
  stored as the carrier item; any already in the bag stay there (they are not converted afterwards).

## Tialla weekday rows; perch Fortuna as the army unit (1.3 wip, untested)
- Owner: Dietrich now has the exchange icon and sits in the top shop rows; Tialla has no icon. The difference in the
  data: Dietrich (like Cai and Theodora) has one hub row per weekday (曜日指定), Tialla had one plain row. Tialla's row
  ティアラ_FW店 becomes seven rows ティアラ_FW店_<day> (same spot, same list FW_Tialla). p1rec/tialla_fortuna_hub.py,
  backup p1rec/Hub_000.before_tialla_fortuna.bin. Whether the weekday rows are what gives the icon is inferred, not shown.
- Owner: the Fortuna beside each perch can't be given gifts or inspected. She is the game's facility person
  PID_拠点_止まり木フォトナ (a copy of Fortuna, not an army unit). Her four rows (フォトナ市街地 / 富裕区 / 参道 / 港) now
  apply only while Fortuna is not in the army (!加入中 フォトナ); four twin rows *_FW with the army unit PID_フォトナ and
  the same scripts (チャプター以後 3-2, Init_PerchFortuna) apply while she is (加入中). Her perch talk is unchanged.
- Requested but NOT built: Fortuna trading gifts for karma shards. Karma shards are not an item (no Item.bin row; the
  name is the currency label MID_Sys_Fragment, kept in game::CausationFile), so a shop line cannot hand them out. It
  needs a code patch that adds to that currency; the routine was not located yet.

## Anatolia and Fabio: weekday seller rows, roaming on the other days (1.3 wip, untested)
- Owner: change Anatolia and Fabio the same way as Tialla, but they should still roam sometimes.
- Hub_000.bin (p1rec/anatolia_fabio_hub.py, backup p1rec/Hub_000.before_anatolia_fabio.bin): アナトリア_FW店 -> four rows
  for Mon / Tue / Thu / Sat; ファビオ_FW店 -> four rows for Tue / Wed / Fri / Sun (曜日指定, same spots, same lists, Anatolia
  'Firm', Fabio 'Shop'). On the other three weekdays they have no seller row and use the free-roam spots; the wandering
  talk already opens their shop.

## Sellers roam three days a week; Fortuna trades a gift for 50 karma shards (1.3 wip, untested)
- Owner: all shop and exchange units should have roaming days. p1rec/seller_roam_days.py (backup
  p1rec/Hub_000.before_roamdays.bin) removes three weekday seller rows per seller (30 rows); on those days the unit
  uses the free-roam spots and the wandering talk opens the shop. At the spot: Cai Mon Wed Fri Sat; Theodora Tue Thu
  Fri Sun; Dietrich Mon Tue Thu Sat; Tialla Mon Wed Fri Sun; Esmeralda Tue Wed Fri Sat; Leda Mon Wed Thu Sun; Talimun
  Mon Tue Thu Fri; Majide Wed Thu Sat Sun; Mu Mon Tue Fri Sun; Credna Tue Wed Thu Sat; Anatolia Mon Tue Thu Sat; Fabio
  Tue Wed Fri Sun.
- Owner: Fortuna at the perch trades gifts for karma shards, 50 per gift.
  - Karma shards are the u32 at [[0x220AB10]+0x50] (player data; gold is +0x48), capped at 99999 by the game's own
    code (0x9D0514 spends them, 0x1967414 awards them).
  - Item.bin (p1rec/fortuna_karma.py, backup p1rec/Item.before_fortunakarma.bin): new carrier IID_FW_KarmaBundle
    "Karma Shards×50" / 因果碎片×50 (kind 14, use 23, 変換数 50, no 変換先); seven lists FW_Fortuna_<day>, one line each,
    priced at one gift from her profile: Mon Exquisite Ring, Tue Blue-Rose Bouquet, Wed Eastern Tea Leaves (her three
    favourites), Thu Red-Rose Bouquet, Fri Morfis Tea, Sat Flower Painting, Sun Eastern Earrings.
  - `Echo Bundles` (p1rec/echo_bundle.py, 101 records): in the purchase function a carrier with no 変換先 adds
    count x 変換数 to the karma shards (cap 99999), stores nothing and reports "stored" so the price is taken; in the
    room-check function such a carrier always has room.
  - New Script/hub/Hub_000_Part3.bin.zst (p1rec/fortuna_talk.py): Talk_PerchFortuna calls a new FWFotShop after the
    talk, which opens 'Firm' with FW_Fortuna_<weekday> (IsWeekString; RunStartFacility imported from HubHeader_Event
    as HubXml_Character does). Applies to both the facility Fortuna and the army-unit rows.
- Not known: whether the module accepts the added import; whether the karma count on screen refreshes at once.

## Hub script slots repaired; perch Fortuna back; skirmishes 12 -> 10 (1.3 wip, untested)
- Owner: after the last build Fortuna was gone from every perch.
- Cause found: a character row in Hub_000.bin has six script slots and the game's file is strict about them - slots
  1-3 hold conditions, slots 4-6 hold what the row does. Each script name is used in only one kind of slot in the
  whole of the game's file (曜日指定 1397x condition, 自由行動 355x condition, 施設アクセス可拡張 39x condition, 月会話 96x
  action, 施設開始拡張 51x action, Init_PerchFortuna 4x action, ...). The mod's row writer packed scripts from slot 1 on.
  The Fortuna rows written last time had Init_PerchFortuna in slot 3 (a condition slot), so the rows never applied.
  The same thing explains earlier reports: a seller row with three scripts had 施設開始拡張 in slot 3 (Cai not at his
  spot until he got weekday rows; Tialla without icon until she got weekday rows - the fourth script moved it to slot 4).
- p1rec/hub_slot_repair.py: 38 mod rows re-laid (conditions in order into slots 1-3, actions into 4-6): Seteth's
  rows (アニメ再生 / 会話 / 月会話 were in condition slots), Centurion's rows incl. the Aurora room guide, Castor's A50
  row, the dungeon Bertrand row. 8 rows have four conditions and only three condition slots; they are left as they
  were (their fourth condition sits in an action slot and is not checked): アナトリア_FW, マーナ_FW, オルヘル_FW,
  ベルトラン_FW自由, カストール (A50), アウロラ_FW x2, マーナ_FW3部酒場.
- Credna's four seller rows: 加入中 dropped so 施設アクセス可拡張 is in a condition slot (曜日指定, !キャラ配置済,
  施設アクセス可拡張 | 施設開始拡張).
- Perch Fortuna (p1rec/fortuna_restore.py, fortuna_twin2.py): per perch, first a row with the army unit PID_フォトナ
  (加入中 フォトナ, チャプター以後 3-2 | Init_PerchFortuna), then the game's facility person with the extra condition
  !キャラ配置済 <unit row>. If the unit row does not place her, the facility Fortuna does.
- Skirmish size: Gmap.bin, all 189 forces of 種類 1 from 12 members to 10 (p1rec/skirmish10.py, backup
  p1rec/Gmap.before_skirmish10.bin). Encounter maps keep 12 slots per side.

## 1.3 packaged (2026-11-28, not published)
- Packaged as 1.3 on the owner's word, but the owner did not publish it; the entries below are part of 1.3 too.

## 1.3: Anna's Part 3 shop sells a premium selection that changes daily (untested)
- Owner: buff Anna's shop with more premium selections (daily selection).
- Before: in Part 3 she sold six stat boosters once (stock 1, no restock).
- Item.bin (p1rec/anna_daily.py, backup p1rec/Item.before_annadaily.bin): seven lists FW_Anna_<day>, 53 rows, each
  item at its own price, stock 1, restocked every chapter. Mon the ten stat boosters (the six + Giant Shell, Talisman,
  Black Pearl, Shoes of the Wind, 20000 each); Tue the six rings, Haze Badge, Sea-Spirit Charm; Wed the five break
  amulets; Thu Wander / Scourge / Bolt / Conflagrant / Verdant / Nullwind / Spirit Gem; Fri Victory / Poisonhunt /
  Poisonbane / Challenge / Sacred / Miracle Gem; Sat the six skill treatises + three luxury food crates; Sun the six
  skill manuals + Luxury Weapon Crate + Da Mina Crate.
- Hub_000.bin (backup p1rec/Hub_000.before_annadaily.bin): her Part 3 row アンナさんの店 becomes seven weekday rows
  (曜日指定, 施設アクセス可拡張 Shop FW_Anna_<day>, フラグチェック 共有_特殊_ソレル外伝_クリア | 施設開始拡張), same spot, same
  unlock flag. Her Part 1 chapter stock is unchanged.
- Not known: whether the shop still carries her name in its title with a different list name.

## 1.3: Orchel trades rare metals for Magic Echo Shards; sellers alternate at their spots (untested)
- Owner: Orchel exchanges Magic Echo Shards for Orichalcum and other very rare metals, with the same location setup
  as the other sellers; all sellers alternate, schedule-wise, whether they stand at the Summit.
- Item.bin (p1rec/orchel_exchange.py, backup p1rec/Item.before_orchel.bin): list FW_Orchel, 7 rows, item for item,
  unlimited: Orichalcum 30 shards, Adamantine 30, Agarthium 10, Umbral Steel 10, Blue Snoll 3, Spellshard 3,
  Nemearite 1 (1 shard per 1000 G of the metal's price).
- Hub_000.bin (backup p1rec/Hub_000.before_orchel.bin): Orchel's seller row at 93.6 / 0 / 221.2 in the sellers' area
  (6.1 from the nearest other row), 'Firm' FW_Orchel, 加入中 オルヘル. Talk script (p1rec/roam_shops.py): Orchel added,
  her wandering talk opens the exchange.
- p1rec/seller_alternate.py: every seller's weekday rows rebuilt into two groups. Group A at the spot Mon / Wed / Fri /
  Sun: Cai, Dietrich, Esmeralda, Talimun, Mu, Anatolia, Orchel. Group B at the spot Tue / Thu / Sat: Theodora, Tialla,
  Leda, Majide, Credna (her city spot), Fabio. On the other days they roam. Anna stays every day (she is not an army unit).
  This replaces the three-roaming-days pattern of 1.3.

## 1.3: Anna alternates too (untested)
- Owner: Anna is in the army. Her Part 3 shop rows are cut to Tue / Thu / Sat (group B; backup
  p1rec/Hub_000.before_annaalt.bin); on the other days she roams and her wandering talk opens that day's list
  FW_Anna_<day> (p1rec/roam_shops.py). The wandering talk does not check her shop's unlock flag
  (共有_特殊_ソレル外伝_クリア); her spot rows still do.

## 1.3: Credna at the Summit, sharing Anna's spot (untested)
- Owner: move Credna up to the Summit; someone should take Anna's spot when she is away.
- Hub_000.bin (p1rec/credna_summit.py, backup p1rec/Hub_000.before_crednasummit.bin): Credna's three city seller rows
  removed; four rows クレール_FW店_<月水金日> in キャラ_A30_3部 at Anna's position and facing (79.6 / 0 / 224.8), Shop
  FW_Credna_<day>, conditions 曜日指定 + !キャラ配置済 クレール (so a story row that places her wins, as before) +
  施設アクセス可拡張. Anna has the spot Tue / Thu / Sat, Credna Mon / Wed / Fri / Sun; each roams on the other's days.

## 1.3: Cai can enter the desert in Part 1; town characters can be invited to meals (untested)
- Owner: give Cai access to the desert area in Part 1. Gmap.bin 関所 G_カイエン関 (the checkpoint that opens 砂漠の入口):
  カイ禁止 1 -> 0 (backup p1rec/Gmap.before_caidesert.bin). Its renown requirement (名声レベル 5) is unchanged. The other
  six checkpoints closed to Cai (ムスター橋, ソルト南, ル・モンテ, シルバス小門, リーザ小門, ルドリア) are unchanged.
- Owner: a player on Cai's route, Part 1 chapter 9, cannot invite Klapka to meals although he stands in Dagsion.
  Found: the facility unit list (0x148E480) sets flag bit 1 on an entry whose whereabouts has no place or a place other
  than the player's, and that greys the unit out. Whereabouts come from GameData/Situation.bin (rows per character:
  from date -> place). The gods have 1449/1/1 帝都ダグシオン and can be invited; Klapka, Long, Aurora, Castor and others
  had no place in Part 1. This also explains the earlier "listed but greyed" finding for Long and Klapka.
- New file GameData/Situation.bin (p1rec/situation_dagsion.py; the game's file + 11 rows / 3 groups, 636 -> 647 rows):
  1449/1/1 帝都ダグシオン for Klapka, Aurora, Castor, Long, Kouka (row inserted), Tahonia, Troia, Fabio (their empty
  1449/1/1 row filled), Fortuna, Mahna, Ishmael (not in the table: new groups). All other characters' rows identical.
- Not changed: Bonaparte and Tobias (their rows are dated 1446, left alone). Not proven in game.

## 1.3: Anna always at her shop; Credna sells in her temple; Anatolia teaches Kunlun magic and qi skills (untested)
- Owner: since Anna got spot days she is nowhere to be found on the other days; make her always show. Her seven weekday
  rows are back (daily premium list every day). She apparently is not among the units the hub lets roam.
- Owner: Credna and the other four gods never leave their temples any more. Found: the game's own temple rows
  (キャラISM_A110/A120/A130/A150/A161_3部, condition フラグチェック 神殿_転移_<god>神殿) place each god in the temple once
  that temple's transfer is unlocked; the mod's city rows only apply while the god is not placed, so from then on they
  stay in the temple. Not changed.
- Credna: her four Summit rows (at Anna's spot) are removed. Her shop now opens in the temple: Script/hub/Hub_000_Part3
  (p1rec/fortuna_talk.py), Run_MID_LGV_3ISM_c02_Cla_m01 calls a new FWCreShop after the talk has ended, which opens
  'Shop' with FW_Credna_<weekday>. No shop icon over her (the temple row is not split by weekday).
- Anatolia (p1rec/anatolia_teach.py, backup p1rec/Item.before_anatoliateach.bin): 13 new items, clones of Archive B
  (用途 16 + 付与スキル), added to FW_Anatolia after the four gun trades (4 -> 17 rows), unlimited:
  Kunlun magic for 2 Spellshards each - Wandering Wall, Glass Wheel, Earth's Jaws, Sandstorm Battalion, Sword of
  Judgment, Hulking Help; qi skills for 2 Warrior's Soulstones each - Celestial Flow (tier 1), Qi Mastery, Qi Gong,
  Reversing Palm, Yin-Yang Reversal, Continuum, Meridian Expansion. Names = the spell / skill names; help as the
  manuals. Needs `Authority Manuals`. The Kunlun spells carry story flags (使用許可_*) like the Hidden arts.

## 1.3: Anatolia sells only equippable skills (untested)
- Owner: only sell equippable skills. Dropped from FW_Anatolia the three qi lines whose skill is 種類 10 (a fixed
  personal skill that has no equip slot): Celestial Flow, Qi Mastery, Qi Gong. Kept: Reversing Palm, Continuum,
  Meridian Expansion (種類 1, abilities) and Yin-Yang Reversal (種類 2, combat art), plus the six Kunlun magic tomes
  and the four gun trades. 17 -> 14 rows. Backup p1rec/Item.before_anatoliaequip.bin.

## 1.3: Chinese help of the karma shard item no longer names the patch in English
- Owner: English in the Chinese version again (a patch name). MIID_H_FW_KarmaBundle (CNzh): “Echo Bundles” -> “魔响礼包”,
  now two lines. Scan of every mod-changed Chinese text for Latin words afterwards: none left (only the game's own
  <BLN> / <DLG> tags). The option folder itself keeps its English name `Echo Bundles`.

## 1.3: Kunlun tomes teach an unlocked copy of the spell (untested)
- Owner: Sandstorm Battalion and Hulking Help are not added when the tome is used; the other magic and abilities work.
- Cause: five of the six Kunlun spells carry a story flag (必要フラグ 使用許可_<spell>). In the owner's saves the flags of
  Glass Wheel, Earth's Jaws and Sword of Judgment are set (value 1) and those of Sandstorm Battalion and Hulking Help
  are absent - exactly the two that fail. Wandering Wall has no flag.
- Skill.bin (backup p1rec/Skill.before_kunlunfree.bin): five new rows SID_FW_<spell>, copies of the five flagged spells
  with 必要フラグ empty (every other cell equal, same 強制装備 item). Item.bin: the five tomes' 付与スキル point at the
  copies. Anatolia's own spells and their story unlocks are untouched.
- Tomes already used gave the original skill: Sandstorm Battalion / Hulking Help will show on those units once the
  story sets the flag; buy and use the tome again to get the unlocked copy now.

## 1.3: Keep Own Mount no longer breaks mount swaps (bug fix, untested)
- Report from a player (Cai's route): switching a unit's assigned mount shows several mounts equipped until the menu is
  closed, then the newly chosen one is gone; a unit that changes to a class without a mount still shows one equipped.
- Cause: the 1.3 `Keep Own Mount` folder changed two instructions INSIDE the mount release routine 0x948FE0
  (0x949114: the unit's slot is not emptied; 0x9490D4: the list entry's owner is not cleared). That routine has ten
  callers - the stable menu, the swap and the class change use it too - so no mount could be unassigned any more. The
  old entry stayed owned by the unit, and the next sync restored it over the new choice.
- p1rec/keep_mount.py (old version kept as keep_mount_v3records.py), still 3 records: the release routine is back to
  the game's code. In the force-change sync 0x9480E0 only: 0x9482D4 stays removed (slot kept when the mount is not in
  the list), and the two "unit is not on the army side" branches 0x948148 / 0x948170 now go to the routine's plain exit
  0x9482D8 instead of the release hand-off. A unit with no force or an empty slot still reaches the release.
- Saves played with the 1.3 folder can hold mounts that are still marked as owned by a unit that no longer rides them.
  The patch does not clean those up.
- The Dagda entrance (the reason for the folder) was confirmed with the old records; with the new ones it is untested.

## Release 1.3 (2026-11-28)
- Owner: 1.3 was never published; everything up to here is 1.3. Entries marked untested were not all confirmed in game.

## 1.4: Da Mina Crate back to the game's contents; new Chaos Loot Crate (untested)
- Owner: restore the original Da Mina Crate loot table and put the changed table on a new box, "Chaos Loot Crate".
- Item.bin (p1rec/chaos_crate.py, backup p1rec/Item.before_chaoscrate.bin): draw table ダ・ミナの武具箱 178 -> 6 entries
  (the game's six Da Mina items; checked equal to the game's file). New draw table FW_カオス箱 = the 178 entries
  (every piece of gear incl. lord / god weapons and the enemy-only relics, weight 1 each), copied with fresh row ids
  (抽選 136 -> 137 tables). New item IID_FW_ChaosCrate "Chaos Loot Crate" / 混沌战利品箱, clone of the Da Mina Crate,
  抽選グループ FW_カオス箱, 8000 G (sells for 1600).
- Where to get it: Talimun's seven lists and Anna's Sunday list, one in stock, restocked each chapter. The Part 2
  chapter boxes and every place that gave a Da Mina Crate now give the original six-item crate again.
- Not changed: the Da Mina Smithy Box (技巧ダ・ミナの武具箱) still has its expanded 183-entry table.

## 1.4: new option folder "Crates Roll When Opened" (untested)
- Owner asked how crates are randomised and for a patch so they can be save-scummed.
- How the game does it: when a crate (用途 17) is obtained, a number 1..1000 is drawn from the game's general random
  generator (xorshift state at [[0x216AF10]], lock 0x21A6898) and stored in the crate instance (bits 4-13 of the item
  word; 0x8B7610-0x8B768C on gain, the same in the shop buy routines). Opening calls 0x9A48A0(table, number - 1, 1000):
  entries with a met condition are listed, and the entry k is taken where number x total weight falls under the running
  sum of weight x 1000. Nothing is removed from a table after a win. So a crate in the bag always gives the same item.
- p1rec/crate_reroll.py, 37 records: the call at 0x8BA3C0 in the item effect goes through a small ordinary function
  that draws a fresh number with the same generator step under the same lock and passes it on. The effect stores the
  drawn item itself for the result (ctx+0x110).
- Not known: whether the generator's state is written to the save. If it is, a reload repeats the same roll until
  something else in the game uses the generator.

## 1.4: Anatolia's exchange priced in ingredients by weekday, limited stock (untested)
- Owner: make her items cost more; plants / fish / meat on different days; limited stock per chapter (1 for the rarer
  ones, 2-3 for the more common ones); don't sell the refined gauntlets.
- Item.bin (p1rec/anatolia_days.py, backup p1rec/Item.before_anatoliadays.bin): seven lists FW_Anatolia_<day>; plants on
  Mon / Thu / Sun, fish on Tue / Fri, meat on Wed / Sat. The days of one kind point at the same twelve rows (three row
  sets), so if the game keeps stock per row a line bought with plants on Monday is also gone on Thursday.
  Lines and stock (= restock per chapter): Salamander 1, Zerberus 1 (the +5 and +3 guns are gone); Wandering Wall 3,
  Glass Wheel 2, Earth's Jaws 2, Sword of Judgment 1, Sandstorm Battalion 1, Hulking Help 1; Yin-Yang Reversal 3,
  Reversing Palm 2, Continuum 2, Meridian Expansion 1.
  Price, two ingredients of the day's kind (by the game's グレード 1-3): stock 1 -> 5 top-grade + 10 mid-grade; stock 2
  -> 3 top-grade + 8 mid-grade; stock 3 -> 5 mid-grade + 10 common. Which ingredient is fixed per line.
- Hub_000.bin: her four seller rows open FW_Anatolia_<day>. Talk script: her wandering talk opens the day's list.
  The old list FW_Anatolia now holds the plant rows and is not opened by anything.

## 1.4: Bonaventure runs Training Drills in Parts 1 and 3
- Hub_000.bin: Bonaventure's talk action becomes 施設開始拡張 [his talk, 'SortiePlan', ''] (same action slot), so he
  speaks and then the Part 2 sortie-planning menu opens. Rows: キャラ_A1_1部 ボナパルテ_FW (Thursday), キャラXXX_A1_3部
  ボナパルテ (Thursday), and his Theodora-route free-time rows in Part 1 ch. 4, 5, 7-12. Conditions/positions unchanged.
- New code patch folder `Drills In Every Part`: 0x95929C `csel w22, wzr, w22, eq` -> `mov w22, wzr` (the drills
  item's Part 2 check). Training and Volunteer in that menu keep their Part 2 check.
- Drill maths (unchanged): target Lv = clamp(floor(sum of the 12 highest unit levels / 12) - 2, 1, 99); the two
  numbers are Variable.bin 拠点_軍針_鍛錬_上位人数 (12) and 拠点_軍針_鍛錬_レベル差 (-2). Units below the target get
  exactly the Exp to reach it (0x1454E30), once per chapter.

## 1.4: Bonaventure's menu: Training Drills + Group Drills, no Group Service; drill formula folder
- `Drills In Every Part` v2 (13 records): 0x95929C and 0x9598FC -> `mov wN, wzr` (Part 2 check of Training Drills
  and Group Drills); 0x9CAB58 `bl 0x1714cc0` -> routine that adds the Group Service item only in Part 2 and otherwise
  releases it with 0x9CB050.
- New folder `Drill Level Formula` (6 records): 0x9597D0 -> `mov x8, #3` (units summed), 0x95983C -> `mov w19, wzr`
  (level offset), 0x959884 `udiv w8, w21, w20` -> `bl` leaf routine dividing the sum by 5. Builder constants
  TOP/DIV/DIFF in p1rec/drill_formula.py. Variable.bin is not changed.

## 1.4: drill formula = top 3 / 3; Shattering Fist
- `Drill Level Formula` now 2 records, both in place: 0x9597D0 -> `mov x8, #3`, 0x95983C -> `mov w19, wzr`
  (the game's own divide by the number summed stays).
- Shattering Fist (破砕の巨拳), a spell the game ships without an item or skill (text MIID_CrushingFist, AssetTable
  条件 AID_破砕の巨拳 -> 魔法 MagicConron_SandArm, EX spot entry only): new Item IID_破砕の巨拳 (clone of Earth's Jaws;
  our numbers: might 15, weight 15, range 1-2, hit 85, 3 uses), Skill SID_FW_破砕の巨拳 (強制装備 the item), tome
  IID_FW_Kunlun_06 (MIID_FW_Kunlun_06). Anatolia's three row sets get a 13th line, stock 1, 5 top-grade + 10
  mid-grade ingredients of the day's kind. p1rec/shattering_fist.py.

## 1.4: diadem, learnset additions, Stone of Lament, Song of Warding (p1rec/batch1128.py, stone_lament.py)
- Person.bin: PID_カイ 強制スキル + SID_献身の天冠 (Diadem of Constancy).
- Growth.bin, level-1 rows: LID_イシュマール and LID_アナトリア + SID_神力の覚醒 (Divine Awakening; every unit using
  those lists gets it, the enemy Anatolia rows included); LID_マーナ + SID_冥府の臓物 (Underworld Viscera) and
  SID_FW_冥護の歌（マーナ）; LID_カーラ + SID_FW_守りの歌, SID_FW_祈りの歌.
- Skill.bin: SID_FW_守りの歌 / SID_FW_祈りの歌 (copies of SID_FW_狩猟の歌 with the game's Def / Res chant effects);
  SID_FW_冥護の歌（マーナ） "Song of Warding" / 冥护之歌 (copy of her Song of Passion, no use notice) granting
  SID_[e]FW_冥護の歌[効果] (copy of the Passion effect: same 周期/寿命; carries Underworld Boon's 効果 25 / 値 50 and
  its 無効スキル lists; 同時習得 SID_冥府の加護持ち); SID_FW_嘆きの飛礫.
- Item.bin: IID_嘆きの飛礫 Stone of Lament (clone of Earth's Jaws, AID_嘆きの飛礫; our numbers: might 8, weight 6,
  range 1-3, hit 100 + SID_必中攻撃, 5 uses), tome IID_FW_Kunlun_07, 14th line in Anatolia's three row sets, stock 1.

## 1.4: Eishet and Yanjin as recruits (2026-11-28, untested)
Builders: p1rec/build_pair_skills.py, build_pair_data.py, build_pair_msgs.py, build_pair_extras.py; saves fix_supports5.py,
save_pair.py. Backups: p1rec/bak_pair/.
- Person.bin PID_イシエト / PID_ガンシン (the game's own entries): flags 39, 身分 1, 3部前 2, roster no. 79 / 80, classes
  The Eternal / Druid, growths = the game's +10 each (Eishet 76/76/70/64/52/28/64/52/52, Yanjin 58/34/76/58/70/46/46/64/46),
  caps 255, lists LID_汎用 + own, bond links RID_イシエト / RID_ガンシン, starting weapons Velheit / Azaga's Bow.
  Eishet ranks Axe 11, Brawl 9, Black 9, White 9; Yanjin Bow 7, Black 11, White 5.
  Forced: Underworld gauge; Eishet Diadem of Constancy; the pair markers; own class ability rows.
- Skill.bin:
  - Eishet: Devoted Tide SID_FW_献潮 (personal; on hit heals half the damage, Trigger % = Lck; from Hidden Soulrend's
    effect), Undertow SID_FW_引潮 / ＋ (Lv 20 / 35; hit inflicts Slow, Trigger % = Str / always; from Reversing Palm),
    class ability Unending Vigil SID_FW_ucls_イシエト (Dark Light's after-combat heal) + SID_[e]FW_ucls_イシエト (cannot
    suffer a follow-up, Trigger % = Lck), both gated on the The Eternal marker.
  - Yanjin: Furnace Heart SID_FW_炉心 (personal; attacks first -> Atk+4, Hit+15; from Windstorm), (replaced later by Unbroken Core) Ember Mark SID_FW_燼印 / ＋
    (magical hit inflicts Def/Res Shift, Trigger % = Mag / always), class ability Silent Liturgy SID_FW_ucls_ガンシン
    (at least 8 damage) + SID_[e]FW_ucls_ガンシン (magical hit inflicts Silence, Trigger % = Mag / 2), Druid marker.
  - Hidden pair: SID_[e]FW_mk_Eishet / mk_Yanjin (range 1 aura markers, copies of Cai's), SID_[e]FW_Yanjin_with_Eishet
    (回避 +50), SID_[e]FW_Eishet_with_Yanjin (物防 +10, 魔防 +10).
  - Spells: SID_FW_溺者の軍勢 / IID_FW_溺者の軍勢 Drowned Legion (copy of Sandstorm Battalion: summons 3 PID_FW_召喚_マミー,
    dark-magic type, map effect Bmap_BrazeArts_Song_Summon; cast animation still Sandstorm Battalion's);
    SID_FW_冥力 / IID_FW_冥力 Abyssal Vigor (black, range 0, grants SID_[e]FW_冥力[効果] Str+8, same duration as Magic Shield).
- Growth.bin: LID_イシエト (from Tahonia's list; black slots = Dora, Slime, Abyssal Vigor, Banshee, Death, Drowned Legion,
  Luna; white Heal, Physic, Recover, Restore, Aura) and LID_ガンシン (from Tialla's; black = all seven dark spells; white
  Heal, Physic, Ward, Thanatos).
- Reliance.bin: bond table 77 -> 79 (Eishet-Yanjin 4, Eishet-Mahna 3, others 1), 9 scout rows each (Renown 10).
- Profile.bin: scout text, roster fields, tastes and gifts. Variable.bin: ファストトラベル_イリアナ / _ガンシン switch on once
  met. Timeline_Com.bin: two recruit-allow rows (58 -> 60). Situation.bin: both get 帝都ダグシオン. Hub_000.bin: Part 1
  Dagsion rows イシエト_FW (Long's spot) and ガンシン_FW (Klapka's spot), Thursdays.
- Msg USen/CNzh: 570 entries (skills, spells, scout talk, scout info, gifts, meals, likes, 20 monthly lines each,
  level-up, class change, roster) plus bath and theatre lines. No voice clips exist for them, so these are silent.
- Not done: perch (bird) lines for the two.
- Saves: support tables converted to 79 units in every save; both added at Lv 50 from the save's Maria record (classes
  unlocked, masteries maxed) in the 27 saves that have an army, and appended to the Part 2 clear roster where present.

## 1.4: Yanjin's Lv 20 / 35 skill is Unbroken Core (p1rec/yanjin_core.py)
- SID_FW_不壊の核 / ＋ (from the survive effect, 効果 23, in Kouka's class ability): a fatal hit leaves 1 HP,
  Trigger % = Mag / 2, + = Mag. LID_ガンシン Lv 20 / 35 rows and the 27 save copies switched; Ember Mark rows unused.

## 1.4: perch lines get speaker + expression; Eishet / Yanjin perch lines and voice clips (untested)
- Cause of "only the mouth moves" at the perch: the game's own bird lines carry the speaker (attribute field 3) and a
  facial expression (field 6); the lines written for the added units were built from an attribute-less entry and had
  neither. bird_build.py now sets both on all 252 such lines (18 units x 14: Castor, Klapka, Maria, Anna, Aurora, Long,
  Fortuna, Kalla, Jurah, Smyrnos, Credna, Tahonia, Mars, Gladius, Cleobulus, Myson, Eishet, Yanjin); expressions follow
  the game's own spread per line type (greeting ニコ / 期待, questions 期待 / ニコ / 同意 / 喜び同意 / 企み / 歓喜, goodbye
  期待 / ニコ), with own sets for Maria, Long, Mars, Eishet, Yanjin.
- Eishet and Yanjin: 14 perch lines each (bird_data.py), Facility.bin 止まり木質問 rows (82 -> 84), FacilityScene.bin
  施設_キャラ反応 rows (84 -> 86).
- Voice (p1rec/pair_voice.py): their scout, gift, meal, likes, monthly, level-up and class-change lines point at short
  voiced story lines through attribute fields 14 / 15, as Castor's added lines do. Eishet: "I see.", "Is that so?",
  "Hmph!", her giggle, "Eeheehee! It's too good!". Yanjin: "Hm.", "Hm?", "Hrm...".

## 1.4: Eishet / Yanjin support bonuses; hub lines taken from their story dialogue (untested)
- Reliance.bin 特殊支援 (325 -> 335), p1rec/pair_supports.py: Eshmel-Eishet AS+1, Cai-Eishet Hit+5, Dietrich-Eishet Atk+1,
  Mahna-Eishet Crit+5, Eishet-Yanjin Avo+5, Eshmel-Yanjin AS+1, Bertrand-Yanjin Atk+1, Fabio-Yanjin Rsl+1,
  Hong Hua-Yanjin Hit+5, Tialla-Yanjin Avo+5. Bond values (支援一覧) for those pairs: Eshmel 4, Mahna 3, the others 2,
  Eishet-Yanjin 4. Save layout unchanged (still 79 units).
- p1rec/pair_voice_lines.py: 28 hub lines (scout talk, gift reactions, monthly, level-up, class change) are now their
  own voiced story lines word for word, with the voice reference pointing at that line (Eishet 19, Yanjin 9). The
  English text is the voiced line; the Chinese is the game's translation, adjusted where the original addressed
  someone else. The remaining lines keep the short clips.

## 1.4: Maria, Long, Castor, Fortuna hub lines use their story dialogue (p1rec/voice4.py, untested)
- 26 mod-written hub lines are now their own voiced story lines word for word, with the voice reference (attribute
  fields 14 / 15) pointing at that line: Maria 12 (scout talk, gifts, meals, likes), Castor 6 (gifts, meal, likes),
  Fortuna 5 (gifts, meal), Long 3 (scout, likes).
- 133 other mod-written hub lines of theirs that had no voice reference (scout talk, gifts, likes, second monthly
  lines) get one of their short clips by mood; their mod-written level-up / class-change lines too. The game's own
  lines are untouched. Backup: p1rec/bak_voice4/.

## 1.4: Abyssal Vigor uses the Berserk staff's cast animation
- Item.bin IID_FW_冥力 アセットフラグ AID_マジックシールド -> AID_バサーク (AssetTable 魔法 Rod_Berserk), a support-spell
  animation with a hostile look instead of Magic Shield's. The attack-spell animations (MagicDark_*) were not used:
  they are built for an attack on a target, and this spell is a self buff.

## 1.4: Eishet / Yanjin remaining line families; supports maxed in saves
- p1rec/build_pair_facility.py: arena training (6), temple service (10), world-map exploring (3) / camp (5) / failed
  capture (1), task-strength lines (4) and fast-travel help for both, USen + CNzh, cloned from Troy's entries.
  Finding: the 13 units added earlier (Long, Maria, Castor, Fortuna, Anna, Klapka, Tahonia, Gladius and the six gods)
  have none of the arena / service / strength families; Gladius also has no dining lines. Not filled yet.
- Saves (p1rec/max_supports.py): every pair in every support table copy set to 3200 points.

## 1.4: facility lines of the added units get a voice that can play (p1rec/facility_voice.py, untested)
- Report: Eishet / Yanjin silent at dining, theatre and bath. Read the game's voice lookup (0x115A770): a line plays
  (1) the voice of the label in ReferenceUSen / ReferenceJPja (attribute offsets 65 / 61), else (2) the cue V_<label>
  for MID_EV / SC / BD / LevelUp / SV_... labels, else (3) V_PTV_<voice>_<NN> from the PartVoice number (byte 53).
  A reference to a movie subtitle (MID_MV) or a hub line (MID_LGV) resolves to nothing.
- Found: bath, theatre-act and theatre-watch lines of all 16 added units had no voice pointer at all (192 lines);
  17 Eishet lines pointed at a movie subtitle (her giggle); 22 dining / scout lines of the gods and Long pointed at
  hub lines with no clip; 36 food-arrival lines (LikesDislikes) of 9 units had none.
- Fix, USen + CNzh: units with reaction clips get a PartVoice number by mood (only clips the game's own lines use
  for that unit); Eishet, Yanjin and Gladius (no reaction clips) point at their short voiced story lines
  ("Eeheehee! It's too good!", "I see.", "Is that so?", "Hmph!" / "Hm.", "Hm?", "Hrm..." / "Hmmm.").
  Backup of the message files: p1rec/bak_facvoice/.

## 1.4: Eishet / Yanjin hidden pair skills grant Burst immunity (p1rec/pair_burst_immune.py, untested)
- Skill.bin: SID_[e]FW_Eishet_with_Yanjin and SID_[e]FW_Yanjin_with_Eishet 同時習得スキル += SID_汚染無効 (Blaze gauge
  never rises; the gods carry it) + SID_バースト無効 (cannot Burst; Orchel / Anatolia carry it). Granted while the
  hidden skill is held, so it is always on, not only when the two are adjacent. Only those two cells changed.
- Saves (p1rec/reclass3.py): Yanjin -> The Avatar, Long -> The Godhand, Nuzzuo -> The Calamity in every save's army
  and clear roster (class id only). Their own class abilities stay keyed to Druid / their old classes.

## 1.4: Iron Palm -> The Godhand, Silent Liturgy -> The Avatar (p1rec/ucls_move2.py, untested)
- Skill.bin: new class marker SID_[e]FW_job_ザ・ゴッドハンド (copy of the War Monk marker), added to the Godhand's
  所持スキル in Job.bin. SID_FW_ucls_ロン / SID_[e]FW_ucls_ロン now require it; SID_FW_ucls_ガンシン / SID_[e]FW_ucls_ガンシン
  require SID_[e]FW_job_ジ・アヴァタール. Help text names the new class (USen + CNzh).
- Person.bin: Yanjin's recruit class Druid -> The Avatar, so a newly recruited Yanjin has his class ability.
  Long's recruit class is unchanged (he starts in a base class).
- Saves (p1rec/reclass3.py): Nuzzuo back to Shadow Seeker in every save and clear roster; Yanjin and Long keep
  The Avatar / The Godhand.

## 1.4: 12 units per squad (untested)
- Variable.bin: 部隊編成_人数 初期値 8 -> 12 (one value). Saves do not store this variable (checked all 33), so every save
  picks up 12 from the game data. The squad unit list window (Gmap.arc blyt/Gmap_Troop_UnitList.bflyt) already holds
  12 rows (L_MenuItem00-11) in a scrolling viewport with a scroll bar, so no layout change was needed.
  Not checked: the five code sites that read the variable for fixed limits of 8.

## 1.4: squad list window shows 12 rows (p1rec/squad12_layout.py, untested)
- Owner's report: with the limit at 12 the squad view still only works for 8. Mods/romfs/Layout/Gmap.arc.zst (new file,
  from the owner's dump, 17 bytes changed in place): Gmap_Troop_UnitList window 640 -> 832 high, list viewport
  522 -> 714, summary box N_Corps y -496 -> -688; Gmap_Troop_Exchange L_Decide y -578 -> -770 and the Left / Right
  groups scaled to 0.767 so the taller lists end above the unit detail panel. No code patch: the list's 12 row parts
  already exist; the summary box sat over rows 9-11.

## 1.4: Gilchris (The Cavalier) and Lechner (The Calamity) recruitable (untested)
- Skills (p1rec/build_gl_skills.py). Gilchris: Royal Guard (SID_FW_近衛 + Silver Maiden's ally-count chain at range 1 +
  hidden Defense Fend copy; needs SID_ギルキルス本人), King's Order (SID_FW_王命, Dance copy, 回数 1), Price in Flesh / +
  (Counterflurry copy, Def / 2 and Def), class ability Tyrant's Command (foes within 2 Hit-15; gambit +1) keyed to new
  marker SID_[e]FW_job_ザ・キャバリアー (both Cavalier classes). Lechner: Off the Leash (kill -> Mov+1 stack 3, whole map),
  Play with Prey / + (hit -> Mov-1 / -2 on foe; move 2 / 3 after combat), class ability Mad Dog's Run (Pass; act again
  after a kill, Spd / 2 %) keyed to new marker SID_[e]FW_job_ザ・カラミティ.
- Data (build_gl_data.py): LID_ギルキルス (from Lysander's with orders, Khamsin, Pivot Strike, Knightkneel, Giant Breaker,
  Bloodbath, Instant Strike, Luck Fend, King's Order Lv 1, Barge Through Lv 10), LID_レヒネル (from Nuzzuo's with Shadow
  Gambit, Dropshadow Blade, Encloser, Leg Shot, Breakaway Shot, Surprise Shot, Foul Play, Close Quarters, Close-Call
  Evasion, Pass, Infantry Canto, Surprise Attack, Overtake Lv 5, Ambush Lv 10, Blink of an Eye Lv 15). Person rows
  (roster 81 / 82, growths = game +10), bond table 79 -> 81, 9 scout rows each, Profile, recruit-allow rows (62),
  Hub_000 Part 1 Dagsion rows on Mondays (Anna's and Diego's spots), Situation.bin, perch rows.
  No fast-travel entry: the game has no ファストトラベル variable for either.
- Special supports 335 -> 342 (gl_supports.py): Aswan-Gilchris Hit+5, Nathan-Gilchris Prt+1, Bertrand-Gilchris Crit+5,
  Gilchris-Lechner Avo+5, Leda-Lechner Crit+5, Yanjin-Lechner Hit+5, Mahna-Lechner AS+1.
- Text USen + CNzh: skills, scout talk, scout info, gifts, meals, likes, strengths, 20 monthly lines each, level-up,
  class change, roster, bath, theatre, arena, temple service, world map, perch (14 each). Voice (gl_voice.py): 258 lines
  each point at their own voiced story lines (no reaction clips exist for either).
- Starting weapons: Gilchris Silver Lance +3 / Silver Axe +3; Lechner Shadowing Sword, Azaga's Bow, Hedagg's Dark Bow.
  Yanjin's starting item is now a Concoction (bows moved to Lechner).
- Eishet / Yanjin: SID_汚染無効 + SID_バースト無効 are now also forced skills, so the Burst immunity does not depend on
  how 同時習得 treats the pair skill's adjacency condition.
- Saves (gl_save.py, gl_save_copy.py): support tables 79 -> 81 units (all pairs max), both added at army level
  (Lv 50; Lv 71 in the d80243b4 Auto) in 28 saves and the clear rosters, Yanjin's two bows removed.

## 1.4: option folder "Cavalier Horse Glow Follows Colors" (p1rec/cavalier_glow.py, untested)
- Owner supplied CD_298 / CD_298m (.bfres + .matb). The .matb shows material Mat_Dress, shader Chara, variant
  Dress_ColorMaskEM, with ChangeColorR0/G0/B0 (unit colours, already written by the game) and fixed EmissionColor
  (0.305, 1.0, 0.156) and DissolveEdgeColor (0, 0, 0). The game never writes those two, so they cannot follow the unit
  from the files alone; the model files are not changed and not shipped.
- AssetTable.bin: scar colour and tattoo colour 0x464C5743 (no scar / tattoo mask on those rows, so neither is drawn)
  on the two mounted Cavalier rows (JID_ザ・キャバリアー 男 / 女) as a marker. A character's own scar row replaces the
  first and its tattoo row the second; the patch accepts either. Only Bertrand has both, so his stays green.
- Code patch (records and gaps as printed by the builder; 19+ padding gaps at 0x904224.., hook 0x10A73DC bl 0xBEE9E0 -> routine): after the game's own
  ChangeColorB0 call, if the marker is present, finds the Mat_Dress material and writes EmissionColor and
  DissolveEdgeColor (material vtable+0x40, as the game does for ChangeColor) with the unit's first colour, gamma
  converted and scaled so the brightest channel is 1. No overlap with any other patch folder.
- Not known: whether another system rewrites EmissionColor afterwards, and whether the rider's own Mat_Dress (if it
  shares the model object with the horse armour) is the material found first.

- Follow-up (owner): glow and dissolve edge must differ. EmissionColor = the unit's first colour (appearance +0x38),
  DissolveEdgeColor = its second colour (+0x3C), each converted and scaled separately. 167 records, 24 gaps.

## 1.4: Eishet / Yanjin facility text, skill icons, Gilchris class ability, Cavalier armour colour (untested)
- Facility lines (bath, theatre, dining, perch) of Eishet and Yanjin never showed. The game reads a unit's facility
  code through the profile group resolver (0x982200), which takes the last group member whose 条件 holds; vanilla
  puts placeholder rows in their groups (PRF_イリアナ, condition AID_イリアナ; PRF_ペリアンドロス, no condition),
  which have no code. Both rows taken out of the groups (p1rec/profile_group_fix.py); no Person uses them.
- Voice references (p1rec/voice_ref_safe.py): the game reads Expression / PartVoice / LipSync / Event from the
  referenced line when the line's own value is empty, so references of Eishet / Yanjin / Gladius / Gilchris /
  Lechner (233 lines) were moved from story lines with cutscene Event scripts to voiced story lines with none.
  Whether story-line voices play outside cutscenes is still unknown.
- Icons (p1rec/icons_fix.py, run after build_gl_skills.py): Royal Guard, King's Order, Price in Flesh(+), Mad Dog's
  Run, Crackshot, Yin and Yang had none (the game then looks for IconSkill_<SID>, which does not exist).
- Gilchris, Tyrant's Command: gambit +1 (mounted units cannot use gambits) replaced by "after defeating a foe, acts
  again, Trigger % = Def" (Lechner's Revitalize row with Def). Both sheets updated.
- Cavalier horse armour (Character/CD/298, 298m, owner-supplied models; w_armor/armor_colour.py): dark plates added
  to the colour mask's green channel (the unit's second colour) and lifted in the base colour from ~0.22 to ~0.60 so
  the tint shows; cloth stays on the first colour, crystals and glow unchanged. All 12 mips re-encoded ASTC 8x8;
  bytes outside the two textures unchanged. In both packs.
- Crash fix (owner's crash log: bad pointer while loading data): rewriting Gilchris's hidden class-ability row in
  place listed three pointer slots twice in Skill.bin's relocation table, so the game relocated them twice.
  Skill.bin re-encoded without duplicates; isfile.py now never writes a slot twice; build_gl_skills.py fixed. No
  other mod .bin had duplicate slots.
- Gilchris: secondary and tertiary colours swapped (AssetTable row AID_ギルキルス; p1rec/gil_colour_swap.py). His Cavalier armour plates are now tan/gold, cloth and glow stay crimson, dissolve edge gold.
- + tiers that did not replace their base (p1rec/tier_pairs_fix.py, run after build_gl_skills.py / build_pair_skills.py):
  Price in Flesh (Gilchris), Play with Prey (Lechner), Undertow and Unbroken Core (Eishet), Ember Mark (Yanjin) had
  separate names and equal or missing tier data. Now X＋ shares X's name with 引数 MID_Plus, 習得優先 1 -> 2,
  装備優先 200 -> 210, like Reversing Palm. The base names (and Reversing Palm's) got the argument tag the game's own
  tiered names carry, without which the "+" is not printed.
- Saves (p1rec/dedupe_tiers2.py on save2_out and save3/out; backups savebak_tiers2 / savebak_tiers3): every unit keeps
  only the highest tier it owns of each line. 21 units in 26 of 28 saves (+ the Lv 71 Auto), mostly class-mastery
  tiers the later save builds had brought back (e.g. Centurio Corundum Guard / + beside ++).
- Rider armour (owner-supplied CD_426a-d male, CD_427a-b female; w_armor/armor_colour.py): same treatment as the
  horse armour - dark plates on the colour mask's green channel (secondary colour) and lifted in the base colour;
  the cape stays on the primary colour. Character/CD/426a-d, 427a-b, in both packs.

## 1.4: "no difficulty changes" packs (p1rec/make_nodiff.py, built by package.sh)
- Every release now has four zips: with / without outfits, each also as "no difficulty changes".
- That version leaves out: the Hard enemy buff (SID_難易度_強化 back to the base game: ×1 multipliers, hidden Hit +30
  restored; folder "Hard Enemies +10 Levels" removed), enemy-only class skills (Job.bin 敵軍スキル back to the base
  game's, 137 classes) and the Hard bosses' extra skill (Person.bin difficulty rows and links back to the base game's:
  17 rows, 54 links), and 12-enemy skirmishes (Gmap.bin member lists back to the base game's, the 44 encounter maps
  removed). Enemy levels following your army stay. README of that version says so.

## 1.4: Shenlo, Churness, Chiara recruitable; Cleobulus -> Druid, Myson -> Dancer (untested)
- Builders (p1rec): build_c5_skills.py, build_c5_data.py, c5_supports.py, build_c5_msgs.py, build_c5_extras.py,
  build_c5_facility.py, bird_data.py + bird_build.py, perch_react.py, situation_dagsion.py, c5_voice.py; saves c5_save.py
  (c5_pre.py / c5_post.py), c5_save_copy.py, then dedupe_tiers2.py. Backups p1rec/bak_c5/.
- Shenlo (PID_シンラ, roster 83, JID_覚者): Iron Litany (kill: Str+2 / Mag+2, max +6), Wrathful Visage / + (fists,
  attacking first: follow-up regardless of AS, Mag÷2 / Mag %), class ability Pilgrim's Fist (foes within 2 Mag-4; kill
  restores 10 HP). LID_シンラ: all eight Kunlun spells from Lv 1 (the unlocked copies), fists Curtail Magic / Mystic Blow
  / Battle Rush / Power Combo, white Heal / Silence / Restore / Ward. Starts with Zagreia + Ogreskull Mask; saves also
  carry the Dark versions. Zagreia is a physical gauntlet. PRF_死の宣告者 taken out of his profile group.
- Churness (PID_チルネシュ, 84, JID_シャドーシーカー) / Chiara (PID_チェイエン, 85, JID_マスターアーチ): the game's
  Siblings in Step (+20 Hit / Avo beside the twin) kept, plus +10 beside any ally through an ally-count chain (the two
  stack to +30 beside the twin); Killing Angle / + (foe attacks first: Crit+15 / +30); Hare's Leap / + (move 2 / 3
  after combat); class abilities Warden's Volley and Huntress's Tally. Affiliation BID_アラゴ軍.
- Cleobulus: recruit class JID_ドルイド; Chief Scholar (allies within 2 Mag+3), Scholar's Rebuke / + (magic hit: Res-4 /
  -6); Stern Lecture's class marker Ovate -> Druid. Myson: JID_踊り子; Sophist's Gaze (foes within 2 Hit-10), Riddler's
  Step / + (half damage, Lck÷2 / Lck %); Sage's Riddle for Dancer = halve foe's Hit (Mag %) + allies within 2 Res+3.
- Growths +10 (three new), bond table 81 -> 84, nine special-support rows (the twins' row has Hit+10 and Avo+10), scout
  rows, recruit-allow rows, fast-travel variables, whereabouts, hub rows (Shenlo Tue at Hong Hua's spot; twins Sat at
  Aswan's and Anna's spots; no overlaps), profiles, perch rows, all line families EN + CN (666 + 90 + 126 + 42 lines).
  Voice: Shenlo from six of his event-free battle lines; Churness and Chiara have only their defeat line in the game,
  used on bad-outcome lines, otherwise silent.
- Saves: support tables 81 -> 84 (all max); Shenlo, Churness, Chiara, Cleobulus and Myson (the last two were not in the
  saves) added at army level to 28 saves and clear rosters; lower skill tiers removed again.
- Chinese names fixed in the Gilchris / Lechner text (22 lines): 亚拉格, 亚丝望, 贝特兰, 鞑古席翁, 卡西托 as the game writes them.
- Wrathful Visage / + (owner): when it triggers it also swaps Shenlo's own Str and Mag for that combat (the game's Str/Mag Shift effect row SID_攻転効果 added to 付与効果スキル beside the forced follow-up; no lingering status). Help text EN + CN updated.
- Map markers (owner): units put into saves by editing had no 面識_<name> flag, the condition of their fast-travel entry;
  saves now set it for the nine added units (p1rec/add_met_flags.py; 加入_ and other units' flags untouched). Gilchris
  and Lechner also had no ファストトラベル_<name> variable at all: two rows appended to Variable.bin (copies of Maria's)
  and Lechner got a fast-travel help line (p1rec/ft_vars_gl.py).
- Underworld look (owner, Shenlo): AssetTable rows 2230 / 2248 / 2259 / 2263 / 2308 (Shenlo, Gilchris, Churness, Chiara,
  Lechner) excluded for the playable person through a forced marker SID_<name>本人, as for Maria (p1rec/c5_fix_look.py).
- Myson's Sophist's Gaze is a forced personal skill (was a Lv 1 list row that did not show). Saves: a fifth equipped
  ability for the nine added units (four of five slots were filled), Myson's list entry removed (p1rec/c5_fix_saves.py).
- Saves: 加入_<name> (joined) also set for the nine added units (owner); the owner's latest Auto (bdf82fd0) updated: met flags, fifth ability, Myson's list entry, lower tiers removed.
- Map / People markers (fast travel) of the nine added units now switch on with the game's own joined flag (加入_<name>) instead of the met flag, which nothing sets for scouted recruits (ft_joined.py).
- Skill tier groups (skill_tiers_fix.py; run it again after any builder adds skill rows). The game groups skills by
  table order: 習得優先 0 ends a run, a row with 習得優先 >= the previous row's joins its group, and a unit keeps only the
  highest tier of a group (code at 0x6FF85C / 0x8535A0). Rows added at the table's end had formed groups out of
  unrelated neighbours, so a unit's Lv 35 ability pushed its personal skill off the unit and out of its learned list
  (Myson, Shenlo, Eishet; Yanjin was exposed too). Now every family (same 名前, 習得優先 > 0) sits together in ascending
  order after its lowest tier, and 13 untiered skills are back at 習得優先 0 (兄妹の連携, 妹兄の連携, 氷鏡の加護（ジュラ）,
  FW_狩猟の歌, FW_守りの歌, FW_祈りの歌, FW_献潮, FW_炉心, FW_近衛, FW_放犬, FW_鉄経, FW_学頭, FW_詭弁). No other field of
  any row changed (checked row by row). SID_[e]FW_zz_exclpad is the last row again, so the class-ability patch can
  also take away the class abilities of the units added after it (Yanjin, Gilchris, Lechner, Shenlo, Churness, Chiara).
- Saves: personal skills the game had dropped were put back (owner's Auto: Eishet, Shenlo; Route2_Seo: Maria).
- Map / People markers of the nine added units are back on the met flag, as the base game has them (owner's choice).
- Cleobulus / Myson brought in line with every other playable person: Person フラグ 63 -> 39 and the nine stat caps
  99 -> 255 (they still had the values of the non-playable originals; all 82 other army members have 39 / 255).
- Saves: Cleobulus's equipped ability list held 魔法指揮＋＋ (a command, 種類 2) - the game showed a locked '--' slot.
  It is now among her equipped arts (in place of 剛撃) and the ability slots hold abilities only (cle_slot_fix.py;
  the script also asserts that no unit in a save has a wrong-kind skill in either equipped list). c5_save.py /
  up_save.py loadout corrected the same way.
- Baozi (PID_ヒョウシ, The Cavalier, roster 86), Dyan (PID_ダヤン, Swordmaster, 87), Orpheus (PID_オルフェウス, Wiseman, 88)
  added as recruits, kits approved by the owner. Builders: build_b3_skills.py, build_b3_data.py, b3_ft_vars.py,
  situation_dagsion.py, b3_supports.py, b3_fix_look.py, build_b3_msgs.py, build_b3_extras.py, build_b3_facility.py,
  bird_data.py / bird_build.py, perch_react.py, b3_voice.py, then skill_tiers_fix.py.
  Skills: Glib Tongue (SID_FW_巧舌), Cheap Shot / + (SID_FW_奇手), Lone Rider (SID_FW_ucls_ヒョウシ, marker chain
  SID_[e]FW_孤騎[...] switches it off while an ally is within 2 spaces); Flawless Plan (SID_FW_万全), Hamstring / +
  (SID_FW_断筋), King's Retinue (SID_FW_ucls_ダヤン + SID_[e]FW_王臣[...]); Long Vigil (SID_FW_久候), Solomon's Key / +
  (SID_FW_王鍵), Steward of Solomon (SID_FW_ucls_オルフェウス). Growths: Baozi / Dyan game's +10; Orpheus new
  (50/20/80/55/45/60/30/80/70), base stats 23/3/11/7/6/8/4/10/9; his structural person fields copied from Baozi's row.
  Bond table 84 -> 87, 9 support-bonus rows (360 total), 27 scout rows, 3 recruit-allow rows, fast-travel rows (met
  flag), Situation rows, hub rows (Sat at Long's spot / Tue at Bonaventure's spot / Fri at Anatolia's spot), profile,
  perch rows, all line families EN + CN. Voice: Baozi and Dyan point at their own voiced story / battle lines; Orpheus
  silent (his four voiced lines are driven by cutscene events). Underworld look excluded for Baozi / Dyan.
  Saves: b3_save.py (tables to 87, three units at army level from Maria's record), add_met_flags.py (met + joined).
  Untested in game: everything; in particular Orpheus's story model in battle, Lone Rider's switch-off chain,
  Solomon's Key firing after a heal.
- Added recruits join in the starting class of the game's own default list at level 1 (start_class.py; owner's choice):
  Yanjin / Shenlo / Cleobulus / Myson JID_シャーマン, Gilchris JID_ガーディアン, Lechner JID_ローグ, Churness / Chiara JID_猟兵,
  Baozi / Dyan JID_闘士, Orpheus JID_呪い師 (no list of his own: lowest class of the Wiseman line), Eishet unchanged
  (her list holds only The Eternal). 固定成長 1 was already set for all. Class abilities stay tied to the classes chosen
  earlier. Saves not touched (they keep the units in those classes).
- Fast-travel variables of the added recruits (Maria, Gilchris, Lechner, Baozi, Dyan, Orpheus) moved from the end of
  Variable.bin (section MS限定, not kept in the save) to rows 970-975, right behind the game's own block in section 限定
  (var_section_fix.py; rows moved whole, section labels verified). Before this, their "met" marker was lost on reload:
  name back to the not-met colour and no entry in the People tab.
- Gilchris joins as JID_兵士, Lechner as JID_猟兵 (owner's choice).
- Starting gear: Silver +3 -> iron for Gilchris, Churness, Chiara, Baozi, Dyan, Orpheus (build_shard.py). Unique
  starting weapons of Eishet, Shenlo, Lechner untouched. Saves not touched.
- Yanjin's Part 1 Dagsion row carries 加入中 イシエト; his scout rows already required 加入_イシエト. Eishet's scout rows:
  support 3, Renown 12 (verified, all nine routes).
- Megalith Shard (IID_FW_石標の欠片, cloned from Solel's Permission; MIID_FW_MegalithShard EN + CN). Orpheus's nine scout
  rows: 種類 1, item x5; scout lines m05-m08 added EN + CN. New files HubDispos/Dng_041/044/045/046/047.bin: one chest
  row appended to オブジェクト_A1, 2.2 units beside the 'A2から' locator, both item slots = the shard. All other rows
  verified identical to the game's. Dng_040 (Catalina, the story Megalith) left alone.
  Untested in game: chest position (could sit in a wall), whether an appended chest keeps its opened state.
- Megalith Shard and the five chests replaced (owner's request; build_vlog.py, build_vlog_msgs.py):
  items IID_FW_音声記録_001..006 (Voice Log No. 001-006, EN + CN, each with its own description), one pickup spot
  (オブジェクト タイプ 4, Obj_Obj_Gmc_Hub_DropItem_Eff_A000, label FW_音声記録_00N) appended to オブジェクト_A1 of
  Dng_040/041/044/045/046/047, 2.2 units beside the 'A2から' locator; every other row verified identical to the game's.
  Orpheus's nine scout rows: 種類 1, IID_FW_音声記録_006 x1 (the table has one item field, so six different items
  cannot all be required). Scout lines m01-m08 rewritten around his search for Anatolia.
  His Part 1 Dagsion row carries アセットフラグ ['SID_電子兵'] (the look token AssetTable row 6181 keys on).
  Untested in game: whether アセットフラグ accepts a SID_ token (if not he simply looks normal), spot positions,
  pickup state of an appended spot.
- Voice Log spots chained (owner's request): six variables 拠点_開封_FW_音声記録_001..006 (copies of 拠点_開封_ジ・エターナル,
  rows 708-713, section 限定; all other rows verified unchanged). Each spot: script slot 4 オブジェ実行フラグオン [its flag]
  (the game's own chests in Dng_022 use the same script), spots 002-006 also slot 1 フラグチェック [previous flag].
  Spots moved onto the approach centre line, 3 units out from the 'A2から' locator, away from the door.
  Untested in game: whether オブジェ実行フラグオン fires for a タイプ 4 pickup (the game only uses it on chests); if it
  does not, No. 002 never appears.
- "Not Recruitable" on recruits added after a save passed the story's recruiting step: the People tab label and the
  recruit talk need the per-person switch 勧誘_<name> (scout check at 0x911a00, result bit 0x10 when it is 0; renown,
  support, required flags and "met" do not affect the label). Only the timeline step メインスカウト許可 turns it on, once per
  route (Cai 2/20, Leda 3/4, Theodora 3/8, Dietrich 3/27). invite_events.py: 31 walk-in event ranges in イベント_A1_1部
  (label FW_勧誘_<name>), one per person the mod added to that list who has a Part 1 Dagsion row, centred on that spot
  (12 units, +4 for each further person sharing the spot), condition 同期_日付_スカウト可能_メインPC, action フラグオン 勧誘_<name>.
  Untested in game: that フラグオン can set 勧誘_<name>, and that stacked ranges all fire.
- Still open: names of added recruits going back to the not-met colour after talking to someone else. Moving the
  fast-travel variables into section 限定 did not fix it; cause not found yet.
- Owner chose a code patch over the walk-in ranges: the 31 FW_勧誘_ event rows are removed again (Hub_000.bin back to the
  previous build) and the new folder `Recruit Without Story Switch` holds one patch (exefs/recruit_switch.py):
  0x911ef4 and 0xeb0358, `cbz w8` after reading the 勧誘 value -> nop. A character without the flag is still refused.
  Side effect: route lists カイ篇/ディートリヒ篇/セオドラ篇/レダ篇_スカウト禁止 and サブスカウト禁止 no longer block. Untested in game.
- Gilchris's class ability Tyrant's Command now belongs to Castle Knight (owner's request): 必要スキル marker
  SID_[e]FW_job_ザ・キャバリアー -> SID_[e]FW_job_フォートレス on SID_FW_ucls_ギルキルス and SID_[e]FW_ucls_ギルキルス; help text
  [Castle Knight] / 【要塞】. Saves not touched: Gilchris is The Cavalier there, so the ability is off until he
  reclasses to Castle Knight.
- Class abilities staying on after a reclass (units added after Long): in builds before the skill-row reorder
  (skill_tiers_fix.py), the pad row SID_[e]FW_zz_exclpad was row 3422 and the class-ability rows of Eishet, Yanjin,
  Gilchris, Lechner, Shenlo, Churness, Chiara, Myson sat above it, outside every person's exclusion range, so the code
  patch could not take them off. Since the reorder the pad is the last row. New packaging guard
  check_class_abilities.py (run by package.sh) refuses to build if any class ability is out of range, lacks 表示 bit 15,
  or names a class marker no Job carries.
- Eishet never appeared in the People list: the list needs a variable ファストトラベル_<PID name> (0x1234ca0 tests that it
  exists), and hers had been put on the game's unused row ファストトラベル_イリアナ. New row ファストトラベル_イシエト (row 982,
  section 限定, condition 面識_イシエト); the イリアナ row is back to the game's own values. Every other playable person
  has its variable (checked; Eshmel has none in the game either).
- Gilchris's class ability also grants +1 gambit use (owner's request): new hidden row SID_[e]FW_ucls_ギルキルス[計], a copy
  of Centurion's gambit row (効果 39, 値 1, Castle Knight marker), added to his 強制スキル; help text EN + CN updated.
  skill_tiers_fix.py re-run (pad row last), check_class_abilities.py clean (175 rows). Saves not touched.
- Class abilities still on after reclass for Eishet, Yanjin, Gilchris, Lechner, Shenlo, Churness, Chiara, Baozi, Dyan,
  Orpheus (Cleobulus / Myson fine): the game's skill number is the row's own number (header +0x16), not its place in
  the file. The pad row had number 3574 and those abilities 3589-3697, outside the exclusion range; the earlier check
  compared file positions and passed wrongly. skill_number_fix.py (now run by skill_tiers_fix.py): all 692 mod-added
  rows renumbered 3006-3697 in file order, pad row highest; the game's own rows keep their numbers; no field changed.
  Same cause fixed for tiers: a + tier is now numbered right after its base (e.g. Hare's Leap / Hare's Leap+), so a
  unit keeps only the higher one. check_class_abilities.py compares numbers now. Untested in game.
- + tiers added to the game's own skills showed next to their base: the base kept its game number (e.g. Storm 497), far
  from Storm+ / Storm++. skill_number_fix.py now moves the whole family: 17 of the game's rows (暴風, 殺意, 獣の衝動, 直撃,
  勝利の風, 夜光, 鋼玉の守護, 弓姫, 猪突猛進, 冷静沈着, 神秘の加護, 戦神の眼, 銀の精神, ピュトーンの流儀, 業師, 大魔結界, 冥炎の主) get new
  numbers directly before their + tiers; every family is numbered between two tier-less rows. Verified by number order:
  no group mixes different skills, no family is split, the game rows left behind form the same groups as in the game.
  709 rows renumbered 3006-3714, pad row highest. Untested in game.
- Dyan's class ability King's Retinue now belongs to Shadow Seeker (owner's request): marker SID_[e]FW_job_ソードマスター ->
  SID_[e]FW_job_シャドーシーカー on both rows; help text [Shadow Seeker] / 【探影者】. Saves not touched.
- Gilchris redesign (owner's wording; gil_redesign.py):
  Royal Guard: SID_FW_近衛 is an ally aura of 2 spaces handing out the new state SID_[e]FW_近衛[護] (half damage when
  attacked, Trigger % = the defender's own Def); his own row SID_[e]FW_近衛[効果] no longer needs an adjacent ally.
  The old chain rows [味方カウント] / [m] are unused now.
  King's Order: area version (選択方法 4, RID_範囲２, 1-2 spaces, 攻撃 3 as the game's area songs), still once per map.
  Tyrant's Command: shown row is the gambit +1 row (body of Aswan's), act-again row kept; Hit-15 aura row [h] and the
  extra gambit row [計] unused (removed from 強制スキル).
  Growth: armour rank 3 Narrow Defense -> Armored Move. Help texts EN + CN. Saves not touched.
  Untested in game: an area command art that is not a Blaze Art; the half-damage state given by an aura.
- Gilchris armour list, the game's usual layout (owner's choice): rank 3 Narrow Defense (back), rank 5 Armored Move,
  rank 7 Armored Move+, rank 11 Luck Fend. Armored Leap and Spearblock leave his list.
- Hidden bond for Gilchris and Lechner (owner's choice), built like Eishet's / Yanjin's: markers SID_[e]FW_mk_Gilchris /
  SID_[e]FW_mk_Lechner (+[e]); SID_[e]FW_Gilchris_with_Lechner: next to Lechner, Hit+30;
  SID_[e]FW_Lechner_with_Gilchris: next to Gilchris, Crit+15 and Avo+15. Added to their 強制スキル. Untested in game.
- Lechner hidden ability Blood Scent (owner's choice): SID_[e]FW_Lechner_bloodscent, a hidden copy of the game's
  "if foe is damaged" skill (foe max HP != HP), Hit+15 and Atk+3; added to his 強制スキル. Untested in game.
- King and Hound bond range: within 2 spaces (marker auras 外射程 2) instead of adjacent.
- Shenlo (owner's wording): Iron Litany caps at +10 (stack 重複数 3 -> 5; help EN + CN). Kunlun spells by level instead
  of all at Lv 1: Lv 1 Glass Wheel, Stone of Lament; Lv 10 Wandering Wall; Lv 15 Shattering Fist; Lv 25 Sword of
  Judgment; Lv 40 Sandstorm Battalion; Lv 45 Hulking Help; Lv 55 Earth's Jaws. Saves not touched.
- Hidden bond Shenlo / Baozi (owner's numbers): within 2 spaces of each other Shenlo's Str x2 and Baozi's Mag x2.
  Markers SID_[e]FW_mk_Shenlo / SID_[e]FW_mk_Baozi (+[e], range 2); SID_[e]FW_Shenlo_with_Baozi sets the Str rate
  (field 力, float) to 2.0, SID_[e]FW_Baozi_with_Shenlo the Mag rate; the game uses the same rate fields at 1.5 for
  the Part 3 songs. Added to their 強制スキル. Untested in game.
- Churness hidden ability Cull the Weak (owner's choice): SID_[e]FW_Churness_cull, against a foe below full HP Crit+10 (same condition row as Lechner's Blood Scent); added to his 強制スキル. Untested in game.
- Chiara hidden ability First Blood (owner's choice): SID_[e]FW_Chiara_firstblood, against a foe at full HP Hit+20 (foe condition as in the game's Surprise Arrow effect row); added to her 強制スキル. Untested in game.
- Cleobulus redesign (owner's numbers): Chief Scholar aura row SID_FW_学頭[h] 魔力 +3 -> 0, 魔力 rate (field 88) 1.5
  (same field/value as the game's SID_[e]熱狂の歌_３部[効果]); Scholar's Rebuke / + debuff rows 魔防 -4 / -6 -> -5 / -10;
  help texts EN + CN. Hidden bond Master and Rival (owner's choice): SID_[e]FW_mk_Cleobulus / mk_Myson (+[e], range 2),
  SID_[e]FW_Cleobulus_with_Myson (魔力 rate 1.5), SID_[e]FW_Myson_with_Cleobulus (幸運 rate, field 91, 1.5); all four in
  the two units' 強制スキル. Untested in game.
- Owner: Myson's side of Master and Rival should be his own effect. SID_[e]FW_Myson_with_Cleobulus: 幸運 rate 1.5 -> 1.0, 回避 +25 (Cleobulus's side unchanged, Mag x1.5). Untested in game.
- Owner: keep the previous effect. SID_[e]FW_Myson_with_Cleobulus back to 幸運 rate 1.5, 回避 0.
- Myson hidden ability Last Word (owner: Lck x1.5): SID_[e]FW_Myson_lastword, timing 2 row with own-HP condition 1012 <= 1014 (50%), 幸運 rate 1.5; in his 強制スキル beside the bond row. Conditions on timing-2 rows have a game precedent (戦車兵の道[LV35]) but not with an HP test. Untested in game.

## 1.4: Baozi redesigned as a gauntlet War Monk (owner's request, untested)
- Person PID_ヒョウシ: starting gear IID_鉄の籠手 + IID_傷薬 (was iron lance / axe); skill ranks 剣 7 -> 0, 槍 11 -> 0,
  斧 11 -> 5, 格闘 5 -> 11, 白魔 0 -> 7, 歩兵 0 -> 11, 騎馬 11 -> 0, 指揮 5; aptitudes 格闘 / 白魔 / 歩兵 = 1 (槍, 斧, 騎兵 cleared);
  自動成長適用技能 4615 -> 4436. Join class stays JID_闘士 (base class of the gauntlet line). Personal, level skills, learnset
  and the Shenlo bond unchanged.
- Class ability: Lone Rider [The Cavalier] -> Sucker Punch / 出其不意 [War Monk] (owner's option 3). Shown row
  SID_FW_ucls_ヒョウシ = Chiara's first-strike body with Lck (timing 3, enemy phase, 1016 >= 1005, grants SID_先制反撃効果);
  hidden row SID_[e]FW_ucls_ヒョウシ grants SID_必殺無効 (as Cleobulus's); both require SID_[e]FW_job_バトルモンク.
  Icon IconSkill_SID_後の先. SID_[e]FW_孤騎[周囲] taken out of his 強制スキル (the three 孤騎 helper rows stay in Skill.bin, unused).
- Hidden ability Slippery (owner's choice): SID_[e]FW_Baozi_slippery, own HP <= 50%: Avo+30 (condition copied from the
  game's 窮地の回避術).
- Saves (baozi_monk_save.py, backup savebak_baozi): every Baozi record, army and clear roster, in 27 saves -> class
  JID_バトルモンク; arts Fading Blow, Razor Fist, Assassin's Fist, Strike and Heal; abilities Fistfaire, White-Magic Mastery,
  Cheap Shot+, Infantry Move+, Combat Advantage; items Silver Gauntlets+3, Concoction, four white spells. Four early
  saves have no Baozi.
- Dyan hidden ability Turncoat (owner's choice, backstab theme): SID_[e]FW_Dyan_turncoat, clone of Flawless Plan's
  "unit attacks first" row (立場 3) with 効果対象 1 (foe, as the game's Dark Rays) and 回避 -20, 必避 -20; in his 強制スキル.
- Saves (dyan_seeker_save.py, backup savebak_dyan): every Dyan record, army and clear roster -> class JID_シャドーシーカー,
  so King's Retinue is active. Skills and items unchanged (sword arts, Silver Sword+3). Untested in game.
- Orpheus redesign (owner's wording): Long Vigil is now an aura. SID_FW_久候 = ally aura range 1-5 (timing 14) granting
  SID_FW_久候[h] (守備 / 魔防 rate 1.5, shown status); own copy SID_[e]FW_久候[自] (same rates, off under 個人スキル無効) in his
  強制スキル. The old enemy-phase Def+5 / Res+5 is gone. Steward of Solomon: the ally status SID_FW_ucls_オルフェウス[h] no
  longer gives Lck+5; it is a timing-4 row that puts SID_必殺無効 on the ally's foe (the game's own "foe cannot crit"
  form, 効果対象 1). "Unit cannot be silenced" kept. Texts EN + CN.
- Orpheus hidden bond Found at Last (owner's choice): SID_[e]FW_mk_Orpheus (+[e], range 2), SID_[e]FW_Orpheus_with_Anatolia
  (魔力 rate 1.5, needs Anatolia's existing marker), SID_[e]FW_Anatolia_with_Orpheus (回避 +20) added to PID_アナトリア.
- Fix: Baozi's Sucker Punch hidden row had 効果対象 3 (self), which would have stopped Baozi's own criticals; now 1 (foe),
  as Cleobulus's row. All untested in game.

## 1.4: People tab drops unrecruited added units after any talk (owner's video, 2026-11-29; fix untested)
- Video: before talking to Creek the Dagsion People list holds Baozi, Gilchris, Dyan, Lechner, Orpheus; after the talk
  they are gone while Long, Churness, Chiara, Shenlo, Yanjin stay. The five are exactly the unrecruited units whose
  ファストトラベル_<name> variable is a row the mod added; the ones that stay use rows the game already has.
- Every Variable.bin row has its own number in the row header (+0x16), rising with file order, game rows 13..2753 with
  gaps. The added rows had 2754..2766: above every game row and above the first MS限定 row (2260), although they sit in
  section 限定. Working assumption (not proven in code): something run at a talk goes by this number, as Skill.bin does.
- var_id_fix.py: the seven added fast-travel rows moved behind AID_イシュマールフード (numbers 1265..1271, the seven unused
  numbers right before ファストトラベル_カイ); the six voice-log rows behind ローカル_第二部_ダグシオンに暗雲が立ち込める (989..994).
  Checks: numbers strictly rising and unique, highest number 2753 again, every game row same order / number, section
  labels on the same rows. Backup p1rec/bak_baozi/Variable.pre_idfix.bin.
- Saves (gil_ck_save.py, backup savebak_gil): Gilchris -> JID_フォートレス in every record that was not already that class;
  Armored Move+ equipped, Intercept learned, items kept. The owner's own Auto already had him as Castle Knight in the
  army: that record is untouched (only its clear-roster copy changed).

## 1.4: Castor - riding pose and own learnset (owner's report, untested)
- Report: mounted Castor stands inside the horse as if on foot. The game's AssetTable row 2243 gives him his on-foot
  lance animation set AB_110MA_W2 on [AID_カストール, デフォルト衣装, 槍] (and [.., JID_ガーディアン, 槍]) with no on-foot test; the
  game's rows of that kind for playable lords (Cai 1646, Theodora 1678) also require SID_歩兵. He was never playable, so
  the game never needed it. Condition is now [AID_カストール, デフォルト衣装, 槍, SID_歩兵]; second group unchanged. Changed in
  Mods/romfs AssetTable.bin and in the "Timeskip looks in Part 1" copy (AssetTable_P0.bin has no such row). Only that
  row differs. This covers the lance case; other weapons have no Castor-specific animation row.
- LID_カストール held only Windstorm+ / ++ (levels 20 / 35). castor_fix.py appends 41 rows the way the other added units
  were built: Centurio's weapon / rank rows, with Castor's own sword arts (Sunder, Finesse Blade, Gale Blow, Windsweep)
  and lance arts (Flowing Spear, Quick Thrust, Vanguard Spear, Raging Tempest). Every other group in Growth.bin compared
  equal to before. Saves not touched.
- Owner: Castor needs a full learnset of his own for every weapon class. castor_full.py: all 41 weapon / rank rows of
  LID_カストール are now his own picks (no Centurio rows left except three single skills that coincide), each type's set
  checked different from every other unit's set for that type, each pick taken from what the game teaches at that rank.
  Axe Smash / Spear Buster / Devilwind Flurry / Double Swing; bow Warning Shot / Leg Shot / Arrowcrack / Calm Call;
  gauntlet Cautious Blow / Beatdown / Jack Hit / One-Two Punch; black ウィンド / サンダー / シェイバー / アイスブレード; white ライブ /
  レスト / リカバー / バリアー; command Attack Formation / Lend Speed / Attack Formation+ / Lend Speed+ / ++; infantry Evasion /
  Avoid Fatality / Evasion+ / Infantry Canto; armour Defense Stance / Spearblock / Pursuit Defense / Strength Fend.
  Other groups in Growth.bin equal to before. Untested.

## 1.4: voice-log hints, iron starting gear for the last three (owner's request, untested)
- Voice Log No. 001-005 descriptions (Item.msbt EN + CN) rewritten so each names the Megalith that holds the next log:
  001 (Katarina) -> Hannibal, 002 -> Hypatia, 003 -> Cassiopeia, 004 -> Ptolemaios, 005 -> Magellan; place names as the
  game writes them (Spot.msbt). No. 006 unchanged. Line limits kept (46 / 20 characters, 3 lines).
- Starting gear (game side only, saves not touched): Eishet IID_邪斧ヴェレルハイト -> IID_鉄の斧; Shenlo IID_邪甲ガゼリア +
  IID_鬼面の髑髏 -> IID_鉄の籠手; Lechner IID_マーズの闇剣 + IID_アガゼの弓 + IID_ヘダグの闇弓 -> IID_鉄の剣 + IID_鉄の弓. A fresh recruit
  no longer brings those unique weapons.
- Owner: voice-log pickup spots must be next to the chamber entrance, on the dungeon side. They were on the centre line
  8 units from the A2 gate (3 units past the 'A2から' return spot; 12 in Dng_045, 6 in Dng_047). Now in area A1, 2.5 units
  in front of the 'A2へ' gate range and 2.5 units to the side of its centre (gate ranges are 11.8-14 wide), at the
  return spot's height. Only the x / y / z of the six pickup rows changed (files compared with the backup
  p1rec/bak_baozi/dng_prespot). Walls are not in this data, so the exact spot needs an in-game look.

## 1.4: default outfit drops the cape in mounted classes (owner's request, untested)
- The game does this for Jasmine and Centurio only: row [AID_x, デフォルト衣装, SID_乗り降り] -> body 'CD_nnn(-A)' (the '(-A)'
  suffix hides the model's part A; Dietrich's own マント無し row and the chariot rows use it the same way; Ishmael's
  no-cape form is '(-AB)'). SID_乗り降り is carried by the 40 mount / dismount classes (not chariots or elephants), so
  the cape is off in those classes whether mounted or dismounted, as for Jasmine.
- cape_mounted.py appends such a row for every character whose default-outfit body is a model the game itself uses
  with '(-A)' somewhere (132 models known to have that part). Rows are appended at the end; a row is skipped where a
  later row already replaces that body, and '!3部' / '3部' is added where the character has a separate Part 3 look.
  With-outfits table and the "Timeskip looks in Part 1" copy: 29 rows (Ishmael's 10 bodies, Theodora, Ultand, Goliath,
  Gaitz, Dante, Simon, Diego, Seteth, Lysander, Sirocco, Mikaela, Daitou, Kouka, Io, Zarkone, Benditz, Cleobulus, Myson,
  Gladius). No-outfits table (built by make_exclude.py from its own rows): 36 rows, which also cover the Part 1-2 looks
  of Dietrich, Leda, Anatolia, Tialla, Buccaneer, Daitou. Not covered: characters whose model is never used with
  '(-A)' in the game's data (no proof the part exists), and Sirocco's Part 1-2 look (bow-specific rows follow it).
- asset_cond8.py: AssetTable 条件 is string[,] with 8-byte elements in the game's file; rows edited earlier through
  SK.nested (Maria / added-unit look fixes, Castor's riding row) had 16-byte elements. All such lists rewritten with
  8-byte elements (39 rows in the main table, 32 in the timeskip copy), content unchanged; make_exclude.py runs it too.

## 1.4: Cai route - desert paths and checkpoints opened (owner: "open all the paths"; untested)
- Report: on Cai's route the player is in the desert (opened to Cai in 1.3 through Kayen Stronghold) and cannot leave,
  "all the other exits are locked". The spot he stands on is not known.
- open_paths.py on Gmap.bin (backup p1rec/bak_baozi/Gmap.pre_openpaths.bin):
  1. 関所 カイ禁止 1 -> 0 on the six checkpoints still closed to Cai: Musta Bridge, South Zorto, Lemont, Sylvas Hold,
     Liza Hold, Ludria. No checkpoint is closed to Cai any more.
  2. Desert (region R_ニュシアデス and the 砂漠 branch nodes, 81 spots, not the Solomon-desert nodes): 到達時開放先 of 71
     spots now also lists that spot's 限定到達解放先 entries (the maze's conditional openings) and every desert spot that
     opens it, so reaching a node opens its neighbours both ways. 限定到達解放先 itself unchanged.
  Every other row of every table in the file compared equal.
- Not changed: Fezzan Gate (通行禁止, closed on every route), renown levels, the four checkpoints that wait for a Cai
  side quest (Hugo, Libertas, Veletta Range, Fort Galcar) and Phrygia's story flag.

## 1.4: owner's save folder updated; battalions and accessories for the twelve new units (saves only, untested)
- Owner uploaded his save folder (000.zip): 29 files equal to the pack's saves from before 2026-11-29's class changes,
  two game .bak files, and his own current Auto (80 units, the twelve at Lv 71, none with a battalion or accessory).
  His Auto is the new p1rec/b3_saves/MyAuto (previous saves in p1rec/savebak_gear).
- On his Auto: Baozi -> War Monk loadout, Dyan -> Shadow Seeker, Gilchris -> Castle Knight (the three scripts of
  today), and Dyan's superseded Hamstring base tier removed from his learned list (tier_clean_save.py; it was the only
  doubled tier left).
- newunit_gear_save.py on every save (army and clear-data roster records): battalion / accessories
  Eishet Alecto Morningstars / Giant's Ring, Dragonscale Amulet+3; Yanjin Brigid Spirit Squad / Magic Staff, Black-Wing
  Amulet+3; Gilchris Noble Bodyguards / Silver Shield, Giant's Ring; Lechner Mahon Twilighters / Hunter's Ring,
  Archer's Ring; Shenlo Hundun Squad / Magic Staff, Black-Plume Amulet+3; Churness Qilin Squad / Hunter's Ring, Haze
  Badge; Chiara Breza's Bau Squad / Phantom Ring, Archer's Ring; Cleobulus Aragonian Mages / Magic Staff, Black-Wing
  Amulet+3; Myson Troupe of Aesobos / Goddess Ring, Phantom Ring; Baozi Aegina Monks / Goddess Ring, Healing Staff;
  Dyan Headsmen / Hunter's Ring, Nullwind Gem; Orpheus Secret-Art Wielders / Healing Staff, Goddess Ring.
  Army units take a spare copy from the party's battalion list (or a new entry); a battalion's id is the 64-bit hash
  of its row name (checked against the save). Roster records point at the clear-data store's entry, owner 0. All
  battalions are rows the owner's save already has in its store (31-90, 91, 92, 97, 98). All 32 saves load and
  hash-check afterwards.
- Owner: Orpheus learns all white magic. orpheus_white.py: LID_オルフェウス gets 16 more white-magic rank rows (he had
  Heal, Resquia, Regenera, Warp, Aura), each at the rank the game most often teaches it: rank 3 Laia; 5 Nosferatu, Torch,
  Restore; 7 Recover, Physic, Seraphim, Emergis, Silence, Freeze; 9 Fortify, Rescue, Ward, Barrier, Berserk, Thanatos.
  Several spells on one rank follows the game's own lists (Olympia, Troia). Left out: Starlight (Aurora's own) and Qi
  Circulation (another added unit's own). Other groups in Growth.bin equal. Saves (orpheus_white_save.py, backup
  savebak_white): every Orpheus record has the 21 spells as learned skills and as spells. Untested.

## 1.4: Shenlo and Baozi shown in underworld form in the People tab, bath and dining (owner's report; fix untested)
- Cause: on the Part 3 Ishmael route the game's timeline (Timeline_Part3_Ism rows 6 / 7, type 31) sets the asset flags
  AID_シンラ冥将 and AID_ヒョウシ冥将 for the whole route - only for these two. Their underworld look row (AssetTable 2230 /
  2233) matches on [AID_x, AID_x冥将]; the mod excluded the recruited person with the forced marker skill SID_x本人,
  which works on the map, hub and in battle but not on screens that show a unit without its skills (People tab
  portrait - the game adds the 冥闘士 portrait suffix when the unit has SID_冥界兵, which that row's キーワード gives - and
  the bath / dining scenes). The other former generals have no such timeline flag, so they were fine.
- look_pid_fix.py: the two conditional groups of the seven look rows (Shenlo, Baozi, Gilchris, Churness, Chiara, Dyan,
  Lechner) also carry !PID_<name>; the PID_冥将_<name> group is unchanged, so enemy generals keep the look. Lists
  written with 8-byte elements. The "Timeskip looks in Part 1" copy had never received the marker fix for these rows;
  it now has the same seven rows. Only those rows differ from before. Not known: whether those screens carry the
  PID tag (the game's own rows use PID_ tags only positively).

### Capes on mounted units, second pass (1.4 wip)
- The first version only took the cape off Ishmael. Reason: "(-A)" hides a different part on each model, and only Ishmael's bodies and Dietrich's CD_019 have a cape-off form defined by the game itself (its マント無し rows).
- Removed the 19 rows that had no visible effect (Theodora, Ultand and the rest). Kept Ishmael's rows, added Dietrich's game-defined cape-off form while mounted (default outfit, no-outfits packs only: the with-outfits packs use his timeskip body CD_019y, for which the game defines no cape-off form).
- The lifted cape of Cai, Tialla, Centurio, Ultand, Bonaventure, Tobias and Esmeralda on the Cavalier is not set anywhere in the game data tables (AssetTable Cavalier rows 599-612 are the same for everyone); it comes from those characters' model files, so it cannot be copied to other characters by a table edit.

### Hub / facility audit of every added unit (1.4 wip)
Found by comparing every hub table and message file against the game's regular recruits.
- **Cleobulus, Myson**: the game ships them with no hub row and with nearly every line dummied out (text of NULs, no
  speaker, no motion; 118 entries each). Now: a free-time hub row each (Mondays, two spots nobody uses that day);
  monthly talk for every month of Parts 1-3 (the game's own Oct / Nov Part 1 lines kept); bath, theatre act / watch,
  arena training, temple service, meal, food-like and task-strength lines, gift reactions, class change, level up,
  world-map exploring / camp / banquet / condition lines, roster career / likes / hobby / title, scout info, defeat and
  retreat lines. Voice: their reaction clips by mood (Cleobulus has Amaze / Furious, Myson Reply / Suggestion / Thought).
- **Fortuna, Castor, Maria, Long**: arena training, temple service, world-map exploring / camp / failed capture and
  task-strength lines (they had none of these).
- **Jurah, Credna, Kalla, Mars, Smyrnos, Aurora, Anna, Klapka, Tahonia, Gladius**: arena training, temple service and
  task-strength lines; exploring, gift-reaction and banquet lines the game ships dummied out; camp lines (also Aswan);
  Gladius also meal / food-like / class change / level up / roster / scout info; Anna's December talk and Part 3 title.
- **World-map condition lines** (desert, night, sea, long march, rough ground, tired, something hidden, enemy near): three
  each for the fourteen newer units, as the game gives its recruits three or four.
- **Defeat / retreat lines** that were dummied out or missing: Fortuna, Chiara, Churness, Orpheus, Jurah, Credna, Kalla,
  Smyrnos, Gladius (Msg/Die is new in the pack).
- **Profile.bin** (Fortuna, Castor, Maria, Long, Eishet, Yanjin, Gilchris, Lechner, Shenlo, Churness, Chiara, Baozi, Dyan,
  Orpheus): placeholder values replaced by personal ones - theatre emotions (acting), liked / disliked plays (watching;
  the three special plays liked, as for nearly every recruit), task strengths, speech; height and birthday where 0.
- Eishet's fast-travel help line.
- Not touched: Cleobulus / Myson ending text and Belhalla-route ranking quotes (still dummied out in the game's files).
- Scripts: p1rec/cm_hub_rows.py, p1rec/hubfill/ (engine.py, d_*.py, run_*.py, profile_refine.py).

### Capes (1.4 wip)
- All cape-off-when-mounted rows removed (Ishmael and Dietrich too); cape_mounted.py is no longer run.
- Test: Character/CD/348a (Guardian body). Cloth limits are bone user data in the model; the cape chains of CD_348a may
  bend 5-40 degrees towards the body, capes that ride above the horse (CD_017y, CD_426) have no such limit. The test model
  sets that inward limit to 0 on the cape chains only (13 floats, nothing else in the file changes).

### Dancer / The Cavalier magic, Eshmel's class ability (1.4 wip)
- Job.bin: Dancer 黒魔 -1 -> 0 (can use black magic), The Cavalier and its dismounted form 白魔 -1 -> 0 (can use white magic).
  0 = usable with no class rank bonus, the value Dancer already has for white magic.
- Eshmel's class ability Radiance: required class The Trident -> The Cavalier (both rows), help text tag updated (EN / CN).
- Script: p1rec/cav_dancer.py

### Cleobulus / Myson not in Dagsion (1.4 wip)
- Situation.bin kept Cleobulus 'whereabouts unknown' / in Ribeira, Fina, Kassite through Part 1 and Myson as his companion
  with no place; the hub and the People tab only show units whose current place is Dagsion. Their Part 1 rows now say
  Dagsion (rows 560-565, 569), Myson's companion link removed. Script: p1rec/cm_situation.py
- Capes: the lift on The Cavalier comes from its horse armour CD_298, which carries cloth colliders on the horse
  (Loc_C_HipCol, Loc_C_Spine1Col, Loc_C_Spine2Col with 'col' data). Other mounted classes use other horse armour.

### Cleobulus / Myson schedule, cape test 2 (1.4 wip)
- Situation.bin (replaces the previous entry): Cleobulus keeps the game's village stays (Ribeira from Oct 1, Fina from
  Nov 1, Kassite from Dec 1); his 'whereabouts unknown' periods (Jan 1 - Sep 30, from Dec 31) are Dagsion; Myson stays his
  companion (unchanged row), so he is wherever Cleobulus is; both have Dagsion in their Part 3 row. Rows 560, 561, 565,
  567, 571.
- Costume.bin (checked, not changed): it is the game's ban list - for 47 characters the default outfit is forbidden on
  mount / dismount classes (SID_乗り降り), on the Elephant Rider and on the Charioteer. It has no cloth or cape setting.
- CD_348a cape, test 2: the riding posture differs by class (the Cavalier's idle sits about 12 degrees more upright than
  the shared rider set AB_998), so with only the inward limit removed the cape still ran into the horse on other classes.
  The three cape root joints now have a minimum outward angle of 15 degrees (cloth_y_angle 0 -> 15).

### CD_348a cape with Cai's cloth setup (1.4 wip, replaces cape tests 1 and 2)
- Built from the original CD_348a (the angle edits of tests 1 / 2 are gone). The cape chains ('M') now carry what Cai's
  cape (CD_017y 'Mt') carries: no bend limits; cloth_param [0.5, 0.13] on the three chain roots; cloth_param2 [0, 0.25, 1]
  and cloth_tag 2 on the first root; cloth_use_capsule on every joint. Not carried over: cloth_radius 0.01, cloth_quiver.
- Written in place: file size and all offsets unchanged, 150 bytes differ (two name strings reused, the user-data records
  and dictionaries of the 15 cape joints). Dictionary builder checked against 737 dictionaries of the sample models.
- Tools: /home/claude/capework (skl.py, ud.py, resdic.py, cape_like_cai.py).

### Ornius mounts: capes sinking into the rump (1.4 wip, test)
- The birds carry the cloth colliders a rider's cape rests on as 'col' user data on Jnt_C_Hip [radius 0.37, length 0.05]
  and Jnt_C_Tail [0.21, 0.3]; the armours CD_281 / CD_287 add none for the body. Enlarged to Hip [0.46, 0.15] and
  Tail [0.29, 0.34] in BD_270a, 270b, 271a, 271b, 272a, 272b and CD_277 (which repeats them). Two float pairs per file,
  nothing else changes. Script: /home/claude/capework/bird_col.py

### CD_348a cape with Eshmel's cloth setup (1.4 wip, replaces the Cai version)
- From the original CD_348a. Values of Eshmel's cape (CD_IsmM05 'Mt'): first chain root cloth_param [0.6, 0.15, 0.5],
  cloth_param2 [0, 0.3, 1], cloth_tag 2, cloth_use_capsule; every other cape joint cloth_use_capsule + cloth_radius
  (0.02 / 0.04 at the top to 0.07 at the hem, as on Eshmel); bend limits off. Not carried over (no free record on the
  first root): its cloth_radius 0.02 and cloth_quiver; Eshmel's -10..45 degree limit on four lower joints.
- In place, same size. Script: /home/claude/capework/cape_like_eshmel.py
- Ornius colliders, step 2: Jnt_C_Tail radius 0.29 -> 0.66 (length 0.34). The armour's blue tail fan (CD_287 chains St / Sf /
  Sr) stands up to about 1.8-1.9 behind the hip; the tail collider now reaches about 1.9 there. Hip unchanged [0.46, 0.15].

### Caladrius fan colliders, Orichaldia back lance (1.4 wip)
- Ornius tail collider back to [0.29, 0.34] (0.66 was one wide dome: the cape slid off to one side). Hip stays [0.46, 0.15].
- CD_287 (Caladrius armour): the three roots of the blue tail fan are now colliders that follow the fan: centre
  Jnt_C_ClothCD1__St_20 [0.17, 0.33], sides Sf_10 / Sr_40 [0.16, 0.40] (their cloth_param record reused as 'col').
  Sized from the mesh (vtx.py): collider top = fan top + 0.05-0.12 on the centre line. Script: capework/fan_col.py
- AssetTable: 2 rows appended - Orichaldia with a lance in the default outfit uses the shared rider set AB_998?C and no
  second lance (the class set AB_392?C carries a second lance across the back, through capes). Units in the class's own
  body keep the two-lance style. Script: p1rec/orichaldia_spear.py
- Fix: the two Orichaldia rows also carried the class masks and 容姿 (copied from rows 464 / 468) and, as the last rows of
  the table, replaced each character's own appearance -> generic helmet portrait. They now set only 左手 and アニメ.
- Caladrius colliders, margin pass after the in-game test (slight contact in motion): Hip 0.46 -> 0.49, Tail 0.29 -> 0.33,
  fan centre [0.20, 0.36], fan sides [0.20, 0.48]. Measured clearance over the fan / saddle back is now 0.03-0.10
  everywhere on the centre strip (was -0.05 to +0.02 at the tightest points).
- Orichaldia lance, second approach (the default-outfit rows had no effect in game and are removed): rows 464 / 468 (the
  class lance rows: second-hand item + set AB_392?C, which holds the lance reversed behind the back) no longer apply to
  Creek and Ludia ('!AID_キリーク' / '!AID_ルルディヤー'); two new rows give those two Bardinger's set AB_354?C instead.
  Script: p1rec/orichaldia_idle.py

### Yanjin: Diviner animations in The Avatar (1.4 wip)
- The Diviner plays the shared set AB_998MA only; The Avatar adds its own AB_428MA. AssetTable row 613 now gives
  AB_998MA only, and one appended row gives AB_428MA to every male Avatar except Yanjin (and not inside dungeons, where
  the game's dungeon set must stay last in the list). Script: p1rec/yanjin_diviner_anim.py
- Appended animation rows (Creek / Ludia on the Orichaldia) now carry '!ダンジョン', like the Avatar row: they sit after the
  game's dungeon animation rows, which must stay last inside dungeons. Pattern for future per-unit animation changes: the
  game's own per-character sets (Orchel: rows 1745-1747, [AID, SID_歩兵, デフォルト衣装, ...] -> her set) - a character row
  that adds the wanted set after the class row.

### Growth fix: seven added units (2026-11-30)
- Eishet, Yanjin, Gilchris, Lechner, Shenlo, Baozi, Dyan had growths = the game's values x1.2 + 10 (totals 498-534), not
  the pack's rule 'game's own +10'. Found by the owner. Now game +10: Eishet 65/65/60/55/45/25/55/45/45 (460), Yanjin
  50/30/65/50/60/40/40/55/40 (430), Gilchris 75/60/30/55/30/55/75/30/40 (450), Lechner 55/55/30/50/60/40/60/35/45 (430),
  Shenlo 50/40/70/60/40/40/40/60/50 (450), Baozi 60/65/30/60/40/60/55/30/30 (430), Dyan 50/60/30/60/75/45/40/30/40 (430).
  Check over the whole roster: every unit with a roster number is now game +10 except Myson's Charm (game value 1, kept)
  and Orpheus (no growths in the game; designed 490). Script: p1rec/growth_fix7.py

## 1.4 wip: stat rebuild at each unit's level, Eshmel -> The Cavalier, Gilchris -> Great Knight (saves, untested)
- Owner's request. Every playable record (army, map copies, clear-data rosters) in all 31 saves:
  stat = personal base + class base + floor(sum of growth / 100), growth per level-up = personal (pack values) + class
  growth of the current class + max-bond mount bonus + growth abilities by level (Charioteer Lv 35 / 45, Elephant Rider
  Lv 45, Signs of Growth); remainder in the progress byte, current HP = max HP. Levels, exp, items untouched.
  Script /home/claude/rebuild/rebuild.py (the item section is no longer scanned as a skill list: read with the skill
  stride it ran into the next record and gave Leda / Kalla Mu's growth ability). Checked by byte comparison: only
  class / stat / progress / HP bytes of playable records differ; enemy records identical. Backup p1rec/bak_rebuild.
- Eshmel: The Trident -> The Cavalier in every record that was The Trident (his class ability needs it); the two
  prologue saves keep him a Guardian. Calculated with the Monoceros bonus.
- Gilchris: Castle Knight -> Great Knight in every record (p1rec/gil_gk_save.py, backup p1rec/bak_gilgk): equipped
  Armored Move+ -> Cavalry Move+. Calculated with the Ferghanan bonus.
- Both: battalion taken off (the game never leaves one on a mounted class: 146 mounted records, none has one); the
  army's copy goes back to stock. No mount record written: they ride the class default until one is assigned.

## 1.4 wip: Gilchris's class ability on Great Knight (untested)
- Tyrant's Command: class marker SID_[e]FW_job_フォートレス -> SID_[e]FW_job_グレートナイト on SID_FW_ucls_ギルキルス,
  SID_[e]FW_ucls_ギルキルス and the unused [計] row; help text [Great Knight] / 【英勇骑士】 (p1rec/gil_gk.py, backup
  p1rec/bak_gilgk). check_class_abilities.py clean. Gambit +1 only counts while dismounted (mounted units have no
  gambits), same as Klapka's ability on the same class.
- Cape on mounts: his body is CD_115 (AssetTable row 2246). The file is not in the pack or among the uploads; needed
  from the owner before the 348a-style cloth setup can be applied.

## 1.4 wip: new optional code patch Clear Data Carry-Over (untested)
- Request: on a fresh run of a route, units come from the clear data and recruits are remembered.
- Found: slots are 0 none, 1-8 Cai .. Anatolia, 9 Eshmel / Part 3 (table 0x1FD9B58). The game's scout already has a
  clear-data mode: ScoutJoinProc 0xF89510 state 1 -> ClearData::Join 0x8F4970(cleardata, slot, person, force, flag),
  which copies the record into a free pool unit, sets the force and runs the join step 0x1231F30. Plain joins go
  through find-or-create 0x1231D40 / 0x1231B80 (fresh unit 0x6D9E50 / 0x6D9C40). Route store 0x8F1D40 -> 0x8F9640.
  Unit level byte +0x1F2. The Trio patch scans slots 0-7, so it never looks at Anatolia's roster (slot 8).
- Patch (102 records, builder p1rec/cleardata_carry.py): hook on the last call of the chapter-change routine
  (0x7187EC). On a real chapter change into Part 1 Chapter 1: for each record of slots 1-8, best record of that
  character in slots 1-9 by level; in the army (forces 0 / 4) at a lower level -> Unit::Merge mode 1; not present ->
  ClearData::Join with force 4.
- Not verified: that the routine runs at a route's start after the unit pool is reset; story maps that place a
  recruited character as a guest or foe; mounts / battalions of the joined records and the party lists.
- Recording: every unit with a roster number has フラグ 39 (recordable) except Eshmel (47, skip bit, kept on purpose).

## 1.4 wip: Eshmel recordable again, Carry-Over covers the Part 3 roster (owner's request, untested)
- Person.bin PID_イシュマール フラグ 47 -> 39 (the game's own value): the clear-data store no longer skips him.
  Backup p1rec/bak_gilgk/Person.before_eshflag.bin. Open again: a route roster holding Eshmel and the Part 3 import.
- Clear Data Carry-Over: the outer loop now walks slots 1-9, so characters recorded only in the Part 3 roster join too.

## 1.4 wip: Gilchris, Tyrant's Command - gambit +1 replaced by an ally Hit aura (owner's choice, untested)
- He holds no battalion as a Great Knight, so the gambit half did nothing. Shown row SID_FW_ucls_ギルキルス now has the
  body of Klapka's aura row (allies within 2 spaces), state row SID_FW_ucls_ギルキルス[h] the body of Klapka's [h]
  (命中 +10); 種類 11 / 表示 32780 kept on the shown row as on Orpheus's shown aura row. Act-again row unchanged.
  Help text EN / CN. p1rec/gil_aura.py, backup p1rec/bak_gilgk/Skill.before_aura.bin. check_class_abilities.py clean.
- Same effect as the aura half of Klapka's ability on the same class; the two are separate states, so an ally next to
  both gets Hit+20.

## 1.4 wip: Gilchris, Tyrant's Command - aura replaced by Atk+3 when attacking first (owner: no overlap with Klapka)
- Shown row SID_FW_ucls_ギルキルス: body of SID_FW_炉心 (attacks-first row, same shape as the game's 恐れ知らず),
  物攻 / 魔攻 3, 命中 0, 無効スキル cleared, 種類 11 / 表示 32780, marker Great Knight, icon IconSkill_SID_恐れ知らず
  (the game skill's own icon name; no other pack row names it, so check it shows). [h] row unreferenced again.
  Help text in the game's wording ("If unit attacks first, grants Atk+3 during combat"). p1rec/gil_atk.py, backup
  p1rec/bak_gilgk/Skill.before_atk.bin. check_class_abilities.py clean. Untested.
- Open: Klapka's gambit +2 on Great Knight is dead for the same reason; replacement waits for the owner's choice.

## 1.4: Klapka's class ability - gambit +2 replaced (owner's choice), release
- Klapka on Great Knight holds no battalion, so gambit +2 did nothing. Shown row SID_FW_ucls_クラプカ now has the body
  of her aura row (種類 11 / 表示 32780 kept); SID_[e]FW_ucls_クラプカ left PID_クラプカ's forced list (nothing else
  hands it out); state row [h] 物攻 / 魔攻 +2 next to 命中 +10. Text: "[Great Knight] Grants Hit+10 and Atk+2 to
  allies within 2 spaces." / "【英勇骑士】周围2格内的我方 命中+10，攻击力+2。". p1rec/kra_aura.py, backups
  p1rec/bak_gilgk/*.before_kra.bin. check_class_abilities.py clean (173 rows). Untested.
- Released as 1.4 (owner's decision). README: version line, four-version note, 1.4 features.

## 1.5 wip: summon spells buffed, Abyssal Vigor cast changed (owner's request, untested)
- Sandstorm Battalion (3 x PID_アナトリア召喚_タイタニス小型), Hulking Help (PID_アナトリア召喚_タイタニス大型), Drowned Legion
  (3 x PID_FW_召喚_マミー). Method of Leda's beast: Person bases / growths (all were 0), Jobs untouched (shared with
  enemies). Bases HP/Str/Mag/Dex/Spd/Lck/Def/Res/Cha and growths:
  mummy 12/6/0/4/3/2/6/4/0, 40/30/0/20/20/10/30/25/0; small Titanis 10/6/0/5/5/2/5/4/0, 35/30/0/25/30/10/25/20/0;
  large Titanis 30/15/0/10/6/6/18/10/0, 60/50/0/35/20/20/50/35/0.
- Weapons: the originals are also carried by map enemies (SC00_13, SC00_15, SC13_07), so each summon gets a copy:
  IID_FW_召喚_マミー_物攻 Mt 5 -> 12, Hit 75 -> 90, Crit 10; IID_FW_召喚_タイタニス小_物攻 Mt 10 -> 15, Crit 10;
  IID_FW_召喚_タイタニス大_物攻 Mt 17 -> 24, Hit 80 -> 95, Crit 15. 初期アイテム of the three Person rows point to them.
  Anatolia's own summons use the same Person rows, so they are buffed too (also where she is a foe).
- Abyssal Vigor IID_FW_冥力 アセットフラグ AID_バサーク -> AID_タナトス (CombatMagic entry Rod_Thanatos, effect
  Magic_Thanatos_Wait). Stays a support-spell entry: the MagicDark_* entries are shoot-and-hit attacks on a target.
  A custom entry mixing a support cast with MagicDark effects needs the CombatMagic.bprop format worked out first.
- p1rec/summon_buff.py, backup p1rec/bak_summon. Version line -> 1.5 wip.

## 1.5 wip: balance pass, proposals approved one by one
- 1 Yanjin: Furnace Heart SID_FW_炉心 物攻 / 魔攻 4 -> 3, 命中 15 -> 10; help text EN / CN. p1rec/balance_01_yanjin.py,
  backup p1rec/bak_balance/Skill.p01.bin.
- 2 Eishet: Devoted Tide SID_FW_献潮 値 50 -> 33 (a third of damage dealt); Undertow SID_FW_引潮 roll 1016 -> 1017
  (Str / 2); Undertow+ SID_FW_引潮＋ gets the roll 1016 < Str (was always). Help texts EN / CN.
  p1rec/balance_02_eishet.py, backup p1rec/bak_balance/Skill.p02.bin.

## 1.4.1 / 1.5 wip: "no difficulty changes" packs carry the base game's growths (owner's request)
- For end users who bring their own growth modifier. p1rec/make_nodiff.py (old copy make_nodiff.before_growth.py) now
  also restores, from the base tables: Person personal growths (692 rows: the +10 on playable units and the x1.2 the
  pack gives named enemies), Job class growths cells 56-77 (85 classes: dismounted = mounted, Charioteer, Priest ...),
  growth-bonus cells of base-game skills (none differed). Fortuna and Orpheus have no base growths: pack design -10
  (50 each; 40/10/70/45/35/50/20/70/60). Summon rows are left alone. README lines of that pack rewritten.
- 1.4.1 = the 1.4 release rebuilt with this builder (tree /home/claude/rel14: Person / Item from bak_summon, Skill from
  bak_balance/Skill.p01.bin, the four help texts of balance 1-2 put back). Checked: every Person row with growths
  equals the base game's except Fortuna, Orpheus and Leda's beast; no Job row differs in cells 56-77.
- Growth.bin is not a growth-rate table in this game: it holds the exp tables, the skill learn lists (技能習得), growth
  lists and auto-grow tables. The pack's copy carries the added units' learn lists.

## 1.5 wip: recruit switches in the Boons of Salvation menu (owner's request, untested)
- Owner wanted a way to choose which added units are recruitable, stored like boons and shown in the boon menu.
- Found (main): boons keep two variables per 効果 kind in the global data ([0x220AB10]+0x30, the store that also holds
  the clear count): level '因果報酬_レベル_<name>' and state '因果報酬_状態_<name>' (1 = OFF). Handles live in two
  32-entry vectors (0x2238620 / 0x2238638) filled by the init 0x9ED000 from the name array 0x1FF71C0 and registered
  by 0x82F3E0 through the walk 0x9ECEC0. All 31 kinds are used. Nothing else is bounded by 32 (audited every function
  that references either vector); the menu lists come from hash maps keyed by kind.
- Always-on code patch, Mods/exefs (p1rec/recruit_boons_code.py, 18 records added to the base IPS, backup
  p1rec/bak_recruit/exefs): tables and registration walk 32 -> 80 kinds; names from index 32 on come from the static
  list 0x1FD9C48 ('0章','1章',...). Kind 32 unused (the init's sentinel).
- Data (p1rec/recruit_boons_data.py; kind / variable map p1rec/recruit_boons_map.json):
  Reward.bin (new in the pack, base file + 39 rows 因果報酬, kinds 33-71, copy of the Dungeon Evasion row, cost 0,
  0 clears; the other three tables identical to the base);
  Msg USen / CNzh Achievement.msbt (base files + MATID_Reward_FW_Recruit_NN / MATID_H_... , 78 labels each);
  Hub_000.bin: 41 free-time rows of the 39 recruits get '!フラグチェック' [因果報酬_状態_<name>] first (backup
  p1rec/bak_recruit/Hub_000.bin). Bertrand's prison row has no free script slot and is left out.
- Not verified: that the hub's フラグチェック reads these variables by name; how the menu draws 39 extra lines; old
  saves loading with the extra variables. Clear Data Carry-Over ignores the switches.

## 1.5 wip: recruit switches - 29 units, the recruit offer itself is gated (owner's request, untested)
- Owner: Anatolia, Orchel, Bonaventure, Tobias, Ursula, Tialla, Peppe, Fabio, Diego, Sha Lan are always recruitable
  (no switch); OFF must mean "not recruitable", not "gone" (Centurio is in the base game's Part 1).
- Checked: the base game's own Part 1 rows of every listed unit are still in the pack's Hub_000.bin; the switch only
  ever dropped the pack's added *_FW row. That stays (31 rows, 29 units).
- Recruit offer: Reliance.bin スカウト rows have an unused list スカウト終了フラグ (+0x38). The scout check 0x911A00 walks it
  first (0x912020, entries = variable handle + expected value): all set -> result 0x10, the "Not Recruitable" state.
  Each unit's nine rows now carry its boon state variable there (243 rows, 27 units; only that field differs from the
  previous file, backup p1rec/bak_recruit/Reliance.bin). A variable the game cannot find counts as set in that walk,
  so if the names did not match, these 27 would all show Not Recruitable - first thing to look at in a test.
  (Cleobulus / Myson had no scout rows at this point: fixed in the next entry.) Note: p1rec/build_scout.py rebuilds Reliance from the base file; rerun recruit_boons_data.py after.
- Kinds are now 33-61 (map p1rec/recruit_boons_map.json); Reward.bin 110 rows; 58 text labels per language; help text
  "<name> can be recruited. Switch OFF to make this unit not recruitable." / "可招募<name>。设为OFF后将无法招募。".

## 1.5 wip: Cleobulus / Myson recruitable like every other added recruit (owner's check, untested)
- Compared with Shenlo, Lechner, Baozi, Dyan, Orpheus, Long, Churness table by table. They had the Person setup
  (roster 67 / 68, フラグ 39), bond row, profile with scout text, scout info card, fast-travel variable and a Dagsion
  row (since 1.4), but no スカウト rows, no メインスカウト許可 row and no recruit talk: in a new game they stood in
  Dagsion on Mondays and could not be recruited. In the base game they only join in Part 3 (限定_第三部 variables);
  the owner's saves had them added at army level, which hid the gap.
- p1rec/cm_recruit.py (backups p1rec/bak_cmrec): Reliance スカウト 9 rows each from Anna's (identical to Shenlo's
  apart from the switch flag; Anna's own switch flag is cleared on copy), Timeline_Com メインスカウト許可 rows cloned
  from Long's. hubfill/d_cm_scout.py + run_cm_scout.py: recruit talk m01-m04, 12 entries per unit per language
  (Cleobulus vain and scornful, Myson dry and methodical, as in their other lines; speaker and expression from
  Shenlo's matching lines).
- recruit_boons_data.py now works on the live Reliance.bin (overwrites the field, so re-runs are clean): 29 units,
  9 gated rows each, every switch unit has its own flag on its own rows.
- Still different from the others: no 特殊支援 (support-bonus) rows; that is combat bonuses, not recruiting.

## 1.5 wip: Cleobulus / Myson support-bonus pairings (owner: each other, Fabio, story ones; untested)
- Reliance.bin 特殊支援 +7 rows (p1rec/cm_supports.py, from c5_supports.py; backup p1rec/bak_cmrec/Reliance.before_sup.bin),
  values on the game's own scale (Atk / Def / AS +1, Hit / Avo / Crit / Dodge +5), bond values never lowered:
  Cleobulus-Myson Hit+10 Crit+5 (bond 1 -> 3, like the twins' row); Eshmel-Cleobulus Mag+1, Eshmel-Myson Avo+5 (they
  join Eshmel's army; game bond 4 kept); Fabio-Cleobulus Crit+5, Fabio-Myson Hit+5 (the game's bath and training
  pairings; bond 2 kept); Alexandra-Cleobulus Dodge+5, Pieter-Myson AS+1 (the game's other bond-2 partners).
- 3 Smyrnos: Archmage SID_FW_ucls_スミルノス (enemy-phase first strike) roll 1016 -> 1017 (Mag / 2); the follow-up row was
  already Mag / 2. Help text EN / CN re-wrapped to the game's widths (55 / 24 characters, 3 lines).
  p1rec/balance_03_smyrnos.py, backup p1rec/bak_balance/Skill.p03.bin.
- 4 Lechner: no change (owner: act again is not move again; Off the Leash stays at max +3).
- 5 Gilchris: Royal Guard unchanged (owner). Tyrant's Command act-again row SID_[e]FW_ucls_ギルキルス roll 1016 -> 1017
  (Def / 2); help text EN / CN. p1rec/balance_05_gilchris.py, backup p1rec/bak_balance/Skill.p05.bin.

## 1.5 wip: skirmishes take 12 of your units (owner: "in a normal skirmish i can still only select up to 6", untested)
- Checked first: the extra story-map spots are intact in all four packs (83 groups on 67 maps with exactly +4 over the
  base game, 131 large spots, no group below the base game; same in every pack). The extra-spots build had skipped the
  random-encounter maps, whose player side is two groups Player1 / Player2 of 6 slots (one per approach side).
- deploy/skirmish_player12.py: Player1 / Player2 6 -> 12 on the 43 encounter maps that have them (Tr002E_1 has one
  group 'Player' of 12 already). Placement as for the 12-enemy sides: valid free tiles inside the field, reachable from
  the group's slots, never closer to an enemy slot than the group already is. Verified separately: 516 new slots, no
  overlap, all on valid ground, none nearer an enemy, no other group changed. Backup p1rec/bak_skp12/.
- make_nodiff.py no longer deletes the encounter maps: it rebuilds them from the base game's files (6 enemy slots per
  side, as before) with the same 12 player slots (old copy make_nodiff.before_skp12.py).
- Not known: whether the skirmish setup also caps the number deployed elsewhere (it sent squads of up to 12 since 1.4).
- Owner: 12 is too many, 2 extra only. deploy/skirmish_player12.py N = 8: Player1 / Player2 6 -> 8 on the 43 maps
  (rebuilt from p1rec/bak_skp12). Verified: 86 groups of 8, 172 new slots, no overlap, valid ground, none nearer an
  enemy, other groups untouched. Tr002E_1 keeps the base game's single group of 12. make_nodiff.py uses the same N.

## 1.5 wip: enemy AI pass 1 - arts, gambits, heals (owner: go; main packs only, untested)
- Survey (3449 enemies, story / side / skirmish maps): 85% use AI_AT_Attack + AI_MV_NearestEnemy. AI.bin sequences:
  AI_AT_Attack = commands 51, 0 (plain attack); AI_AT_ArtsAttack adds 70 (try an art); AI_AT_GambitAttack adds 80;
  ...ToArtsAttackEach tries 80 then 70. Generic enemies learn no arts (LID_汎用 has only proficiency passives); their
  arts come from weapons (248 items carry a 種類 2 skill), so an enemy with AI_AT_Attack never uses its weapon's art.
- p1rec/ai_arts.py (log p1rec/ai_changes.json, originals p1rec/bak_ai/): 119 rows on 38 maps -
  68 Attack -> ArtsAttack (art weapon), 27 ArtsAttack -> GambitAttackToArtsAttackEach (battalion), 7 GambitAttack ->
  ...ToArtsAttackEach (art weapon), 5 Attack -> ...ToArtsAttackEach and 4 Attack -> GambitAttack (battalion), 5
  GambitAttack -> GambitAttackHeal and 3 Attack -> AttackToHeal (healing staff). Hero / Force / Person targeting left
  alone. Verified by re-reading every row: only those 119 攻撃 cells differ from the originals.
- make_nodiff.py reverts every logged cell (checks person and value first); skirmish maps were not touched.
- Open (owner may pick next): waking waiting groups after N turns (about 60% of story enemies hold until a unit is in
  reach), "weakest unit" targeting for some unit types, and what 戦闘評価 1 / 2 and AIフラグ mean (needs the code).

## 1.5 wip: enemy AI pass 2 - wake on turn 4, weakest-unit targeting (owner: "do the rest"; main packs only, untested)
- p1rec/ai_wake_weak.py (log p1rec/ai_changes2.json, originals p1rec/bak_ai2/), Dispos SC* enemy rows:
  906 AI_AC_AttackRange -> AI_AC_TurnAttackRange with turn 4 (AI.bin: condition 7 'turn >= V_0' or condition 1
  'unit in reach'; old range arguments kept after the turn, 14 rows had '100, V_Default'); only units that then walk
  at the army, with no special action, no 移動制限 and not bosses (48 boxed, 38 bosses, 74 guards / escapees / special
  movers excluded). 212 AI_MV_NearestEnemy -> AI_MV_WeakEnemy for JID_ローグ / シャドーシーカー / トリックスター /
  天翼兵 / 聖天翼兵 / カラドリオス / バイヴ・カハ (not bosses). 53 maps (2 copied in from the base game).
  Verified by re-reading every row: exactly the 2024 logged cells differ.
- make_nodiff.py undoes both passes, newest first, checking person and current value per cell.
- 戦闘評価 (combat evaluation): found the routine that copies a unit's AI block (個別AI rows and Dispos rows + 0xC0
  share it, main 0x120BAA0): 戦闘評価 -> AI object +0x12, 行動優先 +0xF, 回復率A/B +0x10/+0x11, 猛撃処理 +0x14,
  猛撃禁止ターン +0x28, AIフラグ remapped into +8. Its save routine (0x120CAD0) stores it; the code that acts on it was
  not found in this pass, so it is left as the game has it.

## Research: 戦闘評価 (combat evaluation) is never acted on (owner: dig deeper)
- The unit's AI object sits at unit +0x7B0 (set at map load, main 0x73E800 / 0x7449D8: 0x120BAA0 from a 個別AI row,
  else 0x120B5C0 from the Dispos row + 0xE0). Both copy 戦闘評価 to AI +0x12 = unit +0x7C2.
- Every way of reaching that byte was searched in the whole binary: byte / halfword / word / 16-byte loads at unit
  +0x7C2 / +0x7C0 (none in game logic; the 16-byte hits are unrelated effect data), loads through a pointer formed as
  unit + 0x7B0 (none), and every function called with that pointer (13 callees; only the save routine 0x120CAD0 reads
  +0x12). The two copy routines (0x120B400, used by the unit copy 0x6C5464 and 0x12139D0) copy it unit to unit.
- So the value is loaded, copied and saved but nothing decides anything from it: 1 / 2 on the ~60 elite units in
  the game has no effect, and setting it on more units would do nothing. Left as is.
- For comparison, its neighbours are live: 行動優先 (unit +0x7BF) read by five AI routines (0x120ED00 ...), 回復率A
  (+0x7C0) by the retreat / heal code (0x1215050, 0x163DEC0 ...), 猛撃処理 (+0x7C4) by 0x129CE60.

## AI behaviour flags (Dispos AIフラグ) — traced, no data changed
- 1: after a fight, wake the unit's whole squad (same as the script ActivateForBand).
- 2: skip attacks that would do 0 damage (SetRejectPower0Attack). Unused in vanilla.
- 4: use a healing item when HP is 74% or lower.
- 8: when nothing is in reach, head for the nearest enemy anywhere on the map.
- 16: plan as if the unit had 0 movement. Unused in vanilla.
- 32 / 64 / 128: SetMoveBreak / SetMoveDestroy / SetMoveThrough (scripted wall and obstacle handling).
- 256: nothing reads it. 512: SetDisableMutationAttack. Unused in vanilla.

## Enemy AI pass 3 (p1rec/ai_flag_heal.py, log ai_changes3.json; reverted by make_nodiff.py)
- AIフラグ +2 (no 0-damage attacks) on all 3449 enemy rows of every map file (story, side, DB, SL, encounter maps).
- Captains and up (SID_将星 / SID_大将星 / SID_撃破対象, monsters skipped): one healing item in the first free slot,
  not dropped: 21 Vulnerary, 55 Concoction, 55 Elixir (Part 1 _00-07 Vulnerary, Part 1 _08+ / Part 2 / side / Part 3
  _00-07 Concoction, Part 3 _08+ Elixir, Commanders one tier up). 1 captain also given flag 4 (use items).
  Talimun in SC13_11 has no free slot; units already carrying a healing item left alone.
- 15 map files new to the pack (DB_01-09, SC00_00/01/03/04/16, SL_01); listed in p1rec/bak_ai3/_new.json.
- Note: re-running deploy/skirmish_player12.py on the encounter maps would drop the flag there; rerun this pass after.

## Balance 6: Fortuna (p1rec/balance_06_fortuna.py, backups bak_balance/*.p06; untested)
- Person PID_フォトナ growths 60 -> 55 each (495). No-difficulty packs follow their rule (design -10 -> 45).
- Fortune's Dance effect rows [効果] / 個人改 / 個人極: all stats +10 / +15 / +20 -> +4 / +6 / +8. Heals 10 / 20 / 30 and
  the haste row (Mov +1, AS / Avo +5) unchanged. Help text EN / CN for the three ranks.
- Time Slip SID_FW_ucls_フォトナ and SID_[e]FW_ucls_フォトナ: 引数１ 1016 -> 1017 (Spd / 2 %); help text EN / CN re-wrapped.
- Saves: stat rebuild (rebuild/rebuild.py now also covers Fortuna, who has no roster number and was skipped before):
  45 Fortuna records in 30 saves, e.g. Lv 71 93/63/65/75/83/74/61/67/88 -> 90/60/61/72/80/70/58/64/84. Byte check:
  only her records changed. Backup p1rec/bak_balance/saves_p06.
- Found: Maria (PID_マーナ, 44 records) also has no roster number and was skipped by the 1.4 rebuild.

## Maria stat rebuild (owner)
- rebuild/rebuild.py now also covers PID_マーナ (no roster number). Her 44 records in the saves already matched the
  formula (stats unchanged); 18 records had current HP 17 below max (60 / 77, 66 / 83, 73 / 90) and are now at max,
  as the 1.4 rebuild did for everyone. Byte check: only her records changed. Backup p1rec/bak_balance/saves_maria.

## Balance 7: Dyan (p1rec/balance_07_dyan.py, backups bak_balance/*.p07; untested)
- King's Retinue crit row SID_[e]FW_王臣[m]: 必殺 15 -> 10; help text EN / CN.
- Fix: that row still required SID_[e]FW_job_ソードマスター (missed when the ability moved to Shadow Seeker; the
  requirement group is AND, as in the game's Lance + Javelin rows), so the crit never applied -> シャドーシーカー.

## Balance 8: Eshmel (p1rec/balance_08_eshmel.py, backups bak_balance/*.p08; untested)
- Radiance SID_FW_ucls_イシュマール: first strike Trigger % = Cha -> Cha / 2 (引数１ 1016 -> 1017). Res +3 aura unchanged.
  Help text EN / CN re-wrapped.

## Balance 9: Shenlo - no change (owner). Balance 10: Baozi - no change (owner: leave it alone)
- A Lck / 2 edit was applied by mistake and reverted from the bak_balance/*.p10 backups: Sucker Punch is the 1.4 one.
- Note: his hidden ability Slippery (SID_[e]FW_Baozi_slippery, own HP <= 50% Avo+30) works as designed; its unused
  name / help labels point at King's Majesty (MSID_PrimeHunt) because the row was cloned from that family, like
  Lechner's, Churness's and Chiara's hidden rows. Hidden (表示 4), so the name never shows.

## Balance 11: Long's Qi Gong, owner's design (p1rec/balance_11_long.py, backups bak_balance/*.p11; untested)
- First strike always physical, follow-up always magical, Mag % gives a guaranteed follow-up.
- SID_FW_気功: timing 17 -> 4 (combat start, as Requiem Style), roll Mag % kept, grants only SID_強制追撃効果.
- New hidden SID_[e]FW_気功[魔] (clone): timing 17, own strike count 1027 >= 2 (the game's follow-up condition from
  Pursuit Defense / No Mercy), no roll, grants SID_魔法攻撃効果 + SID_魔法防御効果, needs gauntlets; in PID_ロン 強制スキル.
- Help EN / CN. skill_tiers_fix.py re-run (741 mod rows renumbered 3006-3746, pad last); check_class_abilities clean.
- Unknown until tested: the game itself never hands out the magical-attack marker per strike (its magic arts attach it
  to the art), so whether the switch lands on the follow-up only is the thing to check in game.

## Balance 12-14: Orpheus, Dietrich, Maxim - no change (owner). Balance 15: Chiara (p1rec/balance_15_chiara.py; untested)
- Huntress's Tally SID_FW_ucls_チェイエン: enemy-phase first strike Trigger % = Dex -> Dex / 2 (1016 -> 1017). Dex +2 per
  kill (max +10) unchanged. Help EN / CN re-wrapped. Backups bak_balance/*.p15.

## Balance 16 part 1: Cleobulus (p1rec/balance_16_cleobulus.py, backups *.p16; untested)
- Chief Scholar SID_FW_学頭[h]: Mag rate 1.5 -> 1.0, flat Mag +5 (allies within 2). Help EN / CN. Part 2 (Master and
  Rival, Mag x1.5) not approved: unchanged.

## Balance 17: Theodora (p1rec/balance_17_theodora.py, backups *.p17; untested)
- Elephant's Weight SID_FW_ucls_セオドラ: enemy-phase first strike Trigger % = Def -> Def / 2 (1016 -> 1017). Bld +5 and
  Unbowed Queen unchanged. Help EN / CN re-wrapped.

## 1.5 wip: Eshmel never ends up with an empty look (owner's user's report + Auto, untested)
- User's Auto (Cai's route: KAI_* markers in the save; an earlier note here wrongly said Seodora / Carry-Over): Eshmel (Lv 23)
  has no look block in his record, while every Eshmel in the owner's saves carries one (01 00 00 07 00). With gender 0
  the token routine 0x7EEF00 adds nothing, so no head / body / skin / hair rows match: generic body, helmet portrait.
- Cause: Unit::SetPerson 0x6DE600 copies the look from an Eshmel in the army, else the saved avatar look, else the
  blank default, and a blank source clears the unit's look. A run with no saved avatar look (fresh route) ends blank.
- Patch (p1rec/eshmel_look_code.py, base IPS +20 words, hook 0x6DE928, gap code 0x8E64A4..): when the unit's gender
  byte is still 0 and the person root's +0x1B9 is 3 (the avatar), write the game's own default look (gender 1, body /
  head / skin / hair 0), the same values the game uses at 0x6DE8E4. Units with a look are untouched. Backup
  p1rec/bak_eshlook/base.ips. Whether it also repairs an already-saved Eshmel on load is untested.
- Join levels checked: every recruit's Person row is 固定成長 1 / rest 0 (only PID_イシュマール 40, the game's own).
  Higher join levels: the join routine 0x1231D40 does not use those fields when (a) the scout runs in clear-data mode:
  ClearData::Join 0x8F4970 brings the recorded unit (the game's own feature), or (b) a unit of that person already
  exists in the unit pool (force != 9), which is reused as it is. Which one applies to the user is not known yet
  (needs their Global file / how they recruited). In the Auto 22 units sit at exactly Lv 18.

## 1.5 wip: recruits really join at level 1 (owner's option 2, code patch, untested)
- Found: the Person join-level fields (固定成長 1 on every recruit) were only used when the chapter's recruit level was
  0. That level is 0x717EE0 = BattleField.bin 勧誘 of the current map (Cai's route SC11_04..14: 4 5 9 13 18 24 26 30 32
  34; 0 -> army base level) + variable 自成_スカウト_レベル差. Matches the owner's user: chapter 8 recruits Lv 17-18,
  chapter 9 Lv 23.
- p1rec/recruit_level_code.py (base IPS, 2 words): 0x6D9E78 bl 0x717EE0 -> mov w0,#0 (unit-from-person routine 0x6D9E50
  now follows the Person fields); 0xF8961C b.le -> b (the join routine 0xF895B0 with the 'Level up and recruit' prompt,
  whose text speaks of the final campaign, always takes the 'as is' path). Clear-data joins (0x6DD200) untouched.
  Backup p1rec/bak_reclevel/base.ips. Note: eshmel_look_code.py / recruit_boons_code.py rebuild the IPS from older
  backups; re-run recruit_level_code.py after either.
- Not verified which in-game joins go through which routine; the README's 'join at Lv 1' now holds for both.
- Update (owner: use the stored customization): the user's Auto (Cai route) stores the avatar look in GameUserData:
  name "Eshmel", look 01 00 00 00 00 (male, body A, head A, skin 1, hair 1), standalone block plus two copies. The
  patch now first copies the stored look block the game itself reads ([0x220AB10]+0xB0, bytes +0x90..+0x94; the game's
  'valid' test at +0x90 is that block's gender byte) when it is set, and only then falls back to the default. Not
  verified: that this runtime block is the GameUserData block found in the save, and why Eshmel was blank at join.
  recruit_level_code.py re-run after (eshmel_look_code.py rebuilds the IPS from its backup).

## 1.5 wip: owner's save folder updated again (2026-11-30)
- Upload 000.zip: 29 files identical (unpacked) to the pack's saves from before the 2026-11-29 class changes
  (p1rec/savebak_baozi), so the pack's updated copies (p1rec/b3_saves) are delivered for them; his two game .bak
  files kept as uploaded. His new Auto (86 army units) already had Baozi / Dyan / Castle Knight, the twelve units'
  battalions and accessories, and Orpheus's white magic; still needed: rebuild.py (stored Eshmel Trident -> Cavalier,
  stats), gil_gk_save.py (Gilchris -> Great Knight + Cavalry Move+, Gilchris's and the stored Eshmel's battalion off),
  rebuild.py again for Great Knight. 32 records changed by the first rebuild (the added units, Theodora, Benditz,
  Fortuna, Long), 2 by the second. Byte check: only class / stat / progress / HP bytes differ; hashes OK.
  Now p1rec/b3_saves/MyAuto; previous copies in p1rec/savebak_1130b.

## 1.5 wip: every save carries the clear data of the owner's new Auto (owner, 2026-11-30)
- The clear data is the GameUserData member keyed 0xA5D56C94 (a struct: all roster records; an empty 1840-byte version
  in saves made before any clear). p1rec/cleardata_sync.py copies the Auto's object over that member in each save,
  rebasing the 966 pointers inside it; aborts if one points outside. All 30 other saves: 86 clear-data records each
  (before: 0 in the Part 0 / Part 1 chapter saves and Part_Seo_2, 75 in Seo 2_1-2_6, 74 in the old Auto, 86 elsewhere).
- Checks: records identical to the Auto's; every unit outside the clear data, every other GameUserData member and
  every other block identical with pointers masked (only an embedded save's hash in HubData differs in 4 saves,
  recomputed because its pointers moved); hashes OK; all saves read. Backup p1rec/bak_cdsync.

## 1.5 wip: Clear Data Carry-Over picks one route clear (owner, 2026-11-30; untested)
- Owner's test: a fresh Cai route gave Lv 1 Cai, Tialla and Pieter although his Theodora Part 2 clear holds them; why
  the patch did not act is not known yet (needs a save from that run).
- Clear data layout checked in the owner's Auto: GameUserData member 0xA5D56C94 holds an array of 9 roster entries in
  slot order (slot names table 0x1FD9B58: 1 Cai, 2 Dietrich, 3 Theodora, 4 Leda, 5 Bertrand, 6 Talimun, 7 Orchel,
  8 Anatolia, 9 Eshmel / Part 3); only the 3rd (Theodora) holds records (86).
- New rule (owner): use ONE route clear, slots 1-8, the non-empty roster with the highest average level (sum of record
  levels / count, compared without division); slot 9 (Part 3) not used. Each of its records: in the army (forces 0 /
  4) at a lower level -> Unit::Merge mode 1; not in the army -> ClearData::Join from that slot. Same hook as before
  (0x7187EC). p1rec/cleardata_carry.py, previous builder cleardata_carry.before_part2.py. README row updated.

## 1.5 wip: Clear Data Carry-Over rebuilt as a join-time patch (owner's fresh Cai run, untested)
- Owner's save from a fresh Cai route (Part 1 Chapter 1, map SC11_01): clear data present (86 records; Cai, Tialla,
  Pieter Lv 50), army = Lv 1 Cai, Tialla, Pieter only. The chapter-change hook (0x7187EC) joined / merged nobody;
  dropped. Verified while rebuilding: the roster at clear data + slot*0xD8 + 0x100 starts with the records base the
  game's own lookup 0x8FD4E0 indexes (index from a hash map, record = base + i*0x8B0).
- Script Join(pid) 0x119E5A0 makes its unit with 0x1231B80 (no clear-data step). Its call at 0x119E7A8 now first tries
  ClearData::Join 0x8F4970 with the chosen slot; the recruit routine 0x1231D40 gets the chosen slot when called with
  none (0x1231D5C). Chosen slot: Parts 1-2 only, slots 1-8, non-empty roster with the highest average level.
  p1rec/cleardata_carry.py (previous versions: cleardata_carry.before_part2.py). README row rewritten.
- Behaviour change: units arrive from the clear data as they join, not all at once at Chapter 1.
- Second test save (fresh Cai route, army = Lv 1 Cai only): Cai is not made by Join(pid) but by the map's unit
  placement (Dispos SC11_01 Hero row PID_カイ, Friends rows Pieter / Tialla, all 軍 0) through 0x743040 -> unit from row
  0x6D7A80. New hook at 0x7430A8: after the unit is made, a 軍 0 row whose character is in the chosen roster at a higher
  level takes the record with Unit::Merge 0x6E47A0(unit, record, 1). Join and recruit hooks kept.
- Third test (owner): Tialla and Pieter now came from the clear data; Cai did not: the game makes Lv 1 Cai before the
  first map. New: every call of the unit-from-person builders 0x6D9C40 (9 calls) and 0x6D9E50 (2) goes through a
  wrapper that runs the builder and then merges the chosen roster's record (Unit::Merge 0x6E47A0) if it is higher
  level. Call-site wrappers (one tail call, 0x89BF4C) because the required 'Enemy Levels Whole Army' patch hooks
  0x6D9C40's entry. Which of the 9 calls makes the route's lord is not identified; all are covered.

## 1.5 wip: Carry-Over for guests, Orpheus data form, Dagsion roaming from the Grand Festival
- `Clear Data Carry-Over` (212 records): the record lookup (0x8FD4E0) in all three places now goes through a routine
  that, when the unit's own character has no record, follows the character's Person アセット流用 link to its end (the
  pointer at runtime person +0x270, the same chain the game walks at 0x6DE658) and looks that character up. Person.bin:
  アセット流用 is the 16-byte slot at +0x268 (runtime offsets equal the data offsets: 性別 at +0x1B9 is 3 only for the
  Eshmel rows). Example: PID_SC11_03_カストール (アセット流用 and オリジナル = PID_カストール). Unit::Merge 0x6E47A0 writes the
  class (+0x190) and level (+0x1F2) and does not write the character (+0x188). p1rec/cleardata_carry.py
  (previous: cleardata_carry.before_guest.py).
- Orpheus data form: his Dagsion row's アセットフラグ SID_電子兵 only matched AssetTable row 6181 (footsteps, material,
  keyword); the white colours (rows 1492, 1493) also need AID_モブ. New rows 6191, 6192 = copies of 1492 / 1493 with
  the condition [AID_オルフェウス, SID_電子兵] (+ Spine). Both AssetTable.bin files (main and `Timeskip looks in Part 1`).
  p1rec/orpheus_dataform.py. Untested.
- Hub_000 キャラ_A1_1部: the 26 rows gated by a recruit switch get フラグチェック 進行_開始_ダグシオン大剣闘祭_開催 (date flag,
  ON from 1449/3/1 11:59) after their switch check. Not changed (all script slots used): マーナ_FW, ガンシン_FW.
  p1rec/hub_festival_gate.py, backup p1rec/Hub_000.before_festgate.bin.

## 1.5 wip: two enemy AI changes reverted; recruit switch / Festival start for the random free-roam spots
- Owner: enemies ran for the weakest unit across the map past closer units -> "revert both" (p1rec/ai_revert_weak_flag2.py,
  backups p1rec/bak_airevert/): the 212 AI_MV_WeakEnemy rows of AI pass 2 are AI_MV_NearestEnemy again (turn-4 wake-up
  kept); AIフラグ bit 2 (no 0-damage attacks) removed from the 3449 rows AI pass 3 added it to (the captain's bit 4 and all
  healing items kept). ai_changes2/3.json rewritten so make_nodiff.py still matches. README lines updated.
- Random free-roam placement: 0xFB15C0 asks a std::function (vtable 0x20365A0, operator 0xFB6900) per character, which
  calls 0xFB3D60 (may this character be placed). Only that call (0xFB6950) now goes through a stub: for the 29 units with
  a recruit switch (PID matched by its FNV-1 64 hash, the game's own 0x7AC700), when the unit is not on the player side
  (0x6EC820, mask 0xF1): switch variable non-zero (OFF) -> not placed; 進行_開始_ダグシオン大剣闘祭_開催 still 0 -> not placed.
  Base IPS, 473 records; p1rec/roam_switch_code.py, backup p1rec/bak_roamgate/base.ips. Untested.
  Verified before: 27 of the 29 have a roster number (通し番号 > 0), so the random placement could pick them; the hub rows'
  !フラグチェック only gated their own rows.

## 1.5 wip: Bonaventure's wandering talk opens the drill menu
- Owner: the drill menu did not appear in Cai's route ch. 4 (Bonaventure not in the army). Verified: on Cai's route only his
  Thursday row ボナパルテ_FW has 施設開始拡張 [月会話, SortiePlan, '']; he has roster number 20, so the random free-roam
  placement can place him first and that row is then skipped (!キャラ配置済); a wandering unit's talk is BasicTalk.
- Script/hub/HubXml_Character (p1rec/roam_shops.py, previous build p1rec/HubXml_Character.before_bona.bin.zst): FWShop
  first checks the character labelled ボナパルテ (new helper FWHBon) and, when he is the one talked to, runs
  PlayTalkStop / RunStartFacility('SortiePlan', '') / PlayTalkRestart, before the Part 3 seller guard, so it works in
  every Part. His own rows use TalkFacilityArg, which calls BasicTalkAccess directly, not BasicTalk, so the menu does
  not open twice there. Verified by re-reading: only BasicTalk (call index 187 -> 188) and FWShop (new first block)
  changed; one new function. Untested in game.
- Owner's test: still no menu - he was in the March pair talk with Tobias (キャラ_A1_1部_Vペア月会話, グループ会話 ->
  GroupTalk -> GroupTalkAccess, never BasicTalk). Talk script: new FWBon(hash) (the Bonaventure block only); all four
  GroupTalk overloads call it right after GroupTalkAccess (no jumps in those functions). Talking to Bonaventure: pair talk,
  then the drill menu; talking to Tobias: unchanged. His label in that row is ボナパルテ. Previous build
  p1rec/HubXml_Character.before_group.bin.zst. Verified by re-reading: only the four GroupTalk functions changed (+2
  instructions each), one new function. Still open: whether wandering units (BasicTalk) carry their person key as label.

## Balance 18: Alexandra (p1rec/balance_18_alexandra.py, backups bak_balance/*.p18; untested)
- Bucephalus's Charge SID_FW_ucls_アレキサンドラ: 引数１ 1016 -> 1017 (cannot be countered when attacking first, Trigger %
  Spd -> Spd / 2). The [e] row (10 HP after combat) unchanged. Help text EN / CN re-wrapped (EN <= 55, CN <= 24 per line).

## Saves: Eshmel's Monoceros at max bond (owner 2026-11-30; p1rec/eshmel_monoceros.py)
- Verified: mount bond = companion entries (rider roster number = Person 通し番号, u16 points, game reads points & 0xFFF;
  Ride bond lookup 0x93DE40). Levels from Growth.bin EID_乗り物レベル 必要経験 0/20/30/40/50 summed (0x7DA560) ->
  0 / 20 / 50 / 90 / 140; max = 140. Eshmel = roster 39 -> entry 27 8C 00.
- Owner's upload (folders 000 / 001 / 002; 001.bak / 002.bak left as uploaded): army Eshmel (The Cavalier) rides a
  Monoceros with (39, 140): the one he had, else the party's Monoceros owned by his unit number, else an unowned one,
  else a new one; the same record in the party mount list. His clear-data record carries the same mount (owner 0,
  unused serial where he is not in the army: Cai-route Autos). Prologue Guardian records not given a mount. Saves
  whose party mount list is empty (early Part 1 chapters, as the game leaves it) only get the record on the unit.
  Checked on every file: only Eshmel's records and his Monoceros entry differ. Global: the three Globals were already
  identical; 000's copied to 001 / 002.
- Same applied to the pack's saves (p1rec/b3_saves incl. MyAuto, Auto_Lv71; backup p1rec/savebak_monoceros).

## Eshmel's outfit colours (owner 2026-11-30; p1rec/eshmel_colors.py, backups p1rec/bak_eshcolor/)
- AssetTable rows 1496 [AID_イシュマール, 男] and 1521 [AID_イシュマール, 女], both AssetTable.bin files: マスク０ (primary)
  F0F7F9 unchanged, マスク１ (secondary) 607384 -> FFD54A (gold; owner picked it over E6B422, then flipped primary and
  secondary), マスク２ (tertiary) D4DCDC unchanged. Only those two
  rows differ. Untested.

## Clear-data units keep their equipped abilities and arts (owner 2026-12-01; p1rec/cd_equip_code.py, base IPS)
- Owner: units placed from the clear data in a new route came with automatically equipped abilities. Traced: Unit::Merge
  0x6E47A0 with flag 1 (the game's clear-data join 0x8F9894 and the Carry-Over stubs) ends with 0x6CF800 / 0x6CFA40, which
  clear the equipped abilities (list object +0x4F0) / arts (+0x490) and refill them from the unit's skill list (type 1 up
  to 5, type 2 up to 0x855620()+3) when unit+0x480 bit 1 / bit 2 is set.
- The two calls (0x6E4BA0, 0x6E4BAC) go through stubs: original routine with its pick bit cleared for the call, bit
  restored, then the record's own equipped entries (+0x510 / +0x4B0 vectors) added in order with 0x8535A0 (accepts only
  skills the unit has), then the game's refresh (0x6C6CC0 / 0x6C8880 / 0x6C89A0). Record == unit: original call unchanged.
  106 records. Untested. Backup p1rec/bak_cdequip/base.ips.

## Class change screen: master / divine preview in Parts 1-2 (owner 2026-12-01; p1rec/classchange_preview_code.py, base IPS)
- How those classes are in the Part 1 list at all: Person.bin 前期デフォルト兵種 (and 後期) hold all 137 classes for every
  unit (with-outfits pack; also the outfit lock). No flag involved.
- Owner: in Part 1 the preview was empty (background only) for them. Found: ClassChangeJobMenu tests the class rank (Job
  ランク +0x31, & 0xFE == 4 -> rank 4 / 5) and requires Part ([0x220AB10]+0x3C) == 3 at 0x16E99F8 (item refresh 0x16E98B0:
  Part 3 path builds the preview with 0x15BA6C0, the other calls 0x15BC850), 0x16E9E64, 0x16EA024 (flags for the same
  refresh) and 0x16EAE18 (class info panel L_ClassInfo, then 0x15BA6C0). The four 'b.ne' -> 'nop': ranks 4-5 handled as in
  Part 3 everywhere. Level text check 0x16F0D08 (LvOn / LvOnPart1_2) unchanged. 4 records, untested.
- Order: this script edits the IPS in place; re-run it after cd_equip_code.py / roam_switch_code.py / eshmel_look_code.py
  if one of those (which rebuild from their own backups) is re-run.

## Saves: clear data all Lv 50 (owner 2026-12-01; /home/claude/rebuild/cd_lv50.py)
- The shared clear data held 74 records at Lv 50 and 12 at Lv 71 (Eishet, Yanjin, Gilchris, Lechner, Shenlo, Churness,
  Chiara, Cleobulus, Myson, Baozi, Dyan, Orpheus). Those 12 clear-data records: level 50, exp 4900, stats rebuilt at Lv 50
  with the rebuild.py rule (personal base + class base + floor(growth sums / 100) incl. mount and growth abilities).
  Army records untouched. Checked per file: only those records' level / exp / stat / progress / HP bytes differ.
- Applied to the pack's saves (backup p1rec/savebak_cdlv50) and to the owner's 000 / 001 / 002 folders.

## No EXP lock in early chapters (owner 2026-12-01; p1rec/exp_cap_code.py, base IPS, 1 record)
- Owner: clear-data units (Lv 56-58) got 0 EXP against Lv 52-53 enemies in Cai's first chapters and Dietrich's ch. 1-3.
- Found: the EXP gain routine 0x8050D0 reads variable 成長制限_レベル (registry index 0x40, 0x9B0840 / static init 0x9B0F98;
  Variable.bin default 0). When it is non-zero the gain is cut so total EXP never passes that level's total (Growth.bin
  EID_ユニットレベル): a unit already above it gets 0. The variable appears in the battle-map scripts SC11_01, SC12_00,
  SC12_03 and SC13_00 (Script/bmap). Patch: 0x8053B8 'cbz w9' -> 'b' (cap never applied).
- Order: edits the IPS in place; re-run after cd_equip_code.py / roam_switch_code.py / eshmel_look_code.py if one of those is
  re-run (and classchange_preview_code.py).

## No Level Cap boon: levels up to 255 (owner 2026-12-01; p1rec/nolvcap_boon.py, level_table.py, level_cap_code.py, untested)
- Owner: "remove level cap" means units can go above level 99, as a Boon of Salvation for 10000 karma shards, listed above
  the recruit switches; max level 255 (owner's choice; the level is one byte at unit +0x1F2). A first version wrongly
  tied the boon to the early-chapter EXP lock; that lock is back to always off (exp_cap_code.py as before).
- Reward.bin 因果報酬: row 81 of 111 (moved in front of the recruit rows, which follow unchanged at 82-110; the rows'
  index field +0x10 renumbered), key 2章以降, kind 62, copy of the Dungeon Evasion row: 1 level, 因果値 10000, クリア数 0.
  Its variables are 因果報酬_レベル_2章以降 / 因果報酬_状態_2章以降 (recruit_boons_code.py 80-kind tables; static name list
  0x1FD9C48 index 30). The menu (0x19627D0) adds the table's row vector in order, so the row's position decides the order.
  Achievement.msbt: "No Level Cap" / "Units can keep leveling up past level 99,\nup to level 255."; 解除等级上限 /
  单位可升级超过99级，\n最高可达255级。
- Growth.bin EID_ユニットレベル: 99 -> 255 rows (levels 100-255 need 100 EXP each, like levels 2-99); checked that every
  other pointer, label and byte of the file is unchanged apart from the shift.
- Code (base IPS, 1911 records): 175 instructions where the game caps a level at 99 now use a cap read at that moment:
  255 when the boon is bought and ON, else 99. Covered: EXP add / level from total EXP (0x8B49F4, 0x8CD5C4), the
  set-level routines (0x6D35AC, 0x6D3778-0x6D379C, 0x6D766C, 0x6DC408, 0x6DCD50, 0x6DDB4C, 0x6DE2BC), level-up loops
  (0x7FFA44, 0x177ACE8), person base level + offsets (Person +0x1BB / +0x1C0, ~60 copies), spawn descriptors, the
  drill level (0x959894), EXP gauge / level-up screens, the "max level" checks of two screens (0x16E953C/44,
  0x18E0398, 0x18E05E4) and the level number widgets (mov w3,#99 before their draw calls). Full list:
  p1rec/level_cap_sites.json. Not changed (not levels): hit/percent maths 0x96A6xx, drill formula rounding 0x80535C,
  discount rates 0x954470 / 0x9567D0, counters 0x8F1E80 / 0x8F29B0.
- Each site jumps to a 5-6 word stub (stp x0,x30 ; bl CAP ; mov/cmp ; ldp ; b back). CAP saves x1-x18, x30, q0-q7,
  q16-q31 and the flags, reads the two variables like the game does (0x65CD00 on [[0x220AB10]+0x30]).
- Not verified: anything in game. Unknown: whether some screen or table indexed by level breaks above 99 (only the
  places listed were found and changed); whether 3-digit levels fit the level boxes; whether switching the boon OFF
  after passing 99 pulls a unit back to 99 when the game re-sets its level (the set-level routines would then clamp to 99).

## Rival copies always take the record's class; Orpheus data form until he joins (owner 2026-12-01; untested)
- p1rec/rival_code.py (previous rival_code.before_forceclass.py): RIV calls Merge with mode 0x201 in every Part; the hook at
  0x6E47DC: bit 9 -> the record's class is stored the way Merge does (0x6E47FC / 0x6E4800) even when its rank is lower
  than the copy's own class, then on at 0x6E4804. Replaces the Part 3 keep-own-class rule (owner chose "Take my unit's
  class" for Part 3 too), so unique-class skills given to the copies act. Static walk 281 words, clean.
- Orpheus (p1rec/orpheus_dataform_join.py, both AssetTable files, backups bak_orpheusjoin/): why [AID_オルフェウス, 拠点,
  !デモ] never matched: the condition set for script-placed characters (0x114DAA0) adds デモ whenever the scene manager
  [0x2273900] exists and 拠点 when the scene type is the hub (0x11B68C0() == 1), so デモ is also set in Dagsion. Now
  6191 / 6192 (white colours): [AID_オルフェウス, 拠点, !加入_オルフェウス] (+ Spine); 6181 (Vision material / footsteps /
  keyword): [SID_電子兵, !AID_オルフェウス] (data soldiers as before) and the same Dagsion-before-joining group. Owner:
  data form in Dagsion, also in Dagsion scenes, back to normal once he joins and normal in battle. Not verified: that
  look conditions read the per-character variable 加入_オルフェウス (the game creates 加入_<name> at 0x6877xx; vanilla look
  rows use other variables, e.g. row 2835).

## Every copy gets its character's unique-class skills (owner 2026-12-01: "apply to all"; untested)
- p1rec/copy_ucls.py (backup p1rec/Person.before_copyucls.bin): 332 Person rows whose look chain ends at a roster
  character get that character's SID_FW_ucls_<name> (and SID_[e]FW_ucls_<name> where it has one) appended to 強制スキル;
  SID_[e]FW_zz_exclpad appended to 除外スキル where missing. They need the unique-class marker, so they only act when the
  copy is in that class (a rival copy can take it from the record). check_class_abilities.py: 841 rows, no problem.
  Nothing else changed (checked row by row).

## Long's copies get his mod skills (owner 2026-12-01; untested)
- The rival merge keeps the enemy's person and its forced skills, so the rival Long (PID_SC12_03_ロン) showed the base
  game's personal skill SID_気の熟知 (Qi Mastery: Avo +40 when attacked, trigger % = Dex) instead of the mod Long's SID_FW_気功.
  p1rec/long_copy_skills.py (backup p1rec/Person.before_longcopy.bin): 強制スキル of PID_SC12_03_ロン, PID_SC13_10_ロン and
  PID_DN_ロン: SID_気の熟知 -> SID_FW_気功, SID_[e]FW_気功[魔], SID_FW_ucls_ロン, SID_[e]FW_ucls_ロン (the unique-class pair only
  acts in ザ・ゴッドハンド); their empty 除外スキル gets SID_[e]FW_zz_exclpad like PID_ロン (the reclass code needs it to take the
  unique-class pair off; check_class_abilities.py). Other cells unchanged.
- Scan (copies whose look chain ends at a roster character): nearly all copies lack the mod's SID_FW_ucls_<name> (only acts
  in that character's unique class); other personal-skill differences: Castor, Churness / Chiara, one Shenlo copy (each
  only lacks the ucls skill or has an extra one); not changed.

## Rival / mirrored copies get the record's learned skills (owner 2026-12-01: rival Long in SC12_03 showed 3 of 5 abilities; untested)
- Owner's record of Long (slot 2): equipped abilities 格闘術の深奥, 白魔術の深奥, SID_FW_逆掌＋, 神命, SID_調魂＋; the rival copy
  (PID_SC12_03_ロン, 増援1) showed only the first, second and fourth. Unit::Merge copies only the record's skill lists +0x550 and
  +0x610; the learned pool (list object +0x430, vector +0x450) stays the copy's own, and the equipped-list refill
  (cd_equip_code.py, 0x8535A0) only takes skills in that pool. The game's full unit copy 0x6C5480 copies +0x430 too.
- p1rec/rival_code.py (previous rival_code.before_pool.py): Merge's +0x550 copy call 0x6E4B78 goes through a stub that, in
  clear-data mode (mode bit 0: rival copies, guest mirror, Carry-Over wrappers, the game's clear-data join / store),
  first copies the record's +0x430 pool into the unit with the game's 0x8538C0(dst, src, 1), then makes the original
  call; the equip refill runs after it. Static walk 277 words, clean.
- Carried-over units joined through the game's ClearData::Join already had the full pool (owner's Dietrich: 5 / 5).

## Fixes from the owner's first NG+ test (2026-12-01, Dietrich route, SC12_00; owner's save checked)
- Save: Elite / Carry-Over / No Level Cap boons level 1, state 0 (ON); clear data slot 2 = 86 records; Dietrich / Fabio
  Lv 50 with their records (Carry-Over worked); enemy fighters Lv 51 with 銀の斧＋１ from 木製の斧 (weapon ladder worked) and
  SID_力＋３ (level skills worked), but still 闘士 / ブリガンド; 成長制限_レベル (the early EXP lock) = 19.
- Class: the stub's choice was right (emulated with Unicorn: Lv 51 闘士 + 木製の斧 -> バトルマスター), but unit init ends with
  0x6D3620-0x6D366C: when the build mode (param +0x68) is 1 / 4 / 5 it sets the class back to the person's 兵種 and calls
  0x6CA110. p1rec/elite_code.py (previous elite_code.before_classfix.py): after 0x6D3200 the chosen class is stored again
  and 0x6CA110 called, as the game does, only when a promotion was chosen and it outranks the class after init (nothing is
  demoted). Emulated: Lv 51 -> バトルマスター after a reverting init; Lv 25 already rank 3 -> unchanged.
- EXP: the lock is read in three routines (every call of the variable reader followed by the EXP table 0x2219A18):
  0x8053B8 (patched before), 0x8CD4F8 and 0xED4A24 (new). p1rec/exp_cap_code.py (previous exp_cap_code.before_3sites.py):
  all three always skip the cap.
- Enemies in a save made after the map started keep the classes they were built with; the change shows on maps started
  after updating.

## Underworld rival copies keep their class; enemy Maria's underworld look restored (owner 2026-12-01; untested)
- p1rec/rival_code.py (previous rival_code.before_keepclass.py): in Part 3 the rival merge calls Unit::Merge with mode
  0x101; new hook at Merge's class step 0x6E47DC: bit 8 set -> skip to 0x6E4804 with the unit's own class (the game's
  'same class' path), so the copy keeps its class and takes level, stats, items and skills. Merge reads only bit 0 of
  the mode until it reuses the register at 0x6E4BFC (checked). Every Part 3 rival candidate (35 copies, SC00_07-15) carries
  SID_冥府の加護 and no copy outside Part 3 does, so the Part 3 test covers exactly the underworld versions. Static walk 261
  words, clean. Owner's clear data: each of the 35 keeps at least one weapon its own class can use (the others, mostly
  tomes, stay in the inventory unused).
- AssetTable row 2225 (Maria's underworld look 104, both copies; p1rec/maria_uw_look.py, backups bak_mariauw/): since
  2026-11-24 it only matched PID_冥将_マリア, which no map uses, so the Part 3 enemy copies (SC00_12, SC00_15) had lost it.
  Now the game's two groups again with the Shenlo / Baozi exclusions: [AID_マーナ, SID_冥界兵, !SID_[e]FW_mk_MariaLook,
  !PID_マーナ, !拠点], [AID_マーナ, AID_マリア冥将, (same)], [PID_冥将_マリア]. Your Maria (PID_マーナ, marker skill) is excluded;
  !拠点 also keeps it out of the hub. Not known: whether the People tab / bath / dining screens honour the PID tag (the
  Shenlo / Baozi fix relies on the same).

## Fortuna and Maria get roster numbers (owner 2026-12-01: "you can give them a number"; untested)
- Person.bin 通し番号: PID_フォトナ 0 -> 89, PID_マーナ 0 -> 76 (p1rec/fm_serial.py, backup p1rec/Person.before_fmserial.bin;
  only these two cells changed). They were the only added recruits with 0 (the game uses 0 for non-playable people).
- Effects (from earlier verified notes): the hub's random free-roam placement now also picks them, so on those days they
  stand somewhere in Dagsion and their own hub rows are skipped (as for the wandering gods); Situation.bin already
  lists both in 帝都ダグシオン from 1449/1/1. Mount bond is stored per roster number, so they get their own. Enemy copies
  of Maria (SC00_12, SC00_15, SC14_09, SC14_14, command battles BD12_06 / WD16_06) now count as rival copies with the NG+
  switch (their look chain ends at a roster character). Clear data storing, lookup and joining do not use the number.

## Clear Data Carry-Over is a boon (owner 2026-12-01; untested)
- p1rec/cleardata_carry.py (previous cleardata_carry.before_boon.py): no optional folder any more (the script deletes
  'Clear Data Carry-Over/'); its 273 words go into the base IPS in place (bak_carry/written.json; gaps 0x1400000-0x1580000,
  the old 0x800000-0xA00000 range is full). Every path (Join, recruit without slot, map spawn, the builder wrappers,
  command battles) asks 'cdata', which now returns no clear data unless 因果報酬_レベル_4章以降 >= 1 and 因果報酬_状態_4章以降
  != 1. The game's own clear-data recruit with a slot is unchanged; the equipped-skills keep (cd_equip_code.py) is
  separate and always on. Static walk 256 words, clean. Base IPS 5364 records.
- p1rec/carry_boon.py (from elite_boon.py): Reward.bin 因果報酬 row 83, kind 64, key 4章以降 (static name list index 32),
  cost 0, after Elite Enemies; Achievement.msbt MATID_Reward_FW_Carry "Clear Data Carry-Over" / 通关数据继承, help
  "In Parts 1-2, each new unit of a character takes its\nhighest-level record from your route clears (level,\nstats,
  class, skills, items), guest copies included." / 第一、二部中，角色的新单位会继承\n通关数据中等级最高的记录（等级、\n
  能力、职阶、技能、物品），含客串角色。 Build order: recruit_boons_data.py, nolvcap_boon.py, elite_boon.py, carry_boon.py.
- Note: cd_equip_code.py and other scripts that restart from an old base backup would drop these records; re-run
  cleardata_carry.py after any of them.

## NG+ paralogue karma, named HP-stock enemies, timeline commands traced (2026-12-01, untested)
- Paralogue karma (owner: "Paralogue karma"): paralogues have no timeline 因果 row, so the bounty gave them nothing.
  p1rec/bounty_code.py (previous bounty_code.before_paralogue.py): the script native SideStoryReward(ssid) (declaration
  string 0x1B37756, registered at 0x11B1370 -> function 0x11AF2F0; the paralogue map scripts call it on clear and the game
  pays SideStory.bin's 20000 gold / 150 renown / item) now starts with a branch to a stub: switch active -> karma shards
  +400 (cap 99999 like the game), then the moved pacibsp and back to 0x11AF2F4. Static walk 148 words, clean.
- Boss table (owner: "Paralogue bosses", "All stock enemies"): p1rec/boss_stock_build.py writes boss_stock.json = the 90
  SID_撃破対象 rows + 98 enemies (Dispos 軍 1) whose 強制スキル has an HP stock skill but no 撃破対象 (list:
  stock_enemies.json; incl. PID_SCXX_06_ヤシン, PID_SCXX_08_ウイニキウス, Part 3 lord copies, Part 2 Kirik / Nathan copies,
  SC30_08 強亡者). All 98 have stock 1 -> 2. They get HP stock +1 and boss spoils. 94 table entries, all 188 matching.
- Paralogue check: enemy growth, dynamic / power-scaled levels, elite classes / weapons / skills, rival copies (SCXX_00
  Centurio, SCXX_04 Pepe), guest mirror and Carry-Over have no map list and cover SCXX_00-08. Part 1 offsets (1.2) were
  Part 1 only by design. Before this change only 4 paralogue bosses (撃破対象) were in the boss table.
- Traced (exe): timeline command names table 0x1FE4070: 19 加入 (join), 21 離脱 (leave), 47 ロ死, 48 ロ生, 49 ロ復. 21 (0x89A440)
  moves the army unit (group 4) to group 6; 19 (0x89A240) moves a group-6 unit back to group 4 (same unit, level kept),
  else makes a new one. 48 / 49 call 0x719980(var, 1 / 2), which only sets a variable (no unit change); per-character
  variables made at 0x6877xx include 生存ロスト_<name>; which one 48 / 49 set is not traced.

## NG+ skills by level band and boss HP stock +1 (owner 2026-12-01: tiers Lv 50 / 75 / 99, all enemies incl. bosses; untested)
- HP stock is the skills SID_ストック１/２/３ (効果 11, 値 1/2/3; Skill rows 287-289); the game gives them through Person
  強制スキル (145 rows) and some 難易度差分 rows. p1rec/boss_stock.json: the 90 SID_撃破対象 rows, target = highest stock
  from forced skills and difficulty rows + 1, at most 3 (19 -> 1, 53 -> 2, 18 -> 3).
- p1rec/elite_code.py (previous elite_code.before_skills.py), base IPS 4702 records: the class stub now calls unit init
  0x6D3200 itself and then POST: enemy row, switch active: role (rank 0 monster; mounted move type; armour move 3; else
  the row's first weapon: bow / black magic / white magic or staff / melee) and tiers reached at Lv 50 / 75 / 99 -> one
  skill per tier (melee 力＋３ / 追撃防御 / 絶対追撃; armour 守備＋５ / 力の大防御 / 大盾; archer 命中＋２０ / 反撃射撃 / 狙撃大回避;
  mage 魔力＋２ / 魔防の大防御 / 多重反撃術; priest 魔防＋５ / 魔防の大防御 / 聖盾; mounted 速さ＋３ / 必殺守備[敵] / 直前防御;
  monster HP＋１０ / 守備の大防御), and a boss gets SID_ストック<target>. Skills are added with the game's 0x8535A0 to
  the unit's list +0x550 (the list Hard's boss skill uses) by index (Skill +0x10 = row, checked for all 3578 rows), the
  Skill found in [0x22099F0] by hash. Boss table: 2 per padding gap (hash + target), 45 entries, all 90 matching; boss
  spoils use the same table. Static walk: 968 words, no empty slot.
- Not verified: that a stock skill added there gives the extra HP bar; how two stock skills on one unit resolve
  (習得優先 1/2/3 suggests the higher wins).

## NG+ Karma Bounty and boss spoils (owner 2026-12-01: bounty part of the NG+ switch, x20; spoils approved; untested)
- Karma Bounty (p1rec/bounty_code.py, base IPS): the karma the game gives after each story chapter is timeline command
  種類 28 (60 rows in Timeline_Part*.bin; 引数 '20', two '30' and one '25' in Part 3), handled as case 28 of 0x894B20
  (jump table 0x1B85282): 0x895048 reads the amount, 0x89504C adds it to [[0x220AB10]+0x50] (cap 99999). The read goes
  through a stub: x20 when the Elite Enemies boon is ON and the clear data holds a route clear. Static walk: 103 words.
- Boss spoils (p1rec/elite_code.py weapon stub; previous elite_code.before_spoils.py): with the switch active, a unit whose
  character is one of the 90 Person rows with SID_撃破対象 (p1rec/boss_pids.json; PID hashes stored 3 per padding gap)
  adds the first weapon of its map row (after the ladder) with the drop flag, unless it is a unique (価値 5). Rivals
  take their record's items afterwards, so their spoils are replaced. Static walk: 551 words; boss table 30 entries,
  90 hashes, all matching.
- Elite Enemies help (3 lines): "With clear data: elite enemies, power-scaled levels,\nrival copies of your units, boss
  spoils, and x20\nkarma shards after each chapter." / 有通关数据时：精英敌人、按战力调整等级、\n我方角色的敌方复制体、首领掉落
  武器，\n每章结束获得的因果碎片×20。
- Not built (owner): Veteran Foes, Iron Rule, overflow EXP to karma.

## NG+ rival copies; Carry-Over picks each unit's best record (owner 2026-12-01: approved; untested)
- Owner: rivals take the clear-data build, extra levels added as stats, items OK, Part 3 included; "find the unit no
  matter which clear data first then apply the highest level", for Carry-Over too (Part 3 clear included).
- Clear Data Carry-Over (p1rec/cleardata_carry.py, previous cleardata_carry.before_best.py, folder IPS 238 records): the
  roster choice (highest average level, slots 1-8) is replaced by 'best': for the character, every slot 1-9 is looked up
  ('look': the game's 0x8FD4E0, then the アセット流用 chain) and the highest-level record wins. Join(pid) hands
  ClearData::Join that record's slot; the recruit routine with no slot gets it; the map spawn, the builder wrappers and
  the command-battle wrapper merge that record when it is higher. Still Parts 1 and 2 only. Static walk: 236 words, no
  empty slot.
- Rival copies (p1rec/rival_code.py, base IPS 3798 records): story maps 0x742068 (deploy loop, other forces;
  x26 = row, 軍 1) and command battles 0x1051998 (request type 1, unit x20). Gate: Elite Enemies ON + a route clear, Part
  != 0. Enemy unit whose character's アセット流用 chain ends at a roster character with a record (best over slots 1-9)
  -> Unit::Merge(unit, record, 1) (level / EXP: the higher; skills added at 0x6E4B78, so the defeat-target skill
  stays); if the map level was higher, 0x6D8F40(unit, difference) adds that many levels' stats (the routine Hard's
  bonus uses). Scan: 54 of your characters have enemy copies on 129 story-map entries (24 bosses), many in Part 3.
  Static walk: 247 words, no empty slot.
- Elite Enemies help: "With clear data: enemies promote and carry stronger\nweapons, enemy levels count your classes and
  gear,\nand enemy copies of your units use your builds." / 有通关数据时：敌人随等级转职并强化武器，\n敌方等级计入我方职阶与
  装备，\n敌方的我方角色将沿用通关数据。
- Not verified: anything in game; whether merged items on an enemy can drop; the Hard bonus-level stats an enemy got
  in the builder are replaced by the record's stats (the difference rule then adds back only map level - record level).

## NG+ power score in the enemy-level average (owner 2026-12-01: approved; gated with Elite Enemies; untested)
- 0x122F8E0 (enemy-level base: top-10 average of your units' levels, stored at game state +0x44) reads each level at
  0x122F9B0 'ldrb w23,[x20,#0x1F2]' -> stub (p1rec/power_code.py, base IPS 3548 records): when the Elite Enemies boon is
  bought and ON and the clear data holds a route clear, level + class bonus + gear bonus (capped at 255).
  Class: 5 x (Job rank +0x31 - expected tier) when positive; expected 1 / 2 / 3 / 4 below 20 / 20-34 / 35-44 / 45+
  (divine rank 5 is one above master). Gear: best weapon among the 10 inventory slots (unit +0x33C, stride 0x18, u16
  item index, present flag bit 0 at +3, as the game's loop 0x6D4900): forge level = digit after '+' in 引数 (+0x28,
  'MID_Arms+N'), capped 3; +3 when 価値 (+0x54) == 5; gear capped 5. Item list [[0x22099F8]+0x40]. The unit is not
  changed. Static check: 204 reachable words, no empty slot.
- The same stored base is read by: the map-row builder (story enemies and guest copies, 0x6D7B6C), command-battle units
  (0x1051900), random-encounter groups (0x1364B00) and two other readers (0x15C71F0, 0x1684278) not identified.
- Elite Enemies help text now: "With clear data, enemies promote and carry stronger\nweapons as they level, and enemy
  levels count your\nclasses and best weapons." / 有通关数据时，敌人会随等级\n转职并装备更强的武器，敌方等级\n也会计入我方职阶与武器。

## NG+ Elite Enemies boon (owner 2026-12-01: approved design; bosses included; tied to NG+; 1000 karma; untested)
- Data: Reward.bin row 82 (after No Level Cap, recruit rows follow at 83-111), kind 63, key 3章以降 (static name list
  index 31, checked), 因果値 1000, one level (copy of the Dungeon Evasion row); Achievement.msbt MATID_Reward_FW_Elite
  "Elite Enemies" / 精英敌人, help "With clear data, enemies promote and carry stronger\nweapons as their level rises." /
  有通关数据时，敌人会随等级\n转职并装备更强的武器。 (p1rec/elite_boon.py; run after recruit_boons_data.py and nolvcap_boon.py).
- Tables (p1rec/elite_tables.py, from the game's data): class paths from the generic level lists (Growth.bin 成長リスト,
  category 0 class order + category 4 weapon type), Job.bin 上級職 as fallback; every step must raise the rank (never to
  5), keep the mount type (foot / light / armour / mage may change among themselves), and the new class must be able to
  use the weapon (Job weapon field s8 >= 0). 77 (class, weapon) paths; 70 equal Job 上級職, so the code follows the
  runtime 上級職 link (Job +0x50) with the same checks plus 7 overrides (sword Warrior -> Swordfighter, sword Hunter ->
  Rogue, staff / mace Curse Mage -> Priest, sword Bardinger -> High Epitaph, lance Skywing -> Holy Skywing, gauntlet
  Warrior (adv.) -> Battle Monk). Weapon steps 116: the lists' category-4 ladders (bronze 5 / iron 15 / Da Mina 30 /
  silver 40, throwing and tome lines, monster attacks) + forged 錬成先 chains for the tops at Lv 50 / 55 / 60.
- Code (base IPS, p1rec/elite_code.py, 3343 records): in the unit-from-map-row builder 0x6D7A80, 0x6D7C68 (unit init) ->
  class stub and the five row-item adds (0x6D7CF4..0x6D7D64) -> weapon stub. Active only when the boon level variable
  >= 1, its state != 1 and a clear-data roster (slots 1-9) is non-empty; enemy rows only (軍 1). Class: persons without
  their own level list and roster number; rank target 2 / 3 / 4 from Lv 20 / 35 / 45, at most 5 steps. Weapons: all
  enemy rows, not drop items. Classes and items are found in the game's own tables (Job [0x2209A00], Item [0x22099F8],
  hash map +0x58 / +0x60, node key +0x10, value +0x18) by the FNV hash of their ID (0x7AC700). Weapon table stored as
  116 data entries chained through padding gaps. Static check: 487 reachable stub words, no empty slot, external calls
  only 0x65CD00 / 0x7AC700 / 0x6D3200 / 0x6D3F40.
- Boss preview (83 bosses): release15/NGplus_elite_bosses.md.
- Not verified: anything in game; that Job +0x50 and Item +0x128-style links read as found in the data layout (Job 上級職
  is an 8-byte ref at +0x50 in the file); scripted reinforcements that are not built from map rows.

## Scripted guests: copy mirrors your unit (owner 2026-12-01; untested)
- Owner: all routes, "If I don't have the unit in the army, use the guest copy"; chose "Copy mirrors your unit" over a
  real unit swap (map scripts in ~35 maps name the copies' own PIDs for talks, moves and defeat checks).
- Scan of every map file (mod 163 + base 171): player-side guest copies (no roster number, Person アセット流用 -> a
  roster character; all 85 such rows link through アセット流用) were left in Cai, Dietrich, Theodora SC13_10 and Ismael
  maps; the 177 entries of the earlier 'Scripted guests replaced by your own units' named the real character.
- Dispos (p1rec/guest_revert.py, backup p1rec/bak_guestrevert/): those 177 entries name the base game's guest copy again
  (same group / slot; only 個人 changed, checked field by field). SC30_03 Aswan / Tahonia stay on force 0.
- Code (base IPS, p1rec/guest_mirror_code.py, 1967 records): the deploy loop makes a player-side row's unit with 0x743040
  at 0x742358 when the character is not in the army (always the case for a copy). That call goes through a stub: Part != 0,
  the unit's character has 通し番号 0 and an アセット流用 chain (runtime +0x270) to another character, and that character
  has a unit in the army (0x6EC820, mask 0x50, the same lookup the loop uses) -> Unit::Merge 0x6E47A0(copy, your unit, 1).
  Merge does not write the character (+0x188), so the scripts still find the copy.
- Command battles (owner: "Yes mirror in command battle"): the queue consumer makes every command-battle unit at
  0x1051990 into x20 (that call is wrapped by Clear Data Carry-Over). 0x1051994 'ldr w8,[x23,#0x40]' -> stub: Part != 0,
  request type != 1 (enemy side), the unit's character followed through アセット流用 to its end (a real character is its
  own end, e.g. BD12_07's starting guest PID_ディートリヒ) has an army unit (0x6EC820, mask 0x50) other than x20 ->
  Unit::Merge(x20, your unit, 1). Runs after the clear-data merge, so your current unit wins. Base IPS 2037 records.
- Not verified: anything in game; what happens to the copy's items at the end of the map (if the game passed them to
  the convoy, merged items would be duplicated); whether Merge keeps the copy's scene-only skills (e.g. SID_敗北対象).

## Clear Data Carry-Over: command battle guests (owner 2026-12-01: Castor not joining as clear data in Cai's early command battle; untested)
- Command battles (Script/cmdbtl) add units with AddTemporaryGuest / AddTemporaryUnit (natives 0xED0000 / 0xECFE70,
  registered at 0xED1000-0xED10C4). They only queue a request; the consumer 0x1051820 makes the unit at 0x1051990 with
  0x6D8AD0(unit, person, level), a builder the patch did not wrap. Cai's BD11_02 adds PID_BD11_02_カストール (Person
  アセット流用 PID_カストール).
- p1rec/cleardata_carry.py (previous: cleardata_carry.before_cmdbtl.py): that call goes through the same wrapper as the
  other builders (record of the chosen roster, following アセット流用 for guests, merged with Unit::Merge 0x6E47A0 when it
  is higher level). Only this call site; 0x6D8AD0's other callers (0x9A39BC, 0x9A3AC0, 0x9A4738) are unidentified and
  left alone. Folder IPS 245 records.
- Follow-up (owner: "Did you fix all the guests in command battles"): CmdBtl.bin パーティ設定 also has starting guests
  (開始時ゲスト, e.g. Member_BD11_02_P = PID_BD11_02_カストール) and side lists A / B (パーティメンバー, 絶対LV). 0xED3160
  turns a member row into the same request (絶対LV -> +0x38 with flag +0x3C, 用途 bits -> type +0x40 / +0x4C), so they
  are made at 0x1051990 too. The consumer gives type 1 force 1 (enemy), type 0 force 0, type 2 force 3, others force 8
  (0x1051994-0x10519DC). The wrapper now skips type 1, so enemy copies of your characters (e.g. PID_SC13_12_カイ on the
  B side of WD13_12) keep their own data. Folder IPS 249 records. The other 0x6D8AD0 callers: 0x9A38E0 is called from
  0x1364AA0 (a group of units at the game-state level + 1, clamped by data at +0xA2/+0xA3 in Part 1) - not command
  battle members; 0x9A46F0 has no direct caller.
- Not verified: that the unit made at 0x1051990 is the one that fights (it is made in a scratch unit, [[0x220A350]+0x38]
  + 0x87CB8, and handled further by the consumer); which native the script helper AddPlayerMember
  (CmdBtlCommon) ends in. 36 of the 44 cmdbtl scripts name AddPlayerMember or AddTemporary*; BD14_17 and BD30_* do not.

## Orpheus: data form anywhere in Dagsion (owner 2026-12-01: "Data form only in Dagsion"; untested)
- Owner: Orpheus did not show in data form. Verified: the colour rows 6191 / 6192 were in both AssetTable files, but only
  his own hub row オルフェウス_FW (Fridays, from the Grand Festival) gives him SID_電子兵; he has a roster number, so the
  random free-roam placement can place him elsewhere and his row is then skipped (!キャラ配置済). Not verified: that a
  random placement carries no asset flag (no code found that adds one).
- AssetTable.bin (main and `Timeskip looks in Part 1`), p1rec/orpheus_dataform_hub.py, backup p1rec/bak_orpheushub/:
  rows 6191 / 6192 (white colours) and 6181 (Vision material / footsteps / keyword, generic [SID_電子兵]) get a second
  condition [AID_オルフェウス, 拠点, !デモ] (+ Spine for 6192). 拠点 = the game's hub condition (vanilla [AID_カイ, 拠点],
  169 rows); !デモ = not in a cutscene (vanilla rows 55-57, 111-114). Nothing else in either file changed (checked row by row).
- Unknown: whether 拠点 is also set in hub talk / facility scenes that are not cutscenes (he would be white there too).

## Enemy growth (owner approved 2026-12-01; p1rec/enemy_growth.py, log enemy_growth.json, backups bak_enemygrowth/)
- Verified: a stat's growth (0x6D77C0 / 0x6D6EB0) = Person growth (+0x21C) when non-zero, else the class's generic growth
  (Job +0x162, fields 56..), plus the class growth (Job +0x178). No playable unit has a zero personal growth, so the generic
  block only serves characters without growth (generic enemies, guests, story copies). Owner's example: Dietrich ch. 2
  (SC12_01) sea monsters, JID_海獣 generic 45/5/40/35/30/25/30/30 + class 10/0/5/0/0/0/0/5 -> weak at Lv 53.
- Job.bin: 120 classes' generic growth HP..Res scaled to total 430, own spread kept (e.g. 海獣 80/9/71/63/54/45/54/54,
  剣士 69/61/31/69/77/46/46/31); Cha / sight / move unchanged. JID_バロール竜 100/60/60/50/40/30/55/55 and JID_冥界の柱
  120/0/60/40/0/0/60/60 (had none). Person.bin SL_01 striped wolves (no class anywhere): 100/70/0/60/80/30/55/35.
  Encounter placeholders PID_EN_* get their class at run time and are covered by the class tables. 994 cells.
- No-difficulty packs: make_nodiff.py already restores Job fields 56-77 to the base game; the wolves now go back to 0 too.
- Owner 2026-12-01: total lowered 430 -> 350 (previous script enemy_growth.before350.py). Same spreads; the SL_01 wolves
  (was 430) scaled to 350 too (81/57/0/49/65/24/45/29); Balor's dragon kept at its designed 450 (owner) and the
  Underworld Pillar (340) unchanged. Examples: 海獣 66/7/58/51/44/36/44/44, 剣士 56/50/25/56/63/38/37/25.

## Monthly camp chats for every added unit, rewritten in character (owner 2026-12-01; untested)
- Owner: Mars and Klapka (and others) had no chapter lines in Dietrich chapter 4; the added units' lines were generic
  weather / season talk. Verified: 13 added units had no Part 1-2 monthly entry at all (Mars, Smyrnos, Credna, Jurah,
  Kalla, Aurora, Zhu Ming, Troia, Eshmel, Tahonia, Anna (except M09-M12), Klapka, Aswan); 15 others had mod-written ones.
- Msg USen/CNzh LG_1_M02-M12, LG_2_M01-M04, LG_3_M02-M06 (p1rec/hub29.py, data p1rec/hub29/d_01..d_09.py, backups
  p1rec/bak_hub29/): 485 chats (bubble + 2 lines, EN + CN), each unit's mod chat deleted and rebuilt from a vanilla chat
  of the same file: speaker, portrait (an expression the unit uses in the game's own text), a motion on the first line,
  and on every line a voice: the unit's reaction clip (PartVoice byte, picked by mood from clips the game's own lines use
  for that unit) or, for units without clips (Eishet, Yanjin, Baozi, Shenlo, Gilchris, Lechner, Dyan), a reference to one
  of their short voiced story lines ("Hm.", "Huh?", "Hmph!"...). Churness, Chiara and Orpheus have no usable voice: silent.
- Content: every backstory detail comes from the unit's own story / support / profile text (e.g. Mars: Breza, Gladius, the
  giant hunt, the Gate Credna broke; Klapka: Mosa cooking, King Oktar's boredom, his wife, eastern porcelain). Part 1 months
  are shared by the four routes, so no line names a route-only event. Chinese names checked against the game's own text.
- Kept as they were: the game's own chats (Fortuna, Centurio, Cleobulus / Myson M10-M11, the gods' Part 3, Anna M09-M11,
  Tahonia / Aswan M04-M06, Klapka M05-M06), Anna's M12 sale chat, and 8 chats that hold a voiced story line word for word
  (Eishet 1_03, 1_07, 1_08, 1_11, 2_01; Yanjin 1_07, 2_04, 3_02). Every other entry checked equal to before (15,536).

## Orpheus: data form fixed (owner 2026-12-01: still normal walking in Dagsion before joining; untested)
- Traced: his look turns to data form only through the asset flag SID_電子兵 of his own hub row (Hub_000 配置
  オルフェウス_FW, Fridays only, '!キャラ配置済'). On other days the random free-roam placement put him first, with no flag,
  and his row was skipped. The [AID_オルフェウス, 拠点, ...] rows did not take: placed NPCs get their tags from 0x114DAA0,
  which adds 拠点 only when 0x11B68C0() == 1 (it returns 0 while certain scene states are set; not shown to hold for
  placed NPCs). His join variable 加入_オルフェウス is 0 in the owner's save, so that part was not the cause.
- Code (p1rec/orpheus_roam_code.py, base IPS in place, bak_orproam/written.json; hook word saved in hook_orig.json):
  0xFB6950 (the random placement's per-character check, already redirected to the roam-gate stub 0xC01BE4) -> a pre-stub at
  0x1454A24: PID_オルフェウス (FNV-1 64) not on the player side (0x6EC820, mask 0xF1) -> not placed; anything else -> the
  roam-gate stub unchanged. Static walk 493 words, clean; no overlap with the optional code folders.
- HubDispos/Hub_000.bin (p1rec/orpheus_hubrow.py, backup bak_orpheushubrow/): his row's 曜日指定 金 -> !フラグチェック
  加入_オルフェウス, so the row places him every day before he joins and never after. 721 rows compared, only this one differs.
- AssetTable.bin, both files (p1rec/orpheus_dataform_flag.py, backups bak_orpheusflag/): 6191 / 6192 get back
  [AID_オルフェウス, SID_電子兵] (+ Spine) as first alternative, 6181 [SID_電子兵]; the hub alternatives are kept. Every other
  row unchanged. After joining, random placement takes him again and his row does not run: normal look.

## Rival copies: "always take the record's class" reverted (owner 2026-12-01; untested)
- Owner: replaying Dietrich chapter 3 (SC12_03) with Elite Enemies, Clear Data Carry-Over and No Level Cap ON, the map
  cleared the moment Anatolia's group arrived (before her arrival talk); owner: the change that gave rival copies the
  record's class broke the rival copies. Not found in code: how the forced class leads to the instant clear (checked: the
  boss rule is "Defeat the boss" = a unit with SID_撃破対象 in its skill set +0x6D0; Merge's skill copies add, they do not
  replace; Merge sets HP to full; 0x6E4C60 and Merge read only bit 0 of the mode).
- p1rec/rival_code.before_forceclass.py re-run (in place, bak_rival/written.json; IPS before the revert kept as
  bak_rival/before_revert_forceclass.ips): RIV calls Merge with mode 1 again (0x101 in Part 3 = keep own class), the
  0x6E47DC stub handles bit 8 only. Kept: the learned-skill pool copy (Long's abilities) and the copies' unique-class
  skills (Person data). 109 records changed, all owned by the rival patch; static walk 757 words, clean.
- Effect: a rival copy takes the record's class only when its tier is not lower than the copy's own (the game's rule),
  so a copy whose own class outranks the record (e.g. promoted by Elite Enemies) keeps it and its unique-class skill may
  not trigger.

## Person skill lists written in the wrong layout: fixed (owner 2026-12-01: Dietrich ch. 3 win rule "defeat all enemies" instead of "defeat Anatolia", broke after the Long fix; untested)
- Cause found in data: copy_ucls.py (332 rows) and long_copy_skills.py (3 rows), both from the Long work, wrote 強制スキル and
  除外スキル with 8-byte entries ('<HH' count, 8). The schema type is data[] with 16-byte entries (name + 8-byte slot);
  vanilla uses 16 in all its rows, as does the proven writer work72/sk.py strs(). PID_SC12_03_アナトリア (her boss marker
  SID_撃破対象 is the first entry) was one of the 335. How the game reads the 8-byte layout was not traced.
- p1rec/fix_list_stride.py (backup p1rec/Person.before_stridefix.bin): rewrites every Person data[] list whose entry size
  is not the schema's, same names in the same order: 670 lists (335 rows x 強制スキル / 除外スキル); and in sheet 難易度差分
  46 初期スキル lists with 8-byte entries (Hard boss skills: DID_SC1x_* rows and DID_FW_Hard_弓/神/近接/重装/騎馬/魔法,
  older than the Long work). Every cell value checked unchanged; rerun changes nothing. Scan of every mod data file whose
  field layout matches (count, size, pointer at +8) against vanilla: no other data[] list with a wrong entry size.

## Orpheus moved to a free spot (owner 2026-12-01; untested)
- p1rec/orpheus_spot.py (backup p1rec/bak_orpheusspot/Hub_000.bin): his row オルフェウス_FW used Dietrich's Tuesday spot,
  shared with Tialla (Wed) and Anatolia (Sun); since his row runs every day they could stand on the same point. Now
  Fortuna's Part 3 spot (キャラISM_A1_3部, -106.7, 61, -148.7, facing copied); nearest Part 1 point (character rows of every
  Part 1 / part-less A1 group, A1 Part 1 locators incl. the 98 free-roam spots) 2.7 away. 13 bytes changed, nothing else.
- Data form: owner reports he still shows normal. Checked: his row passes SID_電子兵; AssetTable rows 6181 / 6191 / 6192
  present in all 4 packs and both tables; no later row matches him; his row is the only hub row placing him. Cause not found.

## Copies get their character's learn sets (owner 2026-12-01: "All 69 copies"; untested)
- Owner: rival Long (SC12_03) still lacked his record's SID_FW_逆掌＋ / SID_調魂＋ (they are in his learn set). Both exist only
  in LID_ロン (Lv 35 / white magic rank 9); PID_SC12_03_ロン, PID_SC13_10_ロン and PID_DN_ロン had only LID_汎用, and
  cd_equip_code.py re-equips only abilities the unit has. Not traced: that the learn set is what the game checks (the
  record abilities that did load all come from LID_汎用).
- p1rec/copy_learnsets.py (backup p1rec/Person.before_copylearn.bin): 69 Person rows whose look chain ends at a roster
  character (20 characters) get that character's 技能習得 entries they lack, appended after their own (their own sets,
  incl. the game's enemy sets such as LID_カイ_敵, stay first). PID_SC00_13_サラン and PID_SC30_03_ギルキルス also get
  LID_汎用 (their characters have it). Side effect (owner told): copies learn those personal abilities by level without
  clear data too. Every other cell unchanged; rerun changes nothing.
- Owner also saw a rival's (Halwen) equipped abilities appear only after some rounds of combat: not traced.

## Solel and Lyrah: NG+ recruits (owner 2026-12-02, approved plan; untested)
- Owner: add Solel (The Trident) and Lyrah (The Avatar), recruitable only in NG+, following the recruit checklist, refined
  dialogue, proper class / learned / hidden abilities (hidden ones named), Solel strong supporting + hitting white magic,
  Lyrah all the strongest black magic but no Kunlun magic, full learn sets like the other units, Lyrah in her own look,
  supports as listed. Beckoning (Lyrah's unique spell: a foe becomes an AI ally for 3 turns, then dies; bosses blocked;
  once per map) is NOT built yet: the side switch is the script native Transfer(int unitIndex, int force) = 0x119E1B0;
  the kill (script Die -> 0x11A46F0, a scene-driven death sequence) has no safe call point found yet.
- Skill.bin (p1rec/build_sl_skills.py; backup p1rec/Skill.before_sl.bin): 13 rows, each a clone of the game skill named:
  SID_FW_預兆 / ＋ (Augury, from SID_[e]FW_ucls_アンナ's Hit x0.5; Lck/2 / Lck), SID_FW_ucls_ソレル + SID_[e]FW_ucls_ソレル
  (+ [h]) (Imperial Decree, from Radiance: vantage at Lck/2, Res+3 aura; Trident marker), SID_[e]FW_Solel_herald (+ [効果])
  (Herald of the Games, from Additional Intel without its trigger: Hit+10 / Avo+10), SID_FW_傀儡糸 / ＋ (Puppet Strings,
  from Ember Mark: Confusion on a magical hit, Mag/2 / Mag), SID_FW_ucls_ライラー (from Monkly Havoc, Mag/2, Avatar marker +
  defeated) + SID_[e]FW_ucls_ライラー (from Ember Mark: Def/Res Shift, Mag/2), SID_[e]FW_Lyrah_veil (+ [s]) (Raksha's Veil,
  from Luck Fend at Lck, co-learns Mag+4 / Res+4).
- p1rec/build_sl_data.py (backups p1rec/bak_sl/): Growth.bin LID_ソレル (55 rows, from LID_アウロラ; white rows replaced:
  Heal known, Physic, Seraphim, Restore, Ward, Starlight, Recover, Barrier, Regenera, Freeze, Fortify, Rescue, Emergis,
  Aura, Warp, Thanatos) and LID_ライラー (51 rows, from LID_スミルノス; Smyrnos's known spells and black rows replaced:
  Bolganone, Banshee Θ, Luna Λ, Ice Blade, Death Γ, Excalibur, Sagittae, Thoron, Bolting, Agnea's Arrow, Fimbulvetr
  Night, Drowned Legion; Kunlun spells left out); Augury / Puppet Strings at Lv 20 / 35. Reliance.bin bond table 87 -> 89
  (partners 3, others 1), 9 scout rows each (Anna's). Person.bin: roster 90 / 91, flags 39, 身分 1, 3部前 2, 固定成長 1,
  classes The Trident / The Avatar, Solel IID_ソレルの輝槍_SCXX_08, Lyrah a vulnerary, LID_汎用 + own, own RID, forced
  skills as above (Lyrah also SID_冥府値), growths Solel 50/40/55/50/45/60/35/55/60 (no game growths), Lyrah game +10
  (76/64/64/76/64/40/64/52/40), bases Solel 25/9/9/8/8/10/7/9/10 (game row all 0), Lyrah her Part 3 human boss row's,
  caps 255, ranks Solel lance / white 11, black 5; Lyrah black 11, sword 7, white 5. Profile tastes, likes, gifts.
  Variable.bin FW_周回 (new, end section, not saved) and Lyrah's fast-travel condition 面識_ライラー. Timeline_Com recruit-
  allow rows (72). Hub_000 キャラ_A1_1部 rows ソレル_FW (Part 3 priest spot 23.8, 73, -185.8 near his closed temple gate;
  nearest Part 1 point 3.6) and ライラー_FW (Part 3 spot 126.5, 44, 6.3; 2.8), daily, フラグチェック FW_周回.
- NG+ flag (p1rec/orpheus_roam_code.py, previous orpheus_roam_code.before_ngflag.py): the free-roam pre-stub now first sets
  FW_周回 = the rival code's NG+ test (Elite boon level >= 1, state != 1, a route clear). Random placement runs before the
  fixed rows, so their check sees this hub load's value. Static walk 578 words, clean.
- Text (p1rec/sl_text.py, build_sl_msgs.py; 448 entries USen + CNzh): skills, scout, scout info, gifts, meals, likes,
  strengths, level-up, class change, roster (Solel keeps the game's own career 1 / hobby / likes / title "Sunbearer"),
  arena, temple service, exploring, camp, capture, fast-travel help, bath, theatre act / watch, perch; each cloned from
  Eishet's entry, speaker swapped, expression mapped to one the unit uses in the story, voice = own short story lines by
  mood. Monthly chats (hub29/d_10.py, hub29.py Sol,Lyr): 20 months each; Solel uses his reaction clips, Lyrah her lines.
  hub29_verify: 15536 unchanged, 0 problems. CN names follow the game (索雷尔, 莱菈, 迪托利希, 大剑斗祭, 米特拉斯修道会).
- Supports (p1rec/sl_supports.py): 15 bonus rows; Anna-Solel already had the game's own row (Avo+5), kept.
- Perch: Facility.bin 止まり木質問 +2 (p1rec/sl_perch.py), FacilityScene 施設_キャラ反応 +2 (perch_react.py).
- Situation.bin (situation_dagsion.py + cm_situation.py): Lyrah new group (Dagsion from 1449/1/1); Solel's three
  'missing' rows (from 1449/12/14, Parts 2 and 3) point at Dagsion, as Gilchris's.
- Copies (p1rec/sl_copies.py): PID_SCXX_08_ソレル and PID_SC00_14_ライラー人 get the unique-class pair and the learn set.
- Saves (p1rec/sl_save.py): support tables 87 -> 89 in every save (new pairs max); the two are not added to any army.

## Lyrah's Beckoning (owner 2026-12-02 "Build beckoning"; untested)
- Data (p1rec/build_beckon.py, backups p1rec/bak_beckon/): Item.bin IID_FW_誘引 'Beckoning' (clone of IID_バサーク: Hit 60,
  range 1-10, 1 use; 種類 5 black, 黒魔 1, 白魔 0 - no game item is black type with 用途 7, so this mix is untested; inflicts
  SID_[e]FW_誘引). Skill.bin: SID_FW_誘引 (spell skill, clone of SID_バサーク), SID_[e]FW_誘引 'Beckoned' (clone of Confusion
  without the attack ban, dying flag and resistance; 寿命 3; only a mark), markers SID_[e]FW_誘引1/2/3 (clones of the inert
  SID_エフェクト_操り, help shows the turns left). Growth.bin LID_ライラー 51 -> 52 rows (Lv 0, black rank 9, SID_FW_誘引); the
  other 111 learn sets compared unchanged. skill_tiers_fix.py: 759 mod rows 3006..3764, pad last; check_class_abilities 0.
  Text USen + CNzh (Skill / Item msbt).
- Code (p1rec/beckon_code.py, records in bak_beckon/written.json): hooks 0x729240 / 0x7296DC (map phase start / end, the
  'bl 0x84CF60' ProcMapSeqPhase jumps, labels 0 / 1). At Player Phase start: ally-army units with marker 3 are removed
  (script native Delete(int) 0x11A4B90: force 9, no death scene, no EXP); marker 2 -> 3, marker 1 -> 2 (equipped list
  +0x550, add 0x8535A0). At every phase start / end, if no ally-army unit has a marker: the first force 1 / 3 unit whose
  skill set +0x6D0 has SID_[e]FW_誘引 and not SID_撃破対象 gets marker 1 and Transfer(int, 2) 0x119E1B0. Static walk 242
  words, clean. Not verified in game: that the status shows in +0x6D0 at those points, how the moved unit's own AI
  behaves on the ally side, and the black-type status item.

## Lyrah: growths 500, triggers on Cha (owner 2026-12-02 "Rebalance to give her 500 total growth / High mag high cha high res / Her abilities should trigger based on cha")
- Growths were her game row +10 (540, highest of 83). Now HP 60, Str 20, Mag 80, Dex 55, Spd 55, Lck 40, Def 35, Res 75,
  Cha 80 = 500 (p1rec/build_sl_data.py CFG; set in Person.bin).
- Trigger stat 1008 (Cha, as the game's Cha-trigger skills) for Puppet Strings / + (Cha ÷ 2 / Cha), Beckoner's Embrace
  (both parts, Cha ÷ 2) and Raksha's Veil (Cha; was Lck) (p1rec/build_sl_skills.py, previous build_sl_skills.before_cha.py);
  help text EN / CN (sl_text.py, previous sl_text.before_cha.py; build_sl_msgs.py rerun). skill_tiers_fix +
  check_class_abilities: 0 problems.

## Beckoning: removal animation (owner 2026-12-02 "make sure beckoning has proper firing animation and removal animation")
- Firing: IID_FW_誘引 keeps Berserk's asset flag AID_バサーク (Berserk's cast effect).
- Removal: the game's script Die(int) (0x11A4A10 -> 0x11A46F0) reads the running script thread's context (+0x1120) with
  no null check, so it can't be called from the phase hook. Instead: new marker SID_[e]FW_誘引4 = Poison (SID_毒, timing
  15, effect 10) with -999 HP, no resistance / immunity / status visuals. Given at the 3rd Player Phase start after the
  switch (added to both +0x550 and the active set +0x6D0), it fires at the start of the ally phase, after 3 ally phases
  of action. Fallback: a unit still carrying marker 4 at the next Player Phase start is removed (Delete, no animation).
  Not verified: whether this phase-start damage can defeat a unit (FE-style poison often stops at 1 HP).
  beckon_code.py (previous beckon_code.before_m4.py) static walk 281 words, clean; marker help texts updated EN / CN.

## Dagsion shops: chapter conditions back on the replaced rows (owner 2026-12-02 test)
- Report: Cai route ch 10, the Da Mina weapons / staves / Da Mina shield never show and the armory and tool shop keep the
  "new items" notice. Their row data equals the game's own working rows elsewhere (Megaira / Grand Aragon Da Mina rows);
  the one Dagsion-only difference found is that the game's Dagsion rows carry chapter conditions.
- p1rec/shop_gate_test.py (backup p1rec/Item.before_shopgate.bin): the game's own conditions of those rows restored, items
  kept: armory rows 36-40 Da Mina weapons ['1部','9章以降'], 47-48 Magic / Healing Staff ['1部','11章以降']; tool shop row 14
  Da Mina Shield ['1部','10章以降']. All other shop rows compared unchanged. Not verified in game.

## 1.6 release (owner 2026-12-02)
- README version 1.5 wip -> 1.6, previous release 1.5 (owner: 1.5 was released). Packs built with package.sh release.
- 1.5 = released by the owner 2026-12-01 ~01:00 (MST): everything up to "Saves: clear data all Lv 50" (00:31). Boundary item: "No EXP lock" (backup 00:56) put in 1.6.

## Solel / Lyrah need both NG+ boons (owner 2026-12-02 "both should be on")
- p1rec/orpheus_roam_code.py (previous orpheus_roam_code.before_carryflag.py): FW_周回 = test E (Elite Enemies boon owned and
  ON + a route clear) AND the Clear Data Carry-Over boon owned and ON (因果報酬_レベル_4章以降 >= 1, 因果報酬_状態_4章以降 != 1,
  same test as cleardata_carry.py 'cdata'). Elite features (test E) unchanged. Static walk 621 words, clean.

## Solel gets Dagda's other two crowns (owner 2026-12-02)
- p1rec/solel_diadems.py (backup p1rec/Person.before_soleldiadem.bin): PID_ソレル forced skills + SID_再生の天冠 (Diadem of
  Revival: a little HP when attacking, Lck ÷ 2) and SID_大地の天冠 (Diadem of the Earth: Atk+7 when attacking, Lck ÷ 2), the
  two crowns Dagda carries besides the Augur's. Playable record only. check_class_abilities 0 problems.
- Reverted the same day (owner: "i meant PERSONAL, NOT DIADEM"): the two crowns removed again (script renamed solel_diadems.reverted.py).

## Solel: personal Divine Protection + Dagda's two dragon abilities (owner 2026-12-02)
- p1rec/solel_dagda.py (backup p1rec/Person.before_soleldagda.bin): PID_ソレル forced skills + SID_神威の肉体 (Divine
  Protection, unused personal in the game: HP >= 2 and lethal damage -> 1 HP), SID_魂の漲り (Overflowing Soul) and
  SID_神力の覚醒 (Divine Awakening, +5 to every stat but HP / Cha) = the latent skills of Dagda's dragon (DID_SC30_06_ダグザ竜).
  Playable record only; the paralogue copy is unchanged. check_class_abilities 0 problems.

## Orpheus: data form through the AssetTable keyword until recruited (owner 2026-12-02 suggestion; untested)
- Found: the alternative [AID_オルフェウス, 拠点, !加入_オルフェウス] used since 2026-12-01 names 加入_オルフェウス, which is no
  Variable.bin variable (vanilla look conditions that read variables use Variable.bin names, e.g. 進行_特殊_ソレルの輝槍がよみが
  えった in row 1639), so it may never have matched. The game's data soldiers and Katarina / Hannibal get the data look from
  the キーワード column SID_電子兵.
- p1rec/orpheus_keyword.py (backups p1rec/bak_orpheuskw/): Variable.bin FW_オルフェウス電子 (copy of FW_周回: max 1, not saved);
  AssetTable rows 6181 (keyword SID_電子兵, material, footsteps), 6191 / 6192 (white colours), both files: that alternative ->
  [AID_オルフェウス, FW_オルフェウス電子] (+ Spine). Every other row compared unchanged.
- p1rec/orpheus_roam_code.py (previous orpheus_roam_code.before_kwvar.py): the stub's Orpheus branch (random placement's
  per-character check, every hub load) writes FW_オルフェウス電子 = 1 when he is not on the player side, 0 when he is.
  Static walk 647 words, clean. Without 拠点: until recruited he is in data form wherever he appears after a hub visit.
- Not verified: that the asset conditions read MS限定 variables like the 進行 ones; that the per-character check runs for him
  before his model is built.

## Three personal-ability rows: Stats page + Abilities menu (owner 2026-12-02; layout + code; untested)
- Same method as the 1.2 fourth class row (slot4.py / mklayout.py), which I should have looked up first.
- Layout (p1rec/mkplayout.py, backup p1rec/bak_pslots/Common.arc.zst): Common_UnitInfoFull_Page00.bflyt gets L_Person01 /
  L_Person02 (copies of L_Person00 + usd1) at y -97 / -145; L_Info_JobSkill .. L_Ride00 move down 96 (L_Ride00 now -769).
  Changed file appended to Common.arc, SFAT entry repointed, every other file byte-identical.
- Code (p1rec/pslots.py, base IPS; 255 new words in 38 gaps 0x1500000-0x1600000, 3 words changed inside slot4 records,
  originals in bak_pslots/orig.json): personal row alloc 0x48 -> 0x58 (0x163C7E8); init stub at 0x163C85C builds the two
  row objects (pane names "L_Person01/02") and keeps them at row+0x48 / +0x50; page-update stub at 0x163FF2C draws them
  with the unit's 2nd / 3rd personal-type skill (Skill +0x68 == 10, list unit+0x6F0, same flag unit+0x720 bit 10 as the
  game's scan for the 1st) or blank; destructor stub 0x163BD74 deletes them; help cursor list 0x420 -> 0x4E0 with the two
  pane paths after L_Person00 (0x1647E8C); Abilities menu personal cap 1 -> 3 (0x15EFDB4) and the padding stub at
  0x15ECBF0 rewritten (personal pads to 1, class to 3). Static walk 240 words, clean.
- Not done: the battle unit window and class-change panel (they cap on their own, as with the 4th class row).
- Risk: the right column now ends 96 lower (L_Ride00 at -769); not checked on screen.

## Lyrah separated from the story Raksha; NG+ recruit gate (owner 2026-12-02 user report)
- Causes found: Solel's and Lyrah's scout rows were copies of Anna's, gated only by Anna's switch
  (因果報酬_状態_13章以前), so no NG+ check; PID_ライラー is the game's Raksha, placed by the story in Dagsion
  (Hub_000 キャラDIT_A1_1部8章 row 8) and open to random free-roam placement (roster number 91); AssetTable rows 2214-2217
  give AID_ライラー Raksha's mask / bare face while the story variables AID_ラクシャ / AID_ラクシャ仮面無し are set.
- p1rec/sl_separate.py (backups p1rec/bak_slsep/): Variable.bin FW_非周回 (初期値 1); Reliance.bin 18 scout rows of
  Solel / Lyrah: スカウト終了フラグ -> [FW_非周回]; AssetTable.bin (both files) rows 2214-2217: + !SID_[e]FW_Lyrah_veil.
- p1rec/orpheus_roam_code.py: the hub stub writes FW_非周回 = 1 - FW_周回 (FW_周回 = Elite Enemies boon, Carry-Over boon,
  a route-clear roster); random placement of PID_ソレル / PID_ライラー only when on the player side or FW_周回 != 0.
  Gaps Gaps(0x1700000, 0x1800000). Static walk clean.
- Not done: a separate character record for Lyrah (a new PID would need its own copies of every per-name variable:
  面識_, 加入_, MS限定_健在_ and the rest). Not verified: that the AssetTable condition sees a unit's hidden skill.

## Hidden abilities shown on the Stats page (owner 2026-12-02; overflow: Overblaze boosts not listed)
- p1rec/hidden_display_data.py + hidden_display.py (backups p1rec/bak_hdisp/): Skill.bin 97 display rows
  SID_[e]FW_disp_<unit> (clones of the inert SID_エフェクト_操り: 種類 0, no timing, no effect) with name, help (EN <= 55,
  CN <= 24 per line, 3 lines) and icon (all from the 193 icon names in Skill.bin; bonds IconSkill_SID_白銀の乙女);
  配置確率 (+0x27A, 0 on every other row) = 0xED as marker. Texts from the review workbook "Skill ideas" tab and this log;
  CN unit names from Person.msbt. Bonds merged per unit (Cai: Peter + Castor; Leda: Olympia + Buccar; Anatolia: Dadao +
  Orpheus). Person.bin: display rows appended to 84 units' 強制スキル. Hidden rows that carried King's Majesty / Flawless
  Plan labels (Churness cull, Chiara first blood, Baozi slippery + bond, Lechner bond + blood scent, Dyan turncoat) now
  use their display labels. skill_tiers_fix.py rerun (pad row last, 3862); check_class_abilities 0 problems.
- p1rec/pslots.py FILL rewritten (previous pslots.before_hdisp.py): rows 0-2 take, from unit+0x6F0, the personal-type
  skills (種類 10, flag bit 10 as before) and then the display rows (+0x27A == 0xED); row 0 is redrawn only for a unit
  with no personal. Static walk 267 words, clean.
- Known overflow: Lechner has two personal-type skills (Off the Leash, Blink of an Eye at Lv 15), so only his bond row
  fits; Blood Scent is not shown. Units whose personal tiers stay separate on the unit would also push rows out.
- Not changed: the Abilities menu (lists only personal-type skills).

## Solel's Part 1 spot moved to the Summit (owner 2026-12-02)
- His row (Hub_000 キャラ_A1_1部 ソレル_FW at 23.8 / 73 / -185.8, by the temple street) could not be reached to talk.
- p1rec/solel_summit.py (backup p1rec/Hub_000.before_solelsummit.bin): the row moves to キャラ_A30_1部 (the Summit) at
  80.0 / 4.5 / 184.5, facing 2.1, in front of the Part 1 gate guards 富裕区警備員4 / 5 (77.0 / 83.0, 4.5, 180), same
  facing as they have. Scripts unchanged (フラグチェック FW_周回, !キャラ配置済 ソレル, 自由行動, 月会話). Every other row compared
  unchanged.
- Not verified: the spot on screen; that FW_周回 is already set when the first area loaded after loading a save is the
  Summit (it is written by the free-roam placement stub at hub load and not saved).

## Lechner's Blink of an Eye: learned ability instead of a second personal (owner 2026-12-02)
- p1rec/lechner_blink.py (backups p1rec/bak_lechblink/): Skill.bin SID_FW_瞬転_習得 = clone of SID_瞬転 with 種類 1, no
  無効スキル (SID_個人スキル無効), 習得優先 0; same name / help (MSID_Flickering) and co-learned helper SID_[e]瞬転[付与].
  Maxim's SID_瞬転 unchanged. Growth.bin LID_レヒネル Lv 15 row -> SID_FW_瞬転_習得. skill_tiers_fix rerun;
  check_class_abilities 0 problems. His Stats-page rows: Off the Leash, King and Hound, Blood Scent.
- Saves (p1rec/lechner_blink_save.py, backup p1rec/savebak_lechblink/before.tgz): learned pool SID_瞬転 -> new skill in
  every Lechner record (none had it equipped): /tmp/b3z (a71, my, saves), /tmp/u000/000, p1rec/b3_saves; 91 files.

## Dagsion shops: base rows restored, new items as added rows (owner 2026-12-02 "RESTORE original shop and ADD ROWS DO NOT REPLACE")
- Owner's test (fresh chapter 12 save): the 1.6 condition fix did not bring the items in. Cause still not known.
- p1rec/shop_add_rows.py (backup p1rec/Item.before_shopadd.bin): 帝都ダグシオン_武器屋 and _道具屋 rows = the base game's
  (Item.before_shops.bin), every field identical, so the early bronze / iron / short axe and spear unlocks of 1.5 and
  the hidden duplicate rows are gone. Added at the end (copies of base row 17 Iron Sword / tool row 13 Iron Shield:
  stock 1, chapter restock 0, new row ids): weapon shop 73 -> 80 rows, Da Mina sword / lance / axe / bow / gauntlets
  ['1部','9章以降'], Magic Staff / Healing Staff ['1部','11章以降']; tool shop 22 -> 23 rows, Da Mina Shield
  ['1部','10章以降']. Every other shop and every item row compared unchanged.

## NG+: master / divine classes in Part 1; Master Licenses 5 per chapter (owner 2026-12-02)
- Found: Variable.bin has the game's class permission switches 兵種_許可_最上 (master) and 兵種_許可_神将 (divine), saved,
  初期値 0; 兵種_表示_最上 / 神将 follow them through their 条件. The game hashes these names at 0x9B0C34 / 0x9B0C50 into the
  table at 0x2234ED0 (+0x210 / +0x220); the reader of those entries was not found.
- p1rec/orpheus_roam_code.py (previous orpheus_roam_code.before_classperm.py): when the hub stub's NG+ test holds it also
  writes 兵種_許可_最上 = 1 and 兵種_許可_神将 = 1 (never cleared, so a save stays open after NG+ is switched off). Static
  walk 731 words, clean. The class-change screen's own Part 3 checks were already removed by classchange_preview_code.py
  (0x16E99F8, 0x16E9E64, 0x16EA024, 0x16EAE18 still nop). Level requirement 兵種_レベル_最上 = 45 unchanged.
- Not verified: that these switches alone let a unit change to master / divine classes in Part 1; that writing a saved
  variable at hub load keeps (it is saved with the next save).
- p1rec/master_cert_stock.py (backup p1rec/Item.before_mastercert.bin): 帝都ダグシオン_手形屋 row 3 (Master License,
  ['1部','10章以降'], the row from the owner's base mod) 在庫数 2 -> 5, 章補給 1 -> 5. Part 3 rows unchanged. Not verified:
  whether 章補給 refills up to 在庫数 or adds on top of unsold stock.

## Solel / Lyrah shown but not recruitable (user report 2026-12-02, current build)
- Report: both boons on, clear data in the master save; Lyrah and Solel stand in Dagsion but are Not Recruitable.
  They are placed only when FW_周回 = 1 (Elite boon, Carry-Over boon, a route-clear roster), so that test held.
- Found: their recruit gate FW_非周回 (and FW_周回, FW_オルフェウス電子) were added rows at the end of section MS限定 with
  numbers 2754-2756, above every game row (2753). The added fast-travel rows had this same state and failed at a talk
  (1.4 People tab), fixed only by giving them free game numbers (var_id_fix.py). The Reliance flag check treats a
  variable it can't find as set (= Not Recruitable). Cause not proven in code.
- p1rec/var_ms_fix.py (backup p1rec/Variable.before_msfix.bin): the three rows moved behind MS限定_第一部_初期クラン_ハルヴィン,
  numbers 2745-2747 (unused; next game row 2751), still section MS限定. Every game row same order, number and section;
  highest number 2753 again. Code looks them up by name hash, unchanged.

## Recruit Without Story Switch: a missing switch counts as on (user's save, owner 2026-12-02)
- User's save (Dietrich ch12 start, every folder on): Solel / Lyrah shown, Not Recruitable. The save has no 勧誘_ソレル /
  勧誘_ライラー at all (also none for Gilchris, Lechner, Eishet, Fortuna, Anna, Orpheus); his route passed the timeline step
  メインスカウト許可 (Dietrich 3/27) in a save made before those rows existed (support table 73 units). Renown-level reward
  flags up to level 10 present; date flag on.
- Code (main 0x911A00): the 勧誘 variable is looked up first (0x911EE8); not found -> 0x911FA8 -> result 0x10 (Not
  Recruitable). The folder only removed the 'value 0' test (0x911EF4), so a missing variable still refused.
- /home/claude/exefs/recruit_switch.py (previous recruit_switch.before_missing.py): folder now 4 records: 0x911EEC
  cbz x0 -> 0x911EF8 (go on with the scout rows), 0xEB0350 cbz x0 -> 0xEB035C (hub test returns 1). No other folder or
  the base IPS touches these addresses. The var_ms_fix change from earlier today was not the cause; kept.
- Not verified in game: whether the hub-side test (0xEB0350) now offers the recruit prompt to characters it did not before.

## Forced art-upgrade tutorial can be left (owner 2026-12-02, NG+ Dietrich ch4 soft-lock)
- Hub_000 キャラDIT_A130_1部4章 'スミルノス 戦技強化チュートリアル目的地' (restriction 6) runs hub facility DitSkillReinforce with
  the variable 拠点_施設_機能強制 set. In that state ProcReinforceSkillMenu (vtable 0x20D7D48) blocks B (+0x328 0x170B370)
  and L / R (+0x330 0x170B3F0, +0x338 0x170B620) unless +0x468 returns true; for this menu +0x468 (0x170BE40) always
  returns 0, so only an upgrade leads out. With every art already upgraded (NG+), nothing can be upgraded.
- p1rec/tutorial_cancel_code.py (base IPS, records in p1rec/bak_tutocancel/written.json): 0x170B3BC, 0x170B43C,
  0x170B66C 'tbz w0, #0' -> nop: B and L / R work in the forced tutorial too. No other folder touches these words.
  Re-run after any script that rebuilds the base IPS from an older backup.
- Not verified in game: what the hub script does when the facility closes without an upgrade (the chapter-4 step may
  continue or the tutorial may be offered again).

## Clear data check for the NG+ Dietrich report (no change)
- The user's saves uploaded today hold 4 clear-data rosters in GameUserData (Cai 17 units, Dietrich 46, Theodora 10,
  Leda 13); no Part 3 / Eshmel roster. Dietrich's only clear-data record: Lv 55, one item (Da Mina Sword +1). His Part 3
  Lv 69 Dietrich (Answerer, Thunder Sword +3, ...) exists only in the Part 3 save's army (Part_Ism_3, last chapter save
  Chapter_Ism_3_6). Carry-Over already takes the highest-level record over slots 1-9 (the Part 3 route included).

## NG+: flame lords have their Blaze relic from the start (owner 2026-12-02, "Drake's treasures")
- Owner: the Lv 55 clear-data Dietrich (Da Mina Sword +1 only) was carried correctly; Part 3 likely makes no clear data
  (beating the game returns to before the final battle). The lords' relics ("Drake's treasures") are not inventory
  items: Person 固有アイテム (e.g. PID_ディートリヒ IID_漆黒のグウェン Ink-Black Wen), shown while 連動_ブレイズ固有アイテム表示_<lord>
  is on; that follows オーバーブレイズ許可_<lord> (Bertrand / Orchel: story flags), which follows the date flag
  同期_日付_オーバーブレイズ許可_<lord>. None of this is in a unit record, so Carry-Over cannot copy it. No relic item id
  appears in any of the user's saves.
- p1rec/ng_relic.py (backup p1rec/Variable.before_ngrelic.bin): Variable.bin 条件 of オーバーブレイズ許可_<9 lords> and of
  連動_ブレイズ固有アイテム表示_ベルトラン_文様 / _オルヘル_機械 get two more OR groups: [FW_周回] and [因果報酬_レベル_3章以降,
  !因果報酬_状態_3章以降, 因果報酬_レベル_4章以降, !因果報酬_状態_4章以降]. Every other row compared unchanged. Variable 条件
  are OR of AND groups with '!' negation (86 game rows use '!', 59 use several groups).
- Not verified: that a variable 条件 can read the boon variables (they live in the global store, not in Variable.bin);
  when the game re-evaluates these (更新 2 / 3). The early-chapter Blaze ban (禁止_汚染) still applies unless the folder
  "Blaze Never Banned" is on.

## Solel / Lyrah recruitable from chapter 1 in NG+ (owner 2026-12-02 test: chapter 1 replay, NG+ on)
- Their 18 scout rows (copies of Anna's) needed Renown level 10 and the game's Part 1 recruiting date flag
  同期_日付_スカウト可能_メインPC, neither of which a chapter 1 save has. p1rec/sl_scout_early.py (backup
  p1rec/Reliance.before_slearly.bin): 名声レベル 10 -> 1, 必要フラグ -> []. Gate unchanged (スカウト終了フラグ [FW_非周回]).
  Before the route's recruiting day the per-person switch 勧誘_<name> does not exist yet; the folder
  "Recruit Without Story Switch" (missing switch = on) is needed for that.
- Owner's screenshot (Part 1): Lyrah shows as "Raksha", masked, Order of Mithras, empty profile / likes. Found:
  Profile.bin has three PRF_ライラー entries: Lyrah [!AID_ラクシャ, !AID_ラクシャ仮面無し], Raksha [AID_ラクシャ] (name
  MPID_Laksa, no texts), unmasked Raksha [AID_ラクシャ仮面無し]. AID_ラクシャ (Variable.bin, saved section 限定) follows
  進行_容姿変化_同期_ライラーがラクシャの姿 = Part 1, or Part 2 to chapter 5, unless 進行_容姿変化_ライラーとなった. These are
  global, so the !SID_[e]FW_Lyrah_veil AssetTable change from earlier today cannot separate her (screenshot: still masked).

## Lyrah is her own character PID_FW_ライラー (owner 2026-12-02, chose "New character for Lyrah")
- p1rec/lyrah_newpid.py (always from the backups in p1rec/bak_lyrpid/): Person.bin PID_FW_ライラー = the mod's Lyrah row
  (name MPID_Lyra, 識別子 Lyr - the game's own Lyrah rows share it -, roster 91, skills, growths, ranks, RID_ライラー,
  LID_ライラー) with プロフィール PRF_FW_ライラー and アセットフラグ AID_FW_ライラー; PID_ライラー is the game's own row again (every
  field compared with the base game's Person.bin: roster 0, no support link, no mod skills). Profile.bin PRF_FW_ライラー =
  the Lyrah entry without condition. AssetTable.bin (both files): rows 2210-2213 copied for AID_FW_ライラー after 2217
  (now 2218-2221); 2214-2217 lose !SID_[e]FW_Lyrah_veil. Reliance (9 strings: scout rows, 7 special supports),
  Facility (perch), FacilityScene (reaction), Situation (Dagsion): PID_ライラー -> PID_FW_ライラー. Timeline_Com メインスカウト許可
  'ライラー' -> 'FW_ライラー'. Hub_000 row ライラー_FW: PID and !キャラ配置済 FW_ライラー. Support table size unchanged (RID_ライラー
  stays, now linked from the new row only), so saves need no change.
- p1rec/lyrah_ft_var.py: Variable.bin ファストトラベル_FW_ライラー [[面識_FW_ライラー]] after ファストトラベル_ガブリエル, number 1360.
- p1rec/orpheus_roam_code.py (previous orpheus_roam_code.before_lyrpid.py): the placement gate checks PID_FW_ライラー.
  Static walk 731 words, clean. hidden_display_data.py: Lyrah's row on PID_FW_ライラー.
- Found on the way: AssetTable 条件 and Variable.bin 条件 lists written with SK.nested had 16-byte inner elements (the
  game's are 8). asset_cond8.py rerun on both AssetTables (11 rows: 2214-2221 and the Orpheus keyword rows 6185 /
  6195 / 6196); new p1rec/var_cond8.py on Variable.bin (68 rows, incl. every added fast-travel row and today's
  Overblaze rows; backup p1rec/Variable.before_cond8.bin). A scan of every GameData table finds no other such list.
  The earlier failures of the Lyrah veil rows and the Orpheus keyword rows may come from this; not verified.
- Superseded builders (would undo this if re-run): build_sl_data.py, sl_separate.py, sl_supports.py, sl_perch.py,
  situation_dagsion.py, sl_copies.py.

## Recruit option missing on Solel / Lyrah: what the code requires (owner 2026-12-02); file-format guard
- Hub talk options 0xEB3740: the recruit option needs (free-time date set OR イベント_制限行動中_スカウト許可), scout state
  != 2, not in the obelisk room (拠点_所在_方尖塔の間 = 0), and 0x911270: scout check 0x911A00 with no bit of 0x11E.
  Bits: 0x100 = not met (面識_<name> off, skipped when the row's 属性 has bit 0), 0x10 = recruit switch off / missing
  (folder) or スカウト終了フラグ all set, 0x08 = no scout row for the current route, 0x02 / 0x04 = state (already joined
  etc.). Renown (0x40), support (0x20) and 必要フラグ (0x80) do not hide the option.
- Solel / Lyrah rows: 属性 bit 0 set (p1rec/sl_scout_met.py notes; backup p1rec/Reliance.before_slmet.bin), so they do
  not need to be met (a gift) first. No game row uses bit 0; every game recruit needs meeting first.
- Correction: the hub function at 0xEB0200 (where 'Recruit Without Story Switch' has nop'ed 0xEB0358 since 1.4) only
  tests four fixed characters (PID_ピーテル, PID_エスメラルダ, PID_グザラン, PID_ザーコネ); it is not the recruit prompt. The
  0xEB0350 change made earlier today is removed again (folder: 3 records: 0x911EF4, 0xEB0358, 0x911EEC).
- Format guard: /home/claude/work72/sk.py nested() now writes string[,] inner lists with 8-byte elements and data[,]
  with 16 (the base game's sizes, checked on every base table; previous sk.before_fmt.py). New p1rec/format_check.py
  runs in package.sh: every list field of every table that exists in the base game must use the element sizes the base
  file uses for that field, or packaging stops. Current build: 0 problems; the old Variable.bin is caught (68 rows).

## Solel / Lyrah: Gift and meals work, Recruit missing (owner 2026-12-02): own NG+ gate removed
- Code (0xEB3740): Gift (0xEB0380) is only checked inside the same gate as Recruit (free time or イベント_制限行動中_
  スカウト許可, recruit state != 2, not the obelisk room), so with Gift shown that gate is open; Recruit then depends only on
  the scout check mask 0x11E (0x100 not met, 0x10 recruit switch / スカウト終了フラグ, 0x08 no row for the route, 0x02/0x04).
- Compared with recruits that work (Shenlo etc.): same Person flag 39, bond link, timeline allow row, a row for every
  route 1-9. The one check only Solel / Lyrah had: スカウト終了フラグ [FW_非周回], a mod variable written by the hub stub
  (orpheus_roam_code.py) and read by the walk 0x912020 through a per-variable callback (node +0x48) that is not decoded;
  the other recruits use the game's own boon-state variables there. Not proven to be the cause.
- Change (backup p1rec/Reliance.before_slnoend.bin): their 18 rows have an empty スカウト終了フラグ (same empty-list shape
  as their 必要フラグ; format check clean). NG+-only stays through placement: the base game places PID_ソレル in no hub
  file, PID_FW_ライラー is the mod's own, and both the mod's Hub rows (フラグチェック FW_周回) and the random placement stub
  (FW_周回 or on the player side) need NG+. FW_非周回 is still written by the stub but nothing reads it now.
- Roster numbers (Solel 90, Lyrah 91) are inside the base game's range (up to 105, Aurora) and unique; the met variable
  name is built at runtime from the PID (0x687850: '面識' + text after the first '_'), no table involved.
- Packaging fault found (2026-12-02): since Lyrah's AssetTable rows were inserted at 2218-2221 (lyrah_newpid.py),
  make_exclude.py stopped with 'timeskip row also edited' (it compared rows by position), and package.sh did not stop
  because the step was piped into tail. The no-outfits packs built since then were the with-outfits files minus the
  timeskip folder (outfit AssetTable and outfit lock still in). Fixed: make_exclude.py maps rows around the 4 inserted
  rows and inserts them at the same place in the no-outfits table (previous make_exclude.before_lyrins.py;
  /home/claude/transplant.py insert_rows got an optional at_index, previous transplant.before_atidx.py); package.sh has
  set -o pipefail and runs the format check on all four trees.

## Part 2 clear data holds no inventory (user save check, owner 2026-12-02; no change yet)
- User's save set (Dietrich route): the 46 Dietrich clear-data records each hold one weapon from the game's auto-growth
  gift table (Growth.bin 自動成長付与アイテム: Da Mina +1 at weapon rank S/A/B, Iron at C/D, Bronze at E) plus their
  spells; none holds the weapons the unit carried at the start of the last chapter (Chapter_Dit_2_6). Example: Kirik
  Short Spear +2 / Gale Sword +2 / Iron Sword +3 / Iron Lance +3 -> record Da Mina Sword +1; Dietrich Answerer (Mod) /
  Thunder Sword +1 / ... -> Da Mina Sword +1. Those carried weapons are in the later Part 3 save's convoy (Part_Ism_3).
  The set has no save written right after the Part 2 clear, so the moment and which convoy are not seen.
- Code: the store-all loop 0x8F1D50 (route slot = arg 1) stores each army unit through 0x8F9640 as it is (new record:
  copy 0x6C5460; existing: merge 0x6E47A0 mode 1, which takes the item block). Neither removes items, so the units
  were already stripped when the store ran; where that happens is not found yet.
- Part 3: the clear-data block has a ninth roster slot (Part 3); the user's saves hold no Part 3 roster.
- Code (same day, owner: "look at the game code"): Timeline_Com.bin runs, at the end of Part 2:
  block 2部終了: [type 68 (妖槍ヴェンデッタ, 邪剣エンジュラ, ダグザの棍棒), jump 2部正式クリア] -> ... -> block 2部クリア: flags,
  type 84, type 46, jump ルート終了. (The skip blocks 2部開始スキップ / 2部中断スキップ also run type 68 before 2部クリア.)
  Timeline command dispatcher 0x894B20 (type = row 種類, jump table 0x1B85282, index type - 5): type 68 ->
  0x1331080 'UnitSupplyPart23::End', type 46 -> 0x89AB20 -> clear-data store-all 0x8F1D40 (route slot 1-8).
  UnitSupplyPart23::End calls 0x6DC780 for every unit of the army list (0x6EC490, kind 0x11, the same list the store
  walks). 0x6DC780: 0x715640 on the item block (unit +0x33C, 6 slots x 8 bytes) passes each item to 0x8A25C0 (store
  object [[0x216AFB8]+8], count 1) and clears the slot; then 0x12E6D40 picks the unit's highest weapon rank and the
  Growth.bin 自動成長付与アイテム item for it (Da Mina +1 at S/A/B, Iron at C/D, Bronze at E), added by 0x715100.
  So type 68 strips every unit and gives one weapon before type 46 writes the clear data: confirms the report.
- Store details: 0x8F9640(roster, unit, slot): skip if Person フラグ bit 0x08; new record = copy (0x6C5460); existing
  record: slot 9 = overwrite copy, other slots = merge 0x6E47A0 mode 1 (copies the 6 item slots when 0x6E4C60 passes).
  Join side: 0x8F4740 / 0x8F4870 copy a record into a unit, then auto-growth 0x6DD200 (arg 1 = 1 clears the 6 item
  slots: 'Level up and recruit'; MID_RouteSelectMenu_AutoGrow_Yes / _Yes_NotGrow 'Recruit as is').
- 'Skip the strip' (owner approved) was built (p1rec/strip_skip_code.py: nop 0x1331360 / 0x13313C8) and then taken
  out again before packaging (base IPS restored from p1rec/bak_stripskip/base_before.ips), because the code shows two
  Part 3 steps that DELETE the 6 item slots (str xzr, no hand-off to the convoy) of a unit copied from a record:
  0x6DC9C0 for the 8 lords + Eshmel (list at 0x1FD9B58) when Part 3 timeline type 69 (0x8F3280, Timeline_Part3_Ism row
  18) adds them, and auto-growth 0x6DD200 with arg 1 = 'Level up and recruit' (0x8F4870 / 0x8F4970). In the game those
  copies only hold the auto-growth weapon, because the real gear went to the convoy at the end of Part 2; with the strip
  skipped the real gear would be deleted there. Type 69 also moves every roster slot's item stock (slot +0x80, the
  route convoy kept in the clear data) via 0x8FB140 -> 0x8A25C0.
- Not done yet, needs the owner's choice. Store-all side call 0x8F8F40 also copies values from the variable store
  (game state +0x28, 0x82CA00), so moving the store in front of the 2部クリア flag rows is not safe either.
- Part 3 slot: slot 9 (game state +0xB0 object, 10 slots of 0xD8 from +0x100; slot 9 at +0x898) is read by type 69 for
  its item stock; store-all accepts slots 1-8 only, so nothing in the game writes slot-9 unit records.
- Done (owner chose 'Strip right after the save' + 'Part 3 save every Part 3 chapter'): p1rec/cleardata_gear_code.py
  (base IPS, 177 words, records in p1rec/bak_cdgear/written.json; gaps 0x1800000-0x1900000):
  - 0x1331360 / 0x13313C8 'bl 0x6DC780' -> nop (UnitSupplyPart23::End no longer strips).
  - Store-all 0x8F1E54 'add x0, x21, #0x9a0' -> bl STRIP (0x1801024): after the store loop, the army walk of
    UnitSupplyPart23 (0x1331334-0x13313CC, transcribed) calls 0x6DC780 per unit, then the replaced instruction. Store-all
    is only reached from type 46 (checked: no IPS in the pack branches to 0x8F1D40 / 0x8F1D50).
  - Chapter change 0x7186AC 'bl 0x122F8E0' (chapter-changed path) -> bl P3 (0x1825AC4): when game state +0x3C == 3, the
    same walk stores each unit with 0x8F9640(game state +0xB0 object + 0x898, unit, 9) (slot 9: overwrite or new
    record), then tail-calls 0x122F8E0. Part number: store-all's own mode is the Part ([+0x3C]) and counts Part 2 clears
    under mode 2.
  - Static walk: STRIP 75 / P3 84 reachable words, no empty word. Known: 'Recruit as is' in the same run duplicates gear.
  - Not verified in game. Existing clear data (e.g. the user's) keeps its stripped records.
- Lords keep their gear (owner 2026-12-02: "Lords join the battle with their intended inventory, not automatic weapons"),
  in p1rec/cleardata_gear_code.py (previous cleardata_gear_code.before_lordgear.py; 270 words now):
  - STRIP's per-unit call goes through SU (0x1872FB8): skip the hand-in when 0x6DC600(person) is true (the game's own
    test for the 8 lords + Eshmel, list 0x1FD9B58, used by the Part 3 lord reset). Their gear stays on them and in the
    record, so it is not also in the convoy.
  - Part 3 type 69: 0x8F3A10 'bl 0x6DC9C0' -> bl LR (0x1883A44): the 6 item slots (unit +0x33C) copied from the record are
    kept across the lord reset and put back, then 0x6D4900 / 0x6DF620 / 0x6DF7A0 / 0x6C60F0 (the post-item updates of
    0x6DC780) and the HP clamp from the end of 0x6DC9C0 (0x6DEC50 x2, +0x1EE / +0x1EC). Level / growth reset unchanged.
    The other caller of 0x6DC9C0 (0x8FB9A0, GameConverge::CommitStartBind) is not changed.
  - Static walk: STRIP 75, SU 15, P3 84, LR 76 words, no empty word.
  - Records written before this build hold the single hand-in weapon, so those lords keep that one. A Part 2 clear made
    with the build sent at about 15:20 today put lord gear in both the record and the convoy (duplicate in Part 3).
- Lord join, checked in code (owner: "before this edit, the mod used to remove their gear and give them back at the
  moment they join?"): not the mod; the game's lord reset 0x6DC9C0 -> 0x12E7580 builds the grant list: the generic
  automatic-levelling weapon (0x12E6D40), then the lord's row of Growth.bin 自動成長主人公付与アイテム (table pointer
  [[0x216ABD0]], read at 0x12E77E0): each 条件付き付与 item (Cai Star Spear, Dietrich Answerer, Theodora Mahadu's Spear,
  Bertrand Zalmoxis, Talimun Long-Night Katara + Aaron's Rod, Anatolia Salamander) is looked up, upgraded forms included
  (item +0x128 / +0x160 chains), in the lord's route stock (route roster non-empty; stock slot +0x148 / +0x180) or in the
  convoy ([[0x216AFB8]+8]); if found, that stored item is given and removed from its store (apply 0x12EA480: 0x715100
  then 0x8A3640 / 0x8A3300); not found -> not given; no route record -> a fresh copy. 無条件付与 (Concoction): fresh.
  0x715100 returns 0 on a full inventory, the store removal happens anyway.
- So the previous build's restore stub (LR at 0x8F3A10) could overwrite a lord weapon the game had just taken out of
  storage. Replaced (p1rec/cleardata_gear_code.py, previous cleardata_gear_code.before_lordtable.py; 254 words): three
  hooks act only when 0x6DC9C0 was called from 0x8F3A14 (type 69), told by the saved return address in its frame
  record (low 32 bits): K1 0x6DCA6C skips the delete block (record inventory stays), K2 0x12E75AC returns no generic
  weapon, K3 0x12E77E0 runs the lord-row step only with >= 2 free item slots (else returns). 0x8F3A10 is the game's own
  call again. Static walk clean. Which store the lookup uses at type 69 time is not settled: the same step moves and
  clears every route stock (0x8FB140) before it adds the lords.
- Mounts and battalions in the clear data (owner 2026-12-02), p1rec/cleardata_gear_code.py (previous
  cleardata_gear_code.before_battalion.py; 311 words):
  - Mounts: nothing in UnitSupplyPart23::End touches the mount slot (unit +0x758) or the mount list; the store copies
    the unit with its mount (merge: same kind). No change needed.
  - Battalions: UnitSupplyPart23::End erases every battalion-list entry ([[0x216AFC0]+8], 300 x 8 bytes at +0x30)
    whose flag byte (+2) has bit 0, after releasing it from its unit (0x943BE0). Bit 0 is what UnitSupplyPart2::Start
    (0x1331820, entry value 0x10000) sets on the battalions the game hands out at the start of Part 2; player-owned
    battalions do not have it. This ran before the store, so those battalions were not recorded. Both modes of the
    routine skip it now (direct 0x1331154 -> b 0x13312E0; deferred lambda 0x1331B3C -> b 0x1331CCC; the two calls
    0x719EC0 / 0x719FA0 before it still run), and REL (called first in STRIP, after the store) does the same release.
  - Found while doing this: the routine's deferred mode (a proc is passed; parts run as lambdas 0x1331B20 / 0x1331DD0 /
    0x1331F40) strips units in 0x1331F40 (bl 0x6DC780 at 0x1331F80 / 0x1331FE8); the earlier builds patched only the
    direct mode. Both are nop now. Which mode the 2部終了 row uses is not known.
  - The story-weapon part (row arguments 妖槍ヴェンデッタ, 邪剣エンジュラ, ダグザの棍棒; 0x8B7880 / 0x8B6C80) still runs
    before the store, unchanged; not decoded.
  - Static walk: STRIP 76 + REL 52 words, no empty word.
- Take-back skipped for recorded units (owner 2026-12-02, chose 'skip + keep on join'), p1rec/cleardata_gear_code.py
  (previous cleardata_gear_code.before_recskip.py; 338 words):
  - SU: no hand-in (0x6DC780) for lords or when 0x8FD4E0(roster just written, person) finds the unit's record.
  - 0x6DD200 (clear-data join auto-growth; callers 0x8F47AC / 0x8F48DC / 0x8F4A10 / 0x8FCD5C all copy a record into
    the unit first): item delete blocks jumped over (0x6DD270 -> 0x6DD2B8 for arg 1 = 'Level up and recruit',
    0x6DD394 -> 0x6DD3DC for lords). K2 (no generic weapon) and K3 (lord row only with >= 2 free slots) now also apply
    when 0x12E7580 returns to 0x6DD9CC / 0x6DDC0C. The compare preview (0x8F4870) also shows the kept items.
  - Mounts: never taken back; in 0x6DD200 the mount is only changed when the unit's mount kind differs from its
    (possibly new) class's default mount kind (0x6DD880-0x6DD91C), unchanged.
  - Battalions NOT changed here although asked: the joins' battalion swap (0x12EA180 hands the unit's battalion to the
    clear-data battalion list at game state +0xB0 object +0x9F8 and releases it from the live list; 0x12EA370 sets the
    automatic-levelling battalion and adds it to the live list) depends on the battalion lists' owner bookkeeping, which
    is not traced; type 69 also empties the +0x9F8 list at Part 3 chapter 1. Lent battalions (flag bit 0) are still
    released after the store, so they are recorded and not duplicated. Owned battalions were never taken back.
  - Static walk: SU 20, K2 20, K3 48, STRIP 76, P3 86 words, no empty word.

## Theodora's Elephant Rush shown (owner 2026-12-02: "it is not displaying")
- Elephant Rush (SID_戦象の進撃, Anna's old personal: +1 Staggering Blows use while an elephant rider) is learned by
  Theodora at Lv 35, but was kept as hidden type 0 when the personal "+" lines were reworked, and the Stats page rows
  (pslots.py) list only personal-type skills (種類 10) and the display rows. Skill.bin: its 種類 0 -> 10 (the game's own
  value). Only that field changed (checked row by row; backup p1rec/Skill.before_elephant.bin); her learnset is the
  only list that has it. Her rows: Royal Bravery, Elephant Rush (from Lv 35), Unbowed Queen (display row).

## Esmeralda's Sea-Tyrant's Reach text revised (owner 2026-12-02: throwable spears get Rng+1 only in combat arts)
- Owner's report: 1–2 range spears get Rng+1 in combat arts but not for normal attacks. Owner allowed either a fix or a
  text change; the text was changed, the skill data is unchanged.
- The skill is `SID_[e]FW_Esmeralda_rng` (effect 3 = Rng +1, 必要スキル [['SID_槍', 'SID_投擲槍']]). Range skills are
  added in main 0x6E01C0 (and the same pattern at 0x6EF264): weapon or art max range plus 0x855760, which checks each
  range skill's 必要スキル (0x849E00) against the tag list at [item data +0x18] +8. `SID_投擲槍` is a 所持スキル of the
  throwable spears (Item.bin), while `SID_槍` / `SID_剣` come from the game's weapon-kind table (0x7CAEA0, stored at
  0x2219760). Mars's `SID_[e]戦神の眼[剣射程]` needs only `SID_剣` and works for attacks. Why `SID_投擲槍` is matched
  for combat arts and not for normal attacks was not traced.
- Text (MSID_H_FW_Disp_Esmeralda, p1rec/hidden_display_data.py; backups p1rec/hidden_display_data.before_esmrng.py,
  p1rec/Skill_USen.before_esmrng.msbt.zst, p1rec/Skill_CNzh.before_esmrng.msbt.zst):
  - EN: "Grants Rng+1 when attacking with a combat art using a throwable spear. If foe is a beast, grants Atk+5 during
    combat." (wording from the game's "Grants Rng+1 when attacking with a bow combat art.")
  - CN: 「使用可投掷长枪的战技时，射程+1。战斗时，若敌人为兽，攻击力+5。」 (from 「使用弓的战技时，射程+1。」)

## Lyrah's lines showed Raksha's name and portrait (owner 2026-12-02 screenshot: monthly chat MID_LGV_1_M03_Lyr_m01_001 as 拉苦裟)
- Cause: the speaker field (attribute 3) of Lyrah's mod lines was 'ライラー'. Every speaker value in the game's
  messages is a Person key without 'PID_' (checked over 200 CNzh files: 117 of 120 values match a PID_ row), so these
  lines spoke as PID_ライラー, the story's Raksha, whose Profile PRF_ライラー switches to MPID_Laksa (拉苦裟) and Raksha's
  look while AID_ラクシャ is set (Part 1, Part 2 to chapter 5).
- p1rec/lyrah_speaker.py (backups p1rec/bak_lyrspk/): speaker -> 'FW_ライラー' (PID_FW_ライラー: MPID_Lyra, PRF_FW_ライラー
  without condition, AID_FW_ライラー) on 298 entries (149 per language: monthly chats LG_1_M02..LG_3_M06, Scout,
  GiftReaction, Meal, Serve, Bird, Arena_Train, Stage_Act / Stage_Watch, Thermae, Levelup, Classchange, LikesDislikes,
  Gmap_Explore / Wait / CaptureAnimal). Message texts unchanged (checked). The game's own Die.msbt entries with that
  speaker (MID_EV_DIE_SC00_14_Lyr_001, MID_RETREAT_Lyr0_01, MID_DIE_Lyr0_01) are untouched.
- hub29.py writes 'FW_ライラー' for Lyr (SPKF; previous hub29.before_lyrspk.py). Run lyrah_speaker.py after
  build_sl_msgs.py / sl_text.py if those are re-run.

## Thanatos moved from Solel to Lyrah; Lyrah's black magic dark only (owner 2026-12-02)
- p1rec/lyrah_dark_learn.py (Growth.bin, from p1rec/bak_lyrdark/Growth.bin):
  - LID_ソレル 55 -> 54 rows: Thanatos (Lv 0, white rank 11) removed.
  - LID_ライラー 52 -> 45 rows: removed Bolganone, Ice Blade, Excalibur, Sagittae, Thoron, Bolting, Agnea's Arrow,
    Fimbulvetr Night (black spells whose item lacks SID_闇魔法). Kept: Banshee Θ, Luna Λ, Death Γ, Drowned Legion (all
    SID_闇魔法) and Beckoning. Added Thanatos after her Aura row, same condition as Solel's row (white rank 11; Thanatos
    is a white spell, IID_タナトス 種類 6). Her white rank in Person.bin is 5.
  - Row indexes renumbered, count fields updated, the new row takes Solel's freed row id; all 4866 learn rows have
    unique ids. LID_ライラー is also the learn set of the copy PID_SC00_14_ライラー人 (sl_copies.py).

## Beckoning: the foe joins the green ally army, not the yellow neutral army (owner 2026-12-02: "yellow bar are neutrals, allies should be green")
- Army numbers from the game code: 0x1867C58 picks the unit's bar colour from its army byte ([unit+0x1B8]+0x10):
  0 Color_Player, 2 Color_Third (yellow: animals, mummies), 3 Color_Ally (green), anything else Color_Enemy.
  The earlier build used 2 as "ally", so the beckoned foe went to the neutral army, and the search for a beckoned foe
  looked at armies 1 and 3 (3 is the green ally army).
- p1rec/beckon_code.py (previous beckon_code.before_force3.py; IPS before: p1rec/bak_beckon/ips.before_force3.ips):
  ALLY = 3, THIRD = 2. Transfer(int, 3); marker walk and "already one beckoned" check on army 3 (list +0x7C28);
  candidates searched in army 1, then army 2 (neutrals; list +0x7C10). Rebuilt: 285 words, no empty word.

## Mars turns into his dragon form below 1/3 HP (owner 2026-12-02: "after a battle - 3 turns - once per map - his own stats")
- How the game transforms a unit (traced): 0x6E18C0(unit, JobData) stores a morph class at unit +0x198; the stat code
  (0x6DEC50 and the others) uses it instead of the unit's class (+0x190); 0x6E18C0(unit, 0) changes back. A skill's
  変身先 field (+0x250) feeds it when the skill is applied (0x748B60) / removed (0x747FA0), and the map sequence's
  MorphOn / MorphOff steps (0x7635F0 / 0x7636E0) run it through ProcUnitMorph 0x76ED40. With no parent proc, 0x76ED40
  calls 0x6E18C0 directly, refits the unit's map position for the new size and refreshes the model. Units are changed back
  when they leave the map (0x6C6840). No skill in the base game (Skill.bin, Skill_P0/P1) fills 変身先.
- Data (p1rec/mars_dragon_data.py, backups p1rec/bak_marsdragon/):
  - Job.bin JID_FW_マーズ竜 = JID_マーズ竜 (the story dragon class: monster, Nabataean dragon, ignores ZOC, large, Warrior's
    Eyes, size 2, move type 10, look AID_マーズ竜) with every stat block copied from JID_ザ・ブレイド (bases 31/15/5/18/19/
    8/6/5/10 and the other blocks), so his stats don't change. Enemy-only skill lists and the difficulty link cleared.
    Class weapon (専用装備, as the War Elephant's) IID_FW_マーズ竜爪.
  - Item.bin IID_FW_マーズ竜爪 = Bringer's Claw (IID_マーズ竜_物攻: name, help, look) with Mt 20, Hit 90 (as the game's
    IID_竜化攻撃_* dragon attacks), range 1-2, weight 0, no rank, flags 53 (as the elephant's weapons).
  - Variable.bin end section: FW_マーズ竜化 (turns left), FW_マーズ竜化済 (used on this map), start value 0.
  - AssetTable.bin (main and Timeskip option): rows 658 [JID_マーズ竜] (dragon model CD_527, battle animations
    AB_532TX_W0 / AB_527TX_W8) and 2189 (Mars dragon look) get one more condition alternative with JID_FW_マーズ竜.
    No rows added; every other row compared unchanged.
- Code (beckon_code.py part 3, same two phase hooks as Beckoning; previous beckon_code.before_mars.py, IPS before
  p1rec/bak_beckon/ips.before_mars.ips; code space now Gaps(0x1400000, 0x1700000)):
  - At every phase start and end: Mars = the player-army unit on the map whose person key hashes to PID_マーズ.
  - If he is not transformed, hasn't transformed on this map, and 3 x current HP (+0x1EC) < max HP (0x6DEC50): transform
    with 0x76ED40(0, unit, buffer with +0x250 = JobData JID_FW_マーズ竜, 1); FW_マーズ竜化 = 3, FW_マーズ竜化済 = 1.
    So a battle in Player Phase is checked at the end of that phase, a battle in Enemy Phase at the end of that phase.
  - Transformed: each Player Phase start counts down 3 -> 2 -> 1 -> 0; at the next Player Phase start after 0 he changes
    back (0x76ED40(0, unit, buffer, 0)). He spends 3 of his own phases as a dragon.
  - Player Phase start of turn 1 resets both variables (once per map).
  - Static walk: 468 words, no empty word; Mars part followed through every branch.
- Not known yet (needs a game test): whether the model and battle animations switch mid-map this way, whether the class
  weapon is picked up as for the elephant, and what a suspend save in the middle of it keeps (the two variables are in
  the end section, which the game doesn't save).

## Dietrich chapter 5 duel: Mars stays the game's own (owner 2026-12-02: softlocked, "no need to replace mars with my clear data copy")
- The duel is command battle BD12_07 (CmdBtl.bin comment ディートリヒ篇５章 BD12_07_マーズとの一騎打ち); the enemy is
  PID_BD12_07_マーズ (The Blade, アセット流用 PID_マーズ), so with Elite Enemies on and a route clear the rival-copy stub
  (command battles, 0x1051998) merged your best Mars record into him: class, stats, items, learned and equipped skills.
- p1rec/rival_code.py (previous rival_code.before_bd1207.py, IPS before p1rec/bak_rival/ips.before_bd1207.ips): RIV skips
  a unit whose character key hashes to PID_BD12_07_マーズ. Every other rival copy unchanged, including Mars's other
  story copy PID_SC12_17_マーズ. Rebuilt: 300 words; all other code patches' records present, no overlaps.
- A save already inside the duel keeps the merged Mars only if the battle state is saved; restarting the battle builds
  him again from the game's data.

## Beckoning: the beckoned unit is removed after 3 turns (owner 2026-12-02: "target doesn't die after 3 turns, he keeps going")
- Cause (from the code): the countdown lived in marker skills added to the unit's equipped list (+0x550, 0x8535A0) before
  Transfer. That list is rebuilt by the game (the rival work found the equip refill draws only from the learned pool
  +0x430), so the markers were gone and nothing counted down. Which rebuild dropped them was not traced.
- p1rec/beckon_code.py (previous beckon_code.before_vars.py, IPS before p1rec/bak_beckon/ips.before_vars.ips): the
  beckoned unit's index (+0x828, read again after Transfer) and its turns left are kept in the variables FW_誘引I /
  FW_誘引T (Variable.bin end section, added by mars_dragon_data.py). Transfer to the ally army (3) sets turns = 4; each
  Player Phase start counts down while that unit is still in the ally army; at 0 it is removed with the script native
  Delete(int) 0x11A4B90 (no death scene). Gone or no longer an ally -> count cleared. Player Phase start of turn 1 clears
  it (new map). One beckoned unit at a time; the next one is taken only when the count is 0. The marker skills
  SID_[e]FW_誘引1-4 are no longer used by the code (so the turns-left help line no longer shows).
- Static walk: 366 words, no empty word, Beckoning part followed through every branch.

## Mars's dragon form: transform animation (owner 2026-12-02: "Mars can transform but there is no transform animation and effects")
- The first build called 0x76ED40 with no parent proc, which is the game's direct path (class swap + position refit +
  model refresh, no ProcUnitMorph). With a parent proc 0x76ED40 builds ProcUnitMorph (skill kept at +0xA0, on/off at
  +0xA8; the parent's child count +0x8A raised), which plays the morph and calls 0x6E18C0 with [skill + 0x250] from its
  own step 0x773EB0, as the map sequence's MorphOn / MorphOff steps (0x7635F0 / 0x7636E0) do with their proc.
- Skill.bin SID_[e]FW_Mars_竜化 (p1rec/mars_dragon_skill.py; clone of the inert SID_エフェクト_操り) with 変身先 =
  JID_FW_マーズ竜 ('data' field, 8-byte string pointer as Person 兵種). skill_tiers_fix.py rerun (pad row last),
  check_class_abilities 0 problems.
- p1rec/beckon_code.py (previous beckon_code.before_marsanim.py, IPS before p1rec/bak_beckon/ips.before_marsanim.ips):
  the hook stubs pass their own x0 (the proc they hand to 0x84CF60) to MD; transform and change back call
  0x76ED40(that proc, Mars, SID_[e]FW_Mars_竜化, 1 / 0). If the skill or its 変身先 is empty, the old direct path runs.
  409 words, no empty word.
- Not known: whether the loader fills +0x250 from 変身先 (no base-game row uses it; if not, the fallback keeps the
  no-animation transform), and how the morph child and the phase proc started right after it by 0x84CF60 play together.

## Mars's dragon form: works again after Fortuna's rewind; class icon (owner 2026-12-02)
- Rewind ("using Fortuna's blessing will make him not transform even the time has rewinded"): the 'used' flag was a
  variable, which the rewind does not restore. p1rec/beckon_code.py (previous beckon_code.before_marsrewind.py, IPS
  before p1rec/bak_beckon/ips.before_marsrewind.ips): FW_マーズ竜化 now holds the stamp of the check where he transformed,
  C = turn x 16 + phase x 2 + (1 at a phase end); FW_マーズ竜化済 is no longer used. Every later check has a higher stamp, so
  a check with a stamp <= the stored one while he is not transformed can only follow a rewind to before the transform:
  the stamp is cleared and he can transform again. He changes back at the Player Phase start of turn (stamp turn + 4),
  the same timing as before, so a rewind into his dragon turns still ends at the right turn. Transformed with no stamp
  (e.g. after loading a suspend): counting starts at that check. 412 words, no empty word.
- Icon ("the transformed dragon form does not have an icon"): class icons are textures named by class ID in
  Layout/Textures/Icon_Job.arc (one BNTX, 333 textures, incl. JID_マーズ竜 and JID_マーズ竜_Clr; checked in the user's dump).
  JID_FW_マーズ竜 had none. New Mods/romfs/Layout/Textures/Icon_Job.arc.zst (/home/claude/iconjob/add_mars_icon.py, from the
  user's dump): JID_FW_マーズ竜 and JID_FW_マーズ竜_Clr added as byte copies of the two, after the 333 originals. The builder
  reproduces the original file exactly when nothing is added (checked). The name dictionary (_DIC) of the game's
  Japanese-named icon files (Icon_Item, Icon_Skill, Icon_Job) does not validate under the standard name-bit rule, so the
  333 original nodes are kept as they are and the two new ones are self-pointing; if the game finds icons through that
  dictionary with some other rule, the new icon may still not show, but the existing ones are unaffected. Texture data
  of all 333 originals compared identical; BRTD / _RLT on 4 KB boundaries.

## Hidden-ability rows also in the Abilities menu and the battle unit window (owner 2026-12-02)
- Owner: the ability equipment view and the unit preview (battle unit window, screenshot: personal row, then an empty
  row, then class abilities) should match the Stats page, which lists the personal and then the display rows.
- Both views fill their personal section through the game's 'skills of one kind' walk 0x6D9940(unit, kind, callback):
  Abilities menu 0x15ECBBC (section kind from table 0x22995B0; personal = 10, cap 3 since pslots.py), battle unit window
  0x1702D5C (its own section kinds). The Stats page has its own scan and asks 0x6D9940 only for kinds 1 and 11.
- p1rec/ability_views_code.py (base IPS, 21 words, records in p1rec/bak_abilview/written.json): 0x6D9A40 -> stub: for
  kind 10 the walk no longer stops when the unit has no personal-type skill (unit +0x720 kind bits); 0x6D9AA8 -> stub:
  for kind 10 a skill is also taken when it is a display row (Skill +0x27A == 0xED). Same list (+0x6F0) and order:
  personal first, display rows after it. Other kinds unchanged. All patch folders' records present, no overlaps.
- Not checked on screen: how many personal rows the battle unit window has room for (the screenshot shows one used
  and one empty), so a unit with personal + 2 display rows may show only the first two there.

## Forced certification-exam tutorial can be left (owner 2026-12-02, NG+ chapter 5 soft-lock: every class already obtained)
- Same lock as the chapter-4 art tutorial: while 拠点_施設_機能強制 is set, the class menu ClassChangeJobMenu (vtable
  0x20C98A0) slot +0x330 = 0x16EA6E0 returns 1 instead of 3 (the base menu's default for +0x330, 0x9BB290, hands the press to
  the child's +0xD8). With every class obtained nothing can be picked, so the menu could not be left.
- p1rec/exam_cancel_code.py (base IPS, 1 record, p1rec/bak_examcancel/written.json): 0x16EA71C 'csinc w0, w0, wzr, eq' -> nop,
  so +0x330 returns 3 as outside the tutorial. Re-run after any script that rebuilds the base IPS from an older backup.
- Which button +0x330 is was read from the code layout (B / back, as for the art tutorial), not seen on screen. Not
  verified in game: what the hub script does when the exam menu closes without an exam (the step may continue or the
  tutorial may be offered again).

## Abilities menu: section bookends follow the scrolling list (owner 2026-12-02: "the bookend needs to match the scroller")
- With the extra personal / class rows the list scrolls (screenshots: Mikaela, 12 rows), but the bookends Personal / Class
  / Mounted stayed where the unscrolled rows were.
- Label setup 0x15EC580 (vtable 0x208DAC8): its mode-2 branch (menu +0x438 == 2, table 0x22995C8) keeps (label pane,
  section index) in the vector at menu +0x440, and the update 0x15EC860 (vtable 0x208DAF0) re-places every kept label on its
  section's first row (0x15ED4E0). The Abilities menu's branch (table 0x22995B0) placed its labels once and kept nothing.
- p1rec/abil_labels_code.py (base IPS, 3 words, p1rec/bak_sublabel/written.json): after that branch's 0x15B0F30 call,
  0x15EC78C / 0x15EC790 / 0x15EC794 -> 'adrp x24, 0x2299000 / add x24, x24, #0x5B0 / b 0x15EC618': the mode-2 loop runs on
  table 0x22995B0, so these labels are kept and re-placed too (Equipped, the first, is placed but not kept, as in mode 2).
- Not known: how often 0x15EC860 runs for this menu (if only when the menu opens, the labels still won't move); each
  rebuild of the list adds its labels to the vector again (a few bytes per unit switch, repositioning the same panes).

## NG+: master / divine tabs, Master Licenses before chapter 10, Orpheus roams (owner 2026-12-02; untested)
- Owner: in NG+ chapter 5 the reclass / exam menus still had no master or divine tab, and the Dagsion certification vendor
  sold no Master Licenses; "you can make him roam" (Orpheus).
- Tabs, traced in code: ClassChangeJobMenu (0x16E8914) and its tab test 0x16EA8B0 use 0x96C600 = highest rank whose
  兵種_表示_下級 .. 神将 (registry 0x9B0840 indexes 0x19-0x1D) is set. The NG+ stub wrote only 兵種_許可_最上 / 神将; the
  表示 rows copy them only through their Variable.bin 条件 (更新 3), and when that runs was not found. The permission
  function 0x96C4D0 (indexes 0x1E-0x22) also checked 最上 / 神将 only in Part 3.
  - p1rec/orpheus_roam_code.py (previous orpheus_roam_code.before_roam.py): with NG+ active the stub now also writes
    兵種_表示_最上 = 1 and 兵種_表示_神将 = 1. 279 words.
  - p1rec/class_perm_part_code.py (base IPS, 2 records, bak_classperm/written.json): 0x96C580 / 0x96C5C0 'b.ne' -> nop.
    Outside NG+ both switches stay 0 in Parts 1-2, so nothing changes there.
- Master Licenses: the vendor's Part 1 row 3 is ['1部','10章以降']. p1rec/master_cert_ng.py (backup
  p1rec/Item.before_mastercertng.bin): one row added at the end of 帝都ダグシオン_手形屋 = copy of row 3 (5 in stock, 5 per
  chapter) with ['1部','FW_周回','9章以前']; from chapter 10 row 3 takes over. Every other shop row unchanged.
  Intermediate (chapter 6) and Advanced (chapter 10) Licenses unchanged.
- Orpheus: the stub's Orpheus branch no longer returns "not placed"; it writes FW_オルフェウス電子 and runs the roam gate
  (recruit boon 因果報酬_状態_0章以前 + Grand Festival flag, as for the other 28 recruit units). His fixed row
  オルフェウス_FW (Hub_000) is off: p1rec/orpheus_hubrow_off.py (backup bak_orpheushuboff/) replaces
  '!フラグチェック 加入_オルフェウス' with '!フラグチェック 進行_開始_ダグシオン大剣闘祭_開催' next to the row's own
  'フラグチェック 進行_開始_ダグシオン大剣闘祭_開催', so it never places him. Only this row differs (10545 rows compared).
  His data form while roaming now depends only on the AssetTable keyword rows (FW_オルフェウス電子); not seen in game.

## Orpheus: "unknown Orpheus" portrait while in data form (owner 2026-12-03; untested)
- Owner: Orpheus now shows in data form in Dagsion, but his talk portrait is still the normal one; use the game's own
  "unknown Orpheus" portrait.
- AssetTable.bin holds a second table, 容姿情報 (612 rows: ボイス, フェイス, 特殊, eye / face centres, 会話フェイス ノイズ再生,
  会話フェイス 非表示). The アセットテーブル column 容姿 (field 46, data) names one of its rows without the FID_ prefix: all 562
  distinct vanilla values have their FID_ row. The game's own Part 3 portraits are later rows with the same AID plus '3部'
  (e.g. Cai: row 1652 カイ３部 after row 1644), so a later matching row's 容姿 replaces the earlier one. The name lookup was
  not traced in code: there is no 'FID_' string in main.
- Vanilla FID_オルフェウス通信 = face 162Unknown, voice Orp0, ノイズ再生 1 (FID_オルフェウス = face 162, ノイズ再生 0).
- p1rec/orpheus_portrait.py (backups p1rec/bak_orpheusface/, rebuilds from them): the Orpheus-only data-form row 6195
  ([AID_オルフェウス, SID_電子兵] / [AID_オルフェウス, FW_オルフェウス電子], white colours) gets 容姿 = オルフェウス通信, in both
  AssetTable.bin files (Mods and 'Timeskip looks in Part 1'). Only that cell differs, and the other tables are unchanged. No
  容姿情報 row was added, so make_exclude.py carries the row into the no-outfits pack as an edited row.
- Resolution check: {AID_オルフェウス, FW_オルフェウス電子} and {AID_オルフェウス, SID_電子兵} -> rows 2331 (オルフェウス), then
  6195 (オルフェウス通信); without either flag only 2331.
- Note: FW_オルフェウス電子 is 1 after any hub visit until he is recruited, so story scenes in that window would also show this
  portrait, like his model.
## Lyrah's defeat / retreat line showed Raksha's portrait (owner 2026-12-03; untested)
- Cause: the recruit PID_FW_ライラー's voice resolves to Lyr0 (容姿情報 FID_ライラー), so the defeat code (0x98AF70 ->
  0x98B220) uses the game's own entries MID_DIE_Lyr0_01 and MID_RETREAT_Lyr0_01 in Msg/<lang>/Die.msbt.zst. Their
  speaker (attribute 3, "PID") was 'ライラー', which is PID_ライラー, the story Raksha (PRF_ライラー, Raksha's look by
  AID_ラクシャ). The talk code reads that attribute and resolves 'PID_' + value (0xA62E30 -> 0x114DAA0). The earlier
  lyrah_speaker.py run skipped entries that match the game's own, so these two were left as they were.
- p1rec/lyrah_speaker.py: new FORCE list (Die.msbt.zst: MID_DIE_Lyr0_01, MID_RETREAT_Lyr0_01) switches attribute 3 to
  'FW_ライラー' in USen and CNzh. Texts are unchanged. New NEVER list keeps MID_EV_DIE_SC00_14_Lyr_001 (story event line)
  as 'ライラー' even when msg_in is missing. Backups p1rec/bak_lyrspk/USen_Die.msbt.zst and CNzh_Die.msbt.zst (first
  written 2026-12-03, state before this change).
- Checked: a decoded comparison with the backup shows exactly 2 entries per language differ, only in attribute 3. ATR1
  entry size 74, 966 records and 17 string fields are unchanged. No other Msg file changed (hash snapshot). A dry run
  showed a full re-run selects nothing outside Die (the other 149 lines per language stay as they are), and a second
  run changed 0 entries. The all-recruit voice check (every roster / PID_FW_ / mod-only Person, resolved through
  AssetTable 容姿 -> ボイス) shows PID_FW_ライラー OK; no other added unit's defeat line names another character.
- Not verified: the story PID_ライラー also has voice Lyr0. If she could be defeated or retreat on a map, these two lines
  would now show Lyrah's name and look. She has 通し番号 0, 死亡台詞 0 and no support link; compressed map scripts were not
  searched.

## Solel, Lyrah, Gladius, Maria: riding pose (owner 2026-12-03, "they clip into mounts like Castor did"; untested)
- Cause, as for Castor in 1.4: each unit's own on-foot battle set comes from an AssetTable row with no on-foot test,
  and the outfit lock (前期/後期デフォルト兵種 = 137 classes) makes デフォルト衣装 true in every class, so a horse / flier rider
  plays the standing set. The game's own rows of that kind for playable lords (1630/1631/1646/1663/1678/1697/1715/1734/
  1747) use [AID, (weapon), SID_歩兵, デフォルト衣装, !重装移動, !資格試験]; SID_歩兵 is in 属性スキル of infantry classes only
  (all 66 classes without it are mounted, flier, beast, dragon or placeholder classes).
- p1rec/mount_gate_fix.py (in place, idempotent, rows found by content; backups p1rec/bak_mountgate/asset0.bin /
  asset1.bin). AssetTable.bin (Mods/romfs and the "Timeskip looks in Part 1" copy), 条件 only, same pattern:
  - 2154 Gladius AB_119MA_W1 [AID_グラディウス, 剣, SID_歩兵, デフォルト衣装, !重装移動, !資格試験];
  - 2182 Solel AB_003MA_W2 [AID_ソレル, 槍, SID_歩兵, ...];
  - 2220 Lyrah AB_012FA_W# [AID_FW_ライラー, SID_歩兵, ...];
  - 2228 Maria AB_104FA_W#: only the デフォルト衣装 group (JID_無職 / デモ / 拠点 groups kept). Her body / footsteps /
    material on a mount still come from row 2230 (marker SID_[e]FW_mk_MariaLook), checked equal.
  - Cutscene rows (2221 etc.) and the story Raksha / Lyrah rows 2212 / 2215 untouched. Only those 4 rows' 条件 differ
    from the backup; row count and the other tables in the file are unchanged; row 6195 (Orpheus portrait) kept.
- Eishet NOT fixed yet: row 2223 [AID_イシエト] carries her whole look (body, head, hair, colours, 容姿) as well as
  AB_103FA_W#, so it can't be gated. Appending a separate row would put her set after the weapon animation rows (2574+)
  and override them (later rows win; reasoning, not traced in code). The fix needs a row inserted after 2223, which
  shifts every later row number (make_exclude.py and the scripts with fixed row numbers need updating). Waiting for the
  owner's decision. AID_イリアナ (her row's 2nd group) is used by no Person; it never changes the match.
- No-outfits pack (make_exclude.py run to a scratch tree, asserts pass, format_check clean): the Solel / Gladius / Lyrah
  rows carry the new 条件 (Lyrah keeps the 137-class lock there, as a mod-only Person). Maria's row stays vanilla in that
  pack (NO_OUTFIT_VANILLA); her default classes there are all infantry, so no change is needed.
- Run order: lyrah_newpid.py and orpheus_portrait.py rebuild both AssetTables from older backups. If either is re-run,
  run mount_gate_fix.py again afterwards (warning added to lyrah_newpid.py's docstring).

## Unit-detail ability panel: 3 personal rows, 4 class rows, tighter spacing; real personal before display rows (owner 2026-12-03; untested)
- Owner (screenshot: Fabio's map unit-detail panel, 1 personal row and 3 class rows): 3 personal rows and 4 class rows
  there, with tighter row spacing so it fits (owner's choice). On every screen the real personal skill goes before the
  forced display rows (owner approved).
- The earlier 3-personal / 4-class work (pslots.py, mkplayout.py, slot4.py) covers the full Stats page (Common_UnitInfoFull
  Page00) and the Abilities menu only. The line at about 3068 above ("Abilities menu (Common_Skillinfo, code 0x160BEA0)")
  is wrong: the unit-detail panel is filled by 0x15B1D80.
- Panel: Common.arc blyt/Common_Skillinfo.bflyt, the part L_SkillInfo of Common_UnitInfoDetail_L (window WdwSkillInfo
  332x710). Battle.arc Battle_UnitInfoDetail and Common_UnitInfoScout use it, both at scale 1.
  - Its rows sit in the alignment pane A_Skill, and the game re-runs the alignment itself (the AlignmentPane starts
    dirty, and fill 0x15B1D80 calls SetDirty 0x56B600 on A_Skill after every fill).
  - Vertical rule (0x56C260): first child's top at the pane top, then each visible child at its own margin (ui2dsys
    flag bit 0 + float) or the pane's default margin below the previous one. This rule gives the vanilla y values
    exactly with part height 35.
  - Row user data (usd1, ui2dsys) holds the help-cursor UpElement / DownElement links by pane name.
- p1rec/mkskillinfo.py (backup p1rec/bak_skillinfo/Common.arc.zst; works on the current arc, Page00 edits kept):
  - New panes: L_Person01 / L_Person02 (copies of L_Person00) and L_Job03 (copy of L_Job02), each with its own usd1.
  - Help-cursor links: Person00 -> Person01 -> Person02 -> Job00, Job02 -> Job03 -> Equip00, and back up the same way.
  - Margins: default 16 -> 6; borders and L_Job00 / L_Equip00 26/22 -> 11; L_Ride00 gets 11 (it used the default).
  - Explicit y: Person 2 / -40 / -82, Border01 -113, Job -144 / -186 / -228 / -270, Border02 -301, Equip -332 .. -500,
    Border03 -531, Ride -562. The stack ends 6 units higher than vanilla's, so it fits wherever vanilla fit.
  - The new bflyt is appended and its SFAT entry repointed; the other 1155 files are byte-identical.
- p1rec/skillinfo_rows_code.py (base IPS, 5 words, p1rec/bak_skillinfo/written.json):
  - 0x15B1DB8 'mov w10,#3' -> '#4' (class rows).
  - 0x15B1DD8 -> stub 'mov w16,#3; str w16,[sp,#0x60]; b 0x15B1DDC' (personal rows; w12 stays 1 for the Ride count and
    the Equip kind). Missing row panes are skipped by 0x15B2220.
- p1rec/ability_views_code.py (now 41 words, p1rec/bak_abilview/written.json): a kind-10 walk 0x6D9940 runs two passes.
  - Pass 1: personal-type skills only, as the game. Pass 2: display rows (+0x27A == 0xED, not +0x68 == 10), started by a
    new stub at 0x6D9A90 when pass 1 ends.
  - Affects the kind-10 callers: Abilities menu 0x15ECBBC, battle window 0x1702D5C and this panel 0x15B2188. The Stats
    page (kinds 1 / 11, own pslots scan, already personal first) and class change (kind 1) are unchanged.
- Checks: no IPS overlaps (all folders), every bak_*/written.json record present, format_check / check_class_abilities
  clean; independent read-back of the bflyt (53 sections, size, links) and of the patched code.
- Not verified: the part height the game uses for the alignment (35 in the editor data, 36 by pane size); at 36 there
  are 24 units spare. Not seen in game: how rows 6 apart read, how empty extra rows look, the help cursor through the new
  rows, and the new order on the Abilities menu and battle window.
- Note: llvm-mc was missing on this PC, so these two code scripts use hand-encoded words checked with capstone.
  exefs/in/main (needed by gapasm for the build id) was copied from the update dump's exefs/main. llvm (llvm-mc 21) was
  installed in WSL afterwards, so the older gapasm scripts work again.

## Command-battle link voices for added units (owner 2026-12-03: substitute clips from their own voice set; untested)
- Owner: added units have no recorded link lines. Use their own clips instead: the speaker's line -> Strategy_Join
  (Strategy_Join_Senior), the partner's reply -> Thanks (Thanks_Senior).
- Traced in code: link step 0xF77C50 (speaker; Arg = 連携掛合 name from 0xF814C0, else "Call" / "Call_Senior" by the
  Profile 目上対象) and 0xF78620 (partner; "Response" / "Response_Senior") both play the line with 'bl 0xE98850'
  (0xF77F48 / 0xF78978; x0 = unit, x1 = std::string Arg, x8 = result, stored to seq+0x98 after). 0xE98850 -> 0x10B4190,
  sa = [[unit+0xD0]+0x88], template "V_AV_<VoiceID>_<Arg>" (0x1AE2B4B). In 0x10B4440 <VoiceID> (tag hash 0x88B7FDAD,
  branch 0x10B47EC) is the C string [[[sa+0x28]+0x188]]. The cue test (0x1016B0, '_Rain' variant) sees only registered
  cues, not audio files: Mars, Smyrnos, Credna, Jurah, Kalla and Gladius have a registered but silent Call_Senior cue, so
  a fallback chain based on that test can't work.
- Sound data (sound ELF cue -> waves -> stream opus, EN and JP): Strategy_Join, Strategy_Join_Senior, Thanks and
  Thanks_Senior have 2 clips with EN and JP files for Mar0 Smi0 Cla0 Jun0 Car0 Gra0 Mna0 Lec0 Day0 Sol0 Lyr0 Fot0 Ish0.
  Klapka (Kra0) has Call audio, but its plain Call / Response / Response_Senior cue names are blank; Call_Senior (3
  clips) is reachable. No '_Rain' variants of these cues exist.
- p1rec/link_voice_code.py (base IPS, 253 words, records in p1rec/bak_linkvoice/written.json, backup
  bak_linkvoice/base.ips): the two 'bl 0xE98850' -> 'bl 0x191C364', a gap routine (own frame, called with bl). It changes
  the Arg only when it is exactly Call / Call_Senior / Response / Response_Senior and the unit's VoiceID is in its table:
  - the 13 codes above: Call -> Strategy_Join, Call_Senior -> Strategy_Join_Senior, Response -> Thanks,
    Response_Senior -> Thanks_Senior;
  - Kra0: Call -> Call_Senior, Response(_Senior) -> Thanks(_Senior).
  The new Arg is a short libc++ string on the routine's stack (nothing allocated, nothing freed). 連携掛合 Name_* lines and
  units with their own link audio (Gil0 Hyo0 Gan0 Shi0 Cas0 Lon0 Ann0 Asw0 Tah0 Cen0 Kou0/Kou1 Tro0 Cle0 Mys0 Aur0) are
  unchanged. 0xE98850's third caller 0xECF69C is untouched. Code placed at 0x1900000-0x1A00000 (the gaps below
  0x1500000 are used up). Instructions hand-encoded and checked against capstone.
- Checks: chk() on the original code; no overlap with any IPS under out143 (all option folders) or any other
  written.json; every other base-IPS record unchanged; re-run gives the same IPS. Static walk plus two independent
  offline emulations of the routine (every code x Arg, long-form Arg, Kra0, units left as they were, Name_* Args,
  near-miss VoiceIDs, null pointers): x0 / x8 are passed through, callee-saved registers are restored, and the expected
  string reaches 0xE98850.
- Still silent: Churness (Cir0) and Chiara (Che0) have cues but no audio files; Orpheus (Orp0) has no voice cues. The
  Mars / Eishet dragon forms (Mar2 / Ish2) have only Thanks / Thanks_Senior, no Strategy_Join, and are not in the table.
- Order: in-place script. Re-run after any script that rebuilds the base IPS from an older backup (roam_switch_code.py,
  cd_equip_code.py, eshmel_look_code.py...), together with the other in-place code scripts (skillinfo_rows_code.py,
  ability_views_code.py, ...).
- Not seen in game: that the unit object at the call sites gives the VoiceID read here (taken from 0x10B47EC's code
  path), and how the substitute clips sound in the link scene.

## Unit-detail panel: why only 2 personal rows seem to show (owner 2026-12-03; investigation only, no file changed)
- Owner (Solel): the panel shows Divine Protection, Herald of the Games, then 4 class rows; the Stats page shows the same 2
  personal abilities plus an empty third slot. Wanted: 3 personal rows on the panel.
- Traced in code (main + the current base IPS): the count stub works. 0x15B1DD8 -> 0x15A7984 'mov w16,#3; str w16,[sp,#0x60]'
  is in the IPS, no other IPS record (base or option folders) touches 0x15B1D80-0x15B2310, 0x15B11E0, 0x18E7F30, 0x15DFA50 or
  the walk 0x6D9940 except ability_views_code's three hooks. The fill first clears rows L_Person00..02 (0x15B1EB8 loop:
  pane lookup 0x15923E0, row controller 0x138B640, 0x18E7F30 with the empty skill [0x216A8E8]), then the kind-10 walk fills
  rows from 0 while the counter < 3 (callback 0x15DFA50). Solel's kind-10 walk gives 2 skills: SID_神威の肉体 (personal, pass 1)
  and SID_[e]FW_disp_Solel (the only skill of his with 配置確率 0xED, pass 2). So L_Person02 is set to the empty state.
- Empty state (0x18E8004 -> 0x15B11E0 -> 0x15B1C60): text T_Txt hidden, IconLock / IconDrop / IconDamage hidden, icon =
  IconEmpty (Layout/Textures/Icon_System.arc), animation Enable. 0x15B2220 does not skip or hide rows. The panel's row
  part Common_SkillinfoItem is only T_Txt + L_Icon (Common_Img: Img 40x40 visible, Bg hidden) + B_Help: no plate. IconEmpty
  is a nearly opaque dark tile (opaque pixels average RGB 38/35/33, max 58), and the window behind it is the texture
  UnitInfoDetail_SkillInfo (BC3, 332x710, average RGB 11/27/29, no row plates drawn in it; decoded here). So an empty row on
  this panel is a dark tile on a dark window with no text, which reads as nothing. The base game's empty Equip rows and the
  Ride row of a unit with no mount look the same.
- The Stats page uses another row part, Common_Equip_MenuItem_SkillArts (a menu item with its own plate), so its empty slot
  is visible.
- Class rows: Solel's class section holds 6 skills: SID_魂の漲り Overflowing Soul and SID_神力の覚醒 Divine Awakening (Dagda's
  dragon skills, added to his 強制スキル by solel_dagda.py; Skill 種類 11 = class type, icon IconSkill_Enemy), SID_FW_ucls_ソレル
  Imperial Decree (his character-attached class ability), then The Trident's 所持スキル Combat Arts +3, Magic Heal +10 and
  White-Magic Zenith, in list order (unit +0x6F0: Person forced skills first). The panel's walk stops after 4 rows (Combat
  Arts +3). The Stats page's class callback (slot4.py, 0x1644590 stub) puts the 4th and every later class skill into the same
  4th row, so the last one, White-Magic Zenith, stays there. Magic Heal +10 shows on neither screen.
- Not changed: making an empty personal row visible needs a new visual on this panel (a plate behind the rows, a placeholder
  text, or a different empty icon). Waiting for the owner's choice. Not seen in game: that the dark tile is there under Herald.

## Solel's Herald of the Games: learned, equippable ability at Lv 1 (owner 2026-12-03; untested)
- Owner: make Herald of the Games a learned, EQUIPPABLE ability instead of a personal one; learn level Lv 1 (owner's choice).
  Built like Lechner's Blink of an Eye (lechner_blink.py).
- p1rec/solel_herald_learn.py (backups p1rec/bak_soherald/, rebuilds Skill / Person / Growth from them):
  - Skill.bin SID_FW_Solel_herald = clone of SID_[e]FW_Solel_herald with 種類 1 (ability, as the game's Additional Intel
    SID_補足説明 it was built from), 習得優先 0, icon IconSkill_SID_助太刀 (its display row's). Only those two fields differ from
    the hidden row: same name / help (MSID_FW_SolHerald / MSID_H_FW_SolHerald, EN 2 lines of 41 / 30, CN unchanged), same
    付与効果スキル SID_[e]FW_Solel_herald[効果] (Hit+10 / Avo+10 for allies within 2 spaces).
  - Person.bin PID_ソレル 強制スキル: SID_[e]FW_Solel_herald and the display row SID_[e]FW_disp_Solel removed (no other Person
    had them; PID_SCXX_08_ソレル never did). The two Skill rows stay, unused.
  - Growth.bin LID_ソレル: new first row, Lv 1, SID_FW_Solel_herald (54 -> 55 rows, row id 5018 = highest + 1, rows
    renumbered). Every other learn row compared unchanged.
  - hidden_display_data.py: Solel's entry removed, so a hidden_display.py re-run leaves his forced list alone. Note: the old
    builder build_sl_data.py still lists the hidden row; re-running it would put it back.
- skill_tiers_fix.py run (no families split); check_class_abilities 849 rows, 0 problems; format_check 0 problems.
- Saves: p1rec/solel_herald_save.py adds SID_FW_Solel_herald to the learned pool of every PID_ソレル record and drops the old
  rows from any list. No save in the repo has a Solel record (dry run on in143, in205, out175, out205, c5_saves, save2_out,
  save_pair_out, bak_glsave), so no save was changed here. Run it on the PC's current saves after backing them up.
- Not verified: the game teaches Lv 1 learn rows when the unit is created; that holds for the base game's 59 Lv 1 personal
  rows, but no base-game Lv 1 row is a 種類 1 ability (the mod already has one: LID_マーズ SID_残心). His personal section now
  shows Divine Protection only.

## Unit-detail panel: empty extra personal rows collapse (owner 2026-12-03 choice "Collapse empty rows"; untested)
- Follows the investigation above: the panel's empty rows can't be seen, so the owner chose to hide empty extra personal
  rows and let the class rows move up. The panel shows 1 to 3 personal rows: L_Person00 always (empty for a unit with no
  personal, as in the base game), L_Person01 / L_Person02 only when the walk filled them.
- p1rec/skillinfo_rows_code.py (in place; records in p1rec/bak_skillinfo/written.json, now 45 words): 0x15B1E64 'ldr x11,[sp,#8]'
  -> stub 0x15C7164. After the Person entry ([sp+8] == 0) it reads the walk's row counter [x29-0x18] (zeroed at 0x15B2110,
  counted by callback 0x15DFA50) and calls 0x1593C40(panel [sp], "L_Person01", count > 1) and (…, "L_Person02", count > 2),
  then goes on at 0x15B1E68 as the game. Pane names are its own strings at 0x15B2304 / 0x15C2984.
- From the code: 0x1593C40 finds the pane under the panel's root (0x15924E0) and sets pane flag bit 0 (visible, +0x58). The
  alignment's child test 0x56C520 returns "not laid out" for a pane without bit 0 in all its branches (0x56C724, 0x56C844,
  0x56CAD0, 0x56CADC), so hidden rows take no space. A row shown again for the next unit is set visible by the same call.
- Checks: no overlap with any IPS under out143 (all option folders); every bak_*/written.json record present; no overlaps in
  the base IPS; disassembly of the stub read back.
- Not verified in game: the help cursor still links Person00 -> Person01 -> Person02 -> Job00 by pane name; whether it skips a
  hidden row or stops on it is not known.
- Order: in-place script; re-run after any script that rebuilds the base IPS from an older backup.

## Orpheus: normal talk portrait in data form; AssetTable look cache (owner 2026-12-03; untested)
- Owner report: in Dagsion he has the data-form model but the normal portrait (orpheus_portrait.py's 容姿 = オルフェウス通信
  on row 6195 is in the built zips).
- Traced in code:
  - Talk face: 0x114DE20 reads the line's speaker (attribute 3, 0xA62E30) and face (attribute 5, 0xA631B0) and calls
    0x114DAA0. A face named in attribute 5 is used directly. Otherwise the keys are those of the person's unit (0x7EC460)
    when the unit pool holds one in any force (0x6EC700: force at +0x1B8 != 9), else the person's (0x7EE420), plus デモ (when
    [0x2273900] is set) and 拠点 / ダンジョン (0x11B68C0 returns 1 / 2; 0 in some states, then neither). 0x7ECE40 resolves
    them; the face is the 容姿情報 row it returns (result +0x150), field +0x20. Orpheus's Scout / GiftReaction / Meal / Serve
    lines name him in attribute 3 and leave attribute 5 empty, so his talk face comes from the AssetTable.
  - Hub model: 0xCC79A0 builds its keys the same way (unit keys when the pool has his unit, else person keys; plus 拠点 /
    ダンジョン / ダンジョンプレイヤー and the placement's asset flags) and uses the same resolver.
  - Map / battle portraits were not traced separately. Units go through 0x7EC460 (unit keys, including the army key:
    赤軍 / 黄軍 / 緑軍 for forces 1 / 2 / 3, 青軍 for any other force, 0x7F0580).
  - A row's 容姿 replaces the earlier one only when the row has one (0x7F1DBC-0x7F1DC8), so the last matching row with a
    容姿 wins, as orpheus_portrait.py assumed.
  - Cache: 0x7ECE40 hashes the sorted key list (FNV-1 64, 0x7ED3CC-0x7ED53C) and keeps the list of matched rows per hash
    (map at 0x2219E30). On a hit (0x7EE078) it re-applies the cached rows without testing their conditions. Conditions,
    including variables such as FW_オルフェウス電子, are tested only when an entry is built (indirect call 0x7ED758). The
    cache is emptied when the game mode changes (0x719020, block 0x7191C8-0x719314), by 0x7ECE40 itself once it holds
    0x1000 entries (0x7ED950 -> 0x7EDAA8), and by the AssetTableFile vtable methods 0x7EA740 / 0x7EBE60 (that these run
    on load is not verified).
  - The hub stub wrote FW_オルフェウス電子 with a plain store. The variable is not saved, so it is 0 after loading a save. A
    look of his resolved before the stub's first write stays cached under that key set until the next mode change, while a
    key set first resolved after the write (the model) gets the data form. This fits the report but is not proven; there
    was no runtime check.
- Change: p1rec/orpheus_roam_code.py (previous orpheus_roam_code.before_cacheclr.py; in place; records in
  p1rec/bak_orproam/written.json, now 295 words, stub still at 0x1706EA4).
  - The FW_オルフェウス電子 write (WV, 0x17791B0) now reads the old value and, when the value changes, calls CLR (0x178C62C).
  - CLR repeats 0x719020's prologue, sets w20 = 0 and branches to 0x7191C8, the game's own clear block. It returns through
    0x719020's epilogue (0x71904C, retab).
  - This happens only on a change: the first hub load after loading a save, and the first hub load after he joins.
- Checks:
  - The 279 earlier words are at the same addresses, plus 16 new ones, and every other IPS record is byte-identical.
  - No overlap with any of the 40 IPS files under out143. The patched disassembly was read back.
  - The clear block uses no stack slot or argument register and reads w20 only at its end (0x719318).
  - AssetTable is unchanged. FW_オルフェウス電子 is the only stub-written variable used in any AssetTable 条件 (both files).
  - Independent static review (separate agent): entry at 0x7191C8 safe (every register it reads is set in the block,
    except w20; all paths with w20 = 0 reach 0x71904C; pacibsp / retab at the same SP); WV correct; the cache claims
    confirmed, plus the 0x1000-entry clear above. Its inferred hazards: the stub must not run from inside 0x7ECE40 (it runs
    from hub placement); a change made elsewhere (e.g. a save load setting the variable back to 0) clears nothing unless the
    mode changes.
- Not verified in game:
  - That the cache was the cause.
  - His portrait in battle / on the map while he hasn't joined.
  - After he joins, the data form stays until the next hub load (the stub writes 0 then, and the change clears the cache).
- Order: in-place script; re-run after any script that rebuilds the base IPS from an older backup.

## Eishet riding pose: Iliana entries checked; no clean fix without a new row (owner 2026-12-03; investigation only)
- Owner: don't insert an AssetTable row; look at "Iliana" (イリアナ) entries for a way to split or gate her look / animation.
- Found (both GameData copies; vanilla and mod agree):
  - Variable.bin AID_イリアナ is a story variable: 初期値 0, 更新 3, 変化 2, 条件 [同期_日付_イシエトがイリアナを名乗り始めた].
    Profile.bin row 241 (条件 [AID_イリアナ]) switches her profile once it is set. Correction to mount_gate_fix.py's note
    ("leftover dev alias, used by no Person"): no Person has it, but it is a live story variable. Her row's 2nd group
    [AID_イシエト, AID_イリアナ] still never changes the match (it needs AID_イシエト, which the 1st group already matches).
  - 容姿情報 FID_イリアナ is her portrait / voice entry (row 2223's 容姿).
  - Named AssetTable rows with no 条件: イリアナ (3719), イベント：イリアナ-髪ジョイント (3856), イリアナ-斧 (5542), ルック確認_イリアナ
    (5749), plus CS_イリアナ / CS_イリアナ(オットーちゃん). The table's load loop skips a row that has a name and no 条件
    (0x7EA938-0x7EA944), so these are used by name only (events, look check) and never join a unit's match.
  - Her other conditional rows: 2224 [AID_イシエト_オットー有] (holds Otto, event set AE_103F), 2225 [AID_イシエト_霊体] (spirit
    colours, no 容姿), 2226 dragon form. None carries her normal look without the battle set, so none can supply her look
    on a mount if 2223 is gated.
  - AnimSet.bin: battle set イリアナ女斧 (row 379) and event set イリアナ人形有 (row 38). The battle sets are keyed by names
    such as 汎用女歩兵槍; their clips are '&' in 549 of 553 rows (generic rows included), so '&' is not a "personal set may
    override" marker. No AssetTable / Job / Person entry names an AnimSet row. No lever there.
- Conclusion: row 2223 carries both her look (body, hair, colours, 容姿) and AB_103FA_W#, and no existing row can take
  either part, so a data-only split needs a new row. Not changed.
- Options for the owner:
  1. Code, no new row: when the resolver applies a row whose アニメ is exactly [AB_103FA_W#] (0x7F1AC0), skip only the
     animation list unless the keys have SID_歩兵 and lack 重装移動 / 資格試験 (the game's lord-row test). Keys are part of
     the cache hash, so this is cache-safe. Where 0x7F1AC0 appends the アニメ list is not traced yet.
  2. Insert one row after 2223 holding AB_103FA_W# with the lord-row test (already rejected; needs row-number updates in
     make_exclude.py and the scripts with fixed row numbers).
  3. Leave it.

## Eishet riding pose: on-foot battle set gated in code (owner 2026-12-03; untested)
- Owner chose option 1 of the entry above (code, no new AssetTable row).
- p1rec/eishet_anim_gate_code.py (base IPS, in place; records in p1rec/bak_gateeishet/written.json, 82 words; first-run
  IPS backup p1rec/bak_gateeishet/base.ips). No data file changes.
- What it does: when the look resolver applies a row whose アニメ list is exactly [AB_103FA_W#] (in both AssetTables only
  row 2223, Eishet's, asserted by content, so row renumbering cannot point it at another unit), the animation list is
  skipped unless the look keys have SID_歩兵 and have neither 重装移動 nor 資格試験. Her look (body, hair, colours,
  容姿) still comes from row 2223 in every context; on a mount / flier / armour class her battle set falls back to the
  class's generic rows, as for Solel / Lyrah / Gladius / Maria (mount_gate_fix.py). The test leaves out デフォルト衣装
  (mount_gate_fix.py has it) because row 2223 never had it and the owner's option named only the three keys.
- Traced in code:
  - 0x7F1AC0 (one row into the result): 0x7F21A4 'ldrb w8,[x22,#0x14b]' / 'str x22,[sp,#8]' / 'cmp w8,#1' /
    'b.ne 0x7F2354' guards the アニメ part; 0x7F21B4-0x7F2350 append the row's animation strings to result+0x68;
    0x7F2354 goes on to the next part. Flag 0x14b is built at 0x7F5514-0x7F5528 from the row's u16 at +0x80 (アニメ
    count; schema field 11 at row offset 0x80, string-pointer array at +0x88).
  - 0x7F1AC0's only callers are in the resolver 0x7ECE40 (0x7ED774 after the condition test, 0x7EDFB4 the default row,
    0x7EE0BC cache hit). The keys are part of the cache hash, so a cached result gives the same answer.
  - Key test: the condition atoms are hashed with 0x7AC700 (FNV-1 64 of the UTF-8 text; 0 -> ~0) and '!' atoms go to the
    negative list (0x7F420C-0x7F4244); the test looks them up in the key set [0x2219db0] (bucket = hash & 0xfff, node
    {hash, next}; 0x7F726C-0x7F7290). The stub does the same lookup inline with the hashes of SID_歩兵 / 重装移動 /
    資格試験.
- Patch: 0x7F21A4 -> b stub (0x18C1E84). The stub repeats the game's flag test; if the row is the gated one and the keys
  fail, it goes to 0x7F2354 (skip), else to 0x7F21B4 (the game's path); x22 is stored to [sp+8] on every path, as the
  replaced 'str' did. Registers: w8 as the game (rewritten at both continuations before any read), x16/x17 (unused in
  0x7F1AC0), x13-x15 saved on the stack and restored before either exit. No calls.
- Checks: the script asserts the vanilla words at the hook, both continuations, the flag build, the key test and the
  hash function, and the row content in both AssetTables. IPS diff against the backup: 82 new words, no existing record
  changed; no overlap with the other 39 IPS files under out143; a second run gives a byte-identical IPS.
  package.sh release: 4 x "problems [] 0", exit 0.
- Not checked in game: that she now uses the generic riding set on mounts and still her own set on foot; whether a class
  without SID_歩兵 but on foot (if any is open to her) now loses her own set as the lord rows do.
- Order: in-place script. Re-run after any script that rebuilds the base IPS from an older backup (roam_switch_code.py,
  cd_equip_code.py, eshmel_look_code.py...), with the other in-place code scripts.

## NG+: no level requirement for class certification exams (owner 2026-12-03; untested)
- Found (code): every reader of the exam / class level requirement takes the class rank byte (job +0x31), looks up the rank
  table 0x1B70CC0 (rank 1-5 -> registry 0x23-0x27) and reads the variable's current value (+0x20) through 0x9B0840 /
  0x65CD00: 0x676B50 (used by the exam rate 0x96A5EC: rate from required level - unit level through 試験_不足レベル減衰),
  0x6E68A0 (class list builder; callers 0x6D30CC, 0x6D7C44, 0x6D8BF8, 0x6D8E0C, 0x6D9D20, 0x6DA024, 0x6DA330) and 0x15BBBF4
  (UI). The registry names (0x9B0C6C-0x9B0CE4) are 兵種_レベル_下級 / 中級 / 上級 / 最上 / 神将, Variable.bin 初期値
  5 / 20 / 35 / 45 / 0 (mod = vanilla).
- p1rec/orpheus_roam_code.py (previous orpheus_roam_code.before_examlv.py; in place; records in bak_orproam/written.json,
  now 353 words): at every hub load the NG+ part of the stub writes the five variables: NG+ active (FW_周回 test) -> 1
  (神将 stays 0), otherwise the Variable.bin 初期値 (read by the script), so a save that leaves NG+ gets the normal levels
  back at its next hub load. The script asserts the rank table 0x1B70CC0 = 0x23..0x27.
- Checks: stub words disassembled (5 writes, hashes = FNV-1 64 of the names, through the stub's raw writer WN); IPS diff
  against the previous build: only bak_orproam records changed / added (198 moved by the re-layout, 58 new), no other
  record touched, no overlap with the other 39 IPS files, second run byte-identical. package.sh release: 4 x
  "problems [] 0", exit 0.
- The same variables are the level requirement the class list uses for class changes (0x6E68A0), so in NG+ that requirement
  goes too. Not verified: whether the game also reads them before the first hub load of a chapter (the values are written
  only at hub load); how the exam screen shows "Lv 1"; licenses are still needed (the vendor's Intermediate row is from
  chapter 6, Advanced from chapter 10, Master in NG+ from the start, master_cert_ng.py).
- Order: in-place script; re-run after any script that rebuilds the base IPS from an older backup.

## More catch-up EXP for low-level units (owner 2026-12-03, chose "Both curves"; untested)
- Found (code + data): the EXP routine 0x8050D0 multiplies each EXP event by two Growth.bin 経験補正 curves, looked up by
  name (registered at 0x7EA100; curve lookup 0x7E0280 = last row whose 値 <= x, column by difficulty; x below the first
  row gives 0):
  - 通常攻撃_レベル差補正 -> EID_レベル差補正 at x = opponent level - unit level (0x805160 / 0x7E0264);
  - 通常攻撃_自レベル補正 -> EID_自レベル補正 at x = unit level, clamped 1-99 (0x7E0510, in the base-EXP function 0x7E0430).
  Each is capped at 500 in 0x8050D0 (0x8051B0, 0x805168). The 補助魔法 / 補助スキル curve names (EID_補正無し /
  EID_自レベル補正) are registered but no reader of their globals was found apart from the registration.
  Mod = vanilla before this change.
- p1rec/catchup_exp.py (backup p1rec/Growth.before_catchup.bin; in place, values only):
  - EID_レベル差補正 rows +1..+20: 100 + 20 per level (was +10 per level): 120 % at +1 .. 500 % at +20 and above
    (was 300 % at +20). Rows -5..0 unchanged (1 / 20 / 30 / 40 / 50 / 100).
  - EID_自レベル補正 rows Lv 1-21: 300 % at Lv 1, -10 per level, 100 % at Lv 21 (was 150 % at Lv 1 .. 100 % at Lv 11-12,
    95 % at Lv 21). Rows Lv 22-99 unchanged.
  - All three difficulty columns the same, as before; Growth.bin is shared by all four packs.
- Checks: decoded diff against the backup: same size, pointers and labels; only those rows' value cells differ (123 cells);
  second run byte-identical; package.sh release 4 x "problems [] 0", exit 0; all four zips carry the new Growth.bin.
- Not verified in game: the EXP numbers shown after a fight. The other EXP factors (経験_通常補正率 etc., boss / damage
  rates, the 控え補正 for reserves) are unchanged.
- Order: re-run after any script that rewrites Growth.bin from an older backup (solel_herald_learn.py, add_tier_rows.py...).

## NG+: Beginner / Intermediate / Advanced Licenses from the start (owner 2026-12-03, chose "Yes, all from start"; untested)
- Owner asked whether the certification vendor was fixed. State before: 帝都ダグシオン_手形屋 Part 1 rows Beginner
  ['1部','4章以降'], Intermediate ['1部','6章以降'], Advanced and Master ['1部','10章以降']; NG+ Master row
  ['1部','FW_周回','9章以前'] from master_cert_ng.py (2026-12-02, not yet tested in game).
- p1rec/cert_licenses_ng.py (backup p1rec/Item.before_certng.bin): three rows added at the end of 帝都ダグシオン_手形屋,
  copies of the normal Part 1 rows (same stock / restock: 5/3, 3/2, 2/1) with 販売条件 ['1部','FW_周回','3章以前'] /
  ['1部','FW_周回','5章以前'] / ['1部','FW_周回','9章以前']; from the chapter where the normal row starts, that row takes
  over. The copied Beginner row's 名前 (MID_Shop_Bill, the shop name the first row carries) is cleared. New row ids =
  highest id in all shops + 1..3. Existing rows identical; the other 202 shops unchanged; second run "already present".
- The N章以前 keys are the game's own (main.mem strings 0章以前-13章以前; vanilla Item.bin shop rows use 5章以前 / 9章以前 /
  10章以前). 3章以前 is in that list but not used by any vanilla table.
- Not verified in game: the vendor in NG+ chapters 1-9 (FW_周回 is written at hub load, orpheus_roam_code.py).

## NG+ chapter 5: vendor sells only Beginner Licenses (user report via owner 2026-12-03; investigation only, no change)
- The baseline / v1.6 Item.bin (commit b86c544) already has the NG+ Master License row ['1部','FW_周回','9章以前'];
  Intermediate is ['1部','6章以降'] and Advanced ['1部','10章以降'] there (NG+ rows for those only since 54f1424).
  So at chapter 5 a v1.6 player gets Beginner only, plus Master only when FW_周回 = 1.
- Shop conditions, checked in code (0x8B1DA0, per item's rows): each atom is looked up in the variable store
  (0x65CD00, the same store where 0x82C690 registers 1部 / N章以前 / N章以降 as computed entries) and its getter is
  called; an atom with no variable counts as true. Evaluated when the function runs, not cached in the data.
- FW_周回 is written by the hub placement stub (orpheus_roam_code.py) = Elite Enemies boon owned and on AND Clear Data
  Carry-Over boon owned and on AND a non-empty route-clear roster (slots 1-9). With FW_周回 = 0 the user sees exactly
  the report. Not checked: the user's save (boons, roster, FW_周回), the user's build. Asked for the save.

## User's NG+ save: why the vendor had no NG+ rows; boss extra HP stock clears early (owner 2026-12-03; investigation only)
- User save set (73 files, Dietrich route NG+, latest Auto / Chapter_Dit_1_5; read in its own scratch folder, not kept in the
  repo). Variables (flag store, name = FNV-1 64 low 32 bits): Elite boon 因果報酬_レベル_3章以降 = 1, Carry-Over boon
  因果報酬_レベル_4章以降 = 1, both 状態 at default; 兵種_許可_最上 / 兵種_表示_最上 = 1 in the ch 5 saves, absent in
  Chapter_Dit_1_4: the NG+ test of orpheus_roam_code.py first passed between those saves. FW_周回 / FW_非周回 /
  FW_オルフェウス電子: absent in all 72 saves.
- Variable.bin sections vs saves: no variable of section MS限定 (0 of 447, game rows included) is in any of the 72 saves;
  限定 371/462, 状況 161/234, 共有 97/136, 日時 107/107, ゲーム 0/420. So the mod's FW_ variables (all in MS限定) and the
  exam level variables 兵種_レベル_* (ゲーム) are not saved: after a load they are at their defaults until the hub stub
  writes them again (it runs inside the random free-roam placement, 0xFB6950).
- Shop stock, code: chapter change 0x7183FC -> 0x8AADC0 walks every shop; for each item whose rows have one passing row it
  runs the restock 0x8B1DA0, which writes the item's sold counter (a variable, low 7 bits) with 0x719980. The buy side
  0x8A9F20 (from the shop menu 0x1734420 / 0x1737060) returns sum of 在庫数 of the rows passing now - sold, -1 when none
  pass. Row conditions in both: variable store lookup 0x65CD00, missing variable = true. So the NG+ rows count only when
  FW_周回 = 1 at that moment; after a save load (or before the stub runs) it is 0 and the vendor shows the normal stock.
- Boss HP stock (subagent static trace, vanilla code): current stock u8 unit +0x1F0, max +0x1F1. The skill recompute
  0x6C6CC0 sets max = highest 値 of 効果 11 skills (0x855620) and moves current by the change; 0x6D3E40 sets current = max.
  In the builder 0x6D7A80 the mod's POST (inside init at 0x6D7C68) runs before 0x6C60F0 (0x6D7D6C), 0x6D3E40 (0x6D8350) and
  0x6C6CC0 (0x6D8368), so statically the added stock is counted. Death = HP 0 and current 0 everywhere checked; the HP-0
  sequence 0x7723E0 consumes one stock. Map script API UnitGetHpStock returns current +0x1F0 (0x1199260). Benditz =
  PID_SC11_06_ベンディッツ (Dispos SC11_06), vanilla stock 1, NG+ target 2. Cause of "3 pips, cleared after 2" not found:
  open candidates are the map script (vanilla Script/bmap not in the repo), the link-unit group code (0xE8EA74-0xE8EA98
  forces current to the group's stored count) and spawn paths other than 0x6D7A80. Side finding: ADDSK calls 0x8535A0
  directly, so the +0x550 cached masks (+0x5A0/+0x5A4/+0x5A8) are not refreshed; the game's own 0x6CC220 does that.

## NG+ switch FW_周回 is saved now (owner 2026-12-03, chose "Make FW_周回 saved"; untested)
- Cause (entry above): FW_周回 was in Variable.bin section MS限定, which the save does not keep, so after a load the vendor's
  NG+ rows (restock 0x8B1DA0 at chapter change, stock check 0x8A9F20) saw 0 until the hub stub ran again.
- p1rec/var_ng_saved.py (backup p1rec/Variable.before_ngsaved.bin; based on var_ms_fix.py): FW_周回 moved into section 状況
  (where the saved 兵種_許可_最上 is), behind 進行_容姿変化_同期_イシュマールがフードの姿 (1733) with the unused number 1734;
  checked: every game row same order, number and section as in the game's file; numbers rising and unique; highest number
  unchanged; row content unchanged; second run "already in 状況". Code finds it by name hash (hub stub, shop rows, hub rows).
- FW_非周回, FW_オルフェウス電子 and the later FW_ rows stay in MS限定 (not saved, rewritten by the hub stub / per map).
  Noted, not changed: FW_マーズ竜化 / 竜化済 / 誘引I / 誘引T have numbers 2754-2757, above every game row (2753), the state
  var_ms_fix.py fixed for the first three FW_ rows.
- Existing saves have no FW_周回 stored (= 0) until the first hub stub run after updating; from then on it is kept.
- Not verified in game: that a chapter save now restores FW_周回 (based on the section statistics of the user's 72 saves,
  not on the save writer, whose section filter 0x83BFE0 was not traced). Order: re-run after any script that rewrites
  Variable.bin from an older backup (var_ms_fix.py, var_id_fix.py, mars_dragon_data.py, ...).

## NG+ exam levels read the saved switch in code (owner 2026-12-03, chose "Yes, in code"; untested)
- 兵種_レベル_* are in section ゲーム, not saved (user's saves: 0 of 420), so the hub-load write (orpheus_roam_code.py) was
  lost after a load until the stub ran again.
- p1rec/exam_lv_code.py (base IPS, in place, 68 words, records p1rec/bak_examlv/written.json, IPS backup base.ips): the
  three reads of the level value (0x676BA0 in 0x676B50, 0x6E6A58 in 0x6E68A0, 0x15BBC34 in 0x15BB540; the readers of the rank
  table 0x1B70CC0) go through CAP (0x18CE284): FW_周回 = 1 (now saved, var_ng_saved.py) -> min(value, 1), else unchanged.
  CAP saves / restores x0-x18 and x29 / x30; x16 / x17 unused in the three functions; each saves x30 in its frame. The
  hub-load writes stay (same result).
- Checks: words disassembled (site stubs, CAP, key = FNV-1 64 of FW_周回 = 0x94AABBA175749237); IPS diff: 68 new words, no
  other record changed; no overlap with the other 39 IPS files; second run byte-identical; package.sh release 4 x
  "problems [] 0", exit 0; all four zips carry the new Variable.bin and base IPS.
- Not verified in game. Order: in-place script; re-run after any script that rebuilds the base IPS from an older backup.

## NG+ Part 1: master / divine exams no longer locked to Part 3 (owner 2026-12-03 screenshot; untested)
- Owner (NG+ Part 1, Dietrich Lv 65, Master Exam): the panel shows "Ideal Lv 1" (exam level change working) but
  "Salvation Arc" in red, the exams are still gated, and the model preview is empty on the exam and reclass screens.
  The Master License vendor fix works (Master License 5/1).
- Found (code): the class status function 0x96A7C0 (about 30 callers in the exam / reclass menus, e.g. 0x16E98B0, 0x16ED440,
  0x16EE230) sets status bit 4 (locked) for rank 4 / 5 classes (Job +0x31 & 0xFE == 4) whenever Part ([[0x220AB10]+0x3C])
  != 3 (0x96A954 / 0x96A958); only in Part 3 does it read the permission variable (table 0x1B70CD4, registry 0x21 / 0x22 =
  兵種_許可_最上 / 神将, which the NG+ stub sets) and lock when it is 0. class_perm_part_code.py (12-02) had removed the same
  Part test only in the highest-rank function 0x96C4D0.
- p1rec/class_perm_part_code.py (previous class_perm_part_code.before_lockflag.py; base IPS, now 3 records):
  0x96A958 'b.eq 0x96A964' -> 'b 0x96A964': the permission variable decides in every Part. Outside NG+ both variables are
  0 in Parts 1-2, so those classes stay locked there as in the game. IPS diff: 1 added word, nothing else; no overlap with the
  option-folder IPS files. package.sh release 4 x "problems [] 0", exit 0.
- Model preview: the reclass item refresh already sends rank 4 / 5 to the Part 3 preview builder 0x15BA6C0 in every Part
  (classchange_preview_code.py); no bit-4 test was found in the menu code 0x16E8000-0x16F2000. Whether the preview needed
  the lock bit cleared is NOT verified; if it is still empty in game, the next step is to trace 0x15BA6C0 / 0x15BA580.

## NG+ Part 1: exam panel no longer shows "Salvation Arc" for unlocked master / divine classes (owner 2026-12-03; untested)
- Owner screenshot after the 0x96A958 fix: the master exam is unlocked (Battlemaster selectable, 100 %), but the panel still
  shows "Ideal Lv 1  Salvation Arc" in red.
- Code 0x16F0CD0-0x16F0D60 (the 'level' part of the exam / class info panel; this is the "Level text check 0x16F0D08
  (LvOn / LvOnPart1_2)" left unchanged on 12-01): Part 3 -> animation LvOff (0x1B1D2D8); other Parts with rank 4 / 5
  (+0x60 & 0xFE == 4) -> LvOnPart1_2 (0x1B02118, the part-requirement label); other ranks -> 0x16F0DA0 (LvOn + a lookup).
- p1rec/exam_partlabel_code.py (base IPS, in place, 25 words, records p1rec/bak_partlabel/written.json, IPS backup base.ips):
  0x16F0D30 -> stub 0x18DA464: reads the rank's permission variable as 0x96A964-0x96A9A8 does (table 0x1B70CD4 -> 0x9B0840
  -> 0x65CD00, value +0x20); set (NG+: 兵種_許可_最上 / 神将) -> LvOff as in Part 3; not set -> LvOnPart1_2 (the game's).
  Registers after the return point 0x16F0D38: only x19-x21 / x0-x1 / x8-x10 (x10 written first) and the epilogue, so
  the stub's calls are safe. IPS diff: 25 new words, nothing else; no overlap; second run identical; package.sh 4 x
  "problems [] 0", exit 0.
- Not verified in game: what LvOff shows in Part 1 (in Part 3 it is the panel without the part label).

## One pack with switches, step 1: boons Original Outfits / Original Difficulty (owner 2026-12-03; data only, no effect yet)
- Owner: consolidate the 4 packs, switch outfits and difficulty changes in game. Decisions (2026-12-03): growths stay the
  mod's in both modes; Hard Enemies +10 Levels follows the Difficulty switch (folder goes); outfits: AssetTable rows OK,
  class-change list stays as now (all classes) in both modes, only looks switch; build everything. Design and traces:
  design/pack_switch_design.md (static analysis).
- p1rec/switch_boons.py (backups p1rec/bak_switchboons/; based on carry_boon.py): Reward.bin 因果報酬 rows 84 / 85 =
  copies of the Carry-Over row (one level, cost 0), kind 65 key 5章以降 'Original Outfits' and kind 66 key 6章以降
  'Original Difficulty', listed after Clear Data Carry-Over (recruit rows follow unchanged, 86-114). Switch ON =
  因果報酬_レベル_N >= 1 and 因果報酬_状態_N != 1. Achievement.msbt USen / CNzh names and help (3 lines, <= 55 / 24).
  Every other Reward row unchanged. The hooks that read the switches follow in the next steps; until then the rows do nothing.

## One pack with switches, step 2: Original Difficulty selects the no-difficulty maps; Hard +10 follows it (owner 2026-12-03; untested)
- p1rec/fwsw.py: shared switch reader for the hooks (boon ON = 因果報酬_レベル_<key> >= 1 and 因果報酬_状態_<key> != 1;
  result in w16, every other register kept).
- p1rec/pack_switch_dispos_code.py (base IPS, in place, 114 words, records p1rec/bak_pswdispos/written.json, IPS backup
  base.ips). Checked in code: the map-file loader 0x6BAFE0 (callers 0x7266AC, 0x865B90, 0x16DA000) builds
  'GameData/Dispos/' (0x1B080A2) + name + '.bin' and loads it with 0x66CC80 (empty result list = not found).
  - 0x6BB14C -> DA: Original Difficulty ON -> prefix 'GameData/DispoN/' (data in a padding gap, 0x15D4564).
  - 0x6BB24C -> DB: if the result is empty and byte 15 of the path is 'N', it becomes 's' and the load runs again, so
    maps without a DispoN file load the normal file. No Dispos _P0 / _2nd variant files exist (vanilla or mod).
  - Hard +10 (was the option folder): 0x6D8544 / 0x6D93E4 -> +5 on the Hard level bonus only while Original Difficulty is
    OFF, i.e. Hard is +10 levels by default now (owner: tied to the Difficulty switch). Folder 'Hard Enemies +10 Levels'
    removed from the tree (it patched the same two words).
  - x16 unused in 0x6BAFE0; at the +10 return points the code calls 0x6D8F40 at once. Stub words disassembled; IPS diff 114
    new words, nothing else; only overlap was the removed folder; second run identical.
- p1rec/pack_switch_dispos_data.py <with-diff tree> <no-diff tree>: romfs GameData/DispoN/ = 105 changed files (no-difficulty
  version) + 17 files make_nodiff.py drops (base copies from gd/x) = 122 files, 2.6 MB; the 41 identical files are not
  copied (fallback). Generated from the current nodiff/w tree; package.sh will regenerate it (step 7e).
- Not verified in game: the redirect and fallback (also suspended maps, battle hint preview), that the switch is readable at
  map load. README still describes the old folder and packs (rewritten in the packaging step).

## One pack with switches, step 3: Original Difficulty and the Hard buff / enemy class skills (owner 2026-12-03; untested)
- p1rec/pack_switch_hard_data.py (backups p1rec/bak_pswhard/): Skill.bin new row SID_FW_難易度_強化 (row 3696, skill
  number 3865, before the pad row; see the correction below) = the mod's Hard buff (HP x1.5, Str / Mag / Def / Res x1.25, Dex / Spd x1.2, no learn-with skill);
  SID_難易度_強化 back to the base game's values (x1.0, 同時習得 SID_内部命中＋３０; equal to the vanilla and no-difficulty
  rows). Job.bin 敵軍スキル: the SID_難易度_強化 entry in all 137 lists -> SID_FW_難易度_強化; every other cell unchanged.
- Checked in code: the Job row builder 0x677F8C makes the class skill sets at [job+0x18]: +0x0 = 所持 + 属性 skills,
  +0x60 = +0x0 + 味方スキル, +0xC0 = +0x0 + 敵軍スキル (0x678358-0x678650); armies 1 / 2 use +0xC0. The base game's
  敵軍スキル lists are empty, so there +0xC0 equals +0x0.
- p1rec/pack_switch_hard_code.py (base IPS, in place, 169 words, records p1rec/bak_pswhardc/written.json):
  - the five +0xC0 picks (0x6C6DA8, 0x6C7034, 0x7418F8, 0x757D18, 0x851228) use +0x0 while Original Difficulty is on;
  - the Hard grant 0x6D85D8 gives SID_FW_難易度_強化 (found by name hash in the Skill table, as elite_code.py does) while it
    is off, the game's SID_難易度_強化 (now base values) while it is on.
  - Checks: x16 free at every site, next instruction flag-independent; stubs disassembled; IPS diff 169 new words only; no
    overlap; second run identical.
- p1rec/fwsw.py: make_gaps2() places code in the 5- and 6-word padding gaps too (only about 59 free 7-word gaps were left).
- Effect with the switch off is unchanged from before (same multipliers, same lists, the skill row renamed). Not verified in
  game. Order: run pack_switch_hard_data.py again after any script that rewrites Skill.bin / Job.bin from an older backup.
- Correction (same day): the first commit of this step (a4220b9) failed the package build: check_class_abilities.py needs
  the pad row SID_[e]FW_zz_exclpad last with the highest skill number, and the new row had been appended behind it. The data
  script now runs skill_tiers_fix.py and check_class_abilities.py itself: the new row is row 3696 / number 3865, the pad
  row 3697 / 3866; no other row's number or cells changed (checked against the backup). The code finds the row by name, so
  the index change needs no code change. package.sh release: 4 x "problems [] 0", exit 0.

## One pack with switches, step 4: Original Outfits (code + package-time merge script) (owner 2026-12-03; untested)
- p1rec/pack_switch_outfit_code.py (base IPS, in place, 228 words, records p1rec/bak_pswoutc/written.json):
  - Look keys: 0x7F0E08 (last 'bl 0x7F7860' of the global key builder 0x7F0920) -> KS: runs that call, then adds the key FWSW
    while Original Outfits is OFF and FWTS while it is OFF or Part == 3, with the game's insertion sequence (0x7F0980-0x7F0A20).
  - デフォルト衣装: 0x7F01A4 in the person look keys 0x7EFCC4 -> DF: while the switch is ON (and the vector is not the Part > 3
    one) the base-game class list stored after a sentinel in the raw Person list decides, testing each class and its linked
    class [job+0x58] as the loader 0x687740 does; else the game's code (the 137-class lists, as now).
  - Checks: words disassembled (KS / AK / DF paths, hashes FWSW 0xEDC12D7E457A0B42, FWTS 0xEDC1267E4579FF63); IPS diff 228 new
    words only; no overlap; second run identical. On the current (unmerged) tables both hooks change nothing.
- p1rec/pack_switch_outfit_data.py <W tree> <N tree> <out tree> (run at package time; out143 stays the with-outfits source):
  merged AssetTable from the no-outfits table: 5953 equal rows; 234 rows only 条件 differ and 3部 -> FWTS / !3部 -> !FWTS
  reproduces both packs; 6 rows (Maria 2227 / 2228 / 2230, Castor 2245 / 2246 / 2248; 0-based) get a W copy with FWSW right
  after the N row with !FWSW (6 new rows, new ids); N's 4 extra rows get !FWSW; the 4 name-only Castor rows (3727, 5554,
  5639, 5893 incl. the cutscene look CS_カストール) keep the with-outfits armour in both modes. 6207 rows; the script checks
  every row against W (switch off) and N (switch on). Person: 1050 lists = mod list + sentinel + base list (decoded back).
- Class-change list: the 137-class lists stay, so every class stays selectable in both modes (owner's choice).
- package.sh release (4 packs, unchanged packaging): 4 x "problems [] 0", exit 0. Single-pack packaging follows (7e).

## One pack with switches, step 5: Original Difficulty and skirmish members / Person 難易度差分 (owner 2026-12-03; untested)
- Static trace by a read-only subagent; sites, data facts and registers re-checked here (asserted by the scripts).
- p1rec/pack_switch_gmap_data.py (backup p1rec/Gmap.before_pswgmap.bin): Gmap.bin 勢力 メンバー = base list + extra entries
  in 189 rows (nothing else in Gmap.bin differs from the no-difficulty / base file). The base count (4 / 5 / 6) goes into the
  row's padding byte +0x21 (zero in all 221 rows before; only those 189 bytes change).
- p1rec/pack_switch_diffrows_code.py (base IPS, in place, 121 words, records p1rec/bak_pswdrow/written.json):
  - 0x9A3948 (force unit build 0x9A38E0: one unit per メンバー entry, in order, list's own count) -> count = min(count, base
    count byte) while Original Difficulty is on. Forces already saved are not rebuilt.
  - Person 難易度差分: the 54 extra links all point to DID_FW_Hard_* rows (indices 83-88, after every base row); the base
    game's rows have identical groups 0 / 1 / 2 and the mod changed only groups 1 / 2 of 17 rows. At the five readers
    (0x6C750C, 0x7BC824, 0x16FF718, 0x16FF820, 0x1707658) the loaded link goes through COM while the switch is on: a link to
    a row >= 83 reads as null (class fallback, as in the base game), any other row is read through group 0. This gives the
    no-difficulty pack's skills / barrier items / latent skills for these units.
  - Checks: x9 / x10 / x16 / x17 written before use after each site, x30 saved by each function; IPS diff 121 new words only;
    no overlap; second run identical; package.sh release 4 x "problems [] 0", exit 0.
- Not verified: that the game keeps the Gmap padding byte and the 難易度差分 row index (+0x10) in memory as in the file
  (inferred from the in-place loader); the three other Gmap list readers (0x135B720, 0x135C758, 0x135D1D8) are not clamped
  (the extra entries only repeat persons already in each list). Units' skills in Original Difficulty follow the base game
  (abilities change only in that mode, as the owner's switch asks).

## One pack with switches, step 6: single-pack packaging and README (owner 2026-12-03; untested in game)
- p1rec/package.sh (previous package.before_onepack.sh, the 4-zip build): builds the no-outfits and no-difficulty trees as
  inputs only, then /home/claude/onepack/ = source tree without the folders 'Timeskip looks in Part 1' and 'Hard Enemies +10
  Levels' + GameData/DispoN (pack_switch_dispos_data.py) + merged AssetTable.bin / Person.bin (pack_switch_outfit_data.py,
  checked row by row against both outfit packs), class-ability and format checks on it, and zips one file
  'Tinkys FW Overhaul v1.6.zip'. GameData/DispoN is no longer kept in the source tree (generated). .gitignore: /onepack/.
- Result: 4 x "problems [] 0" (source, no-outfits, no-difficulty, single pack), exit 0; zip 603 entries, 38 option folders,
  DispoN 122 files; AssetTable 6207 rows, Person 1050 lists with the base list.
- README: 'Four versions' replaced by the two switches (where they are, what each turns off, growth rates stay the mod's,
  delete the old two folders); Hard level bonus +10 by default; the two folders removed from the optional-patch table.
- HANDOFF.md build section updated. Growth rates are not switched (owner's choice).
- Not verified in game: everything in steps 1-6 (switch toggling and persistence, look keys, map redirect, gates).

## Class change / exam screens: 3D preview model for master / divine classes in Parts 1-2 (owner 2026-12-03; untested)
- Owner: in Parts 1-2 the preview model is missing on the class change and exam screens.
- Found (read-only trace, re-checked): the four 12-01 nops (classchange_preview_code.py) only changed the 2D panel
  (0x15BA6C0 / 0x15BC850 / 0x15BC580 fill the layout: L_JobIcon, L_Class, stats, skills). The 3D model is shown by the
  ClassExaminer scene (used by ClassChangeJobMenu and ProcClassTrialJobMenu): 0x149BF30 sets the character object's visible
  byte ([x19+8]+0x121) to 0 when the status (0x96A7C0) gives (flags & 0xBC1) == 0x100, and to 0 for rank 4 / 5 classes
  unless Part == 3 (0x149C0BC 'b.ne 0x149C084'); else 1.
- p1rec/classchange_preview_code.py (previous classchange_preview_code.before_model.py; base IPS, in place, now 5 records):
  0x149C0BC -> nop: ranks 4 / 5 get 1 in every Part, as in Part 3. The status hide case is unchanged. IPS diff: 1 added word;
  no overlap. package.sh release: 4 x "problems [] 0", exit 0.
- Not verified: that byte 0x121 means 'drawn' (inferred from its readers) and that the normal model build then works for
  master classes in Parts 1-2. Classes of other ranks never took this hide path; if they are also empty in game, that has
  another cause.

## Per-unit outfit choice: class / own / own Part 1-2 / own Part 3 (owner 2026-12-03; untested)
- Owner: each unit picks its look among class outfit, default outfit Part 1-2, default outfit Part 3, and any model of that
  unit; choose on the class / exam screen; cutscenes keep the game's looks; build the cycle now, alternate looks later from
  the owner's list. Design: design/outfit_toggle_design.md (read-only trace).
- Found (code): the game saves a per-person variable 衣装_<name> (hash at person ext+0x570, Person loader 0x687A30): 0 auto,
  1 class outfit (key 兵種優先, no デフォルト衣装), 2 own outfit (固有優先 + デフォルト衣装) (0x7EFF6C-0x7F0160); its button is
  in ProcClassExaminerScene (class change and exam): enable query 0x14962C0, toggle 0x149D7BC-0x149D888 (1 <-> 2), both
  behind availability bits from 0xA10B50.
- p1rec/outfit_cycle_code.py (base IPS, in place, 220 words, records p1rec/bak_ocycle/written.json):
  - values 3 (own outfit, Part 1-2 look) and 4 (own outfit, Part 3 look) take the value-2 path (0x7EFFB8);
  - 0x7F0164: per-person key FWT3 = v == 4, or v != 3 and (Original Outfits OFF or Part == 3); v counts as 0 without the
    variable or with 衣装_着せ替え無効 set (as the game's block); while an event runs ([0x2273900], the game's test before
    adding デモ) v 3 / 4 count as 2, so cutscenes keep the game's looks (inferred that 3D cutscenes set it);
  - button: enabled for every person with a 衣装 variable (0x14962F4, 0x149D828 no longer need the availability bits);
    cycle 1 -> 2 -> 3 -> 4 -> 1 (0x149D858); 0 keeps the game's first step.
  - Checks: words disassembled; IPS diff 220 new words only; no overlap; second run identical.
- p1rec/pack_switch_outfit_data.py (previous pack_switch_outfit_data.before_fwt3.py): the 234 converted rows test FWT3 instead
  of FWTS (the global key KS still adds FWTS, now unused). Values 0-2 behave as before (same rule); checks pass.
- design/alt_looks_candidates.md: 132 existing look variants for 68 characters, for the owner to pick (values 5+ not built).
- package.sh release: 4 x "problems [] 0", exit 0.
- Not verified in game: the cycle, the looks per value (Part 3 per-character class rows keyed by 3部 are unchanged and can
  still win in Part 3 over value 3), what 0x96BE30 (writes 衣装 = 0; callers 0x717EB0, 0x8BFFB8, ...) resets, the event flag
  in cutscenes, the button label (shows the game's text).

## Per-unit outfit choice: value 5 = the owner's alternate look for 17 characters (owner 2026-12-03; untested)
- Owner's picks (design/alt_looks_candidates_en.md): Dietrich no cloak, Theodora one arm, Leda dressed up, Orchel disguise,
  Eshmel hood, Lyrah Raksha, Maria Martilla, Castor knight, Gladius Gurjin, Benditz no eyepatch, Olympia / Sirocco /
  Buccaneer / Mu dressed up, Tahounia body double, Fiana Fatima, Majide with cloak; Cai none (red eyes is a story flag).
  Eishet 'Iliana' not built: AID_イリアナ is only an extra alternative of her normal look row 2223 (same model).
- p1rec/outfit_alt_data.py (package-time, after pack_switch_outfit_data.py; package.sh updated): every alternative holding
  the picked variant tag gets a copy with the tag -> FWALT and the character's own AID present (added for Theodora's 3 weapon
  rows; Lyrah's copies of the story Raksha rows 2214-2216 use AID_FW_ライラー). 41 rows, 41 alternatives, no new rows;
  existing alternatives unchanged (checked).
- p1rec/outfit_cycle_code.py (previous outfit_cycle_code.before_alt.py; now 362 words): value 5 takes the own-outfit path,
  adds the per-person key FWALT (not during events: values 3-5 count as 2 there), timeskip key by the normal rule; button
  4 -> 5 only for the 17 main PIDs (衣装_<PID suffix> hash compared), else 4 -> 1; 5 -> 1. No record outside its own changed;
  second run identical. package.sh release: 4 x "problems [] 0", exit 0.
- Not verified in game: each alternate look (some variants only change one part, e.g. a body or a head); the variant rows'
  other condition keys still apply (Eshmel's hood rows need the male head keys as in the game).

## 1.7 release (owner 2026-12-03)
- README version 1.6 -> 1.7, previous release 1.6; README lines added for the NG+ exams / licenses, catch-up EXP and the
  outfit button. Pack: Tinkys FW Overhaul v1.7.zip (package.sh release: 4 x "problems [] 0", exit 0).
- 1.7 = everything after the 1.6 baseline (b86c544, last entry "Orpheus: unknown Orpheus portrait"): from "Lyrah's defeat /
  retreat line" through "Per-unit outfit choice: value 5" above. Player changelog: release/changelog_1.7.md.

## Outfit button order: class -> Part 1-2 -> Part 3 (if any) -> alternate (if any) (owner 2026-12-03; untested)
- Owner: order 1 class outfit, 2 own Part 1-2 look, 3 own Part 3 look (skip when the unit has none), 4 the chosen alternate;
  first press from the automatic setting -> class outfit; "has a Part 3 look" = the rule below (owner approved).
- p1rec/outfit_alt_data.py: P3_PIDS = the 49 main PIDs (no '_' after PID_) whose Person AID appears with FWT3 in a 条件
  alternative of the merged AssetTable. The package-time run asserts the list still matches the table (before FWALT rows).
  Not in it, so step 3 is skipped: e.g. Eshmel, Lyrah, Maria, Castor, Gladius, Benditz, Tahonia, Majide.
- p1rec/outfit_cycle_code.py (previous outfit_cycle_code.before_order.py; now 562 words): hook moved from 0x149D858 to
  0x149D850 (the game's 1 -> 2): 1 -> 3, 3 -> 4 (P3_PIDS) / 5 (alt PIDS) / 1, 4 -> 5 / 1, other values (0, old 2, 5) -> 1;
  0x149D868 (first step with no stored value, from 0x149D838 / 0x149D848) -> 1. Lists compared on the low 32 bits of the
  衣装 hash, asserted unique over all 2925 Person rows. Value 2 still works (MV / FT unchanged) but the button skips it.
- Not verified in game: the order; whether a unit's Part 3 look differs visibly in every class (the rule only shows that a
  Part 3-only row exists for its AID; some rows may change one part only).
- package.sh release: 4 x "problems [] 0", exit 0 ("part 3 looks: persons 49"); second run of the code script identical.

## 1.7.1 release (owner 2026-12-03)
- README version 1.7 -> 1.7.1, previous release 1.7. Pack: Tinkys FW Overhaul v1.7.1.zip (package.sh release: 4 x
  "problems [] 0", exit 0).
- 1.7.1 = 1.7 plus "Outfit button order" above. Player changelog: release/changelog_1.7.1.md.

## Outfit switch removed; playable Lyrah: class outfit -> Raksha -> Lyrah (owner 2026-12-03; untested)
- Owner: the outfit button replaces the Original Outfits switch; Lyrah = class outfit -> Raksha (CD_102, head / hair null)
  -> Lyrah (CD_012 / HD_012 / HR_012).
- Row order traced in game code: 0x7ece40 walks the candidate row list first to last; each row whose 条件 matches (virtual
  test 0x7ed758) is applied by 0x7f1ac0 (call 0x7ed774). 0x7f1ac0 per field: filled -> overwrites the earlier value,
  absent -> keeps it, a string starting with "null" (0x221a020 = 0x6c6c756e, set 0x7f2e20) -> writes 0. So a later matching
  row wins field by field. Not traced: that the candidate list is in table row order (the vanilla layout fits it).
- p1rec/switch_boons.py (previous switch_boons.before_nooutfit.py): only the kind 66 row (Original Difficulty, after
  4章以降). Files holding the 5章以降 row are restored from bak_switchboons first; checked: Reward.bin = the previous file
  minus the 5章以降 row; both Achievement.msbt = previous minus MATID_(H_)Reward_FW_OrigOutfit. Second run identical.
- p1rec/fwsw.py: sw_off(label) = always OFF. pack_switch_outfit_code.py and outfit_cycle_code.py (previous
  *.before_nooutfit.py) use it for SWO, so saves that bought the boon get the mod's looks too. Both re-run (in place).
- p1rec/outfit_alt_data.py (previous outfit_alt_data.before_lyrah.py; package-time): LYRAH step first. Story Raksha rows
  2214-2216 get an alternative AID_FW_ライラー + !FWT3; her rows get FWT3; her body (体モデル, 足音, 鎧(服)材質) moves into a new
  row after 2218 keyed FWT3 + JID_無職 / デフォルト衣装 / デモ / 拠点 (like vanilla Dietrich 1665). Values: 1 = class outfit
  (FWT3, no デフォルト衣装) with her head; 3 = Raksha (no FWT3); 4 = Lyrah; 0 / cutscenes = Lyrah. Lyrah leaves the alternate
  list (16 left) and joins P3_PIDS (50; main-PID rule now ignores a leading FW_).
- Not verified in game: Lyrah's class outfits (generic female class body rows exist for 84 classes; her 体格 2 with them),
  Raksha's head / hair in class change screens, the button order for her.
- package.sh release: 4 x "problems [] 0", exit 0 ("part 3 looks: persons 50", "alternate looks: rows 38 ... characters 16"); Lyrah rows checked in the built AssetTable (2214-2222).

## Outfit button: Credna's mask as her alternate look (owner 2026-12-03; untested)
- p1rec/outfit_alt_data.py: PICKS + ('AID_クレール仮面', 'AID_クレール', 'AID_クレール', 'PID_クレール'). Row 2195 (mask accessory
  AC_StemMask, head / hair null) gets an alternative AID_クレール + FWALT. 17 characters, 39 rows / alternatives.
- p1rec/outfit_cycle_code.py re-run (PIDS now 17; 500 words). package.sh release: 4 x "problems [] 0", exit 0.
- Not verified in game: the mask with her class outfits.

## Prestige review, part 0: base ability changes and Solel's swap (owner 2026-12-04; untested)
- Owner approved design/prestige_abilities.md "all with my notes"; Solel: Divine Awakening moves to learned.
- p1rec/prestige_base.py (backups p1rec/bak_prestige0/; idempotent; then skill_tiers_fix.py):
  - Maxim's Blink of an Eye Avo+50 -> +30 (SID_[e]瞬転[効果] 回避; Lechner's learned copy shares it); EN / CN help text.
  - Dante's Stage Directions 5 -> 4 spaces (base, ＋, ＋＋ share one help text; all three set); EN / CN help text.
  - Eshmel's Light of Salvation 5 -> 4 spaces (range and text argument).
  - Solel: Person 強制スキル gets SID_[e]FW_Solel_herald + display row SID_[e]FW_disp_Solel back and loses SID_神力の覚醒;
    new SID_FW_神力の覚醒_習得 (clone, 種類 1, 習得優先 0) is his Lv 1 learned row (was SID_FW_Solel_herald, now unused).
    hidden_display_data.py lists his Herald again. README Solel line updated.
- skill_tiers_fix.py: no split families; check_class_abilities: 849 rows, no problems. Second run identical.
- Not done yet: Cirnesh / Ganshin redesigns, the prestige abilities themselves (later parts).

## Prestige abilities, part 1: tooling + pilot (owner 2026-12-04; untested)
- Lv 100 learning traced: 0x843d10 is the only learnset level check: unit level (+0x1F2, byte) >= row level (+0x20,
  byte), unsigned; no 99 cap. The learned pool is rebuilt by 0x856460 (from 0x6c60f0: class change, level set, ...), so
  units already past 100 get the row at their next refresh. Lv 100+ needs the No Level Cap boon. Not verified: which
  caller runs on save load.
- Supersede traced: 0x6ff7c0 links consecutive rows (by skill number) with rising 習得優先 into one family; 0x8535ac
  overwrites a unit's same-family entry with the higher tier.
- p1rec/skill_family.py: famkey() = the base's 名前 for prestige rows (prestige_data.FAMILY), else the row's 名前.
  skill_tiers_fix.py / skill_number_fix.py / tier_groups.py use it (previous versions *.before_prestige.py); without
  prestige rows the result is identical (re-run: Skill.bin unchanged).
- p1rec/prestige_data.py (entries) + p1rec/prestige_skills.py (backups p1rec/bak_prestige/; idempotent; runs
  skill_tiers_fix.py and check_class_abilities.py): clone of the base, new name / help labels MSID(_H)_FW_P_<EnglishName>
  (msbt labels must be ASCII), edits, 習得優先 base+1 (a base at 0 becomes 1), Lv 100 learnset row, EN + CN text
  ('Prestige' = 荣耀·).
- Pilot: Leda Prestige Blindside (no trigger), Zaccone Prestige Hatchet (axe Hit+20, Atk+5, Crit+10), Majiide Prestige
  Hellbent (axe Str+7, Hit+20, Crit+10). Each is numbered right after its base with priority base+1 (checked).
- Fixed during the run: an msbt write opened the file before encoding, so a failed encode truncated USen Skill.msbt;
  restored from bak_prestige and the script now encodes first.
- Part 2 (same scripts; prestige_skills.py now takes a PID and finds the unit's learnset; edit types trig2_off / clr):
  18 more, own ability with new numbers / no trigger roll / looser condition: Beltran Requiem (always, Atk+5),
  Loretta Steadfast (any HP, Avo+30 Ddg+10), Tobias Arts (Atk+7 Crit+10), Lillian Safety (Hit+20 Atk+5), Lysander Racing
  (Avo+30 AS+4), Lourdija Falcon (AS+6 Crit+15), Olympia Zeal (Crit+20 Atk+5), Nazha Draw (always, Atk+8), Hong Hua Zhu
  Ming (Hit+20 Mag+5), Catania Squall (AS higher at all; Hit+20 Crit+20), Nuzzo Wisdom (Atk+10 Hit+20), Nathan Rush and
  Hrih Hands (doubled), Kiroica Tyranny (Atk+7 Crit+25), Gladius Ambition (no Lck roll), Tahonia Python (always, Atk+8),
  Hyoushi Tongue (every combat: 立場 0), Mars Eyes (no distance condition; ++ tag cleared).
  All 21 checked by skill number: each sits in its base's tier group, one above the top tier. Untested in game; field
  meanings inferred from the game's own rows (e.g. 20 立場 3 = attacker side, 22-25 / 26-29 the two conditions).
- package.sh release (parts 1 + 2): 4 x "problems [] 0", exit 0.

## Prestige abilities, part 3: helper rows; 18 more; Tyranny helper fix (owner 2026-12-04; untested)
- Found while checking parts 1-2: Kiroica's Tyranny "foe is damaged" half is the Lv 1 learnset helper
  `SID_[e]暴虐[負傷]` (requires `SID_暴虐`), so it stopped once Prestige Tyranny replaced the base. Fixed: the prestige
  row now co-learns `SID_[e]FW_P_暴虐[負傷]` (requires the prestige; Atk+7, Crit+25). No other built base had a
  必要スキル helper (scan of fields 30/31/33/34).
- prestige_skills.py (previous version prestige_skills.before_part3.py; prestige_data.before_part3.py):
  - Edit types `helper` (clone a helper row: 種類 0, 習得優先 0, the prestige's name / help labels), `req`
    (必要スキル), `val` (値), `flt` (float field), `disable` (adds the prestige to an old helper's 無効スキル).
  - New helpers hang off the prestige row's 同時習得 (119), as vanilla Wheeled Warrior does; each requires the prestige
    SID. Where the base had its own 119 helper, that helper gets the prestige in 無効スキル (Wheeled Warrior's,
    Hot-Headed's, Underworld Echo's aura), so the two can't stack if the old one stays on the unit (not traced whether
    the game removes it).
  - Lower tiers that list the base in 無効スキル now also list the prestige (Bow Princess, Headlong Rush, Steady Hands,
    Warrior's Eyes, Spirit of Silver, Python Technique, Hot-Headed helpers). Harmless: supersede already overwrites.
  - List / value fields are written only when they differ; before this, each re-run appended orphan arrays (same
    content, file +1 KB). Rebuilt from the committed part 2 files; a second run is byte-identical.
  - CNzh check allows "HP" (the game's own CN text uses it in 80 skill texts).
- 18 more (Lv 100 learnset rows; each checked: numbered right after its base, priority base+1, helpers priority 0):
  Jasmine Counter (Hit+20 Atk+5 if foe attacks first, forced follow-up), Michaela Mettle (Hit+20 Crit+10 vs adjacent;
  helper: adjacent foe can't follow up), Troja Yun Shou (gauntlets Hit+20 Atk+5; helper: follow-up at Dex %), Daitoh
  Chance (Atk+10 Crit+15; helper: foe can't follow up at Lck ÷ 2 %), Io Steed (every combat; helper: cavalry Mov+1),
  Venditz Wheels (charioteer Hit+20 Atk+5 Mov+1), Gujaran Hot-Headed (Hit/Avo/Crit+10 all; built on 気分屋＋＋, the
  family's top tier, priority 4), Aswan Arrows (++ plus bow Rng+1, effect 3 like Esmeralda's lance range), Noctura
  Clarity (Avo+30 Ddg+10), Klapka Silver (Def+2 Res+2 per combat, 16 stacks, Def % roll kept), Halvin Adaptability
  (Hit+2 Avo+2, 30 stacks), Shinra Litany (Str/Mag+3 Def+1 per kill, 5 stacks), Lechner Leash (Mov+1 Atk+2 per kill,
  5 stacks: so Atk caps at +10, which the design didn't say), Cleobulus Scholar (Mag+10 Res+5, 3 spaces), Orpheus Vigil
  (aura also Avo+20; own helper for his Avo+20, since his ×1.5 is a forced helper), Marna Echo (Hit/Avo-25, 3
  spaces), Esmeralda Brawn (Wt 50%, Str+3), Eishet Tide (no Lck roll; heals half).
  - 値 read as a little-endian s16 shown in hex: Brawn '5000' = 80 (its text says 80%), Tide '2100' = 33 ("a third").
    Prestige values 50 ('3200').
  - Field meanings are inferred from the game's own rows: trigger codes 1016 = rand 100, 1017 = rand 200 (÷ 2),
    1001-1008 = Str/Mag/Dex/Spd/Lck/Def/Res/Cha, 1020 = distance.
- Not built yet, and why:
  - Juno: "criticals deal 0 damage" needs effect 25 at value 0, and vanilla's lowest is 10. Not traced.
  - Inioni: Bld+5 has no stat field; Heavyweight's Bld looks like it's in 値 with effect 0. Not traced.
  - Centurio / Seteth: "every enemy-phase combat"; the first-combat limit (timing 16 / 周期 / 寿命) isn't understood.
  - Gillquils / Theodora / Myson: triggers at stat × 1.5; no trigger code for that has been found.
- package.sh release: rc 0, 4 x "problems [] 0".

## Prestige abilities, part 4: Juno, Inioni, Seteth, Centurio, Gillquils, Theodora, Myson (owner 2026-12-04; untested)
- Owner's answers to part 3's open items: Juno "you can use 0"; Inioni "some skills give effect for bld"; Centurio /
  Seteth "just remove that limitation"; Gillquils / Theodora / Myson "use normal *1".
- Same scripts (prestige_data.py / prestige_skills.py; backups p1rec/bak_prestige/). 46 of 89 built, 22 helpers.
  - Juno Mirror: Frozen Mirror's effect 25 at value 0 (vanilla's lowest is 10, so 0 is untested); helper Ddg+30
    (the old forced Ddg+20 helper requires the base, so it stops).
  - Inioni Heavy-Bow: Str+7; Bld+5 = effect 21 value 5 (as Heavyweight Class '0500' and Build '0700'); helper bow
    Rng+1. Stacks with her Ugo's Bow Rng+1 (the forced SID_[e]FW_Inyoni_rng), so Rng+2 with that bow.
  - Seteth Readiness: vanilla Hunter's Snare layout (timing 3, 立場 2, SID_先制反撃効果) without its conditions or roll:
    first strike in every enemy-phase combat. 立場 2 = enemy phase is inferred from Hunter's Snare.
  - Centurio Corundum (built on ＋＋, priority 4): Royal Resolve's half-damage layout (timing 17, 行動 2, effect 25
    value 50, 効果対象 1) with 立場 2 and no roll; the first-combat buff (timing 16 -> [付与] 寿命 1) is gone. Helper keeps
    the ＋＋ Def+5. Whether 立場 is checked at timing 17 is not traced.
  - Gillquils Guard: Royal Guard range 3; trigger stays Def %.
  - Theodora Resolve: Royal Resolve (Def %) plus a co-learned aura (copy of Gillquils's Royal Guard aura, range 2,
    using his half-damage helper SID_[e]FW_近衛[護], which has 重複数 1). Burst link to Royal Resolve+ cleared, so
    Burst doesn't swap it for a version without the aura.
  - Myson Step (Riddler's Step ＋ is a learned ability, so the prestige is type 1 / equippable, priority 3): Lck % kept;
    helper Avo+20.
- Fix: Io's Mov helper and Myson's Avo helper are clones of Wheeled Warrior's helper and could inherit its
  無効スキル (Prestige Wheels); both now set 無効スキル to [個人スキル無効] explicitly.
- Rebuilt from the committed part 3 files; a second run is byte-identical. package.sh release: rc 0, 4 x
  "problems [] 0".

## Prestige abilities, part 5: auras, map-wide, canto, markers: 14 more (owner 2026-12-04; untested)
- Same scripts (previous data version prestige_data.before_part5.py). 60 of 89 built, 40 helpers.
- Patterns used, each copied from an existing row: aura = timing 14 + 内/外射程 + 付与 helper (Brave Assist); map-wide
  aura = 外射程 99 (Swashbuckler's Luck+); after-combat move = Hare's Leap's timing 13 helper granting effect 32
  (value = spaces, SID_FW_ucls_ハルヴィン[h]); armor-effective immunity = marker SID_重装特効無効 (vanilla
  SID_重装特効 lists it in 無効スキル; All Effects Null co-learns its marker the same way).
- Gates Assist (built on 助太刀＋): Def+5 Res+5, 3 spaces. Bonaventure Advice: Dex ×1.5 (float 89), 3 spaces.
  Diego Caretaker (built on 用心棒＋, range 3): no Dex roll. Dante Directions (built on 戦場の作劇＋＋, which already
  adds Hit/Crit+10): no Cha roll. Alexandra Maiden: Hit/Avo+10 per ally, 3 spaces.
- Talimun Luck: Lck+10; allies Lck+5 map-wide (reuses Swashbuckler's Luck+'s ally effect, so it can't double with his
  Burst). Cai Brio: Mov+1; allies Mov+1 map-wide. Eshmel Salvation: range 8; allies within 8 Atk+3.
  Burst links cleared on Talimun / Eshmel (their Burst versions are weaker than the prestige); kept on Cai
  (Brio+ Mov+2) and Orchel (Solid and Sturdy+ adds Dex). The co-learned helpers don't depend on the Burst swap
  (not traced).
- Nydine Barge: no cavalry requirement; Mov+1 helper. Castor Windstorm (built on ＋＋): AS+4; after combat, move 2.
  Cheyen Leap (learned type 1, built on 兎跳＋): any unit type; Avo+20 until next phase; old infantry canto helper
  disabled once owned.
- Goliath Heavyweight: Bld+10 (effect 21 value 10), Def+5; helper: foe can't follow up at Def %. Orchel Sturdy:
  Def+5 Res+5, co-learns SID_重装特効無効. Not traced: Goliath and Orchel both have forced SID_個人スキル上書禁止;
  no table or code reference to it was found (the FNV hash search finds no skill markers at all, not even
  SID_騎兵), so whether it blocks the supersede is unknown. Check in game.
- Ninae Voices: Hit/Avo+30 vs magic; helper takes half damage from magic (copy of Dilute Magic with value 50;
  vanilla Dilute Magic is 70, '4600', although its text says half).
- package.sh release: rc 0, 4 x "problems [] 0". Second run byte-identical.

## Prestige abilities, part 6: conditional auras: 7 more (owner 2026-12-04; untested)
- Same scripts (previous data version prestige_data.before_part6.py). 67 of 89 built, 57 helpers.
- Aura helpers are copies of Brave Assist's aura (timing 14, 選択対象 2, range 1-2); the row they grant carries its own
  conditions, as vanilla does: Additional Intel (aura -> timing 4 row with conditions), Spirits' Guidance (aura -> a
  copy of Spirits' Voices), Royal Guard (aura -> timing 17 damage row), Patch Up (aura -> timing 13 after-combat heal).
  Conditions are evaluated on the ally who receives the row (inferred from those vanilla rows).
- Buccar Duty: allies within 2 also take 80% damage when attacked. Scirocco Favor: after combat heals 30% of max HP
  (effect 10 = % of max HP, as Patch Up 10 / Monkly Havoc 100; was effect 9 flat 10); allies within 2 heal 30%
  after their own combats (Patch Up model). Smyrnos Dilute (built on ＋＋): allies within 2 get the same magic
  reduction (his value, 70 / '4600'; the text says "half", as vanilla Dilute Magic). Kalla Grace (built on ＋＋):
  allies within 2 get Avo+100 Atk+5 vs foes 2+ away. Aurora Star (built on ＋＋): Shld+10 (+20 vs undead) for her
  and allies within 2. Peppe Snare: allies within 2 get Hunter's Snare (their own Spd roll). Dyan Plan: Hit+30
  Crit+20 if attacking first, the same for allies within 2.
- prestige_skills.py: edit type `base_label`. Scirocco's 女神の恩寵 shared its name label MSID_GoddessGrace with
  Jurah's 女神の恩寵（ジュラ） family (priorities 1 / 2), so raising it to 1 merged it into that family (the tier
  script stopped on it). His base now uses MSID_FW_GoddessGrace_Scirocco, a new label with the same EN / CN text and
  template; nothing visible changes.
- Rebuilt from the committed part 5 files; second run byte-identical. package.sh release: rc 0, 4 x "problems [] 0".

## Prestige abilities, part 7: Cirnesh / Ganshin base redesigns; 5 more (owner 2026-12-04; untested)
- p1rec/prestige_base2.py (backups p1rec/bak_prestige_base2/; idempotent; run before prestige_skills.py):
  - Cirnesh, Killing Angle (learned, Lv 20 / 35): was Crit+15 / +30 if foe attacks first. Now Crit+10 / +15 during
    combat (立場 0) and effective vs. armored at Dex ÷ 2 %: co-learned SID_[e]FW_殺角[特効] = copy of the game's
    SID_重装特効 (timing 6, effect 2; foe must have SID_重装; off vs. SID_重装特効無効 / SID_特効無効) with a Dex ÷ 2 roll,
    requiring either tier. Vanilla abilities co-learn SID_飛行特効 the same way (e.g. SID_攪乱射撃B). Whether a roll on
    an effectiveness row is honoured is not traced.
  - Ganshin, Furnace Heart (personal): was Atk+3 Hit+10 if attacking first. Now after each combat (timing 13), at
    Mag ÷ 2 %, Def/Res ×1.5 until his next phase (helper = Warrior's Clarity's effect row with floats 1.5 and
    重複数 1).
  - EN / CN help of the three rows edited in place ("Effective vs. armored." / "对重装有效", the game's wording).
- 72 of 89 built, 61 helpers (previous data version prestige_data.before_part7.py):
  - Hurtando Triage (built on 応急手当＋, 3 spaces): allies heal 30% of max HP after their combat and lose status
    effects (effect 31 + status list in 付与効果, as vanilla SID_強制リブート after combat; list = the mod's Yang Jie
    cleanse: poison, 虚脱, 凶運, slow, 計封, silence, 移動不能, panic, paralysis).
  - Credna Hurdle: co-learns SID_障壁回復 (Returning Hurdle's refresh, effect 36 value 1) next to SID_障壁[全].
  - Sofia Healing: +20 HP. The design's "healing also removes status effects" is NOT built: no vanilla passive that
    fires on the unit's heal was found (the group-cure staff is an action, timing 17). Needs a trigger to be traced.
  - Cirnesh Angle (built on 殺角＋): Crit+20, armor-effective at Dex %. Ganshin Furnace: ×2 at Mag %.
- Fix: Orchel's prestige CN help "对重装特效" -> "对重装有效" (the game's CN term).
- Rebuilt from the committed part 6 files; second run of both scripts byte-identical. package.sh release: rc 0,
  4 x "problems [] 0".

## Prestige abilities, part 8: Peter, Tiara, Ursula, Anna (owner 2026-12-04; untested)
- Same scripts (previous data version prestige_data.before_part8.py). 76 of 89 built, 70 helpers.
- Peter Aim: Rng+1 with any bow (the row's 必要スキル is now just SID_弓); helper Hit+20 with bow combat arts
  (requires SID_弓 + SID_戦技[攻], as Steady Aim's own condition).
- Tiara Wit: Rng+1 to assist arts (unchanged) and to black magic (helper requiring SID_黒魔法; the design said
  "attack magic": SID_黒魔法 is the black-magic marker, assumed to be it); allies within 2 get Tactician's Wit.
- Ursula Management: storage access aura range 99 (was 2); the old range-2 aura is disabled once owned.
- Anna Sleight (built on ＋＋): keeps the ＋＋ Foul Play bonuses and its dodge Atk helper; after Foul Play she can
  also move 2 (effect 32 value 2 in the after-action chain, the same effect as the Hare's Leap / Castor canto).
- Found for later: Anna's ＋＋ dodge helper SID_[e]妙手（アンナ極）[回避] is a timing 11 / 行動 2 "when unit avoids an
  attack" trigger, the model for Anatolia's "after a dodge" prestige.
- Not built yet: Yanghai (act again after a kill: the game's act-again chain is SID_再行動効果 (Revitalize), but no
  once-per-turn guard is confirmed, and without one kills could chain), Maxim (the swapped ally's bonus needs the
  swap partner as a target; not found).
- package.sh release: rc 0, 4 x "problems [] 0". Second run byte-identical.
- Anatolia Flow (built on 流気功３, priority 4; keeps its Burst link to 七星遁甲 and its unlock flag; no other row
  references 流気功３): Avo+40; when she avoids an attack, Atk+5 until her next phase (dodge trigger = copy of Anna's
  Flickering Edge helper, timing 11 / 行動 2; buff = Warrior's Clarity effect row with 重複数 1). Whether a timing 11
  trigger can grant a buff that outlives the combat is not traced. 77 of 89.

## Prestige abilities, part 9: 8 more; skill numbers reach the 12-bit cap (owner 2026-12-04 "finish"; untested)
- **Skill-number cap.** The game reads skill numbers as 12 bits (& 0xFFF, see "Charge No Battle Scene"), and
  skill_number_fix.py asserts < 4096. Part 8 ended at 4077 (pad row); part 9 needed about 28 more.
  - p1rec/skill_number_fix.py (backup skill_number_fix.before_reuse.py): only when the mod range would pass 4095,
    hidden helper rows (習得優先 0, no tier, 表示 bit 15 clear = not a class-ability row) move from the top of the mod
    range into numbers the game's own rows left free when their family moved up (MOVE_V).
  - Rules: a row is taken out only where its two neighbours in number order cannot chain; it is put only at a free
    number that no tier chain crosses. A 習得優先 0 row can end a tier group but never join one. When everything fits,
    nothing moves: HEAD's data came out byte-identical.
  - Part 9 moved 10 helpers (numbers 482-514). The pad row is now 4095, and 73 freed game numbers remain. That is
    the room left for new rows of any kind. Further additions need rows removed or a code change.
  - The existing checks pass: no mixed groups, no split families, game groups unchanged, unique numbers, pad highest.
- 85 of 89 built, 85 helpers (previous data version prestige_data.before_part9.py):
  - Fabio Calling (on 闇呼び＋＋): Ddg-10 Avo-20. The prestige row is a display row; three aura helpers give range 1
    / 2 (Dark Secrets equipped) / 3 (Dark Secrets+), each off when a higher one applies, sharing one debuff row.
  - Yanghai Havoc: full heal after a kill, no roll. Act again: helper (timing 13, 立場 1 as Revitalize) grants
    SID_再行動単発 (the game's act-again row) and a marker (周期 03 寿命 1, until his next phase). The marker switches
    the helper off, so it works once per turn.
  - Dietrich Intent (on 殺意＋＋): attacking first gives Crit+30, Atk+5. On a critical, it grants move 2.
    - The trigger is timing 19 / 行動 1, the game's "if unit makes a critical" timing (Ravaging Arts). The row is a
      copy of Razor Fist's timing 19 grant row.
    - Not traced: whether a move status granted during combat (周期 08 寿命 1) lasts until after combat. Anna's
      prestige grants it after combat instead.
  - Long Qi Gong: SID_FW_気功 is a forced (Person.bin) skill. The prestige (no Mag roll) is learned at Lv 100 and
    switches the forced row off (無効スキル).
  - Simon Close Call: no roll. Once per map: the row grants a marker lasting to the end of the map (周期 01 寿命 0,
    as Off the Leash / Leda's map-long rows), and the marker switches the row off.
    - Not traced: whether an effect-23 row also applies its 付与効果 when it triggers. Command rows do combine an
      effect with grants (e.g. 冷狂の歌＋＋).
    - The design's "at any HP" is not built: the HP ≥ 2 condition is not in the row's conditions (likely in code; not
      traced), so the text keeps "HP ≥ 2".
  - Lyrah Strings (on 傀儡糸＋, equippable): Confusion on every magical hit. NOT built: the spread to adjacent foes
    (no game row inflicts a status around the target).
  - Maxim Blink: after Swap / Foul Play, also move 2 (Anna's prestige chain). NOT built: the bonus to the swapped
    ally (no target for the swap partner found; the swap commands are effect 30 rows with no grants).
  - Fianna Light: keeps the cost-0 Lck roll, plus +10 HP on magic heals (Healing Knowledge copy). NOT built: the
    second assist-magic use (Cooler Heads / Blow & Heal have no data mechanism; the behaviour is tied to their SIDs).
- Not built (4): Solel (awaits the owner's pick of the personal to move), Moo (growth: the game's Signs of Growth is
  a flat growth-rate bonus, fields 108-116; "+1 becomes +2 at 25%" has no data field), Fortuna (dance on adjacent
  allies: the dance grant is timing 12 on the target only), Sarang (needs the drawn ally as a target, as Maxim).
  Sofia's status removal on heal is also still not built (no row targets the healed ally).
- Rebuilt from the committed part 8 files; second run byte-identical. package.sh release: rc 0, 4 x "problems [] 0".

## Prestige abilities, part 10: Solel, Moo (owner 2026-12-04; untested)
- Owner: Solel "divine awakening"; Moo "yes, 10%" (a flat growth bonus instead of the design's +1 -> +2 roll).
  Solel's swap was already done in part 0 (Divine Awakening learned at Lv 1, Herald back in his personals); part 9's
  "awaits the owner's pick" was wrong: it came from the design doc's old note, not this log.
- Same scripts (previous data version prestige_data.before_part10.py). 87 of 89 built, 87 helpers.
- Solel Herald: Hit/Avo+15 to all allies during their combats (Herald's aura layout, range 99).
  - Built on his visible personal, the display row SID_[e]FW_disp_Solel (now 習得優先 1, tier group with the
    prestige at 2), so the tier group drops it once the prestige is owned. The prestige row is the working aura:
    配置確率 0, 種類 10, timing 14, allies 1-99.
  - The old hidden aura SID_[e]FW_Solel_herald is switched off by the prestige (無効スキル).
  - Not traced: whether the stats page drops a display row that loses its tier group.
- Moo Growth: growth rates +30 (Signs of Growth's +20 plus the owner's +10) on HP and all basic stats, fields
  108-116. The old +20 row is switched off once the prestige is owned. Applies to levels above Lv 100 (No Level Cap
  boon).
- Skill numbers: 15 helpers in freed game numbers, pad 4095, 69 freed numbers left.
- Still not built: Fortuna, Sarang. Partial: Sofia, Maxim, Fianna, Lyrah, Simon (part 9).
- Rebuilt from the committed part 9 files; second run byte-identical. package.sh release: rc 0, 4 x "problems [] 0".

## Prestige abilities, part 11: Sarang; Maxim, Sofia, Fianna completed (owner 2026-12-04 "i want to pursue them"; untested)
- Traced (main 0x749320, after an action): the action's skill is action record +0x38 & 0xFFF.
  - If that skill's 継続行動条件 (field 55: string +0x138, resolved +0x140) names a skill the acting unit has
    (0x8534f0 on unit +0x6D0), the bits of 攻撃 (field 56, +0x148) keep commands open (32 = assist magic, as Draw
    Back / Cooler Heads; 3 = attack, as the songs). Otherwise the action ends (+0x3180 |= 0x40000).
  - 0x748560 allows this only for action types 3, 5, 6, 8, 9, 16, 18, 27 (mask 0x8050368). Which type a magic heal
    is was NOT traced, so Fianna's follow-up relies on magic heals being one of them.
- Partner target: the mod's Sha Lan "Sisterly Shelter" pattern (SID_[e]FW_ShaLan: timing 4, 効果対象 2, needs the
  command's tag -> status on the ally with 周期 08 寿命 1, timing 13, which grants the effect to itself). The game's
  only own grants to an action's target ally are the dance rows (timing 12, 効果対象 2). Swap / Draw Back / heals run
  like a combat (vanilla Blink of an Eye needs SID_入れ替え at timing 4; Soul Harmony heals at timing 13 after a
  magic heal).
- New p1rec/prestige_base3.py (backup p1rec/bak_prestige_base3/; idempotent; run after prestige_base2.py, before
  prestige_skills.py):
  - Draw Back's 継続行動条件: SID_引き留め役 -> new hidden marker SID_[e]FW_引き留め役[可] (copy of the empty
    SID_[e]FW_Maxim_encore), co-learned by Cooler Heads. Without this, Sarang's prestige (which replaces Cooler Heads
    in its tier group) would lose the follow-up. Only Sarang has Cooler Heads (checked Skill / Person / Job / Growth).
  - 18 assist spells (Item 種類 6 white magic, 用途 != 1 not attack; skill 効果 20): 継続行動条件 = new marker
    SID_[e]FW_淑光[再] (copy of the game's act-again status SID_再行動単発, 周期 08 寿命 1, its 同時習得 cleared), 攻撃 =
    32. Fields 55 / 56 were empty on all 18. Only a unit holding the marker gets the follow-up.
- prestige_data.py (previous version prestige_data.before_part11.py). 88 of 89 built, 95 helpers:
  - Sarang Cooler Heads (new): co-learns the Draw Back marker (keeps the assist-magic follow-up). After Draw Back,
    the drawn ally gets the game's Dew of Protection status SID_加護の露効果 (half damage from attacks, 周期 03 寿命 1).
  - Maxim Blink: + the swapped ally gets Blink's Def+5 / Avo+30 until their next phase (partner pattern).
  - Sofia Healing: + after a magic heal, removes the healed ally's status effects (partner pattern; the status
    grants effect 31 with the cleanse list used by Hurtando's prestige).
  - Fianna Light: + a second Lck roll when healing (requires SID_回復魔法, as Graceful Light) grants SID_[e]FW_淑光[再]
    and a once-per-turn marker (周期 03 寿命 1; it switches the roll off). The marker lets her use assist magic again
    after the heal. The roll only happens on magic heals; any of the 18 assist spells can be the second action.
    Not traced: whether a status granted at timing 4 still exists when 0x749320 runs.
- Skill numbers: 27 helpers in freed game numbers, pad 4095, 58 freed numbers left.
- Still not built: Fortuna (dance on adjacent allies), Lyrah's spread, Simon's "any HP": code traces in progress.
- Rebuilt from the committed part 10 files; second run byte-identical. package.sh release: rc 0, 4 x "problems [] 0".

## Prestige abilities, part 12: Simon's Close Call at any HP (code patch; owner 2026-12-04; untested)
- Traced: Close Call / Divine Protection are effect 23. The only handler is case 23 of the effect switch in 0x7A3020
  (jump table 0x1B78B4C, 16-bit, effects 9..51; the other switch at 0x781D00 sends 23 to its default):
  - 0x7A3194: damage [x28+0x78], HP [x28+0x60]. Not lethal -> out. Then `cmp w8,#2 / b.lt out` (0x7A31A8): the
    hard-coded HP >= 2, matching Close Call's text argument "2". Then damage = HP - 1.
- New p1rec/closecall_anyhp_code.py (main IPS, in place; records in p1rec/bak_closecall/written.json, first-run IPS
  backup base.ips; 19 words, stub at 0x18EAF64):
  - 0x7A31A8 -> stub. HP >= 2: the game's path. HP 1 and the skill being run has 配置確率 (+0x27A) == 0xEF:
    damage = 0, the unit stays at 1 HP. Otherwise: no effect, as the game.
  - The skill is read the way 0x7A3888 does ([x27] & 0xFFF). 0xEF was unused (rows hold 0 or 0xED; 0xEE is the
    Charge pack's marker).
  - **Order:** in-place script. Run it again after any script that rebuilds the IPS from an older backup.
  - Tools: the assembler needs llvm-mc (apt package llvm, installed 2026-12-04 as root on this PC).
- prestige_data.py: SID_FW_P_死にそびれ 配置確率 = 0xEF; text drops "HP ≥ 2" ("If damage would reduce unit's HP to 0,
  leaves unit with 1 HP. (Once per map.)"). Without the patch the marker does nothing (the HP >= 2 rule stays).
- Not traced: whether [x28+0x60] is the HP before this hit in every case (forecast and real combat use the same
  function, called from 0x79A1E8).
- Second run of the patch script and of the data scripts: byte-identical. package.sh release: rc 0, 4 x "problems [] 0".

## Prestige abilities, part 13: Fortuna; Lyrah completed (spread code patch; owner 2026-12-04 "i want to pursue them" / "continue"; untested)
- Traced:
  - 0x6CC220(unit, &skill) adds a skill or status to a map unit (it walks the unit's skill list +0x6F0). The map-side
    grant loops call it: 0x748B60 (an action skill's 付与効果 to its target; effect 31 removes through 0x6CCB40),
    0x763A80 (army loop), and the combat-log loop 0x79A6C0 (entry type 0x0E -> 0x6CC220, 0x0F -> 0x6CCB40).
  - In combat, 0x79A4DC..0x79A628 walks a row's resolved grant list ([skill+0x18]+0x1C0..+0x1C8, u32 skill numbers)
    and calls 0x799CC0. That logs 0x0E only when the granted skill has a 周期 (+0x120), else 0x10, which the log loop
    ignores.
  - Square -> unit, as the script native GetIndexByPos (0x1196FE0): map [0x220A340] (origin +0x10/+0x11, size
    +0x12/+0x13, grid +0x60), cell x + z*32, slot byte at cell +8 (1..0xFA), unit = [[0x220A350]+0x38] +
    (slot-1)*0x8B0, valid when +0x188 is set. Unit X = s8 +0x248 (native GetX 0x119BF60), Z = s8 +0x249 (GetZ,
    0x119C240), army = [unit+0x1B8]+0x10. 0x756420 uses one unit object for the army pointer, the skill list (+0x6D0)
    and the position, so it is the same object 0x6CC220 receives.
  - NOT traced: which code runs the timing-12 dance grant (the trigger runners 0x7962C0 / 0x7998D4 are reached only
    through a vtable). The part 11 trace says dances run like a combat, i.e. through 0x799CC0 -> log -> 0x6CC220.
- New p1rec/spread_status_code.py (main IPS, in place; records in p1rec/bak_spread/written.json, first-run IPS backup
  base.ips; 149 words, hook 0x18F2184):
  - 0x6CC220 `pacibsp` -> stub. A skill whose 配置確率 (+0x27A) is not 0xF0 -> the game's function, unchanged.
  - A "spreader" (0xF0): each skill in its grant list goes through 0x6CC220 to every unit on the 4 adjacent squares
    with the unit's army byte, not to the unit itself. The spreader is never added to a map unit. Returns 1.
  - The base rows keep their own grants to the target. If a grant path ever bypassed 0x6CC220, only the spread would
    be lost.
  - **Order:** in-place script. Run it again after any script that rebuilds the IPS from an older backup (as
    closecall_anyhp_code.py).
- prestige_data.py (previous: prestige_data.before_part13.py), SPREAD rows = copy of SID_[e]特別な踊り[演出] (hidden,
  周期 08 05 寿命 1), timing 0, 表示 4, no effect animation, 配置確率 0xF0:
  - Fortuna (row 42, new): SID_FW_P_特別な踊り (base SID_特別な踊り（個人）＋＋, Lv 100) co-learns
    SID_[e]FW_P_特別な踊り[付与]. That is a copy of the 個人極 [付与] row (timing 12, 効果対象 2) that grants the three
    dance statuses plus SID_[e]FW_P_特別な踊り[拡散] (the same three). The old [付与] is disabled once the prestige is owned.
  - Lyrah (row 89, completed): SID_FW_P_傀儡糸 grants SID_混乱効果 and SID_[e]FW_P_傀儡糸[拡散] (SID_混乱効果).
  - Text: "When using Dance, grants all stats +8 for the current phase and restores 30 HP to target ally and allies
    adjacent to target." / "If unit's magical attack hits, inflicts Confusion on foe and on foes adjacent to it."
- Not verified: anything in game. Not checked: whether 0x6CC220 honours Confusion's 耐性スキル for adjacent foes; units
  of other armies (e.g. green allies) next to the target are not included. Fortuna herself is included when she
  stands next to the danced ally (she is an ally of the same army).
- prestige_skills.py: 89 prestige rows, 98 helpers; 31 helpers in freed game numbers (54 left). Second run of the
  patch script and of prestige_skills.py: byte-identical. package.sh release: rc 0, 4 x "problems [] 0".

## Outfit button: Maria and Castor cycle like Lyrah (owner 2026-12-04 to-do; untested)
- Owner: "fix maria and castor exactly the way you fixed lyrah in outfit switching"; Maria = "class outfit (add if not
  present), outfit/hair/accessories 104, outfit/hair/accessories 105"; Castor = "class outfit, part1/2 look, knight look"
  (owner 2026-12-04 picked the knight look = the mod's armour CD_348a, not the story knight's CD_348d).
- Found: only the FWSW rows are live (Original Outfits is always OFF). Maria's Martila row had an alternative
  [AID_マーナ, SID_[e]FW_mk_MariaLook, FWSW] (her body on a mount) that matched in every class, so value 1 showed no class
  outfit; Castor's alternate row (AID_カストール騎士 / FWALT, FWSW) gave CD_348a, the same as his normal look.
- Traced (game code): values 1 / 2 set +0xE2C bit 8 (0x7F0158); 0x7F0168 then skips the block that adds デフォルト衣装
  ([0x2219D38], 0x7F0240) from the class lock, so value 1 has no デフォルト衣装 even with 前期 / 後期デフォルト兵種 = 137 classes.
- p1rec/outfit_alt_data.py (package-time; previous outfit_alt_data.before_mariacastor.py), MARIA_CASTOR step after LYRAH,
  rows found by content:
  - Maria: 105 head / body rows get FWT3; the no-outfits 104 head / body rows get FWSW + !FWT3 alternatives (the body row
    with the 105 body row's groups, so the riding-pose gate is kept); new row after the 104 body row: 104 body only
    (体モデル, 足音, 鎧(服)材質) for FWSW + !FWT3 + JID_無職 / デフォルト衣装 / デモ / 拠点; the Martila row's MariaLook
    alternative also needs デフォルト衣装 + FWT3, its 拠点 / デモ ones FWT3.
  - Castor: CD_348a rows (body groups, 腰の武器なし) get FWT3; CD_110 / CD_110(-B) rows get FWSW + !FWT3 alternatives.
  - Values: 1 = class outfit; 3 = Maria 104 / Castor CD_110; 4 (and 0 / cutscenes) = Maria 105 / Castor CD_348a.
  - Both leave PICKS (15 left) and join P3_PIDS (52).
- p1rec/outfit_cycle_code.py re-run (it reads the two lists). Built table checked row by row (Maria 2228-2235, Castor
  2248-2256).
- Not verified in game: the looks per value, Maria's class outfits with her 105 head.

## Fortuna, Eishet, Solel: class outfits (owner 2026-12-04 to-do; untested)
- Owner: "fortuna, eishet and solel have no class outfits". Their base row ([AID] alone) carried the body (Fortuna CD_008,
  Solel CD_003, Eishet CD_103), so it won in every class (as Lyrah's row 2218 did).
- p1rec/outfit_alt_data.py, CLASS_BODY step after MARIA_CASTOR: 体モデル / 足音 / 鎧(服)材質 move into a new row right
  after the base row keyed [AID, JID_無職 / デフォルト衣装 / デモ / 拠点] (the layout of vanilla Cara's rows 2196-2197).
  Eishet's on-foot set AB_103FA_W# (her base row's only animation) moves into a second new row keyed [AID, JID_無職] /
  [AID, SID_歩兵, デフォルト衣装, !重装移動, !資格試験] / [AID, デモ] / [AID, 拠点], which is also the riding-pose fix left
  open in "Solel, Lyrah, Gladius, Maria: riding pose" (it needed an inserted row; done at package time, no row shift for
  the data scripts).
- Class bodies: the 60 female class body models exist as variants a / b (Fortuna, Eishet 体格 1), male models as used by
  vanilla 体格 4 units (Dietrich). The letter per 体格 is inferred from the files and vanilla use, not traced.
- Not verified in game.

## Outfit button no longer looks greyed out (owner 2026-12-04 to-do; untested)
- Owner: "for some units the class switch option is greyed out but you can still press it".
- Traced: 0x16E9AB8 calls 0x1496230 and sets the button's UI state "Default" (1) or "Disable" (0). 0x1496230 tested the
  availability bits (avail & 3 != 0, avail & 4 == 0, avail & 8 == 0) that the enable query 0x14962A0 and the toggle no
  longer test since outfit_cycle_code.py.
- p1rec/outfit_cycle_code.py (previous outfit_cycle_code.before_grey.py): after its person / 衣装-hash tests, 0x1496284
  'b.eq' -> b 0x1496290, 0x1496290 -> mov w0, #1, 0x1496294 -> nop. Nothing else branches to the two words (checked
  0x1400000-0x1800000). 503 words; second run identical; the other in-place records (spread, closecall) intact.

## Capes clipping into mounts: findings only (owner 2026-12-04 to-do; not built)
- The owner's "collision markers" are the cloth colliders on the mount models (CHANGES 1.4: Cavalier CD_298 HipCol /
  Spine1Col / Spine2Col; Ornius / Caladrius colliders enlarged or added).
- Survey of the mount models used in AssetTable (string search, not a parse): every horse armour / tail has the three
  Loc_C_*Col locators; none on the pegasi (BD_273 / 274, CD_280 / 294 / 296), dragons (BD_275, CD_286 / 295), the
  elephant CD_284, the chariot CD_278. Birds keep 'col' data on bones (mod-edited). Whether pegasi / dragons carry 'col'
  on bones needs the bfres user-data parser.
- Blocked: the capework tools (skl.py, ud.py, bird_col.py, fan_col.py, cape_like_*.py) are not on this PC or in the repo
  (only resdic.py at the repo root); every earlier pass also needed an in-game look.
- The vanilla 条件セット sheet (AssetTable sheet 5) flags the characters with capes (追加フラグ マント, per AID, some only
  in Part 3 / Parts 1-2); kept here as the list to test with.

## Capes clipping into mounts: Gilchris, Klapka, Majide, Nathan, Creek (models; untested)
- Correction to the findings entry above: parsed with capework/ud.py, every mount model carries 'col' cloth colliders on
  bones (pegasi BD_273 / 274, CD_280 / 294 / 296; dragons BD_275, CD_286 / 295; elephant CD_284; chariot CD_278; horses).
  The earlier "no colliders" came from a locator-name search. What differs is the rider's cape: joints without
  cloth_use_capsule do not collide. Survey of every playable default-outfit body (capework, list given to the owner).
- Owner picked the units (Gilchris, Klapka, Majide, Nathan, Creek) and the method: CD_348a's setup (Eshmel's values,
  cape_like_eshmel.py): first chain root cloth_param [0.6, 0.15, 0.5], cloth_param2 [0, 0.3, 1], its cloth_tag kept,
  cloth_use_capsule; every other cape joint cloth_use_capsule + cloth_radius by depth (first chain 0.02 / 0.06 / 0.07,
  other chains 0.04 / 0.05 / 0.06 / 0.07); bend limits off. Creek's root keeps its tag 3 and cloth_quiver. Nathan's
  CD_117 has no cloth_param root (no cloth_tag in the file), so his 6 joints only get capsule + radius.
- Vanilla: Gilchris CD_115 already had capsule on 16 of 17 joints but radius 0 and the root param [0.3, 0.13]; Klapka
  CD_138 and Majide CD_095 had records only on the root (and Majide's Mt_12 limit); Nathan CD_117 limits only; Creek
  CD_118 capsule 0 on Mt_01, nothing on 4 joints.
- New records cannot fit in place on these files, so the tool adds them: bone user-data / dictionary pointers are in the
  relocation table even when 0; new arrays, dictionaries, data and missing strings go into the zero padding after
  section 0 (section 0 extended over it, new pointers added to section 0's relocation entries; the relocation table is
  the file's last part). Majide's padding is too small (0xEE): his block is at the end of the zero gap between section 3
  and section 4, pointers listed under section 0 (every section pointer is 0 in these files). Joints with equal records
  share one array. Checked by the script: old pointers unchanged and still listed, new pointers listed, records read
  back, dictionaries equal to resdic.build, other bones byte-identical, no other byte before the relocation table differs.
  This file-growing method is new (1.4's CD_348a was in place): if one of these units fails to load, this is the cause.
- Script: capework/cape_eshmel_grow.py, run by capework/cape_grow_run.sh (from the game's models each time; no backup
  needed: none of the five was in the pack). Output Mods/romfs/Character/CD/{115,138,095,117,118}. Untested in game.

## Outfit button: dressed-up looks removed; Orchel in the Lyrah format; Maxim's Part 1-2 look is Jester (owner 2026-12-04; untested)
- Owner: "Remove all 'dressed up' alt forms, they look no different". outfit_alt_data.py PICKS: AID_レダおめかし,
  AID_オリンピアおめかし, AID_シロッコおめかし, AID_バッカニアおめかし, AID_ムウおめかし removed (Leda, Olympia, Sirocco, Buccar,
  Mu now cycle class -> Part 1-2 -> Part 3). Orchel's disguise (AID_オルヘル変装) removed too (her value 5 is below).
- Owner: Orchel's Part 1-2 look had no mask; "follow the Lyrah format (class - masked with part 1 outfit - unmasked with
  part 1 outfit - unmasked with part 2 outfit)". Found: AID_オルヘル仮面無し is a global key (Variable.bin: ON while
  進行_容姿変化_同期_オルヘルが猫の仮面を装着 is OFF), so the story unmasked rows ([AID_オルヘル, AID_オルヘル仮面無し]: head HD_021 /
  HR_021, body CD_021x; blaze face AF_021e) replaced her masked look (base row: head null + AC_021, body CD_021) at every value.
  Now (ORCHEL_MAXIM in outfit_alt_data.py): those three rows' alternatives get FWT3; new rows, all with !デモ: unmasked head
  (copy of the 仮面無し head row + the base row's マスク０-２) for FWT3; body CD_021 for FWT3 + !FWALT + JID_無職 / デフォルト衣装 /
  拠点; body CD_021x for FWALT + the same; the 仮面無し blaze face for FWT3 + SID_ブレイズ中. Values: 1 class outfit + unmasked
  head, 3 masked + CD_021, 4 unmasked + CD_021, 5 unmasked + CD_021x. Her Part 3 look (CD_009 / HR_009) and the disguise are
  no longer on the button. "Part 2 outfit" = CD_021x is read from the story rows (the unmasked rows use it).
- Owner: Jester (Maxim's Part 1-2 identity; the story's ジェスター persons use MPID_Maxim) "should be with face paint and
  Mohawk". The Jester head row (HD_028x / HR_028x / AF_028x, 容姿 ジェスター) and its body row matched only AID_ジェスター, a
  global key ON between 進行_変化_マクシムがジェスターになる and 同期_日付_ジェスターからマクシムに戻る. Both get [AID_マクシム, !FWT3]
  alternatives (body: + JID_無職 / デフォルト衣装 / 拠点): value 3 is Jester. Value 1 (class outfit) has FWT3 and keeps his head.
- Cutscenes unchanged: events always have FWT3 and デモ and never FWALT; the story rows keep matching there and the new rows
  carry !デモ. Checked with a row simulator on the built table (Orchel with the story key on / off, Maxim with / without
  AID_ジェスター, values 1 / 3 / 4 / 5 and an event): only the intended looks changed, event results identical.
- outfit_cycle_code.py re-run (PIDS: 9 picks + PID_オルヘル = 10): "P3 52 ALT 10 ... words 479"; second run identical; the
  spread (149) and closecall (19) records intact. outfit_alt_data.py backup: outfit_alt_data.before_orchel.py.
- The new blaze row is a copy of the 仮面無し blaze row (表情アニメ AF_021e, 容姿 オルヘル仮面無し豹変) with its condition replaced.
  A first version copied those two pointer fields by hand into a copy of the Part 3 blaze row; that broke later row
  inserts (one run: segmentation fault, one: AttributeError in transplant.copy_slots) and was dropped.
- package.sh release: rc 0, 4 x problems [] 0; simulator on the built single-pack table = the scratch result; blaze face:
  value 3 null / オルヘル豹変, values 4-5 AF_021e / オルヘル仮面無し豹変, events unchanged (オルヘル３部豹変).

## Outfit button: Orchel's 4th look is her Part 3 outfit, unmasked (owner 2026-12-04; untested)
- Owner: "Orchel option 4 should be part 3 outfit unmasked" (was unmasked + CD_021x, the Part 2 outfit).
- p1rec/outfit_alt_data.py ORCHEL_MAXIM: the new unmasked head row and the new 仮面無し blaze face row get !FWALT (like the
  CD_021 body row already had); the CD_021x body row for FWALT is no longer added. At value 5 none of the new rows match,
  so her own Part 3 rows decide: body CD_009, head HD_021 + hair HR_009 (unmasked), 容姿 オルヘル３部, blaze face AF_021e /
  オルヘル３部豹変 (the same look the simulator gives for events). Values 1 / 3 / 4 unchanged.
- package.sh release: rc 0, 4 x problems [] 0. Row simulator on the built single-pack table: Orchel v5 = the Part 3 look
  with and without the story key AID_オルヘル仮面無し; v1 / v3 / v4, Maxim and every event result identical to before.
  outfit_cycle_code.py needs no re-run (PIDS unchanged).

## Fix: Original Difficulty, maps without a DispoN file loaded no units (owner 2026-12-04; untested)
- Owner: with difficulty changes off (Original Difficulty on), Dietrich chapter 2 spawns no enemies or allies. A player's
  save there (Dietrich route, Part 1 ch 2 = SC12_01, saved before the map) gets an instant game over; that save has
  因果報酬_レベル_6章以降 = 1 and no 因果報酬_状態_6章以降, i.e. Original Difficulty on (checked by hash in the save).
- Cause (code): pack_switch_dispos_code.py's fallback DB tested and rewrote byte 15 of the path, but in
  'GameData/Dispos/' the s / N is byte 14 (byte 15 is '/'). The test never matched, so the fallback never ran and every map
  with no DispoN file (the 41 whose no-difficulty version equals the normal one; SC12_01 is one) loaded an empty list.
- Fix: index 14 in both instructions (0x15EF014 ldrb, 0x15F380C strb); the script also asserts byte 14 of the game's
  string is 's'. IPS diff: exactly these 2 words. Run twice, identical. Previous script:
  p1rec/pack_switch_dispos_code.before_idx14.py. No save edit needed: the map loads from the file when it starts.
- package.sh release: rc 0, 4 x problems [] 0; the zip carries the fixed IPS. Not verified in game; maps that do have a
  DispoN file (e.g. Part 2's SC30 maps) take the unchanged path.

## UK English: the mod's text in Msg/EUen (owner 2026-12-04; untested)
- Owner: "The new added stuff don't have description in UK English, only US English" (screenshot: blank ability name).
  The mod shipped only Msg/USen and Msg/CNzh; a UK English game reads Msg/EUen, so it showed the base game's files.
- Checked: for all 43 files the mod ships in Msg/USen, the base game's (update 131072) USen and EUen files are
  byte-identical. New p1rec/msg_euen.py copies the mod's USen files to Msg/EUen in the single pack (asserts the base files
  are equal when the dump is present, else that each file is one of the 43 checked); package.sh runs it after building the
  single-pack tree (previous package.before_euen.sh). out143 is unchanged.
- package.sh release: rc 0, 4 x problems [] 0, "EUen: copied 43 files from USen (checked against the base game)"; the zip
  has Msg/EUen with the same 43 files. Other languages (EUfr / EUde / EUes / EUit / USes / USfr / JPja / KRko / TWzh) still
  show the base game's text for the mod's additions.

## Released: v1.7.1 as a public GitHub release (owner 2026-12-04: "make public release")
- https://github.com/Tinkyup/tinkys-fw-overhaul-dev/releases/tag/v1.7.1, asset Tinkys.FW.Overhaul.v1.7.1.zip (102524765
  bytes, the package.sh release build of 297f480). Tag v1.7.1 points at the remote main (local commits since the baseline
  are not pushed). Includes the untested fixes above (Original Difficulty fallback, EUen, Orchel / outfits, capes).
- Found while doing it: the GitHub repo reports visibility PUBLIC (CLAUDE.md says it must stay private; it holds main.mem,
  gd/x and the arcs). Not changed; raised with the owner.

## Prestige abilities: icons of their original skills (owner 2026-12-04; untested)
- Owner: "do the prestige skills have icons - they should be the same icon as their original skill".
- Found: the game takes the icon from Skill.bin 表示アイコン (field 154), else from the texture IconSkill_<SID> (Icon_Skill
  archive, names checked in the update's Layout/Textures/Icon_Skill.arc). 45 of the 89 prestige rows had copied an icon name
  from their base; the other 44 bases rely on IconSkill_<base SID>, which the prestige SIDs (SID_FW_P_...) don't have, so
  those 44 had no icon.
- p1rec/prestige_icons.py (backup p1rec/bak_prestige_icons/Skill.bin): those 44 get 表示アイコン 'IconSkill_<base SID>'
  (each texture asserted to exist). Checks vs the backup: only field 154 of prestige rows changed; row order and skill
  numbers unchanged; second run byte-identical. prestige_skills.py sets the same for future runs (previous
  prestige_skills.before_icons.py).
- package.sh release: rc 0, 4 x problems [] 0; all 89 prestige rows have an icon in the built pack.

## Perch "observe": added units animate like the game's own (owner 2026-12-04; untested)
- Owner: at the perch in Part 3, the added units don't animate when Eshmel observes them as a bird; only the lips move.
- Found (Bird.msbt, 74-byte attribute record + AOCM byte per line): all 803 real game lines have attribute byte 69 = 1
  and AOCM 255; only the game's 8 blank placeholders (Cleobulus / Myson m01_01, m01_02, m03_01, m04_01) have 2 / 254.
  bird_build.py copied the new lines of 28 units from the placeholder MID_SV_Bird_Cle_m01_01 (and filled the 8), so 392
  lines per language had 2 / 254. The 7 units built from their own game greeting (Maxim, Centurio, Hong Hua, Nathan, Troy,
  Aswan, Hrih) already had 1 / 255. The earlier speaker + expression fix did not change these two values.
  What byte 69 and AOCM do is not traced in game code; the link to "only the lips move" is inferred from the pattern.
- p1rec/bird_attr_fix.py (in place, backups p1rec/bak_birdattr/): those lines -> 1 / 255 in USen and CNzh (EUen is the
  package-time copy of USen). Checks vs the backup: labels, texts, attribute strings and styles unchanged; only those two
  values on 392 lines per language; second run identical. bird_build.py does the same for future runs (previous
  bird_build.before_attr.py).
- package.sh release: first run crashed with a segmentation fault inside python3.14 in outfit_alt_data.py (inputs of that
  step unchanged; kernel log: same instruction address as an earlier crash today, ip 0x54dfca / 0x54dfd7), so likely an
  intermittent interpreter crash, not a data error (not confirmed). Second run: rc 0, 4 x problems [] 0; the zip's
  USen / EUen / CNzh Bird.msbt are the fixed files.

## Build: one retry for the two outfit steps after random Python failures (2026-12-04)
- Four package.sh runs today failed in pack_switch_outfit_data.py / outfit_alt_data.py with unchanged inputs: three
  segmentation faults inside python3.14 (kernel log: _PyEval_EvalFrameDefault+0x11FA / +0x1207, same address each time) and
  one KeyError inside isschema.Schema on a key it had just checked. The same steps pass on other runs. Cause not found
  (Python 3.14.4 or this PC / WSL); not a data error.
- p1rec/package.sh (previous package.before_retry.sh): py_retry runs those two steps with -X faulthandler and once more on
  any failure. Both steps build their output from other trees and write it at the end (outfit_alt_data.py asserts
  "already applied" if its output were already there), so a retry is safe; a real data error fails twice and stops the build.

## Perch voices always on; four more units get a clip (owner 2026-12-04: "both"; untested)
- The perch plays V_PTV_<voice>_Bird for the observed unit and picks the expression from the played clip's number
  (FacilityScene 施設_PTV表情). Checked in the update's voice cue lists (Sound/Data/Voice/data_sound_V_System_*): of the 28
  units the mod added to the perch, 11 have a _Bird cue (Anna, Aurora, Kalla, Jurah, Smyrnos, Credna, Mars, Gladius,
  Cleobulus, Myson, Klapka); 13 have none but have clip 16 (Castor, Mahna, Long, Fortuna, Eishet, Gillquils, Shinra,
  Cirnesh, Cheyenne, Orpheus, Solel, Lyrah, Tahonia); 4 have none of 16 / 17 / 08 / 07 (Ganshin 20 / 30, Lechner 12,
  Hyoushi 12 / 13 / 26 / 36, Dayan 11 / 12 / 13 / 30). Voice code = Person 識別子 + digit is inferred from the folder names.
- p1rec/perch_voice_base.py: the 'Perch Voices' routine (perch_voice.py) now in the base IPS, fallback 16, 17, 08, 07,
  11, 12, 13, 20. Rewritten as a loop over the numbers packed in one register (54 words; the unrolled form needed ~23 gaps
  and cbz / cbnz reach only +-1 MB). Placed in 0x1790000-0x1870000 away from the old folder's words: only the call site
  0x14C6820 is shared, so a player who keeps the old folder still gets a working routine. Records
  p1rec/bak_perchvoice/written.json, old folder IPS kept as bak_perchvoice/option_folder.ips. IPS diff: 54 new words, no
  existing word changed; second run identical; routine read back (formatter / exists calls, packed list 16..20).
- Folder 'Perch Voices' removed; README: its row removed, a Perch line under Items and looks, delete-the-old-folder note.
  (previous README: p1rec/README.before_perchvoice.md)
- Body motions are not per unit: the perch motions (BirdGreet / BirdFeed / BirdPutArm* / StdReaGood / StdReaBad /
  EmoTalkAction*) exist only in the shared AE_999F / AE_999M sets, which every unit gets in hub scenes.
- package.sh release: rc 0, 4 x problems [] 0 (two earlier runs failed in the outfit steps, see the build entry above);
  the zip has no Perch Voices folder and carries the new IPS.

## Enemy levels: the prologue's Eshmel no longer counted in Parts 1-2 without the folder (owner 2026-12-04; untested)
- Report: without "Enemy Levels Whole Army", a new route (no carry-over, no NG+) has Lv 43 enemies with a Lv 1 army;
  "the game is counting Eshmel from prologue as in the army". The base (top-10 average, 0x122F8E0, stored at game
  state +0x44) is computed when the Part changes (0x7186AC) and also by timeline type 11 (0x71ACE0); entering Part 1 the
  prologue's Eshmel (guest) is still counted.
- p1rec/eshmel_level_code.py (base IPS, in place, run after power_code.py; records bak_eshlevel/written.json, replaced
  word bak_eshlevel/replaced.json, first-run backup bak_eshlevel/base.ips): 0x122F9B0 (was 'b 0xEA1168', power-score
  stub) -> 18-word stub at 0x17EA284: skip the unit (0x122FA8C, the loop's next-unit path) when it is a guest (the
  loop's own 0x8534F0 result, still in w0), its Person roster number (+0x30) is 39 (only PID_イシュマール) and Part
  ([[0x220AB10]+0x3C]) is 1 or 2; else on to 0xEA1168 as before. w0 not written between 0x122F988 and 0x122F9B0 in
  vanilla or the folder's code. A recruited (non-guest) Eshmel still counts; Part 3 unchanged. IPS diff: 0x122F9B0
  changed, 18 words added, nothing else; second run identical.
- Not verified: in game; that a recruited Eshmel never carries the guest skill (if the join reuses the prologue unit
  and it stays a guest, he is left out of the average, nothing else changes).
- Trace for the owner's question (which Eshmel in Part 3), code only: every join (0x1231D40; clear-data join 0x8F4970
  pre-check 0x8F4550 -> 0x6EC820 over forces 0/4/5/6/7) reuses an existing unit of the character, and the Part 3 import
  (Timeline_Part3_Ism row 18, type 69, 0x8F3280) skips a record when the pool already has a unit of that character
  (force != 9, 0x8F381C-0x8F39E8). So there is never a second Eshmel; Part 3 keeps whichever Eshmel unit exists, and the
  Part 2 record only joins if none does. Which one exists on a clean run is not settled: the available saves (in205/000)
  hold an Eshmel in UnitPool in every Part but were edited (Lv 50 army).
- package.sh release: rc 0, 4 x problems [] 0; zip IPS identical to out143.

## Three optional folders now part of Mods (owner 2026-12-04: required, "Merge into Mods")
- Class Abilities Follow Class (69 words), Keep Own Mount (3), Dining Invite Anyone (1) merged into the base IPS by
  p1rec/merge_required_folders.py; folders removed (their IPS kept as p1rec/bak_reqmerge/<folder>.ips, the source from now
  on; first-run base backup bak_reqmerge/base.ips; records bak_reqmerge/written.json). Checked: no byte overlaps the base
  IPS or any other folder. IPS diff: 73 words added, nothing changed or removed; second run identical.
- If a builder (exefs/class_abil_patch.py, exefs/keep_mount.py) is run again it recreates its folder: run
  merge_required_folders.py after it (it takes the new folder IPS and deletes the folder). Also run it after any script
  that rebuilds the base IPS from an older backup (with perch_voice_base.py and eshmel_level_code.py).
- README: the three table rows removed; bullets under Classes and growth (class abilities), Units and recruitment (own
  mounts, dining); the delete-old-folders note lists them. Previous README: p1rec/README.before_reqmerge.md.
- Groups the owner left as they are: Enemy Levels Whole Army, Enemy Copies Not Deployable (README "required"), Recruit
  Without Story Switch, Mount Deeds, Battalion Contracts, Authority Manuals, Echo Bundles, Drills In Every Part ("Needed for").

## Screen Space Reflections: owner reports no visible change (2026-12-04, finding, nothing changed yet)
- 0xBAC1A0 is gfxa::MainPassGeneral::SetupForwardPass (RTTI of the lambdas it builds). The NOP at 0xBAC3E0 makes it take
  the Enabled branch (0xBAC3E4 -> 0xBACA98 block: forward-pass lambdas 0x2008520 / 0x20085B0, TaskSSR node 0x2008640 at
  0xBACDC0, TaskForward::Base 0x20088F8). But the disabled branch (0xBAC4A0 -> 0xBAC6D4 block) also builds a TaskSSR node
  (0x2008640 at 0xBAC8CC); TaskSSR is built nowhere else. So the bit does not switch the SSR pass on or off by itself; what
  the two variants differ in is not traced yet.
- Setting defaults (constructor 0xADF860): RenderResolution 1, RaySamplingCount 32, IntensityMultiplier 1.0 (+0x4B0).
  The SSR setting is created at 0xABA024 / 0xAC8FA8 (stored at +0x158 of its owner); the reader at 0xBAC3C0 takes it from
  slot +0x30 of a different list, whose filling is not traced (a null there skips the Enabled branch).
- Game files (owner: "dig the game files"): romfs Graphics/Settings/**/*.set are MessagePack scene settings with an 'SSR'
  group (526 files, update over base). SSR Enabled true in 52 scenes (Btl 32, Dng 5, Hub 13 incl. Hub_000_A1 and its
  A11-A21 variants, Ptd 2), false in 2 (Btl), unset in the rest. Every enabled scene sets its own values:
  RayMaxDistanceWorld 50-150 (120 most common), GlosinessClip 0-0.8, RenderResolution 1 (50%) or 2 (75%),
  RaySamplingCount 32 (one 16). So the folder changed nothing in those 52 scenes, and elsewhere SSR ran with the engine
  defaults (constructor 0xADF860, mapped by type to the files' values): RenderResolution 1, GlosinessClip 0.0,
  RayMaxDistanceWorld 10.0, RaySamplingCount 32, DepthCompareBias 0.03. A 10-unit ray reach is the likely reason for
  "no visible change".
- Fix (p1rec/ssr_on.py, previous ssr_on.before_dist.py; folder now 2 records): constructor default RayMaxDistanceWorld
  0xADFA04 'mov w8, #10.0' -> 'mov w8, #100.0'. Affects only scenes without their own value (none of the 52 enabled ones).
  No overlap (used() check). Max Quality folder unchanged (it already overrides RenderResolution -> 3 and ray count -> 64
  in every scene, the 52 included). README rows rewritten (the old text said the game leaves SSR off; wrong).
- Not verified in game; whether a scene with no SSR group at all gets a setting object in the slot read at 0xBAC3C0 is
  not traced (null skips the Enabled branch).
- Water (owner: "the water had the unused ssr code"): Shaders/Presets/Map.presetb gives the MapWater preset (presets Water,
  Water_TransAddWaveSpec, Water_Refraction) four passes: Default / Forward -> MapWater, SSR -> MapWater_ssr,
  TranslucencyDepth -> MapWater_depth (programs in Shaders/map.bfsha). The pass name 'SSR' (0x1B270AE) is drawn by the
  TaskSSR code (0xB92AA0, material pass draw at 0xB92F94, no condition before it in that function; also 0xB91BE0). So the
  water's SSR program runs wherever the SSR task runs: already in the 52 scenes, and with the folder in every scene. No
  separate switch for water found. Not verified in game.
- Max range (owner: "all ssr at max range possible in the max quality pack"; p1rec/ssr_max.py, previous
  ssr_max.before_range.py; folder now 10 records): RayMaxDistanceWorld is loaded into s9 at 0xBAC5AC (disabled branch)
  and 0xBACA98 (enabled branch) and only stored into the pass constant buffers; no CPU limit. Both loads -> stubs
  0x17EEE24 / 0x17F9104: w10 = 1000.0, fmov s9, w10, back (w10 is overwritten two instructions later at both sites).
  1000 = about 7x the farthest game value (150); a larger number has no code limit but the same 64 rays then cover a
  longer path (coarser steps). Applies to every scene, the 52 included. Not verified in game. README row updated.

## Enemies: growths tiered 400 / 450 / 500, named enemies +10, level and stat caps 255 (owner 2026-12-04; untested)
- Owner: "Enemy units still have the stats and level cap at 99, remove them as well" / "bump all enemy units growths to
  tiered 400-450-500 (depending on the size and rank)". Choices: rank + monster size; Balor's dragon 500, Underworld Pillar
  400; enemy level cap always 255 (not tied to the No Level Cap boon); Original Difficulty ON = the base game's enemy
  values ("Mod values only"). Named enemies with their own growth: "give them flat +10% growth on each stat, but don't
  duplicate this if I am using a non-player character in vanilla, like maria and lyrah".
- Data (p1rec/enemy_tiers.py; backups p1rec/bak_enemytiers/Job.bin, Person.bin; recomputes from them, idempotent, every
  other cell checked unchanged):
  - Job.bin generic growth (fields 56-63, used for any stat a person has no own growth for; 0x6D77C0 / 0x6D6EB0) of all
    123 classes that have one, scaled from the current spread (350; Balor 450, Pillar 340) to the tier, exact total:
    rank 1-2 (Soldier, Swordsman, Archer ...) 400, rank 3 (Sniper, Guardian ...) 450, rank 4-5 (Swordmaster, The Blade
    ...) 500; rank 0 monsters by move type: 1 / 5 / 7 / 12 / 13 -> 400, 8 (flyers, dragons) -> 450, 10 / 14 / 15 / 16 ->
    500; JID_バロール竜 500, JID_冥界の柱 400. Result 41 x 400, 29 x 450, 53 x 500. Cha unchanged.
  - The base game's HP..Res generic growths (gd/x; JID_FW_マーズ竜 = JID_マーズ竜's) packed for the switch: value/5 in 4
    bits per stat into fields 65 (+0x174) and 76 (+0x18A), the sight growth cells, 0 in every class before (asserted). The
    game never asks for growth index 9: the level-up loops use 0..8, the status screen 0..8 / 10 / 11 (table 0x1C1A1A8).
  - Person.bin: 193 named enemies +10 on each own-growth stat (HP..Cha), and field 96 (sight own growth, +0x22E) = 10 as
    the marker the switch subtracts; list in bak_enemytiers/buffed.json. Who: no roster flag (フラグ bit 0), a full own
    growth sheet (all 8 of HP..Res set), seen on an enemy side (Dispos 軍 1, mod over base; Gmap 勢力 メンバー; CmdBtl
    Member *_E / *_B) or an EN / GM ID, and never on the player side (Dispos 軍 0, CmdBtl *_P / *_A, 進撃固定). Left out:
    roster rows (the Maria / Lyrah / Solel you field are roster rows), test rows, PID_DN_* (in no table checked; side
    unknown), rows only on armies 2 / 3, and partial sheets (1-7 stats): PID_EN_* / PID_GM_* encounter monsters, the
    PID_SL_01 wolves, skeleton soldiers, the low-HP priest; their other stats already use the tiered class growth.
    替 stand-ins (full sheets copied from the named character) are included.
  - Order: run after p1rec/enemy_growth.py, which copies its own 2026-12-01 backups back over Job.bin / Person.bin.
    make_nodiff.py restores Job 56-77 (zeroing the packed cells) and Person growths in the no-difficulty tree; that tree
    is only an input of pack_switch_dispos_data.py (Dispos), so this does not reach the shipped pack.
- Growth and stat caps, code (p1rec/enemy_switch_code.py; base IPS in place; bak_enemysw/written.json, base.ips; 162
  words, stubs in 0x6E0000-0x7D0000):
  - Growth readers G1 0x6D77EC and G2 0x6D6EB0 ('ldrh wN, [.., #0x21c]', own growth): Original Difficulty OFF -> the
    game's code. ON -> own growth minus the person's marker (+0x22E), or, when the person has none for that stat, the
    packed base value for HP..Res (Cha: Job +0x162 as before).
  - Stat caps: the Person cap reads at C1 0x6DF28C / C2 0x6DF364 (cap getter 0x6DF260) and C3 0x6DEFA0 (stat clamp
    0x6DEF38): a person without the roster flag gets 255 while Original Difficulty is OFF; roster persons (255 in the
    data already) and the switch ON keep the stored value (99 for enemies). The class caps are 255 for all classes.
  - x16 / x17 are written before any read in the three functions (checked to their ret); x30 saved by their prologues;
    the instruction after each site does not read the flags. All four growth paths and the caps walked in the patched
    image.
- Level cap, code (p1rec/enemy_level_cap_code.py + p1rec/level_flow.py; base IPS in place; bak_enemylvcap/written.json,
  replaced.json, sites.json, base.ips; 828 words, 140 of level_cap_code.py's 175 site words replaced):
  - A Person has three level pairs: 成長 (fixed +0x1BA / relative +0x1BB), 表示 (+0x1BD / +0x1BE, relative to the growth
    level), 経験 (+0x1BF / +0x1C0). Relative = army base (state +0x44, + the +0x80 bonus) + offset, clamped 1..99 in every
    spawn / descriptor builder; the unit setup 0x6D3200 and the auto level-up 0x6D6BE0 clamp again. All must pass enemies.
  - New routine CP (x0 = person) / CF (w0 = roster byte) at 0x1001048 / 0x1001050: no person or roster person -> CAP
    (level_cap_code.py's, 0x1003E04: 255 with the No Level Cap boon ON, else 99); else Original Difficulty ON -> CAP;
    else 255. Saves the flags and x16.
  - Sites, by the game code (level_flow.py: a register counts only if every path into the site last used it as the base
    of a Person level-field or unit-field load, with no write in between): REG 60 (person / unit register -> stub calling
    CP), STASH 13 (the person register was overwritten by the offset load: 18 loads hooked to also load the roster byte
    into w17 first, 3 of them unit loads [x20+0x1F2] on the player-force paths of 0x803FA0 / 0x8046F0 via
    [unit+0x188]; x17 unused in those functions except a loop in 0x803FA0 that writes it first; no call / x17 write
    between load and site on any path), PAIR 59 (a cmp right after its clamp's mov -> 'cmp wN, wM'), WIDGET 8 (level
    number widgets 0x18C4AE0 / 0x18D7630, max -> 255; display only).
  - Left on CAP (35): EXP gain / level from EXP (0x8B49F4, 0x8CD5C4), level-up loops (0x7FFA44, 0x177ACE8), the drill,
    EXP / level-up screens (incl. the EXP-table clamp 0x178B1DC / 0x178B1FC), and clamps of the bare army base (0x9B4914,
    0x14DB8B0, 0x15622E8, 0x15C71DC, 0x1684270), which passes 99 only when your levels do, i.e. when CAP is already 255.
  - Checked: within each clamp (sites within 0x40 bytes in one function) all halves are changed or none (a half would
    turn Lv 99 into 255). Idempotent; --undo gives back the exact previous IPS.
  - Order: run after level_cap_code.py; to re-run level_cap_code.py, run enemy_level_cap_code.py --undo first (that
    script asserts its sites are free), then both again.
- Unknown / not verified: anything in game. Guests and other non-roster allies count as non-roster too (their level can
  pass 99 like enemies'). Whether some screen or table breaks with enemy levels above 99 is not known beyond the places
  listed in the level-cap entry. Owner said nothing about Cha: the +10 includes it (own growth HP..Cha).
- README: Original Difficulty line, Stat caps line, "Enemies grow like your units" rewritten, new "Enemy level cap" line
  (backup p1rec/README.before_enemytiers.md).

## Part 1 tutorial skip prompt (owner 2026-12-04; untested)
- Owner: a "skip the tutorial?" prompt at Part 1 tutorial segments; Yes = skip but keep the unlocks / rewards. Scope
  chosen by the owner ("safe group"): arena Training (108) and Certification Exams (109) on all routes, Vandahl Trading
  Company (106) on all routes, Dietrich's Boost Combat Arts (TG12_002) and Teach Secrets (TG12_004).
- p1rec/tutorial_skip.py -> Mods/romfs/Script/hub/Hub_000_{DIT,KAI,SEO,LED}.bin.zst (new; built from hubx/*.bin, checked
  byte-equal to the update's files) and Mods/romfs/Msg/{USen,CNzh}/System_Hub.msbt.zst (new; source = the update's file,
  copied to p1rec/bak_tutskip/). Rebuilds everything from those sources each run (idempotent).
- Prompt: inserted at index 3 of the segment's first function (after its SUSPEND / EventStart / SUSPEND, asserted):
  hub::talk::ShowYesNoDialog("MID_FW_SkipTutorial", "") / IsYesNoDialogResult / JLowZ, same pattern as Hub_000_LED
  RunUnitClassChangeDance. Yes -> CALL FWSkipTut_<n>, EventEnd, RET. Nothing is constructed before index 3; no jump
  crosses it (asserted); object-variable info positions shifted. Only the target functions differ from vanilla.
  Where it appears: arena and Vandahl at the segment start (*_108_m01, *_106_m01); exam when talking to the exam officer
  (the segment has no start script: timeline 初期位置上書; officer script *_109_m01 / _m02); Dietrich TG12_002_m01 /
  TG12_004_m01 at the segment start.
- FWSkipTut_<n> makes only the calls kept from the segment's last function (arguments read and asserted), then
  hub::ReserveJumpNextTimeline (the call every one of these segments ends with; Hub_000_LED TG14_103_m01 is a vanilla
  segment-start function that calls it itself):
  arena: GainGoldFund(300) (both vanilla branches give 300; 施設チュートリアル_Hur is only set during the walk-through
  and cleared after, so left out); exam: RunItemGainCount("下級資格手形", 1), EntryFlag("禁止_転職", false) (the
  timeline clears 禁止_転職 again a few rows later); Vandahl: nothing (the tutorial gives nothing; its end trigger needs
  拠点_ヴァンダル商会取引開示済, a variable only the game code sets, not set here); Boost Combat Arts:
  RunItemGainCount("魔響石", 40), NoticeNewAction("戦技強化"); Teach Secrets: RunItemGainCount("魔響石", 50),
  NoticeNewAction("伝授").
  Left out on Yes: talks, camera, warps (TG12_002/004 warp to the temple), hub::ui::Tutorial pop-ups (those tutorials
  are not added to the Tutorials menu) and StartFacilityInstruction walk-throughs. TG12_002 Yes also skips the talk with
  Smyrnos's cat on the way (c06_LG12_006_m01, TG12_002_m02..m05); timeline row 117 still sets 共有_行動_初めてスミルノスと話した.
- Talk-read checks (HubDispos 既読済 / !既読済) on the skipped talks: all inside the segment's own phase flag, which ends
  at once, so no NPC stays misplaced. Left out of scope for that reason: Dietrich TG12_001 (renown; its phase continues
  after the talk and !既読済 TG12_001_m04 keeps a second Dietrich NPC placed), Leda TG14_003 (drink vendor needs
  MID_LGV_1LED_TG14_003_m03 read for good), and the scout / battle / show / bounty-board segments.
- Text (System_Hub, attributes copied from MID_ClassTrialMenu_ChangeConfirm): USen "Skip the tutorial?", CNzh
  "是否跳过指南？" (game's wording: 是否跳过战争篇？, 指南 = Tutorials). UK English gets the USen file through msg_euen.py
  (base USen and EUen System_Hub are byte-identical, checked).
- README: new "Tutorials" section (backup p1rec/README.before_tutskip.md). 下級資格手形 = "Beginner License" there:
  MIID_JuniorLicense, taken from the order of the IIDs in Item.bin (下級, 中級, ...) against JuniorLicense,
  InterLicense, ... (not checked by a direct link).
- Not verified: in game (the prompt's look over the hub, ReserveJumpNextTimeline from these functions, the warp-less
  end of TG12_002/004).
- package.sh release: rc 0, 4 x problems [] 0; the zip has the 4 hub scripts and System_Hub in USen, EUen and CNzh.

## Part 1 tutorial skip, one prompt per chapter (owner 2026-12-04; untested)
- Owner: "each chapter should have a free time segment - can just make skipping prompt to skip to the start of free
  time? resolve all the flags required and rewards and facility unlocks". Decisions: scouting tutorials recruit the target,
  also the two vanilla failed scouts (Theodora ch5 Sofia, Leda ch4 Catania: speaker of MID_LGV_1LED_TG14_103_m02_004 is
  カターニャ, checked); world-map one-time results granted; Cai ch3 Nigria Mine + First Delivery, Dietrich ch5 bounty board
  + Nigria Mine and Leda ch4 tavern show skipped and completed; Theodora ch4 battle still fought, battalion menu kept.
- p1rec/chapter_skip.py (new; replaces p1rec/tutorial_skip.py, which now only runs it). Outputs:
  Mods/romfs/Script/hub/Hub_000_{DIT,KAI,SEO,LED}.bin.zst (rebuilt from hubx/*.bin), Mods/romfs/GameData/
  Timeline_Part1_{Dit,Kai,Seo,Led}.bin (new in Mods; rebuilt from gd/x each run), Variable.bin (backup
  p1rec/bak_chapskip/Variable.before_chapskip.bin), HubDispos/Hub_000.bin (backup bak_chapskip/Hub_000.before_chapskip.bin),
  Msg/{USen,CNzh}/System_Hub.msbt.zst (source still bak_tutskip/). Variable.bin / Hub_000.bin are edited in place and
  check their own state (idempotent; second run: "flags already present", "changed 0 of 9"). Run it after any script that
  rebuilds those two files from an older backup.
- Mechanism (checked in code / data):
  - EntryFlag (0xcd9450 -> 0xdd6160) writes the variable map [[0x220AB10]+0x30] when the name is defined, else creates
    a variable through 0x82c460. A timeline 条件 that names an undefined variable reads ON (research 0x894BAC), so the 13
    chapter flags FW_チュートリアル省略_<route><n>章 (DIT 4-6, KAI 3-6, SEO 4-7, LED 4-5) are Variable.bin rows: copies of
    拠点_進行_初回自由行動 (initial 0, OFF/ON), inserted after 敵対_サラン in section 限定 with the free numbers 1138-1150
    (next game number 1161); row positions renumbered, game rows unchanged (asserted).
  - Timeline rows of the skipped phases get 条件 [['!<flag>']] (string[,] as in vanilla Dit row 179). A false 条件 skips
    the row and the timeline goes on (0x891200 / 0x894B20). Row counts unchanged; every other row equals vanilla (asserted).
  - World-map tutorial rows (ty16) rewritten in place: lasting commands first, then フラグスキップ(<flag>), then the rest
    of the original list in order (non-skippers get every command; only the order of the moved commands differs). The
    row-start scan 0x1576EC0 still finds 通知/コマンド強制, so 機能開放_探索/刃鳴り/おびき寄せ/畑/兵士募集/派兵/拠点興行 are
    set as in vanilla. ty41/ty40 pairs inside a chapter get the 条件 so a skipper has one world-map visit.
  - Prompt (System_Hub MID_FW_SkipTutorialChapter: USen "Skip this chapter's tutorials?", CNzh "是否跳过本章的指南？")
    after the function's SUSPEND / EventStart / SUSPEND (asserted, no object alive there: asserted from ovi). Yes ->
    CALL FWChap_<n>, EventEnd, RET. FWChap_<n> makes the calls listed below; every call not marked "added" is asserted to
    exist with the same arguments in the vanilla functions of the skipped segments.
- Per chapter (rows = timeline rows given the 条件; GM = rewritten ty16 rows, kept commands in brackets):
  - DIT 4, prompt in TG12_001_m01 at index 7 (after its SetHideNearest(false) / EventStart): SetHideNearest(true),
    名声の記録 flag, 素朴なゴーシュ x1, JoinPersonScout(PID_ヨーカイ) (added), 魔響石 x40, NoticeNewAction(戦技強化),
    jump. Rows 113, 115. GM 108 [スポットオン(帝都ダグシオン-アルシネウス大橋)], 109 []. HubDispos イベントDIT_A1_1部4章
    row 13 (Yokai scout-success area, only condition 加入_ヨーカイ, its script ends with ReserveJumpNextTimeline) gets
    フラグチェック[拠点_ディートリヒ篇1部4章_行動制限5] in slot 1, so it can't fire in free time and end it.
  - DIT 5, prompt in TG12_108_m01 (arena; replaces its own prompt): 300 gold, 下級資格手形 x1, 禁止_転職 off,
    クエスト一覧 and ディートリヒ篇_手配屋チュートリアル済 flags, accept SQID_ディートリヒ篇_挑戦状1, RunQuestDone (added;
    LED-show order), accept again (= the report, as TG12_003_m05), jump. Rows 150, 151, 153 (ty71), 157-161, 165, 166 (ty72).
    Hidden Soulrend (owner asked 2026-12-04 that the skip gives it): no extra act is needed, the added RunQuestDone
    grants it. Traced in main.mem: RunQuestDone 0xce1ea0 -> 0x127fa60(mgr, 0, list, 0); a quest in state 2 with 種類 5
    (挑戦状1 is 種類 5, checked in Subquest.bin) goes to state 3 at 0x127fde8 and is listed; after the loop the game looks
    up PID_ディートリヒ (string 0x1b26bff) in the army and, as x1 = 0, calls 0x12844a0(quest, unit) directly (0x1280878).
    0x12844a0 reads 習得スキル (+0x220), sets every 必要フラグ of that skill (+0xd8, here 使用許可_秘伝・魂打) through
    0x719980(…, 1), and adds the skill to the unit (0x6ce4a0 / 0x6ce040 by skill kind). It returns without granting if
    the skill is not in the unit's list at [[unit+0x188]+0x18]+0x3a0 (not identified). The vanilla battle-clear path
    (0x1281760, from 0x1281440) calls the same 0x12844a0 with Dietrich's unit, so the result matches vanilla. State 2
    after the accept call is inferred from vanilla Leda (TG14_001_m03 does accept, RunQuestDone, accept, and the type-7
    branch also needs state 2). Untested in game.
    GM 156 [スポットオン(ニグリア鉱山), スポットオン(帝都ダグシオン-ニグリア鉱山)], 162 [スポットオン(ニグリア鉱山-そよ風の丘-帝都ダグシオン)].
  - DIT 6, prompt in TG12_106_m01 (Vandahl): jump. GM 198 [both スポットオン]. DIT 7: TG12_004 single prompt as before.
  - KAI 3, prompt in TG11_002_m01: 名声の記録, accept SQID_カイ篇_初めての納品, 少女の髪留め x1 (added: the quest's
    delivery item, Subquest.bin), RunQuestDone (added), accept again (report, as FirstDelivery_B01_m02_001), 熟成ゴーシュ x1,
    JoinPersonScout(PID_グザラン) (added), jump. Rows 76, 80, 81, 83-87, 90, 91, 94. GM 79 [勢力配置(カイ篇_チュートリアル用),
    2 x スポットオン], 82 [スポットオン], 88 [勢力配置(闘士), 2 x スポットオン] (移動 dropped: the party never left Dagsion).
    HubDispos イベントKAI_A1_1部3章 row 8 (Guzran scout-success area) gets フラグチェック[拠点_カイ篇1部3章_行動制限6].
  - KAI 4, prompt in TG11_106_m01 (Vandahl): jump. GM 129 [both スポットオン]. Free-time entry TG11_003_m01 (lessons):
    flag set -> NoticeNewAction(稽古) only; else prompt "Skip the tutorial?" with the same. HubDispos キャラKAI_A1_1部4章
    rows 10 (Centurio, !既読済 TG11_003_m02) / 15 (Yokai, 既読済 TG11_003_m02): slot 1 replaced by !FWRead_KAI4 /
    FWRead_KAI4, a new bool function of Hub_000_KAI = IsActiveFlag(flag) || IsAlreadyRead(TG11_003_m02) (same form as
    vanilla F5 IsSubQuestBoard_ForMainIcon_Kai_c02, used the same way by イベントKAI_A1_1部2章 rows 0/1).
  - KAI 5, prompt in TG11_004_Closed_m01 (stable): 300 gold, exam (as above), jump. Rows 153 (capture ty16), 155, 156, 158.
    GM 152 [2 x スポットオン, 獲得(試供餌/2)]. The capture itself is not granted (no script call found for it).
  - KAI 6, prompt in TG11_005_m01: accept SQID_カイ篇_お取り寄せ野菜, カイ篇_畑サブクエ依頼済, 試供種 x1, jump. Row 182.
    GM 180 [both スポットオン], 181 []. The harvest (コマンド進行(そよ風の丘)) is not granted; farming is unlocked.
  - SEO 4, prompt in TG13_108_m01 (arena): 300 gold, exam, jump. Row 79. TG13_001_m01 (battalion; insert at index 23,
    after TryFirstFlag; its JMP 19 -> RET re-aimed, +7): flag set -> RunRecruitResult(LID_駆け出し傭兵団E),
    ShowLegionDeployMenu, RunBattleField(SL_01), SaveReserveEnterEvent(Return_SL_01); flag unset -> vanilla, no prompt.
  - SEO 5, prompt in c05_TEST_m01: accept SQID_セオドラ篇_仕送り1, クエスト一覧, ヒシバナ x5 (added: the world-map
    explore result コマンド進行(ネイピアの森/ヒシバナ/5) = the quest's delivery), jump. GM 107 [2 x スポットオン,
    軍団兵獲得(神官見習いたちE)]. Free-time entry c05_TEST_m07: flag set -> accept 仕送り1 (hand-in), 名声の記録, accept
    仕送り4, サラミスの菓子 x1, JoinPersonScout(PID_ソフィア) (added); else prompt with the same. HubDispos
    キャラSEO_A1_1部5章 rows 22-25 (!既読済 TG13_103_m03) get !フラグチェック[flag] in slot 2.
  - SEO 6, prompt in TG13_106_m01 (Vandahl): RunRecruitResult(LID_下級戦士隊E) (added: the recruit result
    コマンド進行(レギアの町/下級戦士隊E)), jump. GM 139 [2 x スポットオン, UI表示].
  - SEO 7, prompt "Skip the tutorial?" in TG13_005_m01 (free-time entry): flag only, no jump. HubDispos
    キャラSEO_A1_1部7章 row 0 (Bonaparte, !既読済 TG13_005_m01) gets !フラグチェック[flag] in slot 1.
  - LED 4, prompt in TG14_103_m01: 真紅の薔薇の花束 x1, JoinPersonScout(PID_カターニャ) (added), accept 酒場興行1,
    クエスト一覧, RunQuestDone 酒場興行1, accept 酒場興行1 (report), 名声の記録, accept 地方興行1 (TG14_001_m01 + m03
    order), jump. Rows 96, 103. GM 100 [both スポットオン] (103 is skipped whole: 100 already holds 通知(探索)).
  - LED 5, prompt in TG14_108_m01 (arena): 300 gold, exam, jump. Row 138. LED 6: Vandahl single prompt as before.
  - Kept from tutorial_skip.py: exam prompts (all routes), Cai arena (ch5), Leda Vandahl, Dietrich TG12_002 / TG12_004.
- Scout gifts are given as the vanilla scripts give them. Reliance.bin スカウト rows of the four recruits for their own
  route are 種類 0 (no item), so in vanilla the gift is not used up by those scouts (from the table; not traced in code).
- Not covered: Cai ch2 bulletin-board guide (c02_LG11_002_m01; ch2 has no free-time phase), Leda drink vendor
  (TG14_003; the permanent vendor row needs MID_LGV_1LED_TG14_003_m03 read and the common sheet's function scope was
  not checked), the free-time reminder pop-ups (c04_Tutorial etc.).
- Not verified: everything in game; hub::JoinPersonScout (no vanilla script imports it; ufunc = Hub_000_Part3
  JoinPersonCreate renamed; wrapper 0xcd8c20 calls the scout join 0xf889f0 with mode 0 like the scout menu at 0xf8b6d8);
  RunQuestDone + RunTalkSelectQuestMenuAccept as a report for the type-5 / delivery quests (vanilla does it only for
  Leda's show) and what menus they show; 条件 on ty40/ty41/ty71/ty72 rows (vanilla has 条件 only on ty13/14/16; the
  skip code path is type-independent in 0x891200); フラグスキップ's end-of-list call (virtual +0x50); that the brief map
  visit looks fine; that the new 限定 variables persist in saves (how section 限定 is saved was not checked).

## Released: v1.7.2 as a public GitHub release (owner 2026-12-04; logged when the owner called it "the last release")
- https://github.com/Tinkyup/tinkys-fw-overhaul-dev/releases/tag/v1.7.2, published 2026-12-04T21:13:22Z, asset
  Tinkys.FW.Overhaul.v1.7.2.zip (102634086 bytes). The zip was the package.sh release build of the state at 63ff59f
  (enemy growth tiers 757bc56 + per-tutorial skip 63ff59f); the zip was not re-hashed against a rebuild. The tag v1.7.2
  points at 75c3d0b (remote main), as with v1.7.1, so the tag does not contain the local commits.
- Player changelog: release/changelog_1.7.2.md. The README version line (1.7.2, previous 1.7.1) was not committed at the time.

## 1.7.3 version (owner 2026-12-04: "make this 1.7.3 since the last release")
- README version 1.7.3, previous release 1.7.2. 1.7.3 = 1.7.2 plus the per-chapter Part 1 tutorial skip (db0208a).
- Player changelog: release/changelog_1.7.3.md. Pack: Tinkys FW Overhaul v1.7.3.zip.

## Outfit button: Shenlo's alternate look is the Herald of Death (owner 2026-12-04; untested)
- Owner: "add Death's Herald as an alt outfit to him". The look: vanilla AssetTable row 2229 [AID_シンラ, AID_死の宣告者]
  (body CD_106x, head HD_106x, hair null, AC_106x, 容姿 死の宣告者), which the game uses for the enemy PID_WD_シンラ
  ("The Reaper", Person アセットフラグ AID_死の宣告者, アセット流用 PID_シンラ). It was in design/alt_looks_candidates_en.md
  (under "Shinra") but not picked.
- p1rec/outfit_alt_data.py (previous outfit_alt_data.before_shenlo.py): PICKS + ('AID_死の宣告者', 'AID_シンラ', 'AID_シンラ',
  'PID_シンラ'). Package time: row 2229 gets the alternative [AID_シンラ, FWALT].
- p1rec/outfit_cycle_code.py re-run (it reads PIDS): "P3 52 ALT 11 ... words 483"; second run identical. Byte diff of the IPS
  against the copy taken before: only this script's own words changed (its chain branches and the four added compare words).
- README outfit line corrected: it still said 17 characters with removed examples (dressed up, Orchel's disguise, Castor's
  knight); now lists the 11.

## Gladius: class ability Gladiator's Finish works in Swordmaster instead of Shido (owner 2026-12-04; untested)
- Owner (Gladius recruit plan): "join as lv1 shido - but move class ability to swordmaster". He still joins as Shido.
- p1rec/gladius_ucls.py (backups p1rec/bak_gladius_ucls/: Skill.bin, USen / CNzh Skill.msbt.zst), in place, idempotent:
  SID_FW_ucls_グラディウス and SID_[e]FW_ucls_グラディウス 必要スキル first entry SID_[e]FW_job_シドー -> SID_[e]FW_job_ソードマスター
  (asserted: a Job carries it). MSID_H_FW_UCls_Gra tag EN [Shido] -> [Swordmaster], CN 【侍道】 -> 【刀剑将领】 (the tag of the
  other Swordmaster abilities, MSID_H_FW_UCls_Guj / _Dit). Diff vs backup: only those two Skill rows and that one label.
  check_class_abilities.py: 849 rows, problems []. Second run: Skill.bin identical.
- build_unit_class_abilities3.py takes the class from the person's 兵種 (Shido): run gladius_ucls.py again after any rebuild.
- README outfit line: "Gladius as Gurjin" -> "Gladius as Cruaidín" (the game's English name, MPID_Gruadin).

## Gladius: personal stat caps 99 -> 255 (owner 2026-12-04, Gladius recruit plan; untested)
- He was not among the 73 units of "Stat caps raised from 99 to 255"; every other recruit checked (Aswan, Tahonia, Klapka,
  Long, Shenlo, Bertrand) has 255. p1rec/gladius_caps.py (backup p1rec/bak_gladius_caps/Person.bin): PID_グラディウス
  fields 98-106 (HP..Cha) 99 -> 255. Diff vs backup: only those 9 fields. Second run: same result.

## Gladius: Lv 20 / 35 Blows, Not Words; hidden bonds with Bertrand and Mars (owner 2026-12-04, approved numbers; untested)
- Owner: "design a separate skill and its + version at lv 20 and lv 35" and pair bonuses with Bertrand and Mars; the
  numbers below were shown and the owner replied "approve".
- p1rec/gladius_skills.py (backups p1rec/bak_gladius_skills/: Skill.bin, Person.bin, Growth.bin, USen / CNzh Skill.msbt.zst,
  hidden_display_data.py). Rerun leaves all five data files byte-identical (writes skipped when equal; hidden_display.py
  only runs while the Gladius display row is missing, because it rewrites every unit's list on each run).
  - SID_FW_拳語 / SID_FW_拳語＋ "Blows, Not Words" / 以拳代言, clones of SID_怒涛の反撃＋ (立場 4 = foe attacks first, タイミング
    4): Avo+20 Crit+10 / Avo+30 Crit+20 Atk+5 (物攻 and 魔攻 5). 種類 1, 習得優先 1 / 2, 装備優先 200 / 210, base 無効スキル
    [[SID_FW_拳語＋]] (as SID_FW_謎歩). Icon IconSkill_SID_熟練の反撃術. Help EN "If foe attacks first, grants Avo+20,
    Crit+10 to unit / during combat." (+: "Avo+30, Crit+20, Atk+5 / to unit during combat."), CN 若战斗时为后攻，/ 回避+20，必杀+10。
    (+: 回避+30，必杀+20，攻击力+5。), in the game's Raging Counter wording. Not given a prestige version.
  - Growth.bin LID_グラディウス: + (20, 0, 0, SID_FW_拳語), (35, 0, 0, SID_FW_拳語＋) (add_rows as in build_c5_data.py).
  - Bonds, within 2 spaces: markers SID_[e]FW_mk_Gladius / mk_Mars (+[e], 内射程 1 / 外射程 2, clones of mk_Shenlo); Bertrand's
    marker already had range 2. SID_[e]FW_Gladius_with_Bertrand Crit+20; _Bertrand_with_Gladius Hit+20 Avo+10 (clones of
    _Bertrand_with_Maxim); _Gladius_with_Mars 守備 rate 1.5; _Mars_with_Gladius 力 rate 1.5 (clones of _Shenlo_with_Baozi;
    rate fields are float, written as 0x3FC00000). Person 強制スキル: Gladius + mk_Gladius + both; Bertrand + _with_Gladius;
    Mars + mk_Mars + _with_Gladius (the display rows stay last).
  - Display rows (hidden_display_data.py): new Gladius_bond "Same Teacher" / 同源之武 (Bertrand: Crit+20; Mars: Def x1.5) and
    Mars_bond "Giant Hunters" / 猎巨同袍 (Str x1.5); Bertrand_bond keeps its name White-Maned Squire and now lists both bonds
    (Maxim: Atk+4 Avo+15; Gladius: Hit+20 Avo+10). The two approved names are used as the row names of Gladius and Mars.
  - Then hidden_display.py, skill_tiers_fix.py (renumbers mod rows; 43 helpers in freed game numbers, pad 4095) and
    check_class_abilities.py (849 rows, problems []). Numbers: the 12 new rows took 482-514 and 4093-4094; 33 existing
    hidden helper rows (習得優先 0, 表示 bit 15 clear, all checked) moved to other free numbers; no other row changed.
    Unused numbers below 4096 now 194 (not all usable: see "Prestige abilities, part 9").

## Gladius: roster career lines corrected (owner 2026-12-04, Gladius recruit plan; untested)
- MID_Roster_Career_Gra_005 (the mod's own text; vanilla lines are empty) said he defeats the young Leda. In 1_LED_c04
  (MID_EV14_068_m01_001 "You lose, kid...", 008, 009, 014 "one doesn't often see the White-Maned Demon backed into a
  corner") the one he beats is Bertrand. Now "Defeats the young Bertrand and tells him to keep honing his skills." /
  击败年轻的贝特兰，叮嘱他继续磨练武艺。 Line 003 names his alias: "Enters the Heroic Games at Dagsion as Cruaidín." /
  以古鲁金之名参加鞑古席翁大剑斗祭。 (MPID_Gruadin).
- p1rec/gladius_roster.py (backups p1rec/bak_gladius_roster/{USen,CNzh}/Roster.msbt.zst): diff vs backup only those two
  labels per language; second run byte-identical.

## Gladius: his mod-written lines play his own reaction clips (owner 2026-12-04, Gladius recruit plan; untested)
- Correction of "Voice for facility lines" (2026-11-28): Gladius does have reaction clips. The update's voice data
  (Sound/Data/Voice/data_sound_V_System_101-125.elf.zst) holds V_PTV_Gra0_01 .. _40 (every PartVoice number) plus _Bird /
  _BirdE; facility_voice.py had treated him as clip-less (the game's own lines use only Contempt for him,
  work155/partvoice.json) and pointed 5 theatre lines at the story line MID_EV14_068_m01_011 ("Hmmm.").
- p1rec/gladius_voice.py (backups p1rec/bak_gladius_voice/{USen,CNzh}/ of each file it changes): every mod-written line
  (label not in the update's USen Msg) with speaker グラディウス that pointed at that story line or had no voice at all now
  has no reference and a PartVoice number by mood (facility_voice.py's mood table and order). 32 lines per language:
  Stage_Act 3, Stage_Watch 2, Arena_Train 5, Gmap_Wait 4, LikesDislikes 6, Meal 4, Serve 8 (moods n 23, h 9). Texts
  unchanged (asserted). Second run byte-identical (the plan is decided from the backups).
- Not changed: his lines with the game's own labels (level up, class change, defeat, Part 3 monthly, explore, gifts, ...)
  and the bath lines that reference his voiced story lines MID_SC15_08_*. Which clip carries which mood is taken from the
  clip names, as for the other units; not listened to.

## Gladius: recruitable in Part 1 Dagsion as Cruaidín, Renown 11 (owner 2026-12-04, Gladius recruit plan; untested)
- p1rec/gladius_recruit.py (backups p1rec/bak_gladius_recruit/; idempotent, second run byte-identical; every other table
  row and text compared unchanged against the backups). Modelled on Shenlo (build_c5_data.py) and the recruit switches.
  - Reliance.bin スカウト: 9 rows PID_グラディウス (routes 1-9) = copies of Shenlo's (type 0, date flag
    同期_日付_スカウト可能_メインPC), 名声レベル 11, スカウト終了フラグ [因果報酬_状態_7章以降].
  - Timeline_Com.bin メインスカウト許可: row 'グラディウス' (copy of Shenlo's row), 72 -> 73 rows.
  - Recruit switch: Reward.bin 因果報酬 row 114, kind 67, key 7章以降 (copy of Aswan's kind 61 row; kinds 62-64 and 66 are
    the other switch boons, 65 is unused since the outfit switch was dropped). Achievement.msbt USen / CNzh
    MATID_Reward_FW_Recruit_67 "Recruit: Gladius" / "招募：古拉迪乌斯" + help (the other recruits' wording).
  - Hub_000.bin キャラ_A1_1部, Wednesdays, at Fortuna's spot (she uses it on Sundays): グラディウス_FW (every route but
    Bertrand's, from the Grand Tourney opening, like the other recruits) and グラディウスB_FW (Bertrand's route, once
    進行_容姿変化_同期_グルジンの姿 is OFF = from Bertrand's chapter 12 by that variable's condition). Both start with
    the switch gate. 6 script slots per row, so no '!キャラ配置済' (he has no other Hub_000 row).
  - Scout.msbt USen / CNzh MID_LGV_Scout_Gra_m01-m04 (offer, accepted, declined, Renown too low), cloned from Castor's
    entries, speaker グラディウス, story references cleared. Scout info card MID_ScoutInfo_Characteristic_Gra already existed.
- In Part 1 he shows as Cruaidín by the game's own look switch (AID_グルジン / Profile MPID_Gruadin); not seen in game.
- Not verified: whether Fortuna's spot is near the arena (picked as a spot free on Wednesdays); Bertrand's chapter 12
  battle hub (Hub_Btl_409, キャラBEL_A1_1部12章) still places the story Gladius, so a Gladius recruited in that chapter's
  free time can stand there twice; the Part 3 join (Timeline_Part3_Ism, Bertrand route) for a Gladius already in the
  army, the same case as the other Part 3 units the mod made recruitable earlier.
- Still to do: Part 1-2 monthly lines (his rows use 月会話) and ending text.

## Gladius: Part 1-2 monthly hub lines (owner 2026-12-04, Gladius recruit plan; untested)
- p1rec/gladius_monthly.py (backups p1rec/bak_gladius_monthly/{USen,CNzh}/ of the 15 LG files each; idempotent, second
  run byte-identical): LG_1_M02-M12 and LG_2_M01-M04, per month the balloon MID_LGA_<p>_M<mm>_Gra_m01 and the talk
  MID_LGV_..._Gra_m01 (_001, _002), EN + CN, cloned from Castor's entries (speaker グラディウス, story references
  cleared, PartVoice numbers as Castor's = his own V_PTV_Gra0 clips). Every existing label and text unchanged (checked);
  4 labels added per file. Lines <= 52 / 24 characters, no Latin letters in CN.
- Content: terse arena swordsman; 1_09 recalls beating the white-haired boy Bertrand in this arena (the game's duel).
- Ending: not added. Ending.bin 後日談_表示順 (63 people, base game) has no PID_グラディウス row and
  MID_END_Solo_Living_Gra_001 is blank in the base game; none of the mod's added recruits has an ending, and the pack
  carries no Ending.bin / Ending.msbt. Waiting for the owner's decision.

## Endings for all added recruits (owner 2026-12-05: "add it for all added recruits"; untested)
- Owner chose to add endings after the Gladius ending question. 26 roster units had no row in Ending.bin
  後日談_表示順 (base game: 63 people): Anna, Castor, Gladius, Cleobulus, Myson, Mahna, Long, Eishet, Yanjin, Gilchris,
  Lechner, Shenlo, Churness, Chiara, Baozi, Dyan, Orpheus, Solel, Lyrah (PID_FW_ライラー), Fortuna, Jurah, Mars,
  Smyrnos, Credna, Kalla, Aurora (all Person rows with a roster number missing from the table).
- Checked in code (static): 0x19ECD80 builds the epilogue list from that table's own row count (vector at
  [[0x216AE30]+0x40], one 0xE0 heap entry per row, no fixed-size array); 0x19EF780 builds MID_END_Solo_Living_{識別子}_001
  (and 1Lost / 1Dead / 2Dead / 2Lost / 3Dead / Pair variants) from the person's identifier and tests the label with
  0xA60680 before showing it, so variants these units lack are skipped. 後日談_条件 (alternate texts) unchanged.
- p1rec/recruit_endings.py (always rebuilt from the update's files; no backup needed, the files are new in the pack):
  - GameData/Ending.bin (new in the pack): 26 rows after PID_コウカ, before the lords' block (Anatolia ... Eshmel),
    表情(生存時) 喜び; index renumbered, new ids; every other row / table compared equal to the update's file.
  - Msg/USen + CNzh/Ending.msbt.zst (new in the pack): 20 new texts written in the game's epilogue style (Gladius,
    Cleobulus, Myson and Anna fill the base game's blank labels; 16 labels added). Jurah, Mars, Smyrnos, Credna, Kalla
    and Aurora use the base game's own texts, which existed but were never shown. Lines <= 46 / 20 characters.
  - The texts avoid stating what happens to other characters whose endings vary (e.g. Theodora, Dietrich, Aswan).
- Not verified: how the epilogue screen handles 89 entries (only the list code was read), and what EUen players see
  (package.sh copies Msg/USen to EUen through msg_euen.py).

## 1.7.3: Gladius and the endings go into 1.7.3 (owner 2026-12-05)
- README: Gladius recruit line (after Orpheus), recruit switches 29 -> 30 units, endings line. Player changelog
  release/changelog_1.7.3.md: Gladius and Endings sections.


## Saves: clear data Lv 99 + Solel / Lyrah / Gladius added (owner 2026-12-05; p1rec/cd_lv99.py, then sl_save.py + cd_lv99.py --supports; untested in game)
- Input: user zip `000 (2).zip` (slot 000). Output: `000 cleardata Lv99.zip`, next to the input in the emulator's save
  folder. The input zip and the live 000 folder were not touched. 31 files with clear data changed. Auto - Copy,
  Auto.bak and Chapter_Seo_1_1.bak have empty clear data and are byte-identical to the input; so is Global.
- Stat formula: gains = Σ over level-ups 1→99 of (personal growth + class growth (Job 67-75) + growth of the carried
  mount at bond 5 (乗り物 fields 115-123) + skill growth (Skill 108-116; conditions 引数1 1015 = level, 比較 4 ≥ / 5 <))
  ÷ 100; the remainder goes to the progress byte; exp 9800; current HP = max HP. Checked first against the input: it
  reproduced 85 of the 86 Lv 50/71 records exactly (stats and progress bytes; this covers the Chariot / Elephant path
  bonuses and Mu's Growth Signs). The exception is Gilchris (Lv 71, stats above the formula), who is recalculated like
  everyone else. No stat reached a cap (255).
- New records: copied from a same-class clear record (Aurora → Solel The Trident, Jura → Lyrah The Avatar, Guzran →
  Gladius Swordmaster). The script sets the person id and a new unique id, removes the battalion, and runs clean()
  (c5_save.py). Learned list = the template's, minus the template's own non-generic LID entries and personal (kind 10)
  skills, plus the unit's own LID. Masteries are 2560 ×13, as every record. Item extras are copied from a roster
  record that has the same item.
  - Solel: Shining Spear+5, Pilum+3, White-Plume Amulet+3, Concoction, 19 spells. Arts: Holy Spear, Brilliant Strike,
    Frozen-Spear Slice, Flowing Spear, Lend Magic. Skills: Augury+, Spearfaire, White-Magic Mastery, Magic Fend,
    Evasion+.
  - Lyrah: Silver Sword+3, Magic Staff, Black-Wing Amulet+3, Concoction, 10 spells including Drowned Legion and
    Beckoning. Arts: Mystic Blow, Magic Combo, Hexblade, Lend Magic. Skills: Puppet Strings+, Black-Magic Mastery,
    Resistant Armor+, Magic Fend, Close-Call Evasion.
  - Gladius: Igneous Greatsword+3, Killing Edge+3, Hunter's Ring, Sacred Gem, Concoction, 8 spells. Arts: Skysplit,
    Furious Strike, Twin Blades, Windsweep, Astra. Skills: Blows, Not Words+, Swordfaire, Ravaging Arts, Close
    Quarters+, Evasion+.
  - Their personal / prestige skills (kind 10: Prestige Herald, Prestige Strings, Duke's Ambition, Prestige Ambition)
    are in the learned list. No existing record equips a kind-10 skill.
- Supports: Auto already had the 89-unit tables. The other 30 files still had 87-unit tables, which sl_save.py
  converted (new pairs at 3200). Every pair with any of the three = 3200 in every copy.
- Checks: every existing record (army and clear) is unchanged apart from the stat / level / exp / HP bytes. The output
  re-reads equal to what was written. Independent verify: 89 records per file, all Lv 99 with the expected values, all
  support cells 3200.
  - Pre-existing (not changed): 9 unique ids are shared between clear records in the input (e.g. Fabio / Dietrich). The 3
    new ids are unique.

## Maria on mounts still clipping: her idle animation set gated to on-foot (owner 2026-12-05; untested)
- Report: "Maria On mounts is still broken - clipping" (after the 2026-12-03 riding-pose fix).
- Found:
  - Her head rows (AID_マーナ, FWSW / FWT3) carry アニメ [AE_104F / AE_105F, AB_104FA_W0] with no on-foot test.
  - The update's Animation/AB/104FA/W0 holds IdleLoop / IdleStart / IdleDLoop / IdleDStart / BlazeArts1, i.e. on-foot
    idle clips. The lords' W0 sets with the same ungated pattern (Cai 017MA, Theodora 022FA) hold Blaze-art clips only.
  - So in mounted classes she played the standing idle. The 12-03 fix gated only AB_104FA_W#.
- p1rec/outfit_alt_data.py (package-time; previous outfit_alt_data.before_mariaw0.py), MARIA_CASTOR:
  - AB_104FA_W0 removed from both head rows;
  - put in front of W# in her two body rows (on foot in the default outfit (SID_歩兵, !重装移動, !資格試験), no class,
    cutscenes, hub), the same [W0, W#] pairing as the base game's rows 3-4.
- Built pack checked: AB_104FA_W0 is only in those two rows. Rows 5558-5564 (empty 条件) are the base game's and unchanged.
- Side effect: her W0 BlazeArts1 clip is no longer used while mounted or in a class outfit.
- Not verified in game.

## Orpheus: data form by army key instead of a variable (owner 2026-12-05; untested)
- Report: "Orpheus showed up in data form but on a different day shows up in normal form again".
- Found:
  - His data-form 条件 tested FW_オルフェウス電子.
  - That is a Variable.bin row in section MS限定: the sections are the game's variable scopes, enum
    VariableConst::Scope, names at 0x1FDBBF0, MS限定 = 16.
  - The variable is not kept in the save. It is written only by the hub stub's random-placement branch, so a look
    resolved before that write sees 0.
- Traced (game code):
  - The look resolver uses the unit's keys (0x7EC460) when the unit pool holds his unit. Those include the army key
    青軍 / 赤軍 / 黄軍 / 緑軍, added via 0x7F0580.
  - Otherwise it uses the person's keys (0x7EFCC0). Neither 0x7EFCC0 nor its callees (0x7EEF00, 0x7EF320, 0x7EF4C0,
    0x7EF640, 0x7EC200, 0x7F7860, 0x860EE0, 0x9B0840, 0x97A320) reach 0x7F0580.
  - Callers of 0x7F0580: 0x7EC460, 0x7EEC40, 0x7F1480, 0x13658A0.
- Saves (slots 000-005): Orpheus's unit is absent from the pool in Part 1 saves before joining (pools of 0-7) and
  present after.
- The base game tests 青軍 in 条件 itself (row 992 [拠点, 青軍]).
- p1rec/orpheus_army_key.py (both AssetTables; backups p1rec/bak_orpheusarmy/):
  - rows 6185 / 6195 / 6196, alternative [AID_オルフェウス, FW_オルフェウス電子(, Spine)] -> [AID_オルフェウス, !青軍(, Spine)];
  - every other cell is equal to the backup; a second run changes nothing.
  - Different key sets hash differently, so the look cache (0x7ECE40) can't serve an old result.
  - The stub still writes the variable; nothing reads it now.
- Run order: after orpheus_keyword.py / orpheus_portrait.py / lyrah_newpid.py (they rebuild AssetTables from older
  backups).
- Not verified in game. In battles where he is an enemy (赤軍) he also shows the data form.

## Gods recruited inside their temples; outside holy-day rows removed (owner 2026-12-05; untested)
- Report: "gods availability should match when they are available for audience (Jurah's temple is available for
  audience but Jurah is not there for some reason)". Owner: it was on her god day; chose "Recruit inside".
- Cause, reasoned and not traced in code:
  - On the holy day the outside row from 2026-11-24 (<god>_FW in キャラ_A1_1部, 曜日指定 = Facility 吉曜) places the god
    in front of the temple.
  - The audience row inside (謁見日<god>, キャラ_A1x0_1部) then does not show, which assumes one placement per character
    per day.
  - The 11-24 claim that the base game shows a character inside and outside at once was not checked in code.
- p1rec/gods_recruit_inside.py (Hub_000.bin; backup p1rec/bak_godsinside/Hub_000.bin):
  - deleted マーズ_FW / スミルノス_FW / ジュラ_FW / カーラ_FW;
  - throne rows: 玉座マーズ / 玉座スミルノス / 玉座ジュラ get 自由行動 + 月会話; 玉座カーラ gets 自由行動 only, because its
    six script slots allow one more.
  - Recruiting goes through the Reliance scout rows, which keep their switch / Renown / flag gates.
  - Dropped with the outside rows: the Grand Festival gate.
  - On audience days the audience row is used. Jurah's / Mars's / Kalla's throne rows skip that day; Smyrnos's throne
    row (from 1449/5/8) and audience row are both the game's.
  - Credna keeps クレール_FW (Saturdays): her temple has no audience row and her throne row starts 1449/9/28.
  - Aurora is unchanged: no audience row.
- Every other キャラ row in the file is unchanged (checked by label and scripts against the backup); a second run
  changes nothing. README "Part 1 recruiting" line updated.
- Not verified in game: that a throne row with 自由行動 offers the scout talk; Kalla without 月会話 (no monthly talk
  there).

## Anna joins the random free-roam placement; recruits' "missing" whereabouts set to Dagsion (owner 2026-12-05; untested)
- Owner: "When does Anna start appearing? Make her able to roam in part1"; "You should let them bypass the missing state
  bc that prevents them from showing up in dagsion" (seen around April-May 1449). Asked; chose "Join random placement".
- Traced (game code):
  - hub::PushSituationIgnorePerson = native 0xCE29A0 (binding table entry 0x224D678); it adds the person to the list
    at [[0x2233E08]+0x38] (0xFB4840).
  - 0xFB3D60 (the per-character check, also behind hub::IsEnableSituation via 0xCD83C0 -> 0xFB4A40) scans that list at
    0xFB3FB0; a match returns 0 (0xFB41D4), the same as whereabouts "Null".
  - The random placement skips a character when 0xFB3D60 returns 0 (0xFB6950 / 0xFB6954).
  - So the base game's list (Anna, Miwai; Script/hub/Hub_000 Initialize) takes a character out of random placement.
    Anna never roamed; only her own row (Fridays, from the Grand Festival) placed her. Her 行方不明 entry was not
    what hid her.
  - Consequence: adding other recruits to that list (the first idea) would have stopped them roaming. Not done.
- p1rec/recruit_situation.py (replaces credna_situation.py; idempotent):
  - New file Script/hub/Hub_000.bin.zst from the game's script: Initialize pushes only PID_ミワイ. Everything else in
    the script is unchanged; reload round-trips.
  - Situation.bin (backup p1rec/bak_recruitsit/Situation.bin): 7 entries 行方不明 -> 帝都ダグシオン (cell copied from
    Jurah's row):
    - Anna 1449/1/1, 2部 1450/1/1, 3部 1454/1/1;
    - Credna 1449/12/14;
    - Aswan 1449/1/1 and 1449/11/29;
    - Hong Hua 2部 1450/1/1 (her 3部 entry has no place).
    Every other cell is equal to the backup.
  - Not changed: Cleobulus's village stays, Centurio's January trip, Kalla's / Credna's temples until 1449/3/1.
- Anna's random placement stays gated by the roam stub (roam_switch_code.py: recruit switch ON, Grand Festival
  started), until she joins.
- Not verified in game:
  - Anna appearing on random days.
  - Her shops (Part 1 V外伝 A30, Part 3 A30 weekday rows) on a day the random placement has put her elsewhere.
    Whether one character can get both is not traced.
  - Whether an existing save keeps an old whereabouts result. The 11-27 Credna Part 3 edit did not help, but that
    edit was on her 3部 row, not her 行方不明 row.
- Credna in Part 1, checked for the owner's report:
  - Base-game masked rows クレール仮面: Monday (!配置パターン 4/2) and Wednesday (not during Dietrich ch.4
    restriction 3). They show no name (キャラ名上書き null).
  - IsClairHide (Script/hub/Hub_000_Common) = 拠点_クレール仮面発見可 ON and date 1449/3/7 - 1449/9/27; the owner's
    004/Auto has the flag at 1.
  - Plus クレール_FW on Saturdays, random placement from the festival, and her throne from 1449/9/28.
  - Her whereabouts were already Dagsion from 1449/3/1, so nothing blocked her in April-May.
  - Correction to what I told the owner: 進行_開始_ダグシオン大剣闘祭_開催 is in scope 日時 (date-driven). The 0 read
    from the save does not show it is off in game.

## Pegasi: hip collider larger and longer, so capes ride higher over the rump (owner 2026-12-05; untested)
- Owner: Fianna's Part 3 outfit (CD_037y, cape 38 cloth bones, 15 body colliders) on the pegasus: "Cape sinks into the
  hip of the horse a bit, make it flow a bit higher".
- Found (game files; this also answers the 12-04 open question: the pegasi DO carry 'col' user data on bones):
  - BD_273a / 273b / 273x have 21 colliders and the same skeleton and mesh.
  - Jnt_C_Hip [0.26, -0.2] is a capsule from the hip 0.2 backwards; it covers the rump only to about z -0.7.
  - Behind that there is no collider: back top 1.43 / 1.385 / 1.30 at z -0.65 / -0.75 / -0.85.
- capework/pegasus_col.py: Jnt_C_Hip col -> [0.28, -0.42] in all three. Collider top now about 0.12-0.20 above the
  back down to z -0.85. 6 bytes per file, in place; new files Mods/romfs/Character/BD/273a, 273b, 273x.
- Affects every rider's cape on a pegasus (Pegasus Knight, Badhbh Cath, Bucephalus).
- Not verified in game: whether it is enough, or too high close to the rider's back.

## Outfit button: default looks follow the Part; cutscenes too; Lyrah always Lyrah (owner 2026-12-05; untested)
- Owner: "for the outfit switch, it should show default part 1/2 look in part 1/2, and default part 3 look in part 3";
  then "Cutscenes should follow part" and "Lyrah - still Lyrah default regardless of part".
- Found:
  - The per-person key FWT3 (Part 3 look) was added when v == 4, or v != 3 and (Original Outfits OFF or Part == 3).
  - Original Outfits has been always OFF since 12-03 (sw_off), so FWT3 was on for v 0 / 1 / 2 / 5 in every Part, and
    in cutscenes. Every default look was the Part 3 look.
- p1rec/outfit_cycle_code.py (previous outfit_cycle_code.before_partdefault.py; in place, its own records only):
  - FWT3 = v == 4 or v == 5, or (v != 3 and (person is PID_FW_ライラー or Part == 3)).
    - Part: [[0x220AB10]+0x3C] == 3, the game's own test at 0x96C578.
    - Lyrah: low 32 bits of her 衣装 hash (衣装_FW_ライラー).
  - Values 3 / 4 (forced Part 1-2 / Part 3) unchanged.
  - Value 5 (alternate looks, built with FWT3 on) keeps FWT3, so Orchel's Part 3 alternate etc. are unchanged.
  - During events v 3-5 count as 2 (as before). 2 now follows the Part, so cutscenes show Part 1-2 looks in Parts
    1-2 and Part 3 looks in Part 3; Lyrah stays Lyrah in cutscenes.
- Checks:
  - "P3 52 ALT 11 ... words 491"; a second run gives the same IPS (md5 7c51db41...).
  - The 346 changed IPS records are all this script's (written.json).
  - FT stub disassembled from the IPS and walked through its gap branches.
- README outfit-button line updated.
- Not verified in game: looks per Part for untouched units; cutscenes now use the Part 1-2 rows in Parts 1-2 (the
  game's own looks there).

## Outfit button: per-character Part 1-2 / Part 3 looks; three alternates removed (owner 2026-12-05; untested)
- Owner's picks:
  - Removed: Dietrich without cloak, Theodora one arm, Fiana as Fatima.
  - Part 1-2 look / Part 3 look:
    - Eshmel: hooded / normal.
    - Gladius: Cruaidín / unmasked.
    - Credna: masked / unmasked.
    - Orchel: masked outfit / Part 3 outfit (already so).
    - Maria: 104 / Martila 105 (already so).
  - Normal look as default in every Part: Benditz, Tahonia, Majide, Shenlo.
- p1rec/outfit_alt_data.py (previous outfit_alt_data.before_partlooks.py; package-time):
  - PICKS gain a mode.
  - 'alt' (value 5, FWALT as before): Benditz, Tahonia, Majide, Shenlo.
  - 'p12': Eshmel, Gladius, Credna. Every alternative holding the story variant tag gets a copy with the tag ->
    !FWT3 + !デモ (own AID added). Cutscene-only alternatives (デモ) are not copied, so cutscenes keep the story's own
    variant keys.
  - The variant is their Part 1-2 look: value 3, and the default (values 0-2) in Parts 1-2. It includes the head in
    class outfit.
  - P12_PIDS join P3_PIDS, so value 4 (normal look) stays reachable.
- p1rec/outfit_cycle_code.py re-run (reads PIDS / P3_PIDS): "P3 55 ALT 5 ... words 476"; a second run gives the same
  IPS (md5 721c317c...).
- README outfit-button line updated.
- Orchel:
  - Her three ORCHEL_MAXIM rows (unmasked head, CD_021 body, blaze face) were keyed FWT3 + !FWALT. They overrode her
    Part 3 outfit, so her Part 3 default was unmasked + CD_021.
  - Now FWT3 + FWALT: the Part 3 default (and value 4) is her Part 3 outfit, and value 5 is unmasked + her Part 1
    outfit.
- Built pack checked with assetsim (hub, own outfit), Part 1-2 / Part 3 / alternate:
  - Orchel: CD_021 masked / CD_009 + HD_021 + HR_009 / CD_021 + HD_021.
  - Maria: CD_104 / CD_105.
  - Gladius: HR_119x + AC_119x mask / HR_119.
  - Credna: masked / HD_006.
  - Eshmel: hood rows carry the !FWT3 + !デモ copies (his head and body keys are random-appearance tags).
  - Alternates: Benditz HD_096q, Tahonia CD_113w, Shenlo CD_106x.
  - Dietrich / Theodora / Fiana: no FWALT rows.
- package.sh release: 4 x "problems [] 0", exit 0.
- Not verified in game.

## Released: v1.7.3 as a public GitHub release (owner 2026-12-05: "Release the most latest version")
- https://github.com/Tinkyup/tinkys-fw-overhaul-dev/releases/tag/v1.7.3, published 2026-12-05T03:42:41Z, asset
  Tinkys.FW.Overhaul.v1.7.3.zip (106112365 bytes): the package.sh release build of c9af9c3 (4 x "problems [] 0", exit 0).
  Commits after it change only notes and the outfit script's record list. The zip's main IPS has md5 721c317c..., the
  same as the tree.
- Tag v1.7.3 points at e663733 on branch claude/zen-rubin-6lsua1, so unlike v1.7.1 / v1.7.2 the tag contains the work.
  main is not updated.
- Release notes: release/changelog_1.7.3.md. Every change in today's entries is untested in game.

## Mars / Kalla stay seated on the throne when talked to or given a gift (owner 2026-12-05; untested)
- Owner (screenshot): Kalla stands up on her throne after a gift; keep her seated for gifts and recruiting.
- Found: their throne rows seat them with アニメ再生 IdleSitLoop, which a talk replaces. gods_recruit_inside.py made
  those rows talkable. The game's own seated talk partners use 固定アニメ再生 IdleSitLoop instead: 占い用アナトリア
  (自由行動) and Gabriel in the dungeon (月会話).
- p1rec/throne_sit_fix.py (Hub_000.bin; backup p1rec/bak_thronesit/): 玉座マーズ / 玉座カーラ アニメ再生 -> 固定アニメ再生
  (same slot, same argument). Every other row is equal to the backup; a second run changes nothing.
- Jurah's and Smyrnos's throne rows have no sitting animation (they stand); unchanged.

## Gladius moved off Fortuna's Part 1 spot (owner 2026-12-05; untested)
- Owner (screenshot): Gladius and Fortuna stand on the same spot in Dagsion.
- Found: グラディウス_FW / グラディウスB_FW were made with Fortuna's coordinates (フォトナ_FW, -21.6 62.0 -87.2). Their
  day tests differ (Wednesday / Sunday), so why both showed on one day is NOT traced. Both have roster numbers (Gladius
  73, Fortuna 89), and Gladius is not in the roam stub's 29-unit list.
- p1rec/gladius_spot.py (backup p1rec/bak_gladspot/): both rows -> (-12.88, 59.0, -90.82, angle -86.35), the base
  game's セオドラ spot. It is shared only with セオドラ (Sunday) and ペペ_FW (Thursday), so it is free on Wednesday. About
  9 m away. Only those two rows' coordinates differ; a second run changes nothing.

## Orpheus: unknown portrait in meals before he joins (owner 2026-12-05; untested)
- Owner: not recruited yet; in Dagsion talks he has the "unknown Orpheus" portrait (intended), in meals the data-form
  model (intended) but his normal portrait (wrong).
- Reasoned from earlier traces (CHANGES 2026-12-03 / 12-05), the meal path was not traced again:
  - the talk face (0x114DAA0) takes the unit's keys whenever the pool holds a unit of his (any force but 9);
  - unit keys always carry an army key, 青軍 for every force but 1 / 2 / 3 (0x7F0580);
  - as a dining guest he has such a unit, so [AID_オルフェウス, !青軍] fails for the face.
  The meal model passes that test (it shows the data form), so it does not use those keys.
- p1rec/orpheus_unjoined.py (both AssetTables; backups p1rec/bak_orpheusunjoined/; run after orpheus_army_key.py):
  rows 6185 / 6195 / 6196 keep their alternatives and also get [AID_オルフェウス, !加入_オルフェウス(, Spine)].
  Data form, Vision material and the unknown portrait then hold while he has not joined, whatever his army key.
  Every other cell equals the backup; a second run changes nothing.
- 加入_<name> is the game's per-character joined variable (made at 0x6877xx; vanilla Variable.bin 条件 read
  加入_<lord>), and AssetTable 条件 read variables (vanilla AID_ジェスター). That 加入_オルフェウス resolves in an
  AssetTable 条件 is NOT verified.
- Side effect: as a guest in battle before joining he also shows the data form.

## Maria: weapon idles for lances, axes and gauntlets (owner 2026-12-05; untested)
- Owner: "maria doesn't have proper wielding idle animation linked for gauntlets, spears and axes".
- Found:
  - Her own set has idle clips only in W0 and W4 (update romfs Animation/AB/104FA/W0, W4).
  - アニメ lists add up row by row (0x7F21B4-0x7F2350 append). The generic rows 3-4 [AB_999FA_W0, AB_999FA_W#] come
    first. Reasoned, not traced: the most specific set is searched first, or generic W0 would hide every weapon idle.
  - Her body rows had [AB_104FA_W0, AB_104FA_W#] (2026-12-05 mount fix). With a lance / axe / gauntlets 104FA has no
    W2 / W3 / W5 idle, so her W0 idle came before the generic AB_999FA_W2 / W3 / W5.
  - In the base game her W0 sat in the head row, so the same happened there; she uses only swords / bows there.
- p1rec/outfit_alt_data.py (package-time; previous outfit_alt_data.before_mariaw0gate.py), MARIA_CASTOR:
  - both body rows back to [AB_104FA_W#], as in the base game;
  - new row just before b104, アニメ [AB_104FA_W0] only: the body rows' on-foot alternatives, each with
    !槍 / !斧 / !格闘 (the weapon keys of rows 678 / 679 / 681).
  - Swords, bows, tomes and no weapon keep her W0 idle as before.

## Eshmel: no longer "Absent" in the dining menu (owner 2026-12-05: "only fix it for eshmel"; untested)
- Owner: guest Eshmel (not recruited, Part 1) shows "Absent" and can't be invited to meals, though he was standing in
  Dagsion.
- Traced (game code): the facility unit flags (entry +0x30) are built in 0x148E480. The menu cell 0x15A7B00 (called from
  0x161B204 / 0x161B84C) shows MID_Menu_Cause_NotPerson_Absence ("Absent") for bit 0. Bit 0 has two sources:
  - 0x148E5E4: the unit's squad (entry +0x38) is not the current squad (部隊編成_部隊数, 0x1357D00 / 0x13577E0);
  - 0x148E77C: force 8 (bit 2 = guest per 0x8534F0, else 0x40) and the person is not in the list
    [[0x2286EB8]+0x38] (matched by [person+0x18]+0x688).
  - What that list holds is NOT established. Which source set the bit for Eshmel is not known.
- p1rec/eshmel_dining_code.py (base IPS, in place; records p1rec/bak_eshdining/written.json, first-run backup
  bak_eshdining/base.ips):
  - 0x148E7E8 (adrp x8; reached by every path after all flag bits) -> b to a stub at 0x832724, 21 words;
  - the stub clears bit 0 when the unit's person roster byte +0x30 is 39 (only PID_イシュマール) and Part != 3;
  - then it runs the replaced adrp and returns to 0x148E7EC.
  - Diff against the backup: only the 21 new words; a second run gives the same IPS (md5 f9a341d1...).
- Other guests keep the game's rule. Whether the meal scene itself works for a unit the game marked absent is not
  verified.

## Enemy levels above 99: the unit setup's own clamp was missed (owner 2026-12-05; untested)
- Owner (Dietrich NG+, Part 1 ch. 4): enemies stay at Lv 99 while the army averages 100+. Owner's save
  (uploads/acf330b3-Auto): No Level Cap boon level 1, state not stored (= ON); army 7 units at Lv 102-103.
- Traced:
  - Base: 0x122FBC0 averages the top units and clamps to BattleField レベル only when 最小 != 0 (0 on all 62 rows), and
    the power-score stub caps at 255. Stored at game state +0x44 (0x7186C0 / 0x71AD18).
  - The unit setup 0x6D3200 clamps the descriptor level ([x1+0x58], w25) to 1..99 at 0x6D357C 'mov w10,#99' /
    0x6D35AC 'cmp w8,#99' / csel -> w21, the level set at 0x6D35F8. Both words were unpatched: level_cap_sites.json
    did not list them, though level_cap_code.py's notes name 0x6D35AC. So every spawned unit was cut to 99.
  - A scan of the patched image for other '#99' in the unit / spawn code found only 0x6CB440 (percent rounding).
- Change (base IPS; backups p1rec/bak_setupcap/ = IPS, sites list; previous scripts *.before_setupcap.py):
  - level_cap_sites.json: + 0x6D357C ['L','w10'], 0x6D35AC ['C','w8',0] (177 sites).
  - level_cap_code.py: gap window 0x1000000-0x1600000 -> 0x1000000-0x1A00000 (the old window was full; CAP stays at
    0x1003E04).
  - enemy_level_cap_code.py: 0x6D357C classified REG on x22 by hand (x22 = [x1], the descriptor's person, stored to
    unit +0x188 at 0x6D324C, only read up to 0x6D35AC). 0x6D35AC is PAIR 'cmp w8,w10'; the script asserts the span is
    straight-line with w10 unwritten. Counts REG 61 / PAIR 60 / STASH 13 / WIDGET 8 / left 35.
  - Rerun in the documented order: enemy_level_cap_code.py --undo, level_cap_code.py, enemy_level_cap_code.py.
- Checks:
  - IPS md5 c4f3a3f6...; a second run of enemy_level_cap_code.py gives the same file.
  - Every record that differs from bak_setupcap/base.ips belongs to the two scripts' old or new record lists.
  - Read back: 0x6D357C -> stub (mov x0,x22; bl CP 0x1001048; mov w10,w0); 0x6D35AC = cmp w8,w10.
  - Effect: enemies (non-roster persons) get 255 there unless Original Difficulty is ON. Your units get CAP, as before.
- Not verified in game.

## Credna never shows on Saturdays in Part 1 (owner 2026-12-05; untested)
- Owner (Dietrich NG+, Part 1 ch. 4, 1449/3/27): Credna is nowhere; Kalla / Mars / Jurah / Smyrnos can be found; Dagsion
  checked on a Saturday. Save checked: festival on, scout flag on, recruit switch unset (= on like the others), whereabouts
  Dagsion, March monthly label present; scout rows and save flags match Kalla's.
- Cause (from the data, not traced in code): her only Part 1 talk row, the mod's クレール_FW (キャラ_A1_1部, Saturdays), had
  '!キャラ配置済 クレール'. The game's キャラ配置済 argument names a row, as in the game's own 'キャラ配置済 玉座クレール'
  (throne guards) and '!キャラ配置済 謁見日カーラ'. The game's row キャラ_A160 'クレール' (PID_クレール, no scripts, unchanged
  from vanilla) has no condition, so the Saturday row was skipped every time.
- Change: p1rec/credna_sat_row.py (Hub_000.bin; backup p1rec/bak_crednasat/Hub_000.bin) drops that one script; now
  [!フラグチェック 因果報酬_状態_3章以前, フラグチェック 進行_開始_ダグシオン大剣闘祭_開催, 曜日指定 土, 自由行動, 月会話].
  No other Part 1 Credna row falls on Saturday (masked rows: Monday / Wednesday). Every other キャラ row is unchanged
  (checked against the backup by PID, name and scripts); a second run changes nothing.
- Build p1rec/pkg10.log: 4 x problems [] 0, exit 0.
- Not verified in game.

## Credna follow-up: the game's A160 row off on Saturdays (owner 2026-12-05; untested)
- Owner retest with the build above (Dietrich NG+ ch. 4, 1449/4/2): still nowhere on Saturday or Monday.
  - Checked: the April monthly label MID_LGV_1_M04_Cla_m01 exists; the placement gate 0xFB3D60 builds it, then
    0xFB4CD0 asks the status resolver 0x911A00. For a unit not in the army the status is 1 (2 if the Person variable at
    data +0x438 is set; 0 = no person = never placed). Status 1 compares a location from 0x910F00 with the current area.
  - Credna's Situation rows match Kalla's / Mars's in form (区分 0 is what 54 Dagsion residents have). The masked rows
    are not free-roam rows.
  - Hypothesis (reasoned, NOT traced): the game's row キャラ_A160 'クレール' (the room behind her temple A161, no
    scripts) places her there every day, so her location is not Dagsion and the free-roam rows (自由行動) are refused.
- credna_sat_row.py now also gives the A160 row 曜日指定 [月 火 水 木 金 日] (not on Saturdays). Second run: same file.
- Not verified in game.
- Build p1rec/pkg11.log: 4 x problems [] 0, exit 0.

## Majide: cape-less look is the default again in every Part (owner 2026-12-05; untested)
- Owner: "majide: make the cape-less the default look for both part 1 and part 3".
- Found: the base game's own-outfit row (AID_マジーデ + JID_無職 / デフォルト衣装 / デモ / 拠点) uses CD_095(-A) (no cape); the
  caped CD_095 comes with AID_マジーデマント有り (outfit button value 5, outfit_alt_data.py 'alt'). The Nov 2026 change
  "Majide always wears his caped outfit" had set CD_095 on that row and on the four preview rows. He has no Part 3-only
  outfit row, so the one row covers every Part.
- p1rec/majide_capeless.py (both AssetTables; backups p1rec/bak_majidecapeless/): rows 2096, 3676, 4555, 5514, 5721 ->
  CD_095(-A), matched to the base game's rows by every other cell and the nearest index (two base rows are identical).
  Variant row 2097 stays CD_095. Only the body cell of those rows differs from the backup; a second run changes nothing.
- Built pack (p1rec/pkg11.log, 4 x problems [] 0, exit 0): own-outfit row 2099 CD_095(-A), variant 2100 CD_095.
- Not verified in game.

## Dietrich: Blaze Arts need the Ink-Black Wen (owner 2026-12-05, approved "Approve"; untested)
- Owner: "limit the blaze arts to the ink black wen so he can't use them without it".
- Found: his Blaze Arts (Skill.bin 種類 3) are SID_影刃 / 影刃（バースト） (必要フラグ 使用許可_影刃), SID_影縛 / 影縛（バースト）
  and SID_影滅 (no flag); learned by level (Growth LID_ディートリヒ: 影刃 0, 影縛 20, 影滅 35). The Ink-Black Wen
  (IID_漆黒のグウェン) is not an inventory item; it shows in his relic slot while 連動_ブレイズ固有アイテム表示_ディートリヒ is
  on. 必要フラグ entries are ANDed (base game: Eshmel's 白鴉烈光槍０ [!3部, 使用許可_白鴉ノ槍] vs １-５ [3部, ...]).
- p1rec/dietrich_blaze_relic.py (backup p1rec/bak_dietrichrelic/Skill.bin): that variable appended to 必要フラグ of the
  five rows. Only those cells differ from the backup; a second run changes nothing.
- NG+: ng_relic.py turns the relic on from the start, so there he keeps the arts. The check is "has the relic", not
  "has it equipped".
- Built pack (p1rec/pkg11.log): Skill.bin in the zip equals the tree.
- Not verified in game.

## Kalla / Mars: sit back down after a gift or new bond on the throne (owner 2026-12-05; untested)
- Owner: Kalla still stands on her throne when she accepts a gift and forms a bond (after throne_sit_fix.py).
- Traced (game code / scripts):
  - Hub.bin スクリプト変換 maps 固定アニメ再生 -> FixedSetIdleMotionAtRandomFrame (HubXml_Character) =
    SetFixedScriptAnim(true) + SetIdleMotionAtRandomFrame. The native SetFixedScriptAnim (0xCF3500) sets character
    +0xB8 bit 0x80 through 0xCC5F30; nothing else sets or clears 0x80 (all 15 callers of 0xCC5F30 checked).
  - The only reader of that bit on a character is IsIdleForAnimation (0xCE95A0, registered at 0xCF57AC): it returns
    true, so talks don't wait for her idle. The other +0xB8 bit-7 readers (0x66674C, 0x667A44, 0x718858, 0xA1EEF4,
    0xFE0934, 0x146103C) copy a different object's flags into game state +0x5C (read by the Retire menu help 0x188BD60).
  - Talk: BasicTalk -> BasicTalkAccess -> TalkAccessSelectMenu -> hub::character::StartSelectMenu (native). Gifts run
    in TalkSelectGiftSeqProc (steps from 0x1025080; reaction talk::Seq at 0x1025660, result 0x1025BC0). Which call
    there resets her pose is NOT found.
- Change: p1rec/roam_shops.py (previous roam_shops.before_thronetalk.py; previous output
  p1rec/bak_thronetalk/HubXml_Character.bin.zst):
  - New FWSitAnim(hash) calls the game's SetIdleMotionAtRandomFrame(hash, "IdleSitLoop"), built like FWDay*.
  - New FWSit(hash): if the unit talked to is the one placed by row 玉座カーラ or 玉座マーズ (FWHThr0/1 via
    TryGetHandleLabel, as the seller checks), calls FWSitAnim.
  - BasicTalk calls FWSit(hash) right after FWShop. 187 functions; the file reloads and re-dumps identically.
- Not verified:
  - That the gift sequence has ended when BasicTalkAccess returns (the seller shops already rely on this order).
  - That the game's function re-applies the pose: it skips when IsIdleMotionName(handle, "IdleSitLoop") is still
    true, so if the gift plays a standing motion without changing her idle name, this does not help.
- Not tested in game.

## Released: v1.7.4 as a public GitHub release (owner 2026-12-05: "Release it on GitHub once build passes")
- https://github.com/Tinkyup/tinkys-fw-overhaul-dev/releases/tag/v1.7.4, published 2026-12-05T08:31:59Z, marked latest,
  asset Tinkys.FW.Overhaul.v1.7.4.zip (106119861 bytes, same size as the local build): the package.sh release build of
  e172fe9 (p1rec/pkg12.log: 4 x "problems [] 0", exit 0). The zip's main IPS (c4f3a3f6...), Hub_000.bin, Skill.bin and
  HubXml_Character.bin.zst equal the tree.
- Tag v1.7.4 points at e172fe9 on branch claude/zen-rubin-6lsua1 (README version 1.7.4). main is not updated.
- Release notes: release/changelog_1.7.4.md. Every change in it is untested in game.

## Kalla / Mars gift reactions: no standing gesture (owner 2026-12-05; untested)
- Owner: Kalla's gift talk is mod-made; maybe it gives her a motion that needs her standing.
- Checked: the base game's GiftReaction entries for Car / Mar are empty placeholders (no attributes). hubfill
  (p1rec/hubfill/run_gods.py, engine.py) cloned the attributes from another unit's gift line, so each _m01_001 starts
  with 拠点_会話開始(アクセス先, , EmoLaughLow / EmoTouchNeck / EmoFistPumpHigh / EmoConfident): standing gestures.
  The base game never passes a seated motion to 拠点_会話開始 (all hub talk starts scanned); it has a no-motion form,
  拠点_会話開始(アクセス先, ) (LG_1SEO_c06 MID_LGV_1SEO_c06_B04_m01_001).
- p1rec/throne_gift_still.py (backups p1rec/bak_thronegift/<lang>_GiftReaction.msbt.zst; rebuilds from them each run;
  run after hubfill/run_gods.py): the 8 Car / Mar gift reactions (BIRTHDAY / LESS / MORE / NORMAL) in USen and CNzh get
  拠点_会話開始(アクセス先, ). Diffed against the backup: texts equal, only these 8 attribute strings per language changed.
  EUen is copied from USen by package.sh.
- Not changed: their monthly talks (LG_1_M02..LG_3_M06) and recruit talks (Scout, 12) also start with gestures
  (EmoTalk*, EmoProud*, PoseHandWaistStart ...). Not reported as standing; left as they are.
- Not verified: that the gesture is what stands her up (the FWSit re-sit from the previous entry stays in either case).

## Kalla / Mars: gestures only off the throne; recruit lines too (owner 2026-12-05; untested)
- Owner: no gesture only when on the throne, with gestures when standing elsewhere; apply to the recruiting lines too.
- Checked:
  - Hub rows (Hub_000): in Part 1 every row of theirs that offers a talk (月会話 / gift / scout) is the throne row 玉座カーラ /
    玉座マーズ (IdleSitLoop); 謁見日 rows are seated temple-audience access; the Leda-route rows use story talks (会話).
    Part 3: カーラ / マーズ_FW3部定位置 (Dagsion free roam) and キャラISM_A150 / A120_3部 (temple), all standing.
  - Line codes: GiftReaction / ScoutInfo use the Profile 施設会話用識別子 (Cai Kai0 -> Kai1 in Part 3 by a Profile row with
    条件 3部); Scout and the monthly talks use the Person 識別子 (no digit). So the switch is done in the message lines.
  - Base game pattern: two versions of a line with message conditions (attribute strings 0-2), e.g. GiftReaction
    MID_GiftReaction_Gratitude_MORE_Bon_m01_001 [!セオドラ篇, !3部] / _002 [セオドラ篇, 3部], both with a talk start.
- p1rec/throne_gestures.py (replaces throne_gift_still.py; backups p1rec/bak_thronegift/<lang>_<file>.msbt.zst, the
  GiftReaction ones from before throne_gift_still.py ran; rebuilds from them on each run; run after hubfill/run_gods.py):
  - GiftReaction, 8 per language: _001 gets condition !3部 and 拠点_会話開始(アクセス先, ); new _002 = the original line with
    condition 3部 (gesture kept). 880 -> 888 labels.
  - Scout MID_LGV_Scout_Car / Mar_m01..m04: block _001.._00n becomes the !3部 version (first line 拠点_会話開始(アクセス先, ),
    later talk-start gestures removed); new _00(n+1).._00(2n) = the original lines with condition 3部. 2379 -> 2395 labels.
  - USen and CNzh; diffed against the backups: texts equal, only the listed attribute strings differ; added lines are
    exact copies plus the condition. EUen is copied from USen by package.sh.
- Not verified: that the game plays sub-lines past a skipped one in Scout (base Scout does it, e.g. Ale m02_002 / _003
  with route conditions) and that the gestures caused the standing. Monthly talks are unchanged.

## Gods only at their audience; Mars / Kalla seated through it; throne talk removed (owner 2026-12-05; untested)
- Owner: "your throne talk never worked, if there is no audience option they are not reachable. The gift and recruit
  options show up after audience talk"; "Stop them from roaming on the other days, they will be absent on the other days
  and only available on the god day and Sunday"; Credna should get an audience on the god day.
- Correction to gods_recruit_inside.py (a215fba) and roam_shops.py FWSit (0d0a02a): the throne rows' 自由行動 / 月会話 never
  gave a talk (owner's test), so the BasicTalk re-sit never ran for gifts either; gifts / recruiting follow the audience.
- Traced (game code): the audience day is decided by 0xFD99A0: weekday 0 (Sunday) for every god, else Jurah 4 (Thu),
  Mars 2 (Tue), Smyrnos 3 (Wed, plus a date check), Kalla 5 (Fri, plus a situation check); any other god index -> no.
  The temple -> index map 0xFD93F0 compares the name inline: ジュラ神殿 0, マーズ神殿 1, スミルノス神殿 2, カーラ神殿 3.
- p1rec/gods_audience_only.py (Hub_000.bin; backup p1rec/bak_godsaudience/Hub_000.bin; rebuilds from it; run after
  gods_recruit_inside.py, throne_sit_fix.py, credna_sat_row.py):
  - deleted the Part 1 throne rows 玉座マーズ / 玉座スミルノス / 玉座ジュラ / 玉座カーラ / 玉座クレール; their guards
    (キャラ配置済 玉座<god>, 2 per temple) stay in the file and no longer show;
  - 謁見日マーズ / 謁見日カーラ: アニメ再生 IdleSitLoop -> 固定アニメ再生 IdleSitLoop (seated through the audience's gift /
    recruit talk; 謁見日ジュラ / 謁見日スミルノス have no animation command and are unchanged);
  - new 謁見日クレール (キャラ_A161_1部), copied from 玉座クレール (position 49.999 / 21.98 / -37.305 checked equal):
    施設アクセス可拡張 [TempleAudience, クレール神殿], 固定アニメ再生 IdleSitLoop, コリジョンとIK無視, キャラ強制表示. It only
    shows once the code knows Credna (credna_audience_code.py, next entry);
  - deleted クレール_FW (Credna's Saturday Dagsion spot); キャラ_A160 'クレール' 曜日指定 Mon-Fri.
  - Checked against the backup with pointers and row indexes masked: 6 rows gone, 1 new, 3 changed, all others equal.
- roam_shops.py: the FWSit block removed (file restored from roam_shops.before_thronetalk.py, now deleted); its output
  is byte-identical to the pre-FWSit build p1rec/bak_thronetalk/HubXml_Character.bin.zst (183 functions).
- throne_gestures.py stays: the gift and recruit lines it splits are the ones shown after the audience.

## Credna's temple audience: code patch, progress variable, lines (owner 2026-12-05: "create audience function on his god day"; untested)
- Owner approved the code patch and new lines (AskUserQuestion: "Go ahead").
- Traced (game code), the audience knows 4 gods:
  - 0xFD93F0 temple -> index (inline name compares; 0 Jurah, 1 Mars, 2 Smyrnos, 3 Kalla; else not found, and callers
    such as RunTempleAudience 0xEE3480 stop);
  - 0xFD99A0 audience day (Sunday any god; else per-index weekday);
  - 3 pointer tables 0x203A848 (拠点_謁見段階_<god>), 0x203A868 (Jun/Mar/Smi/Car: message code), 0x203A888 (謁見日<god>:
    hub row label), loaded at 11 sites with `cmp wI,#3 ; b.hi DEFAULT`, DEFAULT = "" (0x1AD8517);
  - 拠点_謁見利用ハッシュ値 holds 1 << index (bit 4 fits); 0x101A448 (other caller of 0xFD93F0) only tests index 2.
- p1rec/credna_audience_code.py (IPS in place, 80 records, bak_crednaaud/written.json, base copy bak_crednaaud/base.ips;
  re-run after any script that rebuilds the base IPS from an older backup):
  - 0xFD940C -> trampoline: 18-byte クレール神殿 -> (1<<32)|4; 15-byte names continue at 0xFD9414; else 0xFD9514.
  - 0xFD9B34 -> trampoline: index 3 -> 0xFD9B3C (Kalla); index 4 -> audience day on weekday 6 (Saturday).
  - the 11 DEFAULT pairs (reached only for index > 3, now only 4) load Credna's strings instead of "": 謁見段階_クレール,
    Cla, 謁見日クレール (in free gaps). Checked per site: only its b.hi jumps to DEFAULT, nothing to DEFAULT+4, an
    unconditional branch before DEFAULT. Second run gives the same IPS.
  - Variable.bin: 謁見段階_クレール (copy of 拠点_謁見段階_カーラ, 最大値 6), number 936 (free between 935 and 937), after
    拠点_謁見利用ハッシュ値; backup bak_crednaaud/Variable.bin; all other rows equal; numbers unique and sorted.
- p1rec/credna_audience_text.py (Msg USen / CNzh Audience.msbt, built from the base file each run): Talk1_Cla_m01..m06
  (+ Footer) and Talk2_Cla_m01..m06, 42 entries per language, each a clone of Kalla's entry with the same label (same line
  counts, '○' markers and footer); speaker field 3 = クレール, expression field 6 from Credna's portrait set, reaction clip
  on each block's first line from Credna's clips. New text in Credna's base-game voice (EN <= 54 / CN <= 20 per line,
  2 lines; no Latin letters in CN). Base entries unchanged (checked).
- Hub row 謁見日クレール: gods_audience_only.py (previous entry).
- Not verified: everything in game (the audience screen, topics, gift / recruit after it, Saturday and Sunday).
  No date gate: the base game's throne row for Credna started 1449/9/28 (before that, Part 1 has Credna's masked rows on
  Mondays / Wednesdays); the audience row has no date condition.

## Gods out of the random free-roam placement (owner 2026-12-05: "They are currently roaming too ... remove them from roaming spots too"; untested)
- Checked (Hub_000.bin, mod and base): in Part 1 the only Dagsion rows for Jurah / Mars / Smyrnos / Kalla are their
  audience rows (plus story-chapter rows LED_/DIT_, untouched). So their roaming is the game's random placement (whereabouts
  帝都ダグシオン in Situation.bin); 0xFB6950 asks 0xFB3D60 per character (see roam_switch_code.py).
- p1rec/gods_roam_block_code.py (IPS in place; bak_godroam/written.json keeps its records and the hook bytes it replaced,
  restored on each run; base copy bak_godroam/base.ips):
  - 0xFB6950 -> bl new stub: PID hash (0x7AC700, FNV-1 64) low 32 bits equal to PID_ジュラ / マーズ / スミルノス / カーラ /
    クレール and not on the player side (0x6EC820, mask 0xF1) -> 0 (not placed); otherwise b to the previous target (the
    roam_switch stub 0x1706EA4) with registers and x30 as they came.
  - The 32-bit compare was checked against all 3246 PID strings in Person.bin: no other PID matches.
  - 52 records, 8 gaps (0x16B2FA4-0x16EAA64; 12 free gaps left in the binary). Second run: same IPS.
- Order: run after roam_switch_code.py (it rebuilds the IPS from bak_roamgate and drops this hook); in-place otherwise.
- Not changed: base-game rows キャラ_A160 'クレール' (room behind the temple, Mon-Fri) and the masked-Credna quest rows
  (Mon / Wed, IsClairHide); Part 3 temple rows (ISM) and the _FW3部定位置 rows (only once the god has joined).
- Not verified in game: gods absent on other days; a recruited god still roams.

## Credna: back-room and masked spots removed (owner 2026-12-05: "Remove it bc that is what prevents him from showing up. Same with the masked spots"; untested)
- p1rec/gods_audience_only.py (same backup bak_godsaudience/Hub_000.bin, rebuilds from it) now also deletes:
  - the game's row キャラ_A160 'クレール' (room behind the temple; was Mon-Fri after the previous entry);
  - both masked rows クレール仮面 in キャラ_A1_1部 (Mon !配置パターン 4/2; Wed !拠点_ディートリヒ篇1部4章_行動制限3), which ran
    IsClairHide / ClairHide (Script/hub/Hub_000_Common: exclamation icon, spot camera, ReloadImmediate).
  - Checked: 拠点_クレール仮面発見可 appears only in Hub_000_Common (IsClairHide) and Variable.bin (searched the hub scripts,
    the update's Script folder and gd/x GameData), so nothing else depends on those rows.
- Result: in Part 1 the only row placing Credna is 謁見日クレール (Saturday / Sunday audience). Rows 10545 -> 10537; every
  other row equal to the backup; second run gives the same file.
- Not verified in game: whether these rows were what kept Credna from appearing (owner's diagnosis; the audience also needs
  credna_audience_code.py).

## v1.7.5 released (owner 2026-12-05: "Push to release as 1.7.5")
- GitHub release v1.7.5 (tag at 65b0965, README 1.7.5): https://github.com/Tinkyup/tinkys-fw-overhaul-dev/releases/tag/v1.7.5
- Asset Tinkys.FW.Overhaul.v1.7.5.zip, 106169444 bytes; build log p1rec/pkg16.log: 4 x "problems [] 0", exit 0.
- Notes: release/changelog_1.7.5.md. Contents (all untested in game at release): Kalla / Mars gestures by Part; seated
  through audience; gods only at audiences; Credna's Saturday audience; gods out of random roaming; Credna's back-room and
  masked spots removed.

## Dietrich: Ink-Black Wen only from the story, also in NG+; 影刃 (Moving Shadow) unlocked with it (owner 2026-12-05; untested)
- Owner: "dietrich on save data carry over has blaze art from the start but not the default blaze art - why? make him not
  get in black wen until in story later (and unlock everything that he's learned then)".
- Found (Variable.bin, mod vs gd/x base game):
  - The Wen shows while 連動_ブレイズ固有アイテム表示_ディートリヒ is on = オーバーブレイズ許可_ディートリヒ. Base game: that follows
    only 同期_日付_オーバーブレイズ許可_ディートリヒ (date flag 1449/3/8 15:00). The mod had added [FW_周回] and the boon
    group (ng_relic.py, 2026-12-02) and 初期値 1 (2026-11-23 replay change) -> Wen from the start in Carry-Over.
  - EN names (Msg USen MSID_ShadowBlade / Bind / Destruction): 影刃 Moving Shadow, 影縛 Stifling Shadow, 影滅 Ruinous Shadow.
  - 影刃 / 影刃（バースト） also need 使用許可_影刃 (必要フラグ), which follows only 同期_日付_使用許可_影刃 (same date, 1449/3/8
    15:00). 影縛 / 影滅 have no flag (learned at Lv 20 / 35), so with the Wen and a carried level he had those two only.
- p1rec/dietrich_wen_story.py (in place, idempotent; backup p1rec/bak_dietrichwen/Variable.bin):
  - オーバーブレイズ許可_ディートリヒ = the base game's row again (条件 date flag only, 初期値 0; compared with gd/x).
  - 使用許可_影刃 条件 + OR group [オーバーブレイズ許可_ディートリヒ]: 影刃 unlocks whenever he has the Wen.
  - Rows compared with the backup: only those two differ. ng_relic.py no longer lists Dietrich.
- Order: run after ng_relic.py and credna_audience_code.py (which rebuilds Variable.bin from its own backup).
- Effect: Dietrich gets the Wen (and with it 影刃 plus whatever 影縛 / 影滅 his level has learned) on 1449/3/8 15:00, the base
  game's date, in new games and NG+. Which story event that date is was not checked. Other lords' NG+ relics unchanged.
- Not verified: in game; whether an existing NG+ save that already stored オーバーブレイズ許可_ディートリヒ = 1 drops it again
  before that date (更新 2 / 変化 1 re-evaluation not traced).

## Gods' audience rows: fixed sit removed again (owner 2026-12-05 after 1.7.5: "only Jurah is showing up on her day and sunday"; untested)
- Checked (game code, 0xFD98E0 / 0xFD99A0, the audience gates): Sunday or the god's weekday, plus per god: Smyrnos only from
  1449/5/8 (packed date compare 0x5A9_05200000), Kalla not while game state +0xF == 4, Mars / Jurah / Credna no extra gate.
  The patched instructions (0xFD940C, 0xFD9B34) only change index 4's path (disassembled with the IPS applied).
- Owner's latest save (005/Auto, read from a copy): Dietrich route, 1449/4/13 12:00 (GameSchedule), 拠点_謁見段階_カーラ 1,
  記録_謁見_回数 2: so Kalla's audience was reachable on this route. Smyrnos before 5/8 has no audience in the base game
  either (her base throne row also started 1449/5/8).
- Only the rows changed to 固定アニメ再生 in 1.7.5 (謁見日マーズ / 謁見日カーラ, and the new 謁見日クレール) are missing; Jurah's
  row (unchanged) works. Why 固定アニメ再生 would stop the row is NOT traced (the game uses it with 施設アクセス可 on
  占い用アナトリア); reverting is the fix by elimination.
- p1rec/gods_audience_only.py: Mars / Kalla audience rows keep the game's アニメ再生 IdleSitLoop (now equal to the base rows);
  謁見日クレール uses アニメ再生 IdleSitLoop. Every other row as before (10545 -> 10537).
- Side effect: Mars / Kalla may stand up again during the gift / recruit talk after the audience.

## Credna's Saturday audience row: commands in the right slots (owner 2026-12-05: Credna still missing on Sat 4/14; untested)
- Cause (checked in data): a Hub_000.bin character row has 6 script slots, 1-3 conditions and 4-6 actions. In the base
  game 施設アクセス可拡張 is only ever in slot 1 and アニメ再生 / コリジョンとIK無視 / キャラ強制表示 only in slots 4-6. The
  謁見日クレール row (gods_audience_only.py, set_scripts fills from slot 1) had アニメ再生, コリジョンとIK無視 and キャラ強制表示
  in slots 2-4, so two actions sat in condition slots and the row placed nobody (same failure as the old seller rows).
- Likely also the real reason for the 1.7.5 report: the Mars / Kalla rows written with 固定アニメ再生 were packed the same
  way; the revert put the base rows back. Not re-tested with 固定アニメ再生 in slot 4.
- p1rec/gods_audience_only.py (same backup, rebuilds from it): 謁見日クレール = [施設アクセス可拡張 TempleAudience クレール神殿,
  -, -, アニメ再生 IdleSitLoop, コリジョンとIK無視, キャラ強制表示], the layout of 謁見日マーズ / 謁見日カーラ (asserted for
  both). Position = the base game's 玉座クレール (A161). Rows 10545 -> 10537 as before.
- Owner: Mars and Kalla now sit and stay seated after gifting.

## Tutorial skip: Cai ch. 3 / Dietrich ch. 5 no longer stuck on the world map (owner 2026-12-05: "cannot move to any node"; untested)
- Cause (strongly indicated by code + data, the stuck state itself not seen in a save): in Cai ch. 3 the world-map stretch is
  row 78 (ty40: locks every open node; only a row's goal stays selectable, 0x135AF60 / 0x157FCC4), the tutorial-mode rows
  79 (goal Granada) and 82 (goal Nigria Mine, type 6), row 88 (goal Dagsion) and row 89 (ty41 unlock). A ty16 row only
  finishes when the party reaches its goal; the skip's フラグスキップ (0x155AD64) ends the command list but does not mark the
  goal reached, and in tutorial mode (区間フラグ Gmap_自由行動チュートリアル中) with the talks / forced commands gone the
  party could not move on. Dietrich ch. 5 has the same layout (155 lock, 156 tutorial row to the mine, 162 back to
  Dagsion, 163 unlock).
- p1rec/chapter_skip.py (previous chapter_skip.before_gmfix.py; only the timeline step was re-run, the hub scripts,
  Variable.bin and Hub_000.bin were not rebuilt): with the chapter flag set the whole stretch is passed over: Cai rows 78,
  79, 82, 89 and Dietrich rows 155, 156, 163 get 条件 [!FW_チュートリアル省略_<route><n>章] (the rows between already had it).
  The skipped rows' lasting commands go first in the last world-map row of the stretch (no tutorial mode, goal Dagsion):
  Cai 88 + スポットオン(ニグリア鉱山), (帝都ダグシオン-ニグリア鉱山), (グランナダ砦跡-ニグリア鉱山); Dietrich 162 +
  スポットオン(ニグリア鉱山), (帝都ダグシオン-ニグリア鉱山). The skipped tutorial rows had no 通知 / コマンド強制 (no command
  unlocks lost). Dropped for a skipper: 勢力配置(カイ篇_チュートリアル用/グランナダ砦跡) (row 88 places the regular force there).
- Without the lock the party can walk freely; row 88 / 162 (場所 Nigria Mine, goal Dagsion) finishes on reaching Dagsion.
  Not verified: whether 場所 moves the party to Nigria first (either way the roads home are open), and that a duplicate
  スポットオン on an already open spot is silent for players who don't skip.
- Not changed, same risk not checked in game: the other skipped chapters whose world-map tutorial row has a goal away
  from Dagsion and tutorial mode (Dietrich 4 / 6, Cai 4 / 5 / 6, Theodora 5 / 6, Leda 4). World-map command unlocks are
  variables 機能開放_<command> (table 0x222CE98, filled at 0x826708; set by the row-start scan 0x1576EC0 via 0x8266B0 /
  0x719980), so those rows could also be skipped with the unlocks set by the hub skip function, if needed.

## Boss extra HP pip cleared the map one pip early: revive condition fixed (owner 2026-12-05; untested)
- Owner: Benditz (Cai, SC11_06): the map cleared when the original pip broke, the extra pip unused; same on the
  Dietrich ch. 2 sea monster (SC12_01). Extra pips come only from Elite Enemies NG+ (elite_code.py, boss_stock.json,
  vanilla + 1); Benditz's base-game Person row has SID_ストック１, the mod's Hard rows (DID_FW_Hard_*, 83-88) hold no
  stock skill, the sea monster has none in the base game.
- Cause (base-game map scripts, read with asf/dis3.py): SC11_06 / SC11_11 / SC13_12 register
  EventEntryReviveAfter("StockDamageEvent", boss, Force_Enemy, "condition_Revive", boss); StockDamageEvent gives the
  boss SID_不死身_自動削除 (Undying) and BattleComplete "condition_Clear" (boss on the map, HP 0) ends the map at the
  next lethal hit. No script defines condition_Revive; each defines an unused condition_DraRevive (boss on the map and
  UnitGetHpStock == 0), the form SC30_01 uses for Lin / Januarius with the same call. With one pip both are equal;
  with more, Undying came after the first revive.
- p1rec/stock_revive_fix.py (built from the game's update scripts; bak_stockrevive/ holds the decompressed source and
  output; idempotent): the condition string -> "condition_DraRevive" in Mods/romfs/Script/bmap/SC11_06, SC11_11,
  SC13_12 .bin.zst (new files in the pack). In-place byte patch (asf.py cannot write modules with enums): one inline
  string, header body length +3; checked that the output re-loads (asf2) with every function, instruction and table
  equal to the source except that one string-table entry. SC11_11 names its boss "SC11_11_ゼンゼル" without PID_ (base
  game); effect unknown.
- Native (not fully traced): EntryReviveAfter(funcName, pid, force, conditionFunc, any arg) (decl 0x1B240C4, registered
  0x11961D0) -> 0x118E220 -> generic entry 0x118D740 (type 0x12), condition stored as a string in the event record;
  the routine that evaluates it was not found. The fix uses an existing condition function in the base game's own form.
- Not fixed (a script cannot): SC12_01 sea monster (Person forced SID_不死身, clear on boss HP 0, no revive event; no
  script native removes forced skills or sets pips), SC30_01 Kirik (Undying on revive gated only by
  サブクエ_妹の形見_クリア済), SC11_10 Leda (ReviveBefore Undying, no condition), and the forced-Undying bosses
  PID_SC12_09_アレキサンドラ_下馬 / PID_SC00_05_リンド. Proposal (needs owner OK): drop these five from boss_stock.json and
  rebuild elite_code.py's table. SC12_15 Anatolia already checks stock in both her Undying condition and her clear.

## Undying no longer wastes HP pips (owner 2026-12-05: "can you code patch it for these undying enemies?"; untested)
- Owner: bosses with Undying and an HP pip (Dietrich ch. 2 sea monster SC12_01 with Elite Enemies' +1 pip; also SC30_01
  Kirik, SC11_10 Leda, PID_SC12_09_アレキサンドラ_下馬, PID_SC00_05_リンド) ended the map at the first lethal hit.
- Traced: unit +0x1F0 = HP pips left (+0x1F1 = at most); the pip revive is mode 1 of the dying sequence 0x7723E0
  (0x772624: pips - 1, Bmap_HPStock_Heal_Hit). SID_不死身 has no effect type: its index is cached at [[0x216B370]+0x144]
  (0x22198E4, written 0x7CC08C) and tested with 0x8534F0(unit+0x6D0). The game's dead tests (0x73D10C, 0x772EC4) are
  HP 0 AND pips 0 AND not Undying. The dying mode is chosen in four identical blocks (builders 0x76D760 / 0x76D9A0 /
  0x76DCC0 / 0x76DF70, block +0xEC..+0x148): Undying -> 3 (stays at 0 HP), else pips -> 1 (revive), else SID_残留 -> 2,
  else 0. Undying came first, so a unit with both never used a pip.
- p1rec/undying_stock_code.py (base IPS in place, bak_undyingstock/written.json + base.ips, idempotent; 96 records, no
  stub): each block rewritten in its own 24 words with the order pips -> Undying -> SID_残留 -> 0 (same registers and the
  game's own calls). With no pips left behaviour is the base game's. Always on. Original words asserted; no other
  record in any patch folder touches them. IPS md5 2e9a28e8e1dc6606bbafb1fc95ccd442.
- Order: no overlap with other code scripts; run after any script that rebuilds the IPS from an older backup.
- Not verified: anything in game; that the clear check doesn't fire at 0 HP before the pip revive restores HP (base-game
  Benditz, 1 pip + clear on HP 0, suggests not); command battles (0x1051820 writes +0x1F0) not checked; battle forecast /
  AI readers of the Undying index unchanged; player units with Undying + pips also use the pip first (none found).

## Credna's temple: audience receptionist added (owner 2026-12-05: Credna on his throne on Sat but "no audience options"; untested)
- Traced: the audience is offered by each temple's receptionist row <god>謁見受付 (persons PID_拠点_謁見受付 / 2 / 3 / 4), not
  by the god: its RegisterTempleAudience <temple> runs Script/hub/Hub_000_Common F41, which asks
  hub::unique::GetCanTempleAudienceState (native 0xEE32B0 -> 0xFD93F0 temple index -> 0xFD9550 state) and adds the access
  event RunTempleAudience (state 1: "Do you desire an audience?" + Accept; 0 / 2: priest lines m01 / m03). Credna's temple
  (キャラ_A161_1部) never had a receptionist row, so nothing offered his audience. The native path for index 4 was
  re-read with the IPS applied (0xFD940C chain -> (1<<32)|4 for クレール神殿; 0xFD9B34 -> Saturday; 0xFD95EC / 0xFD9BB8
  DEFAULT -> 謁見段階_クレール).
- p1rec/gods_audience_only.py (same backup, rebuilds from it): new row クレール謁見受付 in キャラ_A161_1部, a copy of
  マーズ謁見受付 (same person PID_拠点_謁見受付2, position 46.93 / 2.649 / 16.678 / 4.062; the five temples share one
  interior, e.g. the shop priest rows are at the same coordinates in all of them), group-name field set to
  キャラ_A161_1部, scripts [施設アクセス可拡張 TempleAudience クレール神殿, -, -, RegisterTempleAudience クレール神殿,
  施設アイコン付与 TempleAudience クレール神殿]. Rows 10545 -> 10538; every other row compared equal; second run same file.
- Also checked for the owner's Sunday report (Kalla missing): game-state byte +0xF (Kalla's extra gate) is the route
  (table 0x1FD9B08: 4 = Leda), so it does not apply on Dietrich's route; 拠点_謁見利用ハッシュ値 is cleared whenever the date
  changes (0x920E80 -> 0xD6C570). By the code, Kalla's Sunday audience should be open on Dietrich's route; cause of the
  report not found (needs a save / what was seen).
- Not verified: in game (receptionist shows, audience runs for Credna, Saturday and Sunday).

## Credna: no standing gesture in his gift / recruit lines in Part 1 (owner 2026-12-05: he stands up on the throne after a gift or recruiting, like Kalla / Mars did; untested)
- Checked: Credna's GiftReaction (BIRTHDAY / LESS / MORE / NORMAL _Cla_m01_001) and Scout (MID_LGV_Scout_Cla_m01..m04) lines open
  with standing talk-start gestures (EmoLaughLow, EmoFistPumpHigh, EmoTalkMiddleStart, PoseHandWaistStart ...), the same form
  Kalla's / Mars's had before throne_gestures.py. Kalla / Mars now stay seated (owner) although the FWSit re-sit
  (roam_shops.py) no longer fires: it tests the throne rows 玉座カーラ / 玉座マーズ, which gods_audience_only.py deleted. So
  the gesture-free lines are what keeps them seated (inferred from the owner's tests, not traced).
- p1rec/throne_gestures.py (previous throne_gestures.before_credna.py; same backups bak_thronegift/, rebuilds from them):
  'Cla' added next to 'Car' / 'Mar'. Same split: Part 1 (!3部) line with 拠点_会話開始(アクセス先, ) and later talk-start
  gestures removed; Part 3 (3部) copy with the original gestures. GiftReaction 888 -> 892, Scout 2395 -> 2403 labels per
  language (USen, CNzh). Compared with the previous output: only Cla labels differ. Second run: same files.
- Not verified in game.

## Eshmel / Hong Hua / Troy: D and C rank learnset rows (owner 2026-12-05: "they don't get any until B or A"; picks approved, Troy's White Magic by the owner; untested)
- Checked (Growth.bin, rows level 0 / type +0x21 / rank +0x22): their lists start late in Eshmel Lance (A), Command / Infantry
  (B); Hong Hua Black Magic (A); Troy Gauntlet / White Magic (A). Cavalry / flying / armour already start at D for all three.
- Rank byte read as E=1 ... S+=12 (D 3, D+ 4, C 5, C+ 6): matches where their lists start and the owner's B / A; the letters
  are drawn as icons, not verified in text.
- p1rec/learnset_lowrank.py (backup p1rec/bak_lowrank/Growth.bin; rebuilds from it; second run same file): 20 rows inserted at
  the end of each group (bytes of one of the group's rank-3 rows; new unique row ids; indexes renumbered):
  - LID_イシュマール: Lance D Gale Spear 烈風槍, D+ Spears Lv1, C Defending Spear 守護突槍, C+ Spears Lv2; Command D Attack
    Formation 攻撃陣形, C Defense Formation 防御陣形; Infantry D Evasion 咄嗟の回避, C Positioning 陣取り.
  - LID_コウカ: Black Magic D Fire, D+ Black Magic Lv1, C Thunder, C+ Black Magic Lv2 (no dark / ice / wind, owner's rule).
  - LID_トロイア: Gauntlet D Deal Death 活殺一撃, D+ Fists Lv1, C Feint, C+ Fists Lv2; White Magic D Torch トーチ, D+ White
    Magic Lv1, C Resquia レスキア, C+ White Magic Lv2 (owner: "change troy to D Torch C Resquia", replacing Laia / Nosferatu;
    the game itself teaches Torch at C, the script allows it as the owner's pick).
  - Each art / spell is taught at that rank for that type in other units' lists (asserted); none was already in that type's
    list. Every old row equal to the backup; ids unique. format_check 0 problems, check_class_abilities [].
- Not verified: in game; whether units already past those ranks in a save get the rows (rank-up learning not traced).

## v1.7.6 released (owner 2026-12-05: "once done this change, release as 1.7.6 on github")
- GitHub release v1.7.6 (tag at a090993, README 1.7.6), published 2026-12-05T22:54:39Z, latest:
  https://github.com/Tinkyup/tinkys-fw-overhaul-dev/releases/tag/v1.7.6
- Asset Tinkys.FW.Overhaul.v1.7.6.zip, 106216168 bytes; build log p1rec/pkg22.log: 4 x "problems [] 0", exit 0. The zip's
  Hub_000.bin, Growth.bin and USen GiftReaction.msbt.zst equal the tree.
- Notes: release/changelog_1.7.6.md. Contents (all untested in game at release): Dietrich's Wen from the story; gods' audience
  rows back to the game's sit; Credna's audience row slots, receptionist and seated gift / recruit lines; Cai ch3 / Dietrich
  ch5 tutorial-skip world-map fix; boss pip fixes (map scripts + Undying code); D / C learnset rows for Eshmel, Hong Hua, Troy.
- Branch claude/zen-rubin-6lsua1 pushed (a090993); main not updated.

## Lv 255 wolves in "Searching for the Sunset" (夕日を探して): not reproduced, closed (owner 2026-12-06)
- Earlier report: the wolves on that map showed Lv 255. Owner 2026-12-06: "I can't replicate lvl 255- it could be a display
  error. The wolves don't have lvl 255 stats". No change made; no save examined.
- Not verified: the cause. Code that touches enemy levels / the level number widgets: "Enemies: growths tiered ..." above
  (enemy_level_cap_code.py: enemy cap 255 while Original Difficulty is OFF; WIDGET sites 0x18C4AE0 / 0x18D7630). If it shows
  up again, a save from just before the map is needed.

## Kalla missing from Sunday audiences: not a bug, closed (owner 2026-12-06)
- Owner: "Kalla is because I already had the audience that week". Matches the code traced earlier (0xFD9550 returns 4 when
  the god's used bit is set). No change made.

## Added units: learnset variety / synergy swaps, 10 units, 28 rows (owner 2026-12-06: audit, "Draft all", "Approve, update save"; untested)
- Audit (read only): 33 added units (roster 65-91, 100-105). Lists the mod wrote (76-91) compared slot by slot (type + rank)
  with the vanilla roster lists (gd/x); vanilla units already share a median 62% of their used weapon slots with their
  closest vanilla list. Near-copies: Hyoushi / Nuzzo 18/21, Solel / Aurora 18/22, Lyrah / Smyrnos 17/22, Eishet's
  gauntlets = Tahonia's, Maria / Lechner / Hyoushi / Nuzzo one gauntlet set. Synergy gaps: Anna's Sleight of Hand needs
  Foul Play (only from Trickster mastery, JID_トリックスター); Gilchris Def kit with Luck Fend / Lend Luck; Yanjin's Ward
  Arrow repeats her class Silence; Gladius crit class without a crit art; Chiara's class Dex gain without a Dex art.
- p1rec/learnset_variety.py + learnset_variety.json (backup p1rec/bak_variety/Growth.bin; rebuilds from it; second run same
  file, md5 a88c9450): in-place swap of the skill pointer (+40) of 28 existing rows, type / rank / ids unchanged:
  - LID_ヒョウシ: Axe C Helm Splitter -> Crash; Fist D Deal Death -> Feint, C Fading Blow -> Knockout, B Razor Fist ->
    Battle Rush; Command C / A / S Lend Strength / + / ++ -> Lend Luck / + / ++.
  - LID_ソレル: Lance C Holy Spear -> Protective Spear, B Frozen-Spear Slice -> Graceful Blow; Infantry C Steady Shot ->
    Avoid Fatality, S Infantry Canto -> Avoid Fatality+; Command C / B / S Lend Magic / + / ++ -> Lend Luck / + / ++.
  - LID_ライラー: Sword A Heat Haze -> Greater Hexblade; Command C / A Counter Mages / + -> Rein / Rein+.
  - LID_イシエト: Fist C Jack Hit -> Feint, A Saving Fist -> Revival.
  - LID_マーナ: Fist D Deal Death -> Cautious Blow, C Fading Blow -> Feint.
  - LID_ギルキルス: Armor S Luck Fend -> Defense Fend; Command D / A Lend Luck / + -> Lend Defense / +.
  - LID_ガンシン: Bow A Ward Arrow -> Spirit Bow.  LID_チェイエン: Bow B Arrowcrack -> Spiral Shot.
  - LID_アンナ: Command D Counter Snipers -> Foul Play.  LID_グラディウス: Sword D Skysplit -> Sunder.
  - Each new art is taught at that type / rank in another list and not already in that type of the list (asserted).
    Rows compared to the backup: only those 28 pointers differ. check_class_abilities [], format_check 0 problems.
  - The story / enemy rows sharing these LIDs change too (Hyoushi 4 rows, Maria 8, Gilchris 3, the others 2 each).
- Saves: p1rec/learnset_variety_save.py <in> <out> (copies, never writes to the input): in every record of these persons,
  each old art is replaced by its new one in all skill lists (learned pool, equipped lists); dropped if the new one is
  already there. A list is only rewritten if rebuilding its ids gives back its stored bytes.
- Not verified: in game; whether the game itself would teach a changed row to a unit already past its rank (not traced),
  which is why the saves are swapped; rank letters (D = 3) are assumed.
  - Run 2026-12-06 on copies of the owner's slots 000-007 (emulator save folder; input untouched): 232 saves read, 194
    changed, 5377 lists rewritten, 46 files byte-identical; rescan: no old art left in any record (352 Gilchris, 351 each
    Anna / Maria / Eishet / Yanjin / Chiara / Hyoushi, 66 Solel, 66 Lyrah, 64 Gladius records). Output
    `000-007 learnset swaps.zip` next to the slots.

## Enemy level cap: flags lost through the non-roster path (owner 2026-12-06; probes run in game, fix untested)
- Report (a user, Dietrich Part 2, Original Difficulty OFF, Carry-Over + Elite Enemies on): guest Theodora (copy row
  PID_SC30_0x_セオドラ: no roster flag, 相対成長 +1) shows Lv 255 with Lv 1 stats (HP 30 + Guardian 3); "not there in 1.7.1".
  Owner: "level cap removal for enemies might be having issues when original difficulty switch is at OFF".
- Probe 1 (deliver195/levelprobe, diagnostic IPS: the non-roster OFF return 255 -> 100 + index of the calling stub):
  she showed 107 = the CP call of the 0x6D379C stub ('mov w10,#99' of the setup's shown-level clamp, 0x6D3200).
  On her path (固定表示 0, 相対表示 0) w9 = clamp(level, 1, cap) <= 105 before the 0x6D3798 compare (106), so 107 meant
  the compare's 'lo' was lost before the csel at 0x6D37A0.
- Probe 2 (deliver195/levelprobe2: 0x6D37A0 csel -> (lo ? 100 : 0) + min(w9, 99)): she showed 1 = w9 1 with lo clear,
  so the flags were lost across the 0x6D379C stub's CP call. The same compare / CP call / flag-use pattern sets the real
  level at 0x6D3578-0x6D35B0 (csinc gt / csel lt): a lost 'gt' gives target 1 -> no level-ups -> Lv 1 stats.
- Code reading does not show the loss: CP (0x1001048) saved NZCV (mrs/msr) around the Original Difficulty check, which
  saves x0-x15 / x17 / x18, and the lookup 0x65CD00 only reads. The one structural difference from CAP (0x1003E04, the
  same mrs/msr save, works for roster units) was a conditional branch (cbnz w0) right after the msr. **Not verified:**
  why the flags are lost in game (the emulator was not identified; this is the leading guess).
- p1rec/enemy_level_cap_code.py (pre-change IPS: scratchpad only; the script rebuilds its own records): the non-roster
  path now decides first ('cbnz w0,on' / 'mov w0,#0xff'), then restores NZCV, then only ldp / add / ret (OFF) or
  ldp / add / b CAP (ON), the shape of CAP. Results unchanged: OFF 255, ON CAP; roster -> CAP. Second run identical
  (IPS md5 61fcf2e2). Test IPS: deliver195/levelfixtest/.
- Not verified: in game (Theodora should get army base + 1 with matching stats and level).

## Guest copies get their character's mod personal abilities (owner 2026-12-06, "Approve all"; untested)
- Owner: "why Theodora only has 1 personal when the mod gave another one?" The mod's personals are forced skills
  (Person 強制スキル: SID_[e]FW_<name>..., display rows SID_[e]FW_disp_*, OB_ / mk_ helpers, pair-bonus _with_ variants)
  on the roster rows only; story copies fighting on your side (e.g. PID_SC30_0x_セオドラ) lacked them.
- p1rec/guest_copy_personals.py (backup p1rec/bak_guestpersonal/Person.bin; rebuilds from it): for every copy with no
  roster flag whose アセット流用 chain ends at a roster character and that is placed on Dispos 軍 0 and never on 軍 1, each
  forced skill of the roster row that the vanilla row lacks (gd/x) and the copy lacks is appended in the roster row's
  order. 133 copies of 32 characters, 510 skills; includes the four vanilla-named additions (Cai SID_献身の天冠, Orchel
  SID_オルヘル隣接, Solel SID_神威の肉体 / SID_魂の漲り). No copy was excluded by the 軍 1 rule. Entries are data[] 16 bytes
  (pointer at +0, 8 zero bytes, as all 4132 vanilla entries). Checked against the backup: only those 133 lists differ
  and each starts with its old list. Second run identical (Person.bin md5 22c3a4ff).
- Not verified: in game; whether every helper skill behaves on a copy as on the roster unit (they key on the skill, not
  the person, as far as the data shows; not traced in code).

## Overlapping deployment spots repaired (owner 2026-12-06, "Repair all"; untested)
- Report: Part 2 Ch1 (Dietrich route, SC30_00): Dante and Theodora shared a spot. Theodora's 2x2 (Player_Dit / _Kai /
  _Led, anchor (9, 1)) covered the main group's small spots Player#6 (9, 1) and #7 (9, 2).
- Scan (rows by group label + index; a pair counts when the footprints share a tile, the rows are not the same
  character, the groups are not route alternatives (same name, different lord suffix) and the pair did not overlap in
  the base game): 9 maps had overlaps (SC13_00, SC13_02, SC30_00-08 except 02 and 04), from the 2x2 spots (2026-11-23) and the extra spots (2026-11-26) placed on tiles
  of guest groups (PlGest*) or named rows.
- p1rec/deploy_overlap_fix.py (backups p1rec/bak_deployovl/<file>.bin; rebuilds from them; report.json there): the
  empty spot of a pair moves (both empty: the one the mod added or moved) to the nearest free tile that is valid ground,
  unused by any row of the file and within 6 steps of its group (deploy/lib.py valid, deploy/build.py lenient walk, as in
  the 2026-11-26 spot edit); size kept. Two named rows: the one the mod moved / resized goes back to its base-game tile
  and size. *_Display twins get the same move where the row matches.
  - SC13_00 Player1#0 (Theodora, 2x2 over Tobias / Bonaventure) -> base game (19, 7) normal size; SC13_02 Player_Orh#1
    and Player_Seo#0 (11, 12) -> normal size; Player1_Orh#1, Player1_Seo#0 / #1 moved.
  - SC30_00 Player#6 -> (8, 0), #7 -> (9, 0); SC30_01 6 moves, SC30_03 7, SC30_05 6, SC30_06 4, SC30_07 1, SC30_08 2
    (the PlGestBel_Bel 2x2 spots and the main groups' spots on guest tiles).
  - 33 moves, 67 cells changed, all 配置X / 配置Z / サイズ (checked against the backups); second run identical; no pair
    left. The 替 stand-in pairs overlap as in the base game (only one spawns).
- Not verified: in game; that every group named with a lord suffix is really one-per-route (taken from the names).

## Outfit button: Bertrand's alternate look is the King of Brezarant (owner 2026-12-06; untested)
- Owner: "add bertrand part 2 outfit (king, not timeskip) as his alt". The look: vanilla AssetTable row 1722, story variant
  AID_ベルトランブレザラント王 (body CD_018v, head HD_018x, hair HR_018v; body only for JID_無職 / デフォルト衣装 / デモ / 拠点,
  as the game keys it). Not his Part 3 (timeskip) rows (3部, CD_018y / HD_018y).
- p1rec/outfit_alt_data.py (previous outfit_alt_data.before_bertrand.py; package-time): PICKS + ('AID_ベルトランブレザラント王',
  'AID_ベルトラン', 'AID_ベルトラン', 'PID_ベルトラン', 'alt'): value 5 (FWALT).
- p1rec/outfit_cycle_code.py re-run (reads PIDS): "P3 55 ALT 6 ... words 481"; second run identical (IPS md5 c05b4725);
  the 78 changed IPS records are all this script's (bak_ocycle/written.json).
- README outfit line: 6 alternates, "Bertrand as King of Brezarant" (the game's English name, USen text "King of
  Brezarant"); previous README p1rec/README.before_bertrandalt.md.
- Not verified: in game; the package-time step asserts its own table checks during the build.

## Part 2: per-chapter copies get their base-game starting items back (owner 2026-12-06, "Vanilla items"; untested)
- Owner: "all guests units only have a weapon lootbox in their inventory" (Part 2 Ch1: Theodora, Dante).
- Code trace (2026-12-06, vanilla addresses, checked against the main IPS):
  - 初期アイテム are added only by unit setup 0x6D3200 (loop 0x6D36B4, add-item 0x6D3F40), always on a unit just reset
    by 0x6C4B30.
  - Part 2 deploy loop 0x741740: row flag bit 4 -> 0x6EC820(row person, 0x50); found = existing unit reused, no setup;
    else a separate copy is built from the row (0x743040 -> 0x6D7A80 -> 0x6D3200). The lookups compare the exact
    person, so PID_SC30_00_ゲイツ never matches your PID_ゲイツ unit.
  - With the guest mirror, Unit::Merge 0x6E47A0 mode 1 copies the army unit's item slots over the copy's (the gate
    0x6E4C60 not fully decoded).
  - So the 2026-11-24 entry's "those items pile up in their inventories" is not supported by the code; no save or
    in-game evidence was found either.
- p1rec/part2_guest_items.py (backup p1rec/bak_p2items/Person.bin; rebuilds from it): the 61 PID_SC30_* rows whose
  初期アイテム was one weapon box get the base game's list again (e.g. Theodora: マハマドゥの槍, 手槍＋２, 調合薬). Diff
  vs backup: only those lists; second run identical.
- The code patch the owner also chose (skip 初期アイテム for a copy whose character is in the army) is not added: no
  case found where it changes the outcome, and as traced it would also strip the enemy rival copies. Owner 2026-12-06:
  "don't add".
- Order: run after guest_copy_personals.py (that script rebuilds Person.bin from its own older backup).
- Not verified: in game; which call removes the copies at map end (a convoy-duplicate risk already noted for the guest
  mirror, unchanged here).

## v1.7.7 released (owner 2026-12-06: "Push to GitHub as 1.7.7")
- GitHub release v1.7.7 (tag at 8846858, README 1.7.7), published 2026-12-06T06:42:21Z, latest:
  https://github.com/Tinkyup/tinkys-fw-overhaul-dev/releases/tag/v1.7.7
- Asset Tinkys.FW.Overhaul.v1.7.7.zip, 106221132 bytes; build log p1rec/pkg27.log: 4 x "problems [] 0", exit 0.
- Notes: release/changelog_1.7.7.md (names checked against the USen Person / Skill text: Baozi = ヒョウシ, Mahna = マーナ).
  Contents (untested in game at release, except the guest level fix, confirmed by the owner): enemy level cap flag fix;
  guest copies' personal abilities; Part 2 per-chapter starting items back; deploy-spot overlaps on 9 maps; Bertrand's
  King of Brezarant alternate look; learnset variety swaps for 10 added units.
- Branch claude/zen-rubin-6lsua1 pushed (8846858); main not updated.

## Perch: added units without a bird clip react with varied clips like the game's own (owner 2026-12-06; untested)
- Owner: the added units "don't have all the reactions like Anna does when you press A to sing"; then "Can you generate
  bird voice clips for the ones lacking them using their existing voice files as base?".
- Found (all 9 data_sound_V_System_*.elf, read as ELF: symbols s_voiceData_V_PTV_<code>_Bird, relocations to the cue
  strings): the game has 92 _Bird cues and every one is a single 9-entry cue (528-byte entries, 4752 bytes) over the unit's
  own clips V_PTV_<code>_11, 15, 16, 17, 18, 36, 37, 38, 40; no _Bird audio file exists (stream/V_EN|V_JP/.../PTV has only
  _01 .. _40). These are the 喜び clips of 施設_PTV表情 except 19. The expression follows the played clip's number, so a
  _Bird unit varies its clip, face and lip-sync each time. The 2026-12-04 fallback always tried 16 first, so the units
  without a _Bird cue gave one fixed reaction. Whether the cue picks at random was not read from the cue fields (taken
  from the game's use of the 9 clips; not verified).
- No new sound data: a cue built from the unit's own clips is exactly what the game's _Bird cues are, so the routine does it
  in code instead of adding cues to the sound ELF (no writer for that format exists here).
- p1rec/perch_voice_base.py (previous perch_voice_base.before_random.py; base IPS, in place, its own records only):
  _Bird cue if it exists (unchanged), else one random pick among the nine (RandomGetInt 0xB46B50, the script native
  "as_s32 RandomGetInt(as_s32 max)": the game's xorshift under its mutex, w0 = max -> [0, max)), then the first existing of
  the nine in order, then 12, 13, 20, 08, 07. No name exists: the game's code after the call drops it (0x14C6840), as with
  the _Bird name before. 58 words in 10 gaps (window widened to 0x1680000-0x1870000; cbz / cbnz reach asserted by gapasm).
- Checks: chk() on the call site, formatter strings and RandomGetInt's code; IPS diff vs the copy taken before: 59 records
  changed, all in bak_perchvoice/written.json (old routine's records all replaced); second run identical (md5 4aaae493).
  Routine run offline in a small instruction interpreter over the patched image (formatter / exists / random stubbed,
  exists returns junk above bit 0) for 20 codes x 9 picks with the real cue list (8564 cue names from the ELFs):
  Cas0 Mna0 Lon0 Fot0 Ish0 Gil0 Shi0 Cir0 Che0 Orp0 Sol0 Lyr0 Tah0 -> pick r gives 11 15 16 17 18 36 37 38 40;
  Gan0 20, Lec0 12, Hyo0 36, Day0 11 for every pick; Ann0 / Kai0 _Bird; unknown code -> nonexistent name; null sound manager
  -> no exists call. sp and x19-x29 restored in every run.
- Limits: Yanjin (20 / 30), Lechner (12), Baozi (12 / 13 / 26 / 36) and Dayan (11 / 12 / 13 / 30) have only those clips, so
  they still give one reaction; Cirnesh and Chiara have cues but no audio files (silent, as before). New audio for them
  would need new sound files and cues (not done).
- README perch line updated (previous p1rec/README.before_perchrand.md).
- Owner follow-up: Anna also plays reaction animations when Eshmel sings. Checked: the perch motions (BirdFeed /
  BirdPutArm* / EmoTalkAction*) are in the shared AE_999F / AE_999M sets and in some story characters' own sets (AE_020M,
  027F, 029M, 038M, 043M, 050yF, 093F, 100F ...; the 2026-12-04 note "only in AE_999F / AE_999M" was incomplete), but not in
  Anna's AE_163F, nor in Castor AE_110M, Orpheus AE_162M, Mahna AE_105F, Long AE_144M: Anna has no motion file the others
  lack. Lip-sync is mouth only (time / value pairs). What starts the sing animation was not found in code (perch function
  0x1468060 reads three strings from an object found from the played voice, not decoded). Open until tested with this
  change (the varied clips are the remaining difference found).

## Orpheus: voice clips made from his own story lines (owner 2026-12-06; untested)
- Owner: "Can you locate Orpheus voice audio files and generate new ones as voice lines using the base game audio as the base".
- Found:
  - The sound data has his 40 cues V_PTV_Orp0_01 .. _40 (data_sound_V_System_151-175.elf; the _16 record has the same layout
    as Anna's, only the hash differs), but no audio and no lip-sync exist for them in the base game or the update.
  - His only recorded lines: cutscene EV18_037 (his message to Anatolia), MID_EV18_037_m01_025 / 026 / 029 / 030, EN and
    JP (base romfs Sound/stream/V_EN|V_JP/V/<lang>/MID/EV18/037/), 4.4-8.0 s each.
  - Audio format (read from the game's files): Switch OPUS, header 0x80000001, mono, 48 kHz, pre-skip 120, data chunk
    0x80000004 of packets [u32 BE length][u32 BE encoder final range][Opus packet], 20 ms frames. Lip-sync (.lips): float
    pairs (time, mouth) every 40 ms.
- New tools: libopus0 + opus-tools installed in WSL (apt, Ubuntu repository); orpvoice/swopus.py reads / writes that
  format through libopus (ctypes). Round trip on the 8 source lines: same length (+20 ms padding).
- p1rec/orpheus_voice.py (rebuilds all its output each run; second run byte-identical):
  - Six phrases per language cut at the pauses (loudness scan), leaving out the parts naming Anatolia, Nuwa, Solomon:
    intro "My name is Orpheus." / 僕の名はオルフェウス。; hope "I hope your journey has been safe thus far." /
    無事に旅立つことができたのだろうか。; listen "If you are listening to this," / これを聞いているということは; wait "I will
    continue to wait for you." / 僕は待っている。; think "Waiting for..." / 君がここへ……; longing "when you come..." /
    僕は君のことをずっと待っていた。 (the JP longing phrase means "I have waited for you all along"; the EN line has no
    equivalent without a name). Phrase-to-text match taken from the pause order and the msbt text, not listened to.
  - Each of the 40 numbers gets a phrase by its PartVoice name (MOOD table: greetings intro / hope, calling listen,
    thought think / longing, resolve / yes / reply wait, delight / gratitude hope...). Perch picks (11 15 16 17 18 36 37 38
    40) cover all six phrases.
  - 10 ms fade in, 40 ms fade out; level matched to the median voiced RMS of 200 game PTV clips per language (gain
    1.03-1.69), peak limit 0.89. Lip-sync from loudness (v = 0.789 * rms + 0.049, fitted on 1780 frames of the game's own
    clips, correlation 0.77).
  - Output: Mods/romfs/Sound/stream/V_EN|V_JP/V/<lang>/PTV/Orp0/V_<lang>_PTV_Orp0_NN.opus and
    Mods/romfs/Sound/lipsync/V/<lang>/PTV/Orp0/*.lips (160 files, 2.2 MB). Previews (WAV per phrase + clip number list):
    deliver195/orpheus voice preview/ (not in the pack).
- Effect: his lines that already carry a PartVoice number (perch, gifts, world-map, likes...) should now speak; lines with
  PartVoice 0 (arena, class change, defeat, hub chats) stay silent. Cue -> file path is inferred from the game's layout
  (every unit's PTV audio sits under its cue name), not traced in code. Not verified in game: that the clips play, the
  cut points, the volume, and how a cutscene recording sounds as a reaction.

## Lyrah turns into her dragon form on a fatal blow (owner 2026-12-06: "create a transform into dragon mechanic for Lyrah the same way as mars previously - she transforms into dragon whenever she receives a fatal blow that would drop her hp to 0"; untested)
- Owner's choices (asked): survive, full HP as the dragon; once per map; 3 of her phases; her own stats, size 2 (Part 2 /
  Part 3 dragon look by Part).
- Data: new p1rec/lyrah_dragon_data.py (backups p1rec/bak_lyrahdragon/, first run; always rebuilds from them; second run
  byte-identical):
  - Job.bin JID_FW_ライラー竜 = clone of JID_ライラー竜_３部 with every stat block from her class JID_ジ・アヴァタール (if she is in
    another class, the dragon still has The Avatar's class stats), size 2 (game's 3), move type 10 as Mars's dragon (the
    game's 15 is used only by Queen Hydra, the cocoon, the Underworld pillar and the two Lyrah dragon classes; not traced
    what it does), class skills Monster / Nabataean dragon / ignore ZOC / large (boss skills SID_冥光 and SID_定位置戦闘
    dropped), enemy lists and difficulty link cleared, class weapon IID_FW_ライラー竜息.
  - Item.bin IID_FW_ライラー竜息 = clone of IID_ライラー竜_魔攻 (Lyrah's Breath, magic, range 1-2) with Mt 20, Hit 90, weight 0,
    no rank, flags 53 (Mars's claw values).
  - Skill.bin SID_[e]FW_Lyrah_竜化 (morph skill, 変身先 JID_FW_ライラー竜, as SID_[e]FW_Mars_竜化) and SID_[e]FW_Lyrah_竜化守り
    (clone of SID_神威の肉体: effect 23 survive; hidden 表示 4; marker 配置確率 0xF1, unused before). skill_tiers_fix.py and
    check_class_abilities.py run by the script (849 rows, problems []).
  - Person.bin PID_FW_ライラー 強制スキル + SID_[e]FW_Lyrah_竜化守り (before the display row). No guest copy of Lyrah chains to
    PID_FW_ライラー (checked), so guest_copy_personals.py does not copy it.
  - Variable.bin FW_ライラー竜化 (end section, start 0).
  - AssetTable.bin (main + Timeskip option), rows 659 / 660 / 2222: [JID_FW_ライラー竜, !3部] on the Part 2 dragon row (CD_530),
    [JID_FW_ライラー竜, 3部] on the Part 3 row (CD_530x), [AID_FW_ライラー, JID_FW_ライラー竜] on the Lyrah dragon look row.
    No rows added; all other rows compared unchanged.
  - Class icon: iconjob/add_mars_icon.py (previous add_mars_icon.before_lyrah.py) adds JID_FW_ライラー竜 = copy of the game's
    JID_ライラー竜_３部 icon and JID_FW_ライラー竜_Clr = copy of JID_ライラー竜_オルヘル_Clr (the game has no _３部_Clr; the
    icons were not viewed). 337 textures, the originals unchanged; second run identical.
- Code:
  - p1rec/closecall_anyhp_code.py (previous closecall_anyhp_code.before_lyrah.py): the effect-23 stub (hook 0x7A31A8) now
    also takes marker 0xF1: survive at any HP >= 1 (damage = HP - 1) while FW_ライラー竜化 == 0, or greater than now
    (turn * 16 + phase * 2: only after Fortuna's rewind to before the transform); else no effect. Other skills unchanged
    (HP >= 2 the game's path; HP 1 only with 0xEF). The variable lookup is a call (0x65CD00, as beckon_code.py), so x0-x18
    and x30 are saved around it (the float registers used in 0x7A3020 are temporaries of other cases, checked). 88 words,
    now in 0x1700000-0x1A00000 through fwsw.make_gaps2 (the old 0x1800000 window had 3 free 7-word gaps).
  - p1rec/beckon_code.py part 4 (previous beckon_code.before_lyrah.py, IPS before p1rec/bak_beckon/ips.before_lyrah.ips):
    Mars's routine is now generated by dragon(); Mars's instructions are the same, Lyrah's copy (LD) runs from the same
    two phase hooks for the player unit whose person hashes to PID_FW_ライラー. Trigger: HP == 1 at a phase start / end
    check (the survive leaves exactly 1 HP); then the morph through 0x76ED40 with SID_[e]FW_Lyrah_竜化 (or the direct
    path), stamp stored, and current HP (+0x1EC) = max HP (0x6DEC50). Change back, rewind handling and the turn-1 reset
    are Mars's (change back at the Player Phase start of stamp turn + 4). Code placement switched to fwsw.make_gaps2
    (whole free gaps; the 7-word gaps ran out): 615 words incl. chain branches.
  - IPS diff against the backup: only the two scripts' own records moved / changed; every other record identical.
    Both routines read back from the IPS (disassembly followed through the chain branches).
  - Mishap during this step (fixed): a first run of both scripts stopped on "no free gap" after each had removed its old
    records; they were re-placed by the successful runs above (the diff check covers it).
- Known limits (not tested in game): a phase that ends with her at exactly 1 HP from a normal hit also starts the transform
  (not told apart from a survived fatal blow); a staff heal after the fatal blow and before the phase ends cancels it,
  and the survive stays available; whether the model, size refit and breath animation switch as for Mars; after loading
  a suspend save while she is a dragon, the survive could fire once more before the next phase check sets the stamp.
- README: Lyrah's line describes the dragon form.

## Build: outfit_alt_data.py no longer stalls the package (2026-12-06)
- package.sh builds pkg28 / pkg29 sat for 15+ minutes at 100% CPU in outfit_alt_data.py (stack dumped with SIGABRT through
  -X faulthandler: line 281, insert() for ORCHEL_MAXIM). Its pointer-order line built set(K.slot_order) once for every
  pointer of the AssetTable (quadratic), on every row insert.
- p1rec/outfit_alt_data.py (previous outfit_alt_data.before_speed.py): the set is built once per line (5 lines). Same
  result: the list is replaced only after the whole expression is evaluated. Other scripts with the same line (carry_boon,
  elite_boon, majide_capeless, nolvcap_boon, orpheus_army_key, orpheus_unjoined) are not in the package path; unchanged.

## Build: make_exclude.py finds the Lyrah copy rows by their first condition (2026-12-06)
- package.sh (pkg30) stopped in make_exclude.py: `assert INS == list(range(2218, 2222))` got [2218..2222]. It took every
  AssetTable row mentioning AID_FW_ライラー as one of the four rows lyrah_newpid.py inserted; the Lyrah dragon look row 2222
  now has the alternative [AID_FW_ライラー, JID_FW_ライラー竜] (lyrah_dragon_data.py).
- p1rec/make_exclude.py (previous make_exclude.before_lyrahdragon.py): inserted rows = first alternative starting with
  AID_FW_ライラー. Run on the source: rows edited 28, appended 9 + Part 3 looks 4; the no-outfits AssetTable has the three
  Lyrah dragon alternatives (rows 659, 660, 2222).

## v1.8.0 released (owner 2026-12-06: "Push release as 1.8.0")
- GitHub release v1.8.0 (tag at b686cc4, README 1.8.0), published 2026-12-06T08:50:41Z, latest:
  https://github.com/Tinkyup/tinkys-fw-overhaul-dev/releases/tag/v1.8.0
- Asset Tinkys.FW.Overhaul.v1.8.0.zip, 108336476 bytes; build log p1rec/pkg32.log: 4 x "problems [] 0", exit 0.
- Notes: release/changelog_1.8.0.md. Contents (all untested in game at release): Lyrah's dragon form on a fatal blow;
  Orpheus voice clips cut from his EV18_037 story lines (EN / JP, with lip-sync); perch random happy clips for the added
  units without a bird clip. Build fixes: outfit_alt_data.py speed, make_exclude.py Lyrah row test.
- The first `gh release create` with the short target b686cc4 was refused (HTTP 422, target_commitish invalid); the full
  hash worked.
- Branch claude/zen-rubin-6lsua1 pushed (b686cc4); main not updated.

## Dungeon enemy levels traced (owner 2026-12-06: "check if dungeon enemies can go above level 99"; investigation only)
- Dungeon enemies are placed in HubDispos/Dng_*.bin (37 files) as roaming symbols with an encounter list of PID_DN_*
  phantoms (250 rows; 237 are 相対成長 +10). The hub script starts the fight with BeginEncounter (ProcHubSeqEncounterBegin,
  steps from 0xDB9F38); its first step reaches the unit builder 0xCC6F50 (0xDBD7B0 -> 0xDBC100 -> 0x10E4870 -> 0x10E2950).
- Builder 0xCC6F50 (level part 0xCC7A80-0xCC7C1C): a relative-level person normally gets army base (state +0x44) +
  battlefield 相対 ([state+0x10]+0x80) + 相対成長. If 0xF7B6C0 returns a level (bit 32 set), a relative person gets that
  level + 相対成長 instead, clamped at 0xCC7ADC / 0xCC7AE8: both already patched by enemy_level_cap_code.py (CP: 255 for
  non-roster persons while Original Difficulty is OFF).
- 0xF7B6C0: looks up the current dungeon row by hashed name (table [0x2209D60]) and calls 0xE00BA0(row, [state+0xF],
  [state+0x3C], [state+0x40]). 0xE00BA0: the row's 条件 is parsed (0xE00D20) into (route, part, chapter) entries; on a
  match the level = army base + that entry's 相対レベル (row +0x48, s8 list); otherwise by [state+0x3C]: 0 / 1 / 2 ->
  the fixed values 0部 / 1部 / 2部 (row +0x50 / +0x51 / +0x52); 3 -> army base + the single 相対レベル (row +0x53) when it
  is >= -99. No 99 clamp in 0xE00BA0 / 0xF7B6C0. [state+0x3C] = Part is inferred from the 条件 triples (e.g. ISM 3 1 =
  Dagsion unmanned in Part 3), not traced to its writer.
- Base data (the mod does not ship Dungeon.bin): every real dungeon has Part 3 = base +0..+5; Part 1 fixed levels 3-35
  outside the listed story chapters (13 listed entries over 9 dungeons); 0部 / 2部 are 0 everywhere.
- So: Part 3 dungeons and the listed Part 1 story visits scale with the army and can pass 99 (base + 0..5 + the
  phantom's +10, up to 255) once the army base is high enough; Part 1 visits outside the listed chapters use the fixed
  level (+10) and do not scale. Not tested in game.

## Dungeon encounters scale on every visit (owner 2026-12-06: "Can you make the static level encounters scale as well"; untested)
- New p1rec/dungeon_scale_code.py (base IPS, in place; records p1rec/bak_dgscale/written.json, first-run IPS backup
  bak_dgscale/base.ips; 87 words incl. the fwsw switch subroutine, stub 0x1755E2C, fwsw.make_gaps2 0x1700000-0x1A00000):
  - 0xE00C90 (start of 0xE00BA0's no-match fallback, both entries) -> stub. Original Difficulty OFF: dungeon level = army
    base ([[0x220AB10]+0x44]) + the row's single 相対レベル (+0x53, the value Part 3 uses: +0..+5 on every real dungeon)
    when it is >= -99; else, and with Original Difficulty ON, the game's path (fixed 0部 / 1部 / 2部, Part 3 rule).
    Listed story visits keep their own entries (they never reach the fallback); Part 3 gives the same result as before.
  - Checked: x16 unused in 0xE00BA0; x30 restored from its own frame; the function's instructions at the hook, the
    branch sources and the return path asserted. IPS diff: 87 new records, none removed or changed; read back through
    the chain branches; second run identical.
  - Effect: free Part 1 visits (fixed 3-35 before) now use army base + 0..5, and the phantoms add their +10, so they can
    pass 99 like the others (cap already patched). Not tested in game.
  - **Order:** in-place script; run again after any script that rebuilds the IPS from an older backup.
- README: the "Enemy levels follow your army" list has a dungeon line.

## v1.8.1 released (owner 2026-12-06: "Push to a new version")
- GitHub release v1.8.1 (tag at fe98acc, README 1.8.1), published 2026-12-06T09:10:42Z, latest:
  https://github.com/Tinkyup/tinkys-fw-overhaul-dev/releases/tag/v1.8.1
- Asset Tinkys.FW.Overhaul.v1.8.1.zip, 108338684 bytes; build log p1rec/pkg34.log: 4 x "problems [] 0", exit 0.
- Notes: release/changelog_1.8.1.md. Contents (untested in game at release): dungeon encounters scale with the army on
  every visit (dungeon_scale_code.py).
- Branch claude/zen-rubin-6lsua1 pushed (fe98acc); main not updated.

## Level number drawn smaller (owner 2026-12-06: 3-digit levels cover other words; "Unit info view for example. Scale it down a bit"; untested)
- New p1rec/lvnum_scale.py (backup p1rec/bak_lvscale/Common.arc.zst, first run; idempotent, same-size in-place edit):
  Common.arc blyt/Common_UnitInfoLv.bflyt part L_Num (the level number, layout Common_StatusNum, box 136x40, origin centre)
  scale 1.0 x 1.0 -> 0.8 x 0.8. Diff vs backup: 6 bytes (the two floats); second run identical.
- Checked: Common_UnitInfoLv is the level part of Common_UnitInfoFull / UnitInfo / UnitInfoSimple / UnitInfoStatus
  (L_LvGroup), Battle_UnitInfoSimple and Common_UnitCommand / Battle_CmdBtl_ActionUnit (L_Lv), Common_UnitInfoLv_BeforAfter;
  only Common.arc holds it. The parents' L_Num overrides set position only (basic usage flag 8; Border / B_Help use 16 for
  size), so the scale applies on all of them (flag meanings read from the override data, not from a spec). Common_StatusNum
  (also the stat numbers) is not changed, so stats keep their size. 1- and 2-digit levels are also drawn at 0.8.
- Owner 2026-12-06 "Rescale level number to 90%": SC 0.8 -> 0.9 (same script; still 6 bytes vs backup; second run
  identical). Not tested in game.
- Not changed: level numbers in other layouts with their own text boxes (world map squad list, unit select dialog, battle
  EXP screen, class list, etc.; listed in the session scan). Not tested in game.

## Ability help text re-wrapped by real letter width (owner 2026-12-06: text "a bit contracted or stretched to fit in the UI"; untested)
- Cause (measured, not traced in code): the skill help box (Common.arc Common_UnitInfoStatus T_Help, 346 wide, System font
  at 22.0) holds 1101 units of the System font (height 70). The mod's help text was wrapped by character count (55 EN /
  24 CN); with proportional letters 127 EN and 14 CN mod help texts had a line wider than the box, so the game squeezed it.
  Vanilla: 1 line over per language (MSID_H_Clair3). Widths read from base romfs Font __System.bffnt / __System_CNzh.bffnt
  (+ __System_Ext) by the new p1rec/fontw/ffnt.py (CWDH + CMAP; kerning ignored, so widths are upper bounds).
- Skill names were measured too: none wider than any skill name box found (skill list 192 @ 24.5, equip menu, learn result,
  map popups), EN or CN; vanilla widest names 508 EN / 384 CN units.
- New p1rec/help_wrap.py (in place; backups p1rec/bak_helpwrap/<lang>_Skill.msbt.zst): only mod-added/changed help texts
  over the limits (EN 1101 units and <= 55 chars; CN 1104 units = 24 full-width, the owner's limit; <= 3 lines) get new line
  breaks; words / characters unchanged (checked against the backup). EN greedy word wrap, "Trigger % = X[ ÷ 2]", "N
  space(s)", "N HP", "(min. N)" never split; CN packs clauses (split after 。，、；：）】), never splits digits. Result: 115 EN
  + 5 CN re-wrapped; second run identical.
- Left as they are (still 4 lines at the real width, need shorter wording; proposed to the owner, not applied):
  MSID_H_FW_UCls_Sar / Sci / Fot / Nuz / Kou / Che / Die / Oly / Naz / Smi.
- Owner approved the shorter wording for those 10 ("Approve", 2026-12-06): new p1rec/help_reword.py (in place, idempotent;
  backup p1rec/bak_helpreword/USen_Skill.msbt.zst; only the 10 labels differ from it; each fits 3 lines at 1101 units).
  Run after help_wrap.py; help_wrap.py skips these labels in its word check. EN only (the CN texts already fit).

## Class growth paths: Caladrius, Dancer, Blacksmith; Caladrius loses Combat Arts +1 (owner 2026-12-06; approved; untested)
- Request: "add caladrius' path (mag, spd focused), dancer's path (spd, cha focused) and blacksmith's path (str, mag, dex
  focused) for each class based on war elephant. Remove combat art +1 for caladrius". Approved numbers: Dancer / Blacksmith
  as proposed; Caladrius "+15 mag, +10 str, +10 spd, +5 HP, +10 Res"; removal "Approve".
- Model read: SID_戦象兵の道 (Elephant Rider's Path) + SID_[e]戦象兵の道[LV45]: timing 2, 引数1 1015 (level) 比較 4 (>=) 45,
  growth HP/Str/Dex/Def/Res +10 (Skill fields 108-118); base-game rows, unchanged. Condition codes as logged in
  "Saves: clear data Lv 99" (formula reproduced 85 of 86 records); before/after-level-up timing not traced.
- New p1rec/class_paths.py (backups p1rec/bak_classpaths/: Skill.bin, Job.bin, USen/CNzh Skill.msbt.zst; always rebuilds
  from them): clones of both rows per class, growth fields set, condition kept; help label MSID_H_ElephantRoad (same text);
  new names MSID_FW_CaladriusRoad / DancerRoad / BlacksmithRoad = Caladrius's Path / 神鸵兵之道, Dancer's Path / 舞者之道,
  Blacksmith's Path / 锻造师之道.
  - SID_FW_神鸵兵の道: HP 5, Str 10, Mag 15, Spd 10, Res 10. SID_FW_舞者の道: Dex 10, Spd 15, Lck 10, Cha 15.
    SID_FW_鍛冶師の道: HP 5, Str 15, Mag 15, Dex 15 (each +50 total, as the Elephant's).
  - Job 所持スキル: path after the last named ability on JID_カラドリオス / JID_カラドリオス下馬 / JID_踊り子 / JID_鍛冶師;
    SID_戦技装備＋１ removed from both Caladrius rows. skill_tiers_fix [] 0, check_class_abilities [] (849 rows).
  - Checks vs backup: only those 4 Job lists differ; Skill.bin has the 6 new rows and every old row unchanged.
- Not done / not verified: saves. A Caladrius unit with 2 more arts equipped than its new limit was not checked (the
  emulator save slots were not found on this PC; the pack ships no saves); how the game treats extra equipped arts was not
  traced. No-difficulty reference tree: these are mod skills, so make_nodiff.py (base-game skills' growths only) leaves
  them; growth rates are not switched in game (owner's choice).
- README: class growth paths line.

## Class path icons (owner 2026-12-06: "Make sure they have proper icons"; untested in game)
- Cause: the three new path rows (class_paths.py) have no 表示アイコン, and the game then looks for IconSkill_<SID>, which
  did not exist -> blank icon. The vanilla Elephant / Charioteer paths use IconSkill_SID_戦象兵の道 / 戦車兵の道 (by ID).
- Looked at (decoded, first time textures were viewed in this project): the two vanilla path icons are a cream picture of the
  class's mount (elephant head / horse head) on brown diagonal stripes. New iconjob/bc7view.py (stdlib BC7 decoder, RGBA,
  Tegra block-linear tiling, PNG writer). Note: the GOB sector order that matches the game's data is
  x/32*256 + (y%8)/4*128 + (x%32)/16*64 + (y%4)/2*32 + (y%2)*16 + x%16 (bytes; found from the data's empty blocks).
- New iconjob/path_icons.py (builds the pictures) + iconjob/add_path_icons.py (writes Mods/romfs/Layout/Textures/
  Icon_Skill.arc.zst, new to the mod; source = the update's file, never modified; rebuilds each run; second run identical):
  - IconSkill_SID_FW_神鸵兵の道 = the Caladrius mount head from IconSkill_SID_再移動（駝） (the game's （駝） icons);
    IconSkill_SID_FW_舞者の道 = the dancer from IconSkill_SID_神舞; IconSkill_SID_FW_鍛冶師の道 = the hammer from
    IconSkill_SID_業師 (Makeshift). Cream pieces cut out by colour (largest pieces, thin light streaks dropped), put on a
    brown background rebuilt from both vanilla path icons (median per stripe diagonal), Charioteer icon's corner alpha.
  - Encoded BC7 mode 6 (own encoder), BRTI copied from IconSkill_SID_戦象兵の道 (40x40, BC7 sRGB, 3072 bytes); max decode
    error per channel 35 / 46 / 35. 549 originals byte-identical; 552 textures.
  - Preview: deliver195/path icons preview.png (not shipped).
- iconjob/bntx3.py fix (previous: bntx3.before_rltgroup.py): full runs of 255 texture pointers now share one relocation
  entry (repeat count), as the game's files do; before, files over 510 textures did not rebuild identically. Now
  Icon_Skill / Icon_Job / Icon_Item / Icon_System all rebuild byte-identical; add_mars_icon.py output unchanged.

## Saves: class path stats for the clear data (owner 2026-12-06; untested in game)
- Request: "In my 000 save folder, recalculate affect units' lv99 stats for all clear data saves"; folder = "inside obelisk
  chamber folder": ObeliskChamber-0.2.0/save/account/0100000000000000706d635257464546/000 (32 saves with clear data: 89
  records, all Lv 99). The emulator's own slot (user/nand/.../04007EF01F8AE000/000) still has Lv 50/71 clear data with 86
  records; not used.
- New p1rec/cd_paths_lv99.py <in> <out> (imports cd_lv99.py; never writes the input): clear records in JID_カラドリオス /
  下馬 / 踊り子 / 鍛冶師 get cd_lv99's stat formula with today's data (class_paths.py rows included); level / exp kept
  (asserted 99); snapshot check: no other record or byte changed. Same result in all 32 files:
  Cai HP+3 Str+5 Mag+8 Spd+6 Res+6; Nydine HP+3 Str+6 Mag+8 Spd+5 Res+5; Ursula / Leda / Mna / Myson Dex+5 Spd+8
  Lck+5 or +6 Cha+8; Orchel HP+3 Str+8 Mag+8 Dex+8 (55 level-ups x the bonus).
- Output `000 class paths Lv99.zip` (000/ + 36 files) next to the slot; slot 000 untouched (md5 compared).
- Found, not changed: Nydine (Caladrius) has 5 equipped arts in 27 unit copies (Barging Order, Power Spike, Spike, War
  Master's Strike, Enrage); 13 units with no art-slot ability equip exactly 4, so 5 is one over now that Combat Arts +1 is
  gone. Loretta (JID_天翼兵, without her Celestial Trooper +2) also has 5 (older). How the game treats extra arts: not traced.

## Icons: class path icons v2 (owner 2026-12-06; untested in game)
- Owner: "Dancer's path icon is missing the head and sparkles. The 3 new icons are also not as smooth as the two existing ones".
- iconjob/path_icons.py (v1 kept as path_icons.before_v2.py): pieces now chosen by seed points (dancer body, head, raised
  arm and 3 sparkles; hammer head + handle + fist, without the diagonal spark streak v1 kept; Caladrius mount head); the
  light arch above the dancer cut; source anti-aliased coverage on a 1-pixel rim (pale grey ray pixels never count);
  silhouette smoothed (4x supersample, blur, smoothstep, area average) with the source's inner lines kept; BC7 mode 6
  encoder now refits endpoints by least squares (mean channel error 0.75-0.89, max 35-45).
- Rewritten by iconjob/add_path_icons.py (Icon_Skill.arc.zst, 552 textures, 549 originals byte-identical; second run
  identical). Preview deliver195/path icons preview.png. Build pkg41: 4 x problems [] 0, exit 0.
- Follow-up (owner: "Blacksmith's path hammer is missing the effect on the bottom left"): the source's effect streaks kept
  (left vertical streak, lower-left diagonal streaks, the small one by the fist; seeds added); pieces that vanish under a
  3x3 erosion (1-2 px streaks) are drawn from the source coverage, not smoothed away. Build pkg42: 4 x problems [] 0, exit 0.

## Icons: redesign of borrowed ability icons - pilot (owner 2026-12-06; preview only, nothing in the game files yet)
- Owner: "redesign all abilities' icons that used borrowed icons. The redesign should be on point and clear and smooth";
  choices: pilot of 8 first, "Match source family" (keep each borrowed icon's colours / frame, new symbol).
- Inventory (Skill.bin mod rows with a name, field 表示アイコン): 197 rows show an unrelated vanilla ability's icon (145 distinct
  designs once tiers / Prestige / [h] share: 82 unique-class, 22 class, 41 personal/other); ~30 more designs use generic
  icons from Icon_System.arc (IconSkill_Sword / Bow / Black / White, IconBlazeArts_HellPoint songs, IconSkill_Enemy,
  OnMap_IconBadStatus_*); 86 rows show their own base skill's icon (tiers / Prestige; vanilla does the same) - not counted.
  Icon_System names carry the suffix ^q and are RGBA 40x40 (fmt 0x0b06); Icon_Skill ones BC7 (0x2006).
- New iconjob/redesign.py: background of the borrowed icon with its picture refilled along its structure (diagonal /
  radial / ring / vertical key), new symbol from an 8x-supersampled vector drawer. Pilot: Edge Mastery (sword + crit gleam),
  Healing Wings (wings + sparkle), Divinium Plating (breastplate), Quartermaster (sword + infinity), Whirlwind (tornado),
  Devoted Tide (wave + heart), Puppet Strings (marionette, map-status style), Song of Passion (note + flame, art orb).
  Preview deliver195/icon redesign pilot.png (top: current, bottom: new).
- Not traced: whether a combat art row can show an Icon_Skill texture through 表示アイコン (vanilla arts only name Icon_System
  textures); new art icons would go into Icon_System.arc.
- Follow-up 2 (owner: "Hammer streaks are still not showing full. Same with the actual hammer"): the hammer uses a new exact
  mode (figure(..., exact=True)): pieces grown from the seeds through source coverage >= 0.35 (>= 0.2 in the lower-left
  corner for the fanned effect rays), source coverage values kept (no smoothing, so the head / neck / fist outline and gaps
  match the source), thin parts' faint tails strengthened (sqrt); the dancer's pale-grey arch rule is skipped there (it
  had zeroed the pale streak tails). Vertical streak now full height; diagonal streaks and corner rays as in the source.
  Build pkg43: 4 x problems [] 0, exit 0.

## Nydine: Spike unequipped, Lightning Axe replaces Spike (owner 2026-12-06; untested in game)
- Owner: "Unequip one for nydine" (Caladrius lost Combat Arts +1; she had 5 arts equipped) and "give nydine lightning axe in
  axe proficiency"; session choice "Replace Spike (rank 3)". Approved learnset change.
- p1rec/nydine_arts.py <in> <out>: Caladrius Nydine records with > 4 equipped arts lose Spike (SID_スパイク / ＋; "High
  Hit.", covered by Power Spike "High Mt/Hit.") from the equipped list only; snapshot check.
- p1rec/nydine_laxe.py (backup p1rec/bak_nydlaxe/Growth.bin): Growth.bin LID_ヌディーヌ row (Lv 0, axe, rank 3) SID_スパイク ->
  SID_雷斧 (only that pointer differs, all lists compared). --saves: every Nydine record SID_スパイク -> SID_雷斧, ＋ -> ＋,
  replaced in place (same size; a full list rewrite was rejected: the list parser reads the count byte 0x41 as a phantom
  id and a rewrite would re-encode the section); snapshot check.
- Saves: Obelisk Chamber slots 000 (input = the class-path Lv 99 output, "000 class paths Lv99.zip") and 001-005, plus the
  emulator's own slot (user/nand/.../04007EF01F8AE000/000). Slot 006 has no Nydine. Slot 007 (Nydine as Camel Knight /
  Priest, 2 arts) gets the learnset swap only: `007 Nydine arts.zip` (15 lists, she now equips Lightning Axe, Enrage). Outputs `000-005 Nydine arts.zip` next to the
  Obelisk slots and `000 Nydine arts.zip` next to the emulator slot; inputs untouched. Result: Caladrius Nydine equips
  Barging Order, Power Spike, War Master's Strike, Enrage; her Blacksmith record equips Lightning Axe, Battleblade Strike,
  Barging Order.
- Also made: deliver195/magic combat arts.md (owner: list of all magic combat arts on weapons and who can learn them) -
  arts whose granted skills include SID_魔法攻撃効果: learned ones with every playable learner and rank (Growth.bin via
  Person.bin learn lists), weapon-granted ones with their weapons (Item.bin 使用スキル).
- Follow-up (owner: "Only in 000 slot, replace one of nydine's equipped art to be lightning axe"): p1rec/nydine_laxe_equip.py
  on the slot 000 output above: Caladrius Nydine's equipped Enrage (SID_レイジアップ, Str after combat; least useful for her
  magic build) -> SID_雷斧, same position, equipped list only (27 records; learned list unchanged, Lightning Axe already
  learned). Now equips Barging Order, Power Spike, War Master's Strike, Lightning Axe. Output `000 Nydine Lightning Axe.zip`
  next to the Obelisk slots (supersedes the 000 folder of `000-005 Nydine arts.zip`). Snapshot check passed.

## Icons: every borrowed ability icon redesigned (owner 2026-12-06; untested in game)
- Owner: "Pilot looks good finish the rest". 164 families / 221 Skill.bin rows (iconjob/rd/inventory.py -> inventory.json;
  a family = base, ＋, ＋＋, P_ prestige and [h] rows, which share one icon; SID_FW_P_宣告者 joined to SID_FW_Solel_herald).
  Left out (not borrowed: they show their own vanilla base skill's icon): tiers / prestige of vanilla skills, Fortune's
  Dance, Goddess's Favor (Jurah), the Mahna songs (vanilla 熱狂の歌 etc. use IconBlazeArts_HellPoint) - so the pilot's
  Song of Passion design is not installed.
- Designs: iconjob/rd/pilot.py (7 pilot) + rd/b1..b6.py (157, drawn by six parallel design agents with redesign.py's
  drawer, each on the cleaned background of the icon the ability showed before; then a cross-batch pass redrew 30 that
  repeated another batch's symbol: fans, horseshoes, wheels, hourglasses, towers, hammers, dice, lances, crowns, tridents,
  feathers, paws, banners, afterimages, speech bubbles, cards, bows, targets, eyes, snowflakes, mountains, croziers).
  Check: rd/sheet.py (40x40x4, alpha / frame equal to the source's except map-status icons). Preview sheets:
  deliver195/icon redesign all.png (all 164) and icon redesign pilot.png.
- Install: iconjob/rd/install.py (backups p1rec/bak_rdicons/Icon_System.arc.zst, Skill.bin):
  - abilities (157): IconSkill_RD_<family key>, BC7 40x40, appended to Icon_Skill.arc by iconjob/add_path_icons.py (now
    552 + 157 = 709 textures; 549 originals byte-identical);
  - combat arts (7: Crackshot, Hunting / Defense / Prayer Chant, Song of Warding, Yin-Yang Reversal, King's Order):
    IconRD_<key>^q, RGBA8 40x40 (BRTI of IconSkill_Enemy^q, data padded to 12288 like it) appended to Icon_System.arc
    (501 -> 508; originals byte-identical), because vanilla arts only name Icon_System textures;
  - Skill.bin 表示アイコン of the 221 rows -> the new name; vs backup only those cells differ. Second run byte-identical.
- ORDER: install.py edits Skill.bin in place - run it again after any script that rebuilds Skill.bin from an older backup
  (class_paths.py, prestige_skills.py / prestige_icons.py). add_path_icons.py also pulls the redesigned textures.
- Not verified: that the game finds textures appended with self-pointing dictionary nodes (same method as the path icons
  and Mars's class icon); if the path icons show in game, these will too.
- Build pkg44: 4 x problems [] 0, exit 0.
- Follow-up, style pass (owner: "The three purple / With no background icons - they are status condition icons, design
  them to match the other icons' background and style"; "some of them feel a bit too on the nose and too modern. The
  setting of the game is fantasy and a little medieval. Inspect base game icons and bring the new icons in line"):
  - Brief from a sheet of 252 vanilla skill icons: big figures cropped at the edges, figurative medieval subjects (figures,
    arms / fists, beasts, weapons, armour, tomes, banners), long tapered motion streaks, bursts and rays, engraved inner
    lines and shading in the background colour; no UI pictograms (check marks, speech bubbles, refresh arrows, charts,
    loudspeakers, emoji hands, jigsaw, top hat, cards, coin stacks, crates) and no literal puns.
  - All 7 design files redone by the same agents (about 60 icons redrawn, the rest enlarged / engraved / given long
    streaks), then two more cross-batch passes (hooded figures, tomes, hands with light, canine heads, dancers, horns,
    knives, maps, candles, targets, bows; the Undying Might ankh became a phoenix).
  - Status-icon sources (OnMap_IconBadStatus_*, no background) now drawn on a cleaned vanilla skill-icon background with
    its frame: Puppet Strings on IconSkill_SID_剣術ＬＶ１ (navy), Ember Mark on IconSkill_SID_ぶっ壊し (crimson), Reversing
    Palm on IconSkill_SID_抵抗 (purple; alpha equal to it).
  - Re-installed with iconjob/rd/install.py (same names / rows); sheet.py passes on all 7 files. Preview:
    deliver195/icon redesign all v2.png. Build pkg46: 4 x problems [] 0, exit 0. Untested in game.
- FIX (owner: "none of the new icons are showing", screenshot: Dante's class ability Endless Script blank): every texture
  these scripts appended had a Japanese name and a self-pointing _DIC node. Checked: under the standard ResDic rule
  (bit (n&7) of byte len-1-(n>>3)) all 481 vanilla and all 501 pre-RD mod names of Icon_System resolve (ASCII names,
  dictionary fully rebuilt by resdic.build, which reproduces the vanilla one exactly), the 7 Japanese-named art textures
  did not. (The vanilla Icon_Skill / Icon_Job / Icon_Item dictionaries, Japanese names, resolve under no rule tried:
  UTF-8 / CP932 / UTF-16 / UTF-32 keys, from the end or the start, LSB or MSB first; how the game reads those is not traced.)
  - iconjob/rd/install.py (previous install.before_ascii.py): all 164 families + the 3 class path icons go into
    Icon_System only, as IconRD_<nnn>^q (nnn = family index in rd/inventory.json) / IconRD_PathCaladrius / PathDancer /
    PathSmith ^q, RGBA8 (BRTI of IconSkill_Enemy^q), whole _DIC rebuilt; checked: every one of the 668 names resolves
    to its own index, the 501 originals keep their data, every Skill.bin 表示アイコン resolves in Icon_System (+^q) or the
    vanilla Icon_Skill (except the 12 vanilla miasma rows, IconBadStatus_Miasma, which use neither archive).
  - Skill.bin 表示アイコン: the 221 rows -> IconRD_<nnn>; SID_FW_神鸵兵の道 / 舞者の道 / 鍛冶師の道 (no icon field before,
    looked up by ID) -> IconRD_Path*. Second run byte-identical.
  - iconjob/add_path_icons.py retired (previous add_path_icons.before_ascii.py): it now removes the mod's Icon_Skill.arc
    (the mod did not ship it before the path icons), so the game uses its own.
  - Also affects Mars's / Lyrah's dragon class icons (Icon_Job, same self-pointing method, add_mars_icon.py): not changed;
    if they also show blank, the Icon_Job dictionary rule needs tracing in code.
  - Build pkg47: 4 x problems [] 0, exit 0; the zip has no Icon_Skill.arc. Untested in game.

## Stats page: a personal ability shown twice (Dante) (owner 2026-12-06; untested in game)
- Owner (CN screenshot, Dante Lv 71): personal rows 战场剧作家, 战场剧作家, 尖刻剧评.
- Cause (data and code checked): the save holds only SID_戦場の作劇 (learned list); his equipped SID_追加演出＋
  (Dramatic Effect＋) has 同時習得スキル SID_戦場の作劇＋＋ (vanilla data; SID_追加演出 gives ＋), so at runtime the unit
  list unit+0x6F0 has two personal-type skills (種類 10) with the same name (tiers share the name string). Vanilla has one
  personal row, so it never showed; pslots.py's rows 2-3 take the 2nd / 3rd personal-type skill.
- p1rec/pslots.py (previous pslots.before_dedupe.py; in place, re-run): the personal scan skips a 種類-10 skill whose name
  pointer (Skill +0x20) equals the first or last one already counted. Dante: Stage Directions, 尖刻剧评, empty.
  IPS: 10219 records, no overlaps, every bak_*/written.json record present; scan disassembled and read back.
- Not changed: the Abilities menu / battle unit window personal sections (kind-10 walk 0x6D9940, ability_views_code.py)
  may show the tier too; not checked on screen.
- Build pkg47: 4 x problems [] 0, exit 0.

## Learnsets: Sha Lan Frozen Spears, Eishet Underworld Viscera, Mahna Hexblades, Long Magic Combo / Mystic Blow (owner 2026-12-06; approved; untested in game)
- Owner: "Sha lan should learn the two frozen spears / Eishet should also learn underworld viscera" (choices "Replace
  ranks 3 and 5", "Lv 1, extra row"); "Mahna should learn both hexblades / Long should learn magic combo and mystic blow"
  (choices "Add as extra rows" for both; ranks as the vanilla lists use them).
- p1rec/shalan_eishet_learn.py (Growth.bin, always from backup p1rec/bak_shaeish/Growth.bin; second run same file):
  - LID_サラン lance rank 3 Tempest Spear -> Frozen Spear (SID_氷槍), rank 5 Protective Spear -> Frozen-Spear Slice.
  - LID_イシエト + row Lv 1 SID_冥府の臓物 (copy of Mahna's row; her class Eternal has axe 5 / cap 11).
  - LID_マーナ + sword 7 Hexblade (after Mist Reaper), + sword 9 Greater Hexblade (after Dark Ray).
  - LID_ロン + fist 7 Mystic Blow (after Spirit Fist), + fist 9 Magic Combo (after Assassin's Fist).
  - New rows copy the list's own row at that type / rank (pointers +8 / +40 only), new unique row ids, lists renumbered.
    Checks: every other list decodes equal to the backup; indices, list names, unique ids. The story / enemy PIDs that
    share these LIDs change too.
- Saves (copies; inputs untouched), on top of the slot 000 Lightning Axe output and the 001-005 / 007 / emulator Nydine
  outputs:
  - p1rec/shalan_eishet_saves.py: Sha Lan's old ids swapped in place (tag 67) in learned / equipped lists (106-110 per
    slot); Eishet's learned list + Underworld Viscera (26-27 records per slot).
  - p1rec/mahna_long_saves.py: a record gets Hexblade / Mystic Blow only if it already learned its list's rank-7 art
    (Mist Reaper / Spirit Fist), Greater Hexblade / Magic Combo only with the rank-9 art (Dark Ray / Assassin's Fist):
    mastery exp -> rank not decoded. 52-54 lists per slot.
  - Snapshot check in both (only those lists of those units differ). Slots 006 (Global only) / 007 (early chapters, no
    such units) unchanged.
  - Output: `000-005 Sha Lan Eishet Mahna Long arts.zip` next to the Obelisk slots; `000 Sha Lan Eishet Mahna Long
    arts.zip` next to the emulator slot. They include every earlier change to those slots this session.
- Builds pkg45-47: 4 x problems [] 0, exit 0.

## Outfit button: Bertrand's Part 1 look back at value 3 in Part 2; king alternate no longer hidden (owner 2026-12-06; untested in game)
- Owner: "bertrand has the king alt outfit now, but his part 1 look is not in the rotation anymore?"; then "defaults: part 1
  look in part 1, part 2 look in part 2, part 3 look in part 3".
- Found (built AssetTable + assetsim-style simulation, row-order rule of 12-03):
  - The vanilla row 1722 alternative [AID_ベルトラン, 2部, 進行_変化_第二部_ベルトランの姿を視認した] gives the king look in
    Part 2 at every value without FWT3 (0-3), so value 3 never showed his Part 1 look there (true before the 12-06 alternate too).
  - Value 5 adds FWT3 as well, so his later Part 3 rows 1723 (head) / 1727 (body) overrode the king row: value 5 showed
    his Part 3 look, not the king.
- p1rec/outfit_cycle_code.py (previous outfit_cycle_code.before_bertp1.py; in place, records p1rec/bak_ocycle/written.json,
  IPS before this run p1rec/bak_ocycle/before_bertp1.ips): value 3 outside events also adds the per-person key FWP12.
  Events count 3 as 2, so cutscenes never get it. "P3 55 ALT 6 ... words 488"; second run identical (IPS md5 ac37e223...).
- p1rec/outfit_alt_data.py (previous outfit_alt_data.before_bertp1.py; package-time): new step BERTRAND (after ORCHEL_MAXIM):
  - row 1722's 2部 alternative gets !FWP12 (only row in the table that tests FWP12);
  - his own FWT3 rows 1723 (head HD_018y), 1724 (hair HR_018k), 1727 (body CD_018y), 1728 (quiver) get !FWALT in every
    alternative. Not 1725 (cutscene face) nor 1726 (sword animation). Rows found by content, asserted.
- Simulated (hub, body / head / hair), outside cutscenes:
  - Part 1: values 0 / 1 / 3 CD_018 (Part 1), 4 CD_018y (Part 3), 5 CD_018v + HD_018x + HR_018v (king).
  - Part 2 (flag set): 0 / 1 king (as vanilla), 3 Part 1 look (was king), 4 Part 3, 5 king (was Part 3).
  - Part 3: 0 / 1 Part 3, 3 Part 1, 4 Part 3, 5 king (was Part 3).
  - Cutscenes: unchanged (Part 1 / king / Part 3).
- Checks: built AssetTable vs the previous build: only rows 1722-1724 / 1727 / 1728 differ, all Bertrand's
  ([AID_ベルトラン, ...]); FWP12 only in row 1722. IPS: 320 changed records, all in bak_ocycle/written.json; no overlapping
  records; every record of every p1rec/bak_*/written.json present. pkg48 (second attempt; the first stopped on this step's
  own assert, empty list read as [] not None, fixed): 4 x "problems [] 0", exit 0.
- Not verified in game.

## Orpheus: data form in hub activities after joining (owner 2026-12-06; untested in game)
- Owner: "orpheus is showing in data form in hub activities like perch and dining even after I recruited him".
- Cause (reasoned from the 12-05 traces; the meal / perch look path itself not traced): those activities resolve his
  look from key sets with no army key (person keys 0x7EFCC0 never reach 0x7F0580), so the alternative
  [AID_オルフェウス, !青軍] of rows 6185 / 6195 / 6196 matched there whether or not he had joined.
- p1rec/orpheus_hub_join.py (both AssetTables; backups p1rec/bak_orpheushub/; run after orpheus_unjoined.py): that
  alternative -> [AID_オルフェウス, FW_オルフェウス電子(, Spine)]. The hub stub (orpheus_roam_code.py) writes that variable on
  every hub load: 1 while he is not on the player side, 0 once he is; a change also invalidates the look cache
  (0x7ECE40). [AID_オルフェウス, !加入_オルフェウス] (orpheus_unjoined.py) is kept for battles / roaming before he joins.
  Only those 3 条件 per file differ from the backup; second run changes nothing.
- Not verified: that 加入_オルフェウス resolves in a 条件. If it does not, his data form before joining outside the hub
  rests on the variable again (the 12-05 "normal on a different day" case).

## Lyrah: Beckoner's Embrace heal only in dragon form (owner 2026-12-06; untested in game)
- Owner: "when lyrah hp drops to 1, the healing triggered in the same enemy round making her never able to transform -
  the healing should only trigger AFTER she transforms".
- Cause (data + beckon_code.py part 4 read): the fatal blow leaves her at 1 HP (SID_[e]FW_Lyrah_竜化守り); the transform
  runs only if HP == 1 at the phase start / end hooks (0x729240 / 0x7296DC). Beckoner's Embrace (SID_FW_ucls_ライラー,
  clone of SID_破戒僧: after combat, 100% max HP, also in the Enemy Phase) healed her to full after a counter-kill first.
- p1rec/lyrah_heal_dragon.py (in place; backups p1rec/bak_lyrheal/): its 必要スキル [[SID_[e]FW_job_ジ・アヴァタール,
  SID_撃破済み]] -> [[SID_ナバテア竜, SID_撃破済み]] (class skill of JID_FW_ライラー竜). Partly traced: while transformed
  the skill set is built from the morph class (+0x198, 0x6C6CC0), so the Avatar marker is absent and the dragon class's
  skills present. Def/Res Shift half unchanged (Avatar). Only that cell differs from the backup; second run same file.
- Help text: EN "[The Avatar] If unit's magical attack hits, inflicts / Def/Res Shift. Dragon form: after defeating a
  foe, / recovers HP equal to max HP. Trigger % = Cha ÷ 2."; CN "【圣转神将】魔法命中时使敌人陷入防转状态。/
  龙形态时击破敌人后HP全回复。/ 均根据（魅力÷2）%几率发动。"
- ORDER: run again after scripts that rebuild Skill.bin from older backups (class_paths.py, prestige_*.py).
- Still open (known limits): heals from allies, staves or Resire in the same phase can still cancel the transform.

## Lyrah: dragon form drawn as a stretched human figure (owner 2026-12-06; untested in game)
- Owner (screenshot): "dragon model is messed up, due to making it 2x2?". Not the size: in the built AssetTable her outfit
  rows (2219-2227: Raksha alternative [AID_FW_ライラー, !FWT3] with body CD_102 / head + hair null / AE_102F / head
  accessory; the Lyrah rows with head HD_012, hair, AE_012F, accessory) come after the dragon class rows 659 / 660 and
  override them field by field. The game's own dragon Lyrah is a separate person (PID_竜化_ライラー), so it never hit this.
- p1rec/outfit_alt_data.py (package-time; previous outfit_alt_data.before_lyrdragon.py): new step LYRAH_DRAGON after the
  PICKS alternatives: every alternative with AID_FW_ライラー gets !JID_FW_ライラー竜, except those naming the dragon class
  (row 2228, her dragon look). Rows 2219-2227 changed; assert: every AID_FW_ライラー alternative has one of the two.
- Simulated on the built table (assetsim.py): dragon class, Part 2 values 1 / 3 / 5 -> body CD_530, head null, anims
  AB_532TX_W0 + AB_530TX_W8; Part 3 -> CD_530x; human form Part 2 default unchanged (CD_102 Raksha).
- Not checked: Mars's player dragon gets his row 2190 [AID_マーズ] head HD_004 / hair / AC_004 the same way (head model is
  'null' in the dragon row, later overridden); no report of it.
- Build pkg50: 4 x problems [] 0, exit 0.

## Clear data: no squad numbers (owner 2026-12-06; untested in game)
- Owner: "remove ALL Squad number references on my units in all my clear data - make the game not write squad number to
  clear data".
- Traced: squad number unit+0x1F5 (0-based, 0xFF = none, as the game's remove-from-squad 0x97FB34 / 0x1767C30 writes);
  unit+0x1A0 bits 0x100000 in squad / 0x80000 leader; readers 'flags & 0x100000 ? [0x1F5] : -1' (0x97F43C, 0x12347BC).
  Serializer 0x6E29C0: +0x1A0 -> record +6 (u32; fefw_core 'flags' byte +8 = its third byte: 0x10 member, 0x08 leader),
  +0x1F5 -> record +70. Battle band no (unit+0x7BD) is saved only when record +5 = 1 (0 in every record).
- Code, p1rec/cd_nosquad_code.py (in place; records bak_cdnosquad/written.json, base.ips): store-all 0x8F1D50 -> 0x8F9640
  makes records by the full unit copy 0x6C5460 then 'bl 0x6D1200' (x0 = record) at 0x8F978C (Part 3 slot-9 overwrite) and
  0x8F97B4 (new record); both -> bl stub 0x15553C4: clear bits 0x180000 of [x0+0x1A0], strb 0xFF to [x0+0x1F5], b 0x6D1200.
  Merged records (slots 1-8, 0x6E47A0) never copy either field. Not verified: 0x8F1F20 (from 0x9CC22C) also copies a unit
  into game state +0xA8; not known to be clear data. Run after any script that rebuilds the IPS from an older backup.
- Saves, p1rec/cd_nosquad_save.py <in> <out>: every clear record: +8 &= ~0x18, +70 = 0xFF, plus cd_lv99.clean() (tail unit
  number 0, squad tag 00 00 00 00 00 FF FF; already so). Check: unpacked payload differs only at those bytes; repack re-read.
  Live army untouched. Input = the live slots (equal to the 000-005 Sha Lan... outputs except a newer 005/Auto).
  Clear records with squad data before / total: 000 2720/2848, 001 2706/2838, 002 2460/2580, 003 2460/2580, 004 2720/2848,
  005 2952/3096, emulator 000 2460/2580 (slot 006 empty, 007 no clear data). Recount after: 0 flag bits, all +70 = 0xFF.
  Zips: '000-005 clear data no squads.zip' (Obelisk account folder), '000 clear data no squads.zip' (next to emulator 000).
- Build pkg51 (with the dragon clip below): 4 x problems [] 0, exit 0.

## Dragons: transform clip (owner 2026-12-06; untested in game)
- Owner: "dragons should have entrance clip, dragon cry and their voice should distort". Choices: "Story for Mars, Lliana
  for Lyrah"; "Transform only"; roar: "Effect sound only" (no code roar for now).
- Traced: ProcUnitMorph (0x76ED40, flag [proc+0xA8] bit 0 = on) fade-out 0x773E70 plays [skill + (on ? 0x2F8 : 0x310)],
  fade-in 0x774030 plays [skill + (on ? 0x310 : 0x2F8)] via ProcUnitFade 0x76E9D0; skill runtime = file layout, so +0x2F8
  発動エフェクト (141), +0x310 命中エフェクト (144). Both were empty on the two morph skills: a plain fade.
- p1rec/dragon_morph_fx.py (Skill.bin in place, backup bak_dragonfx/Skill.bin): SID_[e]FW_Mars_竜化 命中
  Field_Gim_SC12_17_MarsTransform_Done (story effect, no start effect exists); SID_[e]FW_Lyrah_竜化 発動
  Transform_Lliana_Start, 命中 Transform_Lliana_Hit. Run after any script that rebuilds Skill.bin from an older backup.
- p1rec/dragon_morph_fx_code.py (in place; bak_dragonfx/written.json, base.ips): loads 'ldr x2,[x8,x9]' at 0x773E90 /
  0x774064 -> stubs 'ldr; csel x2,x2,xzr,ne; b back' (flags from tst w9,#1): no effect when changing back.
- Not verified: whether a Field_Gim_ (map gimmick) effect shows when attached to a unit by ProcUnitFade; whether the
  Lliana effects carry a sound. Cry / voice: the dragon rows (658 / 2189 Mars, 659 / 660 / 2222 Lyrah) resolve 容姿 to the
  dragon (voice Mar2 / Lyr2) and 鎧(服)材質 MarDragon / LyrDragon (IdleStart roar cue in AB_527TX / AB_530TX_W8), so these
  should already play with the dragon model (research; not heard in game).
- Build pkg51: 4 x problems [] 0, exit 0.

## v1.8.2 released (owner 2026-12-06: "push to next version")
- GitHub release v1.8.2 (tag at 454a728, README 1.8.2), published 2026-12-06T16:58:26Z, latest:
  https://github.com/Tinkyup/tinkys-fw-overhaul-dev/releases/tag/v1.8.2
- Asset Tinkys.FW.Overhaul.v1.8.2.zip, 108799984 bytes; build log p1rec/pkg52.log: 4 x "problems [] 0", exit 0.
- Notes: release/changelog_1.8.2.md (everything since 1.8.1: class growth paths, transform clips, icon redesign, learnsets,
  Lyrah / Orpheus / Bertrand / Dante fixes, clear data without squad numbers, help-text wrap, level number size).

## Outfit button: Bertrand's Part 1 look at value 3 in Part 3 (owner 2026-12-06; untested in game)
- Owner: "betrand is not showing any part 1 outfits in part 3 outfit switch - it shows 2 part 2 (king) outfits".
- Cause (built AssetTable, assetsim): row 1722 (king look) also matches [AID_ベルトラン, AID_ベルトランブレザラント王,
  JID_無職 / デフォルト衣装 / デモ / 拠点]. No Person row carries that AID, so the story presumably adds it once he is king
  (inferred, not traced); value 3 (own outfit, デフォルト衣装, no FWT3) then matched the king. The 12-06 fix had given
  !FWP12 only to the Part 2 story-flag alternative.
- p1rec/outfit_alt_data.py BERTRAND (package-time; previous outfit_alt_data.before_bertking.py): every alternative of row
  1722 gets !FWP12. FWP12 is only added at value 3 outside events, so cutscenes keep the king.
- Simulated on the built table, Parts 2 / 3, with and without the king AID: value 1 class body; 3 CD_018 / HD_018 (Part 1);
  4 CD_018y / HD_018y (Part 3); 5 CD_018v (king); Part 2 cutscene with the king AID -> king, Part 3 cutscene -> Part 3 look.
- Build pkg53: 4 x problems [] 0, exit 0 (zip "Tinkys FW Overhaul v1.8.2.zip" rebuilt locally; not released).

## Saves: Part 3 army takes the Lv 99 clear records (owner 2026-12-06; untested in game)
- Owner: "why for my save the lv99 army are not being written in part 3 chapter start data?". Answer (save read + earlier
  traces): cd_lv99.py changed only the clear-data records (89, Lv 99); each save's army is its own copy (Part_Ism_3 /
  Chapter_Ism_3_3 Lv 50-81, Chapter_Ism_3_1 Lv 50), and the game copies records into the army only when it creates a
  unit in Parts 1-2 (Carry-Over), never into units already in the army. Choices: "Edit the Part 3 saves", "Whole record".
- p1rec/p3_army_from_cd.py <in> <out> <names>: every army unit with a record is replaced by a relocated copy of the record
  object (as ClearData join copies a record into a unit, 0x8F4740); kept from the army unit: unique id, flags word +6..+10
  (squad bits, state), squad number +70, tail unit number (2 units have no tail). Checks: other units and all clear
  records unchanged; each replaced unit = its record apart from the kept bytes; output re-read equal.
- Input: slot 000 = the 'clear data no squads' output. Files: Chapter_Ism_3_1 / 3_2 / 3_3, Part_Ism_3, Route_Ism: 86 of 86
  army units -> Lv 99 records. Auto not changed (army Lv 71-83, Part not identified). Solel / Lyrah / Gladius are only in
  the clear data (not in these armies), not added. Zip '000 Part 3 army Lv99.zip' (Obelisk account folder).
- Found while checking (not changed yet): the Part 3 clear-data store (cleardata_gear_code.py patch B, 0x7186AC) runs only
  when the chapter-change routine 0x718380 sees [state+0x40] change (w24 = 0 path, 0x7183D4-0x718404; the Eshmel trace
  calls this the Part change), not at every Part 3 chapter as its docstring / README say. Slot 9 is empty in every slot
  000 file; whether those saves predate the patch is not known.

## Maria: no unarmed idle after a song / dance (owner 2026-12-06; untested in game)
- Owner: "after maria uses a song or dances, her pose reverted back to her unique idle animation when she has nothing
  equipped. causing weapons to clip".
- Traced: the unit look (0x7EC464) adds weapon keys from the item at unit+0x7A0 (Item table [0x22099F8]+0x40): 0x7F0E40
  reads 種類 (+0x48; 0 剣, 1 槍, ..., 7 特殊 via the key table at 0x2219C18) and アセットフラグ (+0x1B8). Her songs are copies of
  the enemy songs, whose items IID_武器_*の歌 / 女神の舞 are kind 7. Inferred, not traced: after a song / dance +0x7A0
  holds that item, so her keys have 特殊 (row 684: W8_000 in hand) and no weapon-type key, and her W0 idle row (gated only
  !槍 / !斧 / !格闘) matched.
- p1rec/outfit_alt_data.py MARIA_CASTOR (package-time; previous outfit_alt_data.before_mariasong.py): that row also !特殊.
- Simulated on the built table (Dancer, default outfit): 剣 / nothing -> AB_104FA_W0 as before; 槍 / 特殊 -> no 104FA W0 (dancer
  AB_380FA / generic sets). Build pkg54: 4 x problems [] 0, exit 0.

## Generic weapons: handle in the unit's first colour (owner 2026-12-06: "all of them"; untested in game)
- Owner: "All tiers generic weapons - can you make their handle part to be the character's primary color like on class
  mounts"; scope "all of them" (swords, lances, axes, bows, gauntlets, shields; tiers Wooden / Bronze / Iron / Da Mina /
  Silver: W1_003/000/001/004/005, W2_002/000/001/003/004, W3_002/000/001/003/004, W4_002/000/001/003/004_Bw,
  W5_002/000/001/003/004, S_002/000/001/003/004).
- Code, p1rec/weapon_colour_code.py (base IPS, in place, records bak_wepcol/written.json): CharacterBuilder::
  CommitMaterialParams callback 0x10A7320 (only caller of the ChangeColor setters 0xBEE6A0 / 0xBEE840 / 0xBEE9E0; runs
  over the 12 model slots incl. Loc_L/R_Weapon) gives Mat_Wep only R0 from colour +0x7C (= 武器色, 18th colour field;
  inferred from the layout). 0x10A742C 'add x3,x21,#0x7c' -> stub 0x155B124: +0x7C when that word != 0, else +0x38
  (マスク０). Shields (Mat_Acc) already get マスク０-２.
- Guard, p1rec/weapon_colour_guard.py (both AssetTables, backups bak_wepcol/asset<n>.bin): rows with the game's
  pre-tinted monster weapons (W1_507 giant, W1_509L/R Titanis, W3_510 / W3_510x golem) and 武器色 0 -> 0x00000001 so the
  fallback skips them: rows 934, 936, 937, 4169, 4172, 4173, 4174, 6136. Assumes a later row with 武器色 0 does not
  override (merge rule not traced).
- Models, p1rec/weapon_handle_models.py <romfs out root> (+ p1rec/bfresw.py, wh_render.py previews; built from the
  update romfs; re-runs rebuild from the game's file when the mod copy already has the mask: second run identical):
  the game loads <id>.matb (0xAE9AF0); per model a <id>_CM texture (red = handle) added to the embedded BNTX (builder
  reproduces every vanilla BNTX byte for byte; in the bfres only external-file size, last relocation section size, RLT
  offset and file size change), BC handle texels neutralised and lifted (colour multiplies), matb shader Dress ->
  Dress_ColorMask (weapons), ChangeColorR0/G0/B0 params + CM texture entry (slot hash 0xC06202D8, as W6_000 / CD_298).
  Handle found from mesh geometry (thin segment around the hand at the model origin, then the dominant material).
  Doubtful picks: W2_002 / W3_000 (wood at the hand, not the wraps), W2_003 (strip shares texels with the lower shaft),
  W2_001 / W3_001 (long shaft), W5_000 (sleeve, not the bar), S_002 (only 4 strap blocks), S_003 (grey back face);
  shields have no modelled grip: their inner face is used. Preview sheet: scratchpad whandle/prev/sheet.png.
- Tools installed (apt, root): python3-pil, astcenc. Not verified in game: that the tint shows, that the added texture
  loads, the shader blend. Build pkg55: 4 x problems [] 0, exit 0; 60 files under Mods/romfs/Character/W, S.

## Clear data: Part 3 slot written after beating the game (owner 2026-12-06; untested in game)
- Owner: "Make it write units and inventory mounts battalions to part 3 clear data (DROP and NEVER write the squad number)
  after beating the game".
- Traced (research + re-check): Part 3 timeline エンディング ends with type 75 -> ProcMainSeq label 31 -> 0x6677F0 (then
  MID_Clear_Message "Clear data saved..."). 0x6677F0 (only when snapshot 4, the final-battle snapshot, is valid) restores
  it with 0x8B3D20(4, 0) and tail-calls 0x880A00 -> 0x87BF30(.., 1, 2) = the slot's Auto save. Snapshot (de)serialize sets
  [[0x222EB08]+0x21] = 1, so GameUserData skips the clear-data member (+0xB0; save 0x71C9D4, load 0x71DC7C): clear data
  written before the restore survives and is saved in Auto (not in Route / Part / Chapter files).
- Mounts / battalions / items are unit fields copied by the record copy 0x6C5460 (mount +0x758, battalion slot +0x798..
  (inferred), item block +0x33C); owner's Theodora roster: 23 of 89 records with a mount, 55 with a battalion.
- p1rec/cd_gameclear_code.py (base IPS, in place, records bak_cdgameclear/written.json; run after cleardata_gear_code.py):
  0x667854 'mov w0,#4' (right before the restore) -> bl GC (0x1560944, 83 words): UnitSupplyPart23's army walk (walk()
  loaded from cleardata_gear_code.py) calls the slot-9 helper 0x186094C (0x8F9640(clear data +0x898, unit, 9)); then
  'mov w0,#4', ret. Squad numbers: both record paths already go through cd_nosquad_code.py's stub. Second run same IPS.
- The Part-change store (cleardata_gear_code patch B) is kept: it writes once when Part 3 begins (its docstring's
  "every Part 3 chapter" was wrong); the game-clear store overwrites every unit still in the army.
- README "Part 3 in the clear data" rewritten. Not verified: nothing between the final battle and label 31 changes units;
  what 0x8F2280 (called after the restore) writes. Build pkg56: 4 x problems [] 0, exit 0.

## Maria: her own idles only with magic or nothing equipped (owner 2026-12-06; untested in game)
- Owner: "maria's bow and sword idle are always her unique idle which should only apply when she has magic equipped.
  this causes severe clipping".
- Found (update romfs Animation/AB/104FA has only W0 and W4): her body rows' AB_104FA_W# added her own bow idle (W4) for
  bows; the W0 row was not gated against 剣 / 弓, so swords fell to her W0 idle; the no-outfits Part 3 look rows
  ([AID_マーナ, 3部, SID_[e]FW_mk_MariaLook, ...], merged into the pack) carried AB_104FA_W0 / AB_104FA_W# with no weapon gate.
  Weapon keys (rows 677-684): 剣 槍 斧 弓 格闘 黒魔 白魔 特殊.
- p1rec/outfit_alt_data.py MARIA_CASTOR (package-time; previous outfit_alt_data.before_mariamagic.py): W0 row gated
  !剣 !槍 !斧 !弓 !格闘 !特殊 (so magic or nothing); body rows b104 / b105 lose AB_104FA_W# (field zeroed); the Part 3 look
  rows lose their AB_104FA entries and their conditions (with the same gate) are added to the W0 row (17 alternatives).
  Bows / swords now use the generic AB_999FA sets. Rows 5559-5565 (empty 条件, CD_104/105 with 104FA sets; not known what
  uses them) not changed.
- Build pkg58: 4 x problems [] 0, exit 0; built table checked (rows above).

## Saves: Solel joins the army in slot 000 Auto (owner 2026-12-06; untested in game)
- Owner: "can you make solel join my army in my 000 auto save".
- p1rec/army_add_from_cd.py <in> <out> PID_...: appends a copy of the character's clear-roster record to UnitPool
  (core.copy_unit; the record object equals an army unit except uid / flags / squad / tail number, see p3_army_from_cd.py);
  new unique id (86 of 88 army units already have a uid different from their record), flags 0, squad 0xFF, lowest free
  unit number. Checks: other army units and every record unchanged, new unit = record except those bytes, re-read equal.
- Input: copy of Obelisk slot 000 Auto (written 2026-12-06 18:59). Solel: Lv 99, unit number 25, army 88 -> 89. The save
  has no 加入_ソレル variable (no table defines it); the hub recruit check reads the joined state from the army (bits
  0x02 / 0x04 of 0x911A00; not re-traced). Output '000 Auto Solel.zip' next to the Obelisk slots; slot not touched.

## Weapon handles: magenta fixed - the weapon-colour word is not 0 for normal units (owner test 2026-12-06; untested in game)
- Owner: "all the handles are just showing the default pink"; same magenta on every unit (screenshot pixel ~ 207,39,203).
- Diagnostic (deliver195/test/weapon colour test.zip, not committed): Mat_Wep R0 = green when colour +0x7C != 0, red
  otherwise; Iron Sword matb default blue. Owner: "the handles are green now" -> +0x7C holds a non-zero default for
  normal units (the magenta), so the != 0 test always kept it.
- p1rec/weapon_colour_code.py (previous weapon_colour_code.before_whitelist.py; in place, bak_wepcol/written.json):
  +0x7C kept only when it equals a 武器色 value set by some AssetTable row (read at run time: 0x1, 0xFF5656B8,
  0xFF6084AB, 0xFF799962, 0xFF8BD4E6, 0xFFA2768C, 0xFFA97C5B, 0xFFAB8888), else +0x38 (マスク０). Second run same IPS.
- Build pkg59: 4 x problems [] 0, exit 0.

## Saves: Gilchris at max bond with his Ferghanan Horse, slot 000 (owner 2026-12-06; untested in game)
- Owner: "max out gilchris bond with the ferghanan horse that is assigned to him in my auto, and apply this to every
  chapter start save and the clear data".
- Slot 000 Auto (saved 19:21): army Gilchris (Great Knight, unit number 7) rides RID_汗血馬 serial 24, companions
  (roster 0, 0x108B) and (81 = Gilchris, 17 points). Every other file: no mount on any of his records.
- p1rec/gil_ferghanan.py (eshmel_monoceros.py rules; bond max 140): per file his army unit gets the list's Ferghanan
  serial 24 (else one he owns, else an unowned one, else a copy of the Auto horse with an unused serial), owner = his
  unit number, entry (81, 140), other companion entries kept; same horse on his clear-data record (owner-0 copy where he
  is not in the army). Results: Auto / Part 2-3 chapters, Part / Route files serial 24; Seo 1_7-1_9 an unowned
  Ferghanan serial 4; Ism 3_1 and Seo 1_6 had none in the list -> copy added; Seo 1_1-1_5 (no party list) on the unit
  only (as Eshmel's); Part 1 files where he is not recruited: clear record only.
- Checks on all 31 files: every other unit object equal (position-independent copies), each party list changed in
  exactly one entry, his records at 140. Global, the 'Auto - Copy' files and .bak copied as is.
  Output '000 Gilchris horse bond.zip' next to the Obelisk slots; slot folder not touched.

## v1.8.3 released (owner 2026-12-06: "fixed, push this to release")
- Owner confirmed the weapon handles show the unit colour ("fixed") after the whitelist fix (3c8c238).
- GitHub release v1.8.3 (tag at 8143cd7, README 1.8.3), published 2026-12-06T19:36:46Z, latest:
  https://github.com/Tinkyup/tinkys-fw-overhaul-dev/releases/tag/v1.8.3
- Asset Tinkys.FW.Overhaul.v1.8.3.zip, 117700538 bytes; build log p1rec/pkg60.log: 4 x "problems [] 0", exit 0.
- Notes: release/changelog_1.8.3.md (weapon handles in the unit colour, Part 3 clear data written after beating the
  game, Maria idle fixes, Bertrand Part 3 outfit button). Save edits (Solel, Gilchris horse, Part 3 Lv 99 army) are
  owner-only and not in the notes. README: weapon handle line added (tested), Maria idle line added (untested).

## Maria: song animation with a weapon equipped (owner 2026-12-06; untested in game)
- Owner: "when she uses songs with weapons equipped, the animation does not fire (with nothing but moonstone equipped,
  the animation works as usual)". Her song clip BlazeArts1 exists only in AnimSet row AB_104FA_W0, and that row is gated
  off whenever a weapon is equipped (the idle fix, `!剣 !槍 !斧 !弓 !格闘 !特殊`).
- New AnimSet row AB_104cFA_W0 (`p1rec/maria_song_set.py`, backup `p1rec/AnimSet.before_mariasongset.bin`): a copy of
  AB_104FA_W0 with every clip field emptied except BlazeArts1 / BlazeArts2 = `AB_104FA_W0_BlazeArts1` (explicit clip
  name, the form the game's own rows use). Idempotent; every other row equals the backup.
- `p1rec/outfit_alt_data.py` (package time, backup `.before_mariasongset.py`): her ungated head rows list it after the
  face set: rows 2235 / 2236 `AE_104F|AE_105F, AB_104cFA_W0`; the Part 3 MariaLook row that keeps AB_104FA_W0 out
  of the body list also gets it (6213 `AE_105F, AB_104cFA_W0`). Checked in the built table (pkg61/pkg62).
- Not verified: that the game takes a battle clip from a set that only fills the BlazeArts slots (no idles).

## Weapon handles: every other generic-type weapon with a grip (owner 2026-12-06: "extend the weapon handle color fix to all weapons that have a handle"; untested in game)
- `p1rec/weapon_handle_models.py` (backup `.before_all.py`): EXTRA list of 88 sword / lance / axe / bow / gauntlet
  models an AssetTable row puts in hand; DressEM (glowing) materials become Dress_ColorMaskEM (the game's own variant,
  W3_300) with the CM texture placed before the _EM entry; Mat_Wep3 accepted (the game compares 7 chars). A model that
  fails is logged and skipped. `p1rec/bfresw.py` (backup `.before_uvfmt.py`): UV formats unorm16 / snorm16 x2 too.
- Run to scratch with previews; 73 installed into Mods/romfs/Character/W (all new files; list and skips in
  `p1rec/bak_whall/installed.json`). The weapon-colour stub already applies the unit colour to any Mat_Wep* material.
- Skipped: no grip found (W1_006 W1_010 W1_014 W1_017 W1_024 W3_022 W4_014_Bw W4_018_Bw); preview showed the blade
  picked instead of the grip (W1_013 W1_018 W1_020 W1_022); script cannot handle yet (W3_023 mixed texture hashes,
  W4_016_Bw and W5_015 two materials). Excluded on purpose: monster weapons (W1_507, W1_509L/R, W3_510/x), dungeon prop
  W8_001, unused models, arrows / quivers, models that already have a colour mask.

## Eshmel: generic body when recruited without carry-over (player report via owner 2026-12-06; untested in game)
- Player save (original difficulty, no carry-over): Eshmel in Chapter_Kai_1_9..1_12 has no look (tail `00 05`, gender 0).
- Cause (code): a join without a clear-data record builds a fresh unit (0x1231D40 / 0x1231B80 -> 0x6D9E50 / 0x6D9C40 ->
  0x6C4B30 zeroes the look -> 0x6D3200). 0x6D3200's look block runs only for a person with an asset link
  (`ldr x8,[x22,#0x270]; cbz` at 0x6D3250) and PID_イシュマール (Person row 39) has none, so the look stays 0 and
  0x7EEF00 adds no 男/頭部 token. eshmel_look_code.py (1.5) hooks SetPerson 0x6DE600, which this path never calls.
  Save 0x71E500 / load 0x71E820 copy the look only when the gender byte is set, so a blank Eshmel never heals.
- `p1rec/eshmel_join_look_code.py` (in place, records `p1rec/bak_eshjoin/written.json`, IPS backup `bak_eshjoin/base.ips`):
  0x6D33A4 (common exit of the look block) -> stub at 0x14E82A4..: the 1.5 logic with the unit in x19 (avatar-type
  person root +0x1B9 == 3 and gender 0 -> stored avatar look [0x220AB10]+0xB0 +0x90..+0x94, else gender 1 / rest 0),
  then the original `cbz x21`. 41 words. Idempotent (same IPS md5 on both runs).
- Order: run after eshmel_look_code.py and recruit_boons_code.py (they rebuild the IPS from older backups).
- Not fixed: an Eshmel already saved blank (the player's Cai saves) stays blank; options (load-time copy, display-time
  hook, save edit) not done, waiting for the owner. The player's Seodora run has no save after Eshmel joined.

## Saves: player's blank Eshmel given his look (owner 2026-12-06: "edit his saves directly"; untested in game)
- `p1rec/eshmel_save_look.py <in dir> <out dir>` (never edits in place): adds the name / look block of the same save
  set's prologue Eshmel (Route_Ism: name 'Eshmel', look 01 00 00 00 00, his stored avatar look too) to every Eshmel
  record without one. Format copied from that record (`03 08 00 07 Eshmel 00` + look, before `05 <count>`), +16 bytes.
- Player's slot 000 (bugged_eshmel_save.zip): Chapter_Kai_1_9, 1_10, 1_11, 1_12, Part_Kai_2 changed. Checks: re-read name
  / look as above, class / level / stats / items / skills / counters unchanged, every other unit unchanged
  (position-independent). Other 27 files byte-identical. Output: `deliver195/test/Eshmel fixed saves.zip` (not in git).

## Enemy Level Bonus boon: a slider for the mod's extra Hard levels (owner 2026-12-06; untested in game)
- Owner: "separate the enemy additional levels feature and add a modifier in the boon menu that controls the additional
  levels enemies get (make a slider into that boon, 1 as increment)"; chose the mod's extra on top of the game's Hard +5,
  0..+20, default +5 (as before); Original Difficulty no longer changes it (before: Original Difficulty ON -> +0 extra).
- Data `p1rec/enemy_level_boon.py` (backups `p1rec/bak_enemylv/`): Reward.bin 因果報酬 kind 68 (key 8章以降) rows 85-105
  = levels 1..21, 値 0..20, 演算 2, 報酬名 MID_Sys_Increase_Value ('+' + number), cost 0, after Original Difficulty; the
  31 recruit rows behind move down (position field renumbered, everything else equal to the backup, checked). Achievement
  USen / CNzh 'Enemy Level Bonus' / '敌军等级加成' + help (3 lines, 51 / 41 / 48 and 15 / 20 / 13 chars). Idempotent.
- Reader `fwsw.el_sub` (backup `fwsw.before_enemylv.py`): not bought / missing -> 5, else レベル - 1 (max 20), 状態 == 1
  (OFF) -> 0. `p1rec/pack_switch_dispos_code.py` (backup `.before_enemylv.py`): the Hard bonus sites 0x6D8544 / 0x6D93E4
  now do `bl el_sub; add w1,w1,w16` instead of the Original-Difficulty-gated +5. Re-run, second run identical.
- Menu `p1rec/enemy_level_boon_code.py` (in place, records `p1rec/bak_enemylvc/written.json`, 106): vtable slots 39 / 40
  of ObeliskCausationMenuItem (words 0x2153918 / 0x2153920, RELR-relocated, were the 'return 0' defaults) -> stubs that
  step レベル +1 / -1 (clamped 1..21) for kind 68 and return 1; other kinds return 0 as before. A (0x19636E0 in the buy
  handler) for kind 68 -> +1 with wrap (21 -> 1), return 0xD, no buy dialog. Not set steps from level 6 (+5). Write
  0x719980, redraw 0x19658C0 + 0x1965380 as the game's toggle. First patch of vtable words in this mod.
- Inferred, not verified: slot 39 = Right / 40 = Left and that the boon menu's controller asks the row (0x1A25C10 /
  0x1A25C90 path, the config gauges' mechanism); that the variables of never-bought kind 68 exist (as for 66 / 67).
  With the 'Boons Double Bonus' folder the menu shows double the value; the real bonus reads レベル, so it is not doubled.
- README: Original Difficulty line, Hard line, new boon line. package.sh release (pkg63): 4 x "problems [] 0", exit 0; the
  zip's IPS and Reward.bin equal out143's.

## v1.8.4 released (owner 2026-12-06: "push to release next version")
- GitHub release v1.8.4 (tag at 2499591, README 1.8.4), published 2026-12-06T20:43:56Z, latest:
  https://github.com/Tinkyup/tinkys-fw-overhaul-dev/releases/tag/v1.8.4
- Asset Tinkys.FW.Overhaul.v1.8.4.zip, 149958955 bytes; build log p1rec/pkg64.log: 4 x "problems [] 0", exit 0.
- Notes: release/changelog_1.8.4.md (Enemy Level Bonus boon, 73 more weapon handles, Maria song with weapons, Eshmel
  recruit look). The player's Eshmel save fix is not in the notes (sent separately).

## Correction: "models that already have a colour mask" (2026-12-06, owner asked about the weapons' colour textures)
- The 73-model weapon handle entry excluded W1_100*, W2_020*, W2_300, W3_300, W6_000 and W7_000 as already having a colour
  mask. Checked in the update romfs: their Mat_Wep uses Dress_ColorMask / Dress_ColorMaskEM, but only W6_000 has a _CM
  texture (slot 0xC06202D8); the others carry BC / MU / NM (/ EM) only. Across all 188 vanilla weapon models the textures
  are BC / MU / NM, 35 EM, 1 CM (W6_000), 1 BY / EY (W8_165). The handle script makes each _CM itself from the detected
  grip; nothing was extracted. The five without a CM are not changed yet.

## Water reflections: add the draw call the game leaves out (2026-12-06, owner: "this mod works but the water ssr in my mod does not work")
- Owner sent a working PC-runtime mod (nxrt mod API DLL, water_ssr.c / waterssr.cpp; kept in the session scratchpad, not
  in the repo). Its checked bytes (108 bytes at 0xB92FA4, vtable words 0x2005808 / 0x2005810 = 0xB939B0 / 0xB939C0) equal
  our main.mem, so it targets the same code.
- Correction of the 2026-12-04 water note ("the water's SSR program runs wherever the SSR task runs"): wrong. The TaskSSR
  draw 0xB92AA0 looks up pass 'SSR' (0xB92FA0), runs the collector 0xA86500 on the list [x26+0x58] (0xB92FD0) and
  destroys its filter (0xB92FD4-0xB93008), but never calls the dispatcher 0xA86A90; callers.py: 0xA86A90 has 12 callers,
  none in 0xB92AA0. Every other function that calls the collector and the dispatcher does collect -> cleanup ->
  dispatcher(list, context) (e.g. 0xB6FBCC / 0xB6FC04, 0xB7E83C / 0xB7E874). So MapWater_ssr never ran, with or without
  our folders.
- Fix in the `Screen Space Reflections` folder (p1rec/ssr_on.py, previous ssr_on.before_water.py; folder 2 -> 8 records):
  0xB9300C `ldr x0,[x21,#8]` (where all three cleanup paths meet) -> b 0x197BAC8: ldr x0,[x26,#0x58]; mov x1,x21;
  bl 0xA86A90; ldr x0,[x21,#8]; b 0xB93010. x21 / x26 are callee-saved; no caller-saved register is live there. Stub
  from fwsw.make_gaps2 0x1900000-0x1A00000 (0x1790000-0x1870000 had no gap left). Second run identical; no overlap
  with any other IPS (used()). Unlike the PC mod, the call does not depend on which filter cleanup path was taken.
- README row updated (previous p1rec/README.before_waterssr.md). Not verified in game on Switch; the PC mod making the
  same call is reported working by the owner. package.sh release (pkg65): 4 x "problems [] 0", exit 0; the zip's SSR IPS equals out143's.

## Fix: Enemy Level Bonus slider crashed on PC (2026-12-06, owner: "game crashed when trying to use the slider you added")
- Owner's ObeliskChamber 0.3.6 log: "GUEST TRAP: indirect call to an address that is not a known function
  (0x710196bcd4)" = the slot 39 stub R39, called from the menu controller 0x1A25C10 (lr 0x1A25C78). So the controller
  does reach slot 39 on the boon menu (was unverified). Cause: the runtime's setup lifts patched code it reaches by
  branches from known code; R39 / L40 were reached only through the vtable words 0x2153918 / 0x2153920, so they were
  never lifted. (Inferred from the trap message; the setup's discovery rules are not documented to us.)
- Fix (p1rec/enemy_level_boon_code.py, previous enemy_level_boon_code.before_lift.py; in place, records 106 -> 112): the
  A hook's other-kinds path (kind != 68) now does mov x19,x0; bl R39; mov x0,x19; bl L40; mov x0,x19 before the original
  instruction. For kinds other than 68 both stubs only set w8 / w0 and return 0, so nothing changes in game; x19 is saved
  by the prologue (0x19636D8) and set to x0 by the game at 0x19636F0. Stub addresses unchanged (R39 0x196BCD4, L40
  0x196D0F0); IPS diff: only those words. Second run identical.
- Not verified in game that the runtime now lifts the stubs (needs the owner's test after Set up re-runs). package.sh release (pkg66): 4 x "problems [] 0", exit 0; zip IPS equals out143's.

## Fix: Enemy Level Bonus value did not change on screen (2026-12-06, owner: "don't i need to buy this first? there is no sliders and i cannot buy this")
- By design the boon is not bought: A / Right / Left change its level directly (no buy dialog), and never set = +5.
- Found in code: the step routine redrew only the ON/OFF icon (0x19658C0) and 0x1965380. The row's value text is drawn
  by the item's slot 55 (0x19643A0, word 0x2153998): it reads the current-level row (0x9EC300(kind, level)) and the next
  one, prints their values and calls slot 58 (0x1965060) and 0x1965380 itself. So the level could change while the row
  still showed the old (not bought) values.
- Fix (p1rec/enemy_level_boon_code.py; in place, records 112 -> 115): STEP ends with mov x0,x19; bl 0x19643A0. The stubs
  moved (R39 0x196C46C, L40 0x196D0F8, AH 0x19791F0); vtable words and the direct calls point to the new addresses
  (checked in the IPS). Second run identical.
- Not verified in game. There is no slider graphic: the value is the row's "+N" text. A never-set boon (level 0) is drawn
  by the game's not-bought path; its real bonus is +5 until it is first changed. package.sh release (pkg67): 4 x "problems [] 0", exit 0; zip IPS equals out143's.

## Note: Original Difficulty and the enemy level bonus (2026-12-06)
- Player reports: Original Difficulty ON still gives Hard enemies +10 levels. That is the current design (game +5 and the
  Enemy Level Bonus default +5). Owner asked again and chose to keep it: for vanilla levels, set the boon to +0 or switch it OFF.

## Enemy Level Bonus raises the real level too (2026-12-06, owner: "i put the level to +20 and enemy levels did not change" / "Make it raise the real level too")
- Found in code: the Hard bonus routine 0x6D8F40(unit, n) adds growth x n / 100 to each of the 9 stats (+0x1D4..+0x1E4)
  and never writes the level byte (+0x1F2). So the game's Hard +5 (variable 0x2B) and the boon's value were stat-only
  "levels": the shown level never changed, in the base game as well. The boon itself was read correctly.
- Order checked: main map spawn 0x743040 -> 0x6D7A80: the unit is created at 0x6D7C68 (0x6D3200 sets the level,
  0x6D35DC / 0x6D37B4), the Hard bonus 0x6D8460 runs after it (0x6D8348, enemy forces 1 / 2). Other callers: deploy
  loops 0x73E700 / 0x7448D8 (after 0x6C5460 builds the unit), command battles 0x1051CD4 -> 0x6D9300.
- Change (p1rec/pack_switch_dispos_code.py, previous .before_reallv.py; in place, 184 -> 198 words): HA / HB also add the
  boon's value (w16) to [x19+0x1F2], capped at 255 (the mod's enemy level cap); the game's own +5 stays stat-only.
  x19 = unit at both sites (checked 'mov x19, x0' at 0x6D8480 / 0x6D931C); w17 dead like w16. The stub chain was laid
  out again (139 words differ, 14 added, none removed; cover() checks passed). Second run identical.
- Effects not traced: anything that reads an enemy's level after spawn sees the higher level (EXP the player gets for a
  kill, level-based checks); skills from learnsets are not added for the extra levels (learned at creation).
  Not verified in game. package.sh release (pkg68): 4 x "problems [] 0", exit 0; zip IPS equals out143's.

## Enemy Level Bonus for skirmish enemies (2026-12-06, owner: "still not working ... at +40" on a wild Lv 106 wolf / "It was a skirmish")
- "+40" in the menu = the Boons Double Bonus folder doubling the shown value; the reader uses レベル (+20).
- Checked in code: skirmish units are built by 0x1364AA0 -> 0x9A38E0 in a scratch unit on the stack (0x6D8AD0 type 1 /
  0x6DE600 type 2) and copied into the list. 0x9A38E0, 0x6D8AD0, 0x6D2FF0, 0x6D8D30, 0x6D9C40 never call the Hard bonus
  (0x6D8460 / 0x6D9300 / 0x6D8F40), so skirmish units never had Hard's bonus (base game too). Variable 0x2B is
  難易度_強化_レベル差 (0x2A 難易度_弱体_レベル差), present in the vanilla and mod Variable.bin.
- New p1rec/skirmish_level_code.py (base IPS, in place, 101 records, p1rec/bak_skirmlv/written.json, IPS backup base.ips):
  0x9A39D8 (both build paths meet; unit at sp complete, not yet copied) -> stub 0x197EE4C: Hard only
  ([[0x220AB10]+0xD] == 2, the byte deploy loops copy into unit +0x270), w16 = fwsw.el_sub copy (0x1989494); if != 0:
  level byte +0x1F2 += w16 (max 255) and 0x6D8F40(unit, w16) for the stats; then the replaced 'ldp x23, x8, [x19, #0x10]'.
  The game's +5 is not added to skirmish units. Independent of the other code scripts (own records only); second run
  identical. Not verified in game. package.sh release (pkg69): 4 x "problems [] 0", exit 0; zip IPS equals out143's.

## Finding: dungeon enemies already get the Enemy Level Bonus (2026-12-06, owner: "make it apply to dungeon enemies too"; no code change)
- Traced: the hub encounter steps 0xDBA670 (0xDBC100 + 0xDBC720: request with the dungeon level from 0xF7B6C0 at
  request +0x38) and 0xDBA6C0 (each request entry of type 1 = enemy -> 0x1051820(entry, 1)). 0x1051820 builds a new unit
  with 0x6D8AD0 (0x6D3200 inside copies [[0x220AB10]+0xD] into unit +0x270, 0x6D3574), sets w25 = 1 on that path
  (0x1051B30) and, for type 1, calls 0x6D9300 (0x1051CD4) = the second Hard bonus function, whose Hard branch is the HB
  stub (pack_switch_dispos_code.py): boon value added to the stats and, since 1c9e8dd, the level. So dungeon enemies on
  Hard get it like story enemies (the game's +5 stats as well). The hub model builder 0xCC79A0 (0xCC6F50 path) only picks
  the symbol's look by level.
- Inferred from code, not verified in game; the early exit at 0x6D9348-0x6D9364 (same test as 0x6D8460's) was not traced.

## Fix: Enemy Level Bonus skipped units with SID_難易度_無効 (wild monsters); skirmish creation hook retired (2026-12-06, owner: "slider is not working at all" - same Lv 106 wolf after restarting the battle)
- Found in code: 0x6D8460 / 0x6D9300 first test whether the unit has the skill in table 0x22197A0 +0x1FC (filled at
  0x7CC638 from 'SID_難易度_無効'; +0x1F4 = SID_難易度_弱体, +0x1F8 = SID_難易度_強化) and if so return at once
  (0x6D84C4 / 0x6D9364 'tbnz w0, #0, <epilogue>'), before the Hard branch where HA / HB sit. So such units never got the
  game's Hard bonus or the boon. The wolf's unchanged stats over three builds fit this (inferred: that it has the skill).
- Skirmish deployment: 0x727654 -> 0x73DF60 collects the encounter group's stored units (0x13664C0 walks group +0x238,
  stride 0x8B0) and for each copies it onto the map (0x6C5460), sets +0x270 from [[0x220AB10]+0xD] and calls 0x6D8460.
  So skirmish units get the bonus at deployment, on every (re)start.
- p1rec/pack_switch_dispos_code.py (previous .before_immune.py; in place, 198 -> 246 words): 0x6D84C4 / 0x6D9364 -> IA /
  IB (fwsw.make_gaps2 0x1900000-0x1A00000; the 0x1400000 chain is too spread out for conditional branches): not immune ->
  back to 0x6D84C8 / 0x6D9368; immune -> on Hard (unit +0x270 == 2) the boon's levels to the level byte (max 255) and
  0x6D8F40(unit, w16), then w0 = 1 and the original epilogue. No game +5 and no Hard skill for them. Return value unused
  by all four callers; x30 saved by both prologues. IPS read back; second run identical.
- p1rec/skirmish_level_code.py retired (ENABLED = False: removes its 101 records; 0x9A39D8 back to the original). With the
  deployment path it would have applied the bonus twice and kept it in the group's stored units, stacking on restarts.
- Not verified in game. Units already stored in an existing skirmish group were made without the bonus; they get it
  when deployed, so a restart now shows it. package.sh release (pkg70): 4 x "problems [] 0", exit 0; zip IPS equals out143's.

## v1.8.5 released (owner 2026-12-06: "Release")
- GitHub release v1.8.5 (tag at 1c06b20, README 1.8.5), published 2026-12-06T23:26:05Z, latest:
  https://github.com/Tinkyup/tinkys-fw-overhaul-dev/releases/tag/v1.8.5
- Asset Tinkys.FW.Overhaul.v1.8.5.zip, 149964063 bytes; build log p1rec/pkg71.log: 4 x "problems [] 0", exit 0.
- Notes: release/changelog_1.8.5.md (Enemy Level Bonus: real levels, units with SID_難易度_無効, slider crash and display
  fixes; water reflections in the SSR folder; Original Difficulty note). README boon lines rewritten (previous
  p1rec/README.before_185.md). Branch claude/zen-rubin-6lsua1 pushed; main not updated.

## Fix: Enemy Level Bonus never ran on Hard - difficulty byte 1 = Hard, not 2 (2026-12-07, owner: Lv 106 commander unchanged; "nothing changes" with the boon OFF vs +20)
- Found in code: the difficulty byte ([[0x220AB10]+0xD], copied to unit +0x270) is 0 = Normal, 1 = Hard, 2 = Lunatic.
  Checked in the lower-difficulty dialog 0x169BA10: current byte 1 shows MID_Difficulty_Hard, 2 MID_Difficulty_Lunatic, and
  the new value is byte - 1 (names table 0x20B7D88 = Normal / Hard / Lunatic); 0 = "already lowest". Lunatic's System.msbt
  texts are empty (unused). Person 難易度差分 slots are indexed by the same byte (pack_switch_diffrows_code.py), slot 1 = Hard.
- So in 0x6D8460 / 0x6D9300: Normal (0) -> variable 0x2A (弱体), Hard (1) -> no bonus at all (0x6D84EC / 0x6D938C
  'cbnz w8' straight to the HP fix-up), Lunatic (2) -> variable 0x2B (強化, the "+5") and the SID_難易度_強化 grant.
  Consequences found: the game's Hard has no level bonus; HA / HB, the old 'cmp w8,#2' in IA / IB, the old "Hard Enemies
  +10 Levels" folder (variable 0x2B) and the Hard grant at 0x6D85D8 (pack_switch_hard_code.py) only run on Lunatic, so
  never in play. Earlier notes calling 0x2B "the game's Hard +5" were wrong. Not changed here: the 0x6D85D8 grant.
- p1rec/pack_switch_dispos_code.py (previous .before_hardidx.py; in place, 246 -> 298 words): new HC / HD at 0x6D84EC /
  0x6D938C (Hard): boon levels on the level byte (max 255) + 0x6D8F40(unit, w16), then the game's HP fix-up (0x6D8A4C /
  0x6D9480, w20 = old max HP from 0x6D84E0 / 0x6D9380), so current HP rises with max HP. IA / IB now apply on Hard and
  Lunatic (+0x270 != 0), take the old max HP first (0x6DEC50 with the same arguments as 0x6D84C8 / 0x6D9368, into w20,
  callee-saved) and continue at the HP fix-up instead of the epilogue. Normal unchanged. HA / HB unchanged (Lunatic only).
  IPS read back (87 words differ, none removed); second run identical.
- p1rec/enemy_level_boon.py (previous .before_hardidx.py): help text without "on top of the +5": USen "Extra levels for
  enemies on Hard." / CNzh "困难难度下敌军追加的等级。" (lines 2-3 unchanged). README boon and Hard lines corrected (previous
  p1rec/README.before_hardidx.md).
- package.sh release (pkg72): 4 x "problems [] 0", exit 0; zip IPS equals out143's.
- Not verified in game. Not checked: whether the Hard buff multipliers in the README (SID_FW_難易度_強化 from the classes'
  敵軍スキル lists) depend on the difficulty.

## Solel stands at the Summit in Part 3 too (2026-12-07, owner: "solel is not spawning in part 3 like lyrah and gladius")
- Found in Hub_000: Lyrah's and Gladius's rows are in キャラ_A1_1部 (shown in Part 3 as well, per the owner); Solel's row
  was moved to キャラ_A30_1部 (solel_summit.py), and the Summit has a separate Part 3 group キャラ_A30_3部 with its own copy
  of the two gate guards at the same spots (77.0 / 83.0, 4.5, 180), so Part 3 does not use the 1部 group there (inferred
  from that duplicate guard pair and the report).
- p1rec/solel_p3.py (backup p1rec/Hub_000.before_solelp3.bin): his row copied into キャラ_A30_3部 as ソレル_FW3部, same spot
  80.0 / 4.5 / 184.5, facing 2.1, same scripts (フラグチェック FW_周回, !キャラ配置済 ソレル, 自由行動, 月会話). Part 1 row kept.
  Every other 配置 row compared unchanged (10538 -> 10539). Idempotent. Not verified in game.

## Boons Double Bonus no longer doubles the Enemy Level Bonus value in the menu (2026-12-07, owner: "in the boons it shows +40 because of double boon so pls fix")
- The folder doubled 値 (row +0x3A) at the menu's seven print sites (0x9ECAE0, 0x1963AE4, 0x19645F0, 0x19647C8, 0x19647F8,
  0x1964890, 0x1964964) and in the getter 0x9EC2E4 (3-word stubs, made 2026-11-26 without a script). The Enemy Level Bonus
  (kind 68) is read from its レベル (fwsw.el_sub), so its real value was never doubled; only the text was.
- New p1rec/boons_double_code.py (folder IPS backup p1rec/bak_dblboon/folder.ips, own records bak_dblboon/written.json;
  rebuilds from the backup, idempotent): those 8 stubs become ldrb kind [row+0x38] ; cmp #68 ; ldrb 値 ; b.eq back ;
  lsl #1 ; b back (fwsw.make_gaps2 0x1900000-0x1A00000). At 0x9EC2E4 (w0 from [x0]) the kind goes to w16 (the getter
  returns at once). Flags not live after any site (checked). The apply-routine records are unchanged. 66 words; folder
  43 -> 77 records. Stubs read back. Not verified in game.

## Map preview enemy level includes the Enemy Level Bonus (2026-12-07, owner: "the levels are working but in map preview it is not updated")
- Found in code: the battle hint / map preview 0x16DA000 -> 0x15C7180 prints one enemy level in pane 'T_Lv', computed from
  the battle row, not from units: fixed level (+0x112) or the army base ([[0x220AB10]+0x44]) + offset (+0x111), clamped
  1..99 (0x15C71D8-0x15C71F4 -> w21; printed at 0x15C722C). Same formula at 0x16840E0 (0x168426C-0x168427C -> w1, passed
  to 0x1683430; caller and screen not identified). Neither adds the Hard bonus (units only, HC / HD).
- New p1rec/preview_level_code.py (base IPS, in place, 120 words, records p1rec/bak_prevlv/written.json, first-run IPS
  backup base.ips): 0x15C71D8 / 0x168426C 'cmp w8, #1' -> PA / PB: difficulty byte != 0 (Hard; Lunatic) and boon value
  (own fwsw.el_sub copy) != 0 -> level += boon, clamp 1..255, continue after the game's clamp; else the replaced cmp.
  x16 / x17 unused in both functions (checked), x30 saved by both prologues. Stubs read back; second run identical; no
  overlap with any folder IPS. Order: run again after any script that rebuilds the base IPS from an older backup.
- package.sh release (pkg73, also covers the Solel and Boons Double Bonus fixes): 4 x "problems [] 0", exit 0; zip IPS
  (base and folder) and Hub_000 equal out143's.
- Inferred that this 'T_Lv' pane is the preview the owner means; not verified in game.

## v1.8.6 released (owner 2026-12-07: "release as 1.8.6")
- GitHub release v1.8.6 (tag at 6e11d7c, README 1.8.6), published 2026-12-07T03:57:20Z, latest:
  https://github.com/Tinkyup/tinkys-fw-overhaul-dev/releases/tag/v1.8.6
- Asset Tinkys.FW.Overhaul.v1.8.6.zip, 149967781 bytes; build log p1rec/pkg74.log: 4 x "problems [] 0", exit 0.
- Notes: release/changelog_1.8.6.md (Enemy Level Bonus on Hard + HP, map preview level, Boons Double Bonus display,
  Solel in Part 3; correction: the base game gives Hard no extra levels). Branch claude/zen-rubin-6lsua1 pushed; main not
  updated.

## Test build: owner's water reflection DLL for ObeliskChamber (2026-12-07, owner: "can you compile it for me"; not part of the mod)
- Source: the owner's water_ssr.c (from waterssr.zip). Its header nxrt/mod_api.h was not available (not in the zip, the
  EmblemWeave 0.1.31 tree, source.zip or ObeliskChamber's tools/build/sdk; no public copy found), so the API layout was
  read from ObeliskChamber 0.2.0 fefw_rt.dll: loader 0x4A0C80 fills the struct at mod record +0x20 (version 6, size 0xD0,
  +0x08 main base, +0x10 game id, 23 function slots) and calls nxmod_init at 0x4A104E. Slots used by water_ssr.c, each
  identified by behaviour: +0x18 log (finds the mod by &api), +0x40 call_guest (copies the 0x370-byte context, checks fn),
  +0x48 is_mapped (page range), +0x50 on_frame, +0x58 is_function (0x44C190 lookup), +0x60 make_function ('mod.fn.'),
  +0x68 make_writable (page protection); +0x20 / +0x28 / +0x30 hook_inline / hook_mid / hook_entry, +0x70 edit_file.
  Context: x[0..30] at i*8, sp at +0xF8.
- Built with ObeliskChamber's own zig 0.17.0 (x86_64-windows-gnu, -O2): WaterReflections.dll exports nxmod_init only,
  imports KERNEL32 + UCRT. Package tmp_scratch/waterdll/Water Reflections DLL test.zip (not in the repo): the DLL in
  mods/Water Reflections/exefs plus a Screen Space Reflections folder without the water records (0xBAC3E0 and 0xADFA04
  only), since the DLL's own 108-byte check covers 0xB9300C and declines while our water hook is there.
- Not verified in game. The reconstructed header (tmp_scratch/waterdll/include/nxrt/mod_api.h) names only those slots.

## World map enemy preview shows the Enemy Level Bonus on Hard (2026-12-07; owner: "on the overworld it is still showing lvl 106 when in the battle it shows correctly level126", "it shows in the world map preview of the enemies")
- Traced in code: the world map troop preview (0x16819C0) makes one entry per troop (vtable 0x20B2DD0) with the leader
  unit from 0x1365C20, which picks it from the group's stored units (group +0x238). Those units are made by 0x1364AA0 ->
  0x9A38E0 and get the bonus only when deployed (0x73DF60 -> 'bl 0x6D8460' at 0x73E700, on a copy), so the preview showed
  the level without it. 0x13664C0 (deployment) collects only the +0x238 list. The second list (+0x258, lambda 0x9A46F0) is
  not read by the preview or by this deployment and is unchanged.
- skirmish_level_code.py re-enabled and rewritten (backup .before_store.py, records bak_skirmlv/written.json): at 0x9A39D8,
  difficulty byte != 0 (Hard) and boon w16 != 0 -> level += w16 (max 255), 0x6D8F40(unit, w16), current HP += the max-HP
  increase (at most the new max). Stored once in the group's units, at creation. Its gap window moved to 0x900000-0xA00000
  (0x1900000 window full).
- pack_switch_dispos_code.py (backup .before_skirmstore.py): new ELVD = ELV, but w16 = 0 when 0x6D8460's saved return
  address is 0x73E704 (the encounter deployment), so those units don't get it a second time. HA / IA / HC use ELVD;
  HB / HD / IB (0x6D9300) keep ELV.
- The battle hint T_Lv (preview_level_code.py) computes from the battle row, not from units: unchanged, no double count.
- Known limits: troops created before this version keep units without the bonus and deploy without it (until new
  encounters appear); changing the slider later doesn't change troops already on the map.
- Run order: skirmish_level_code.py, pack_switch_dispos_code.py, preview_level_code.py (all idempotent; IPS md5
  4f8836aceea18592ce669a329317feac after two runs). package.sh release: 4 x problems [] 0, exit 0 (pkg75.log).
- Not tested in game.

## Screen Space Reflections Max Quality removed (2026-12-07; owner: "remove max quality bc it wasn't doing anything")
- Folder out143/.../Screen Space Reflections Max Quality deleted (git rm), README row removed. Last IPS kept in
  p1rec/bak_ssrmax_removed/. p1rec/ssr_max.py marked RETIRED (running it would recreate the folder).
- The owner's water reflections now work in their own SSR folder (not part of this repo); the DLL test build is not needed.
- package.sh release: 4 x problems [] 0, exit 0 (pkg76.log); the zip has no Max Quality entries.

## World map troop plate level: fixed at display; stored-units change undone (2026-12-07; owner: "the level thing is still not fixed tho? still showing 20 levels less")
- Traced (the earlier entry traced the wrong screen: 0x1681E20 / 0x16819C0 are menu::CorpsSelectDialog): the world map
  troop plate ("动物群 LV 106") is gameui::control::GmapTroopInfo (vtable 0x203F440). 0x102E720 sets 'T_NumLv' from the
  troop's own level field: 0x102E8E4 'ldr w21, [x8, #0x50]' (x8 = troop) -> 0x159F690 at 0x102E91C. It never reads the
  troop's units, so the stored-units change could not affect it.
- preview_level_code.py (backup .before_plate.py): new site PC at 0x102E8E4: the replaced load, then on Hard (difficulty
  byte != 0) with boon w16 != 0: w21 += w16, at most 255; back to 0x102E8E8. Gap window moved to 0xD00000-0xE00000.
- Undone: skirmish_level_code.py ENABLED = False again (its records removed); pack_switch_dispos_code.py restored from
  .before_skirmstore.py (no ELVD; the ELVD version kept as .elvd_unused.py). Every troop gets the bonus at deployment
  again (as in 1.8.6), so troops made before and after show and fight at the same level.
- Run order: skirmish_level_code.py, pack_switch_dispos_code.py, preview_level_code.py (IPS md5
  62b63b09432396858037c4e33df2cd18 after two runs). package.sh release: 4 x problems [] 0, exit 0 (pkg77.log).
- Not tested in game.

## Battle EXP screen: level number drawn smaller (2026-12-07; owner: "the level number is also overflowing next to the exp bar")
- New p1rec/exp_lvnum_font.py (base / backup p1rec/bak_explv/Battle.arc.zst = the update's romfs Layout/Battle.arc.zst;
  the mod had no Battle.arc before; idempotent, same-size in-place edit). Battle.arc blyt/Battle_Exp_StatusNum.bflyt (the
  L_Lv part of Battle_Exp, used by no other layout): text pane T_Lv_Num (box 79 x 84, origin centre) font size
  39.2 x 56.0 -> 31.36 x 44.8 (x 0.8). Font size, not pane scale: anim Battle_Exp_StatusNum_LvUp animates T_Lv_Num's
  scale 1.0 -> 1.4 -> 1.0 and would reset a pane scale after the first level-up. Diff vs the base: 7 bytes in those 8.
- New file in the pack: Mods/romfs/Layout/Battle.arc.zst. package.sh release: 4 x problems [] 0, exit 0 (pkg78.log).
- Not tested in game.

## Build sync into the owner's ObeliskChamber mods folder (2026-12-07; owner chose "option 1")
- New p1rec/sync_mods.sh: after package.sh, copies the built pack (/home/claude/onepack, the zip's content) into
  C:\Switch\Fire Emblem Fortune's Weave\ObeliskChamber-0.2.0\mods. Only changed files are copied, nothing there is
  deleted, and it reports whether Set up must run again (any exefs change).

## Prestige aura icons on allies; Fianna's assist follow-up: diagnosis so far (2026-12-07; owner: "some prestige aura skills don't have the icon when trigged on allies"; "fianna's prestige skill does not work on the use assist magic again part (the magic doesn't go down part works)")
- Cause (from the data, the game's icon lookup itself not traced): rows cloned from a base ability keep its empty
  表示アイコン (154). Vanilla base rows (e.g. SID_守護騎士の務め) show an icon with that field empty, so the game
  apparently falls back to IconSkill_<own SID>; for a helper SID such as SID_[e]FW_P_守護騎士の務め[効果] that icon
  doesn't exist. The prestige rows themselves already set IconSkill_SID_<base> explicitly.
- Scan: mod-added Skill rows with no icon and 表示 != 4 (4 = hidden, as the vanilla hidden helpers): 12. Fixed the 4
  prestige ones: SID_[e]FW_P_守護騎士の務め[効果] (Buccar, aura on allies), SID_[e]FW_P_狩人の待ち伏せ[効果] (Peppe,
  aura on allies), SID_[e]FW_P_淑光[回復] and SID_[e]FW_P_淑光[再付与] (Fianna) -> IconSkill_SID_<base>. Not changed (not
  prestige): SID_[e]FW_溺者の軍勢, SID_[e]FW_ucls_ヒョウシ / ダヤン / オルフェウス, SID_[e]FW_誘引1-4.
  Other prestige aura rows without an icon are hidden in vanilla too (白銀の乙女[効果] 表示 4 = vanilla; 軍師の才 / 神秘の
  加護[冥魔] helpers 表示 4).
- prestige_skills.py: new edit type ('str', field, text) (backup .before_icon.py); prestige_data.py ICON(base)
  (backup .before_icon.py). Skill.bin diff vs before: exactly those 4 fields; second run identical.
- help_wrap.py must run after prestige_skills.py (prestige_skills writes the prestige help with its own line breaks, which
  undid help_wrap's width re-wrap of 7 EN rows). Its check compared against its first-run backup, which predates later
  edits (3 new MSID_FW_*Road labels, Lyrah's reworded class help), so it stopped. Now it compares against this run's
  input (backup .before_newlabels.py). Result: both Skill.msbt identical to the committed ones. It reports
  MSID_H_FW_UCls_Lyr (EN) as too wide for 3 lines (pre-existing, not changed).
- Fianna (traced, cause NOT found yet): 0x749320 (after an action) takes the action's skill (record +0x38 & 0xFFF); if
  its 継続行動条件 (the 18 assist spells incl. SID_ライブ: SID_[e]FW_淑光[再]) is in the unit's skill bitset
  (0x8534F0 on unit +0x6D0) AND that skill's own 必要 / 無効スキル pass against the same bitset (0x849E00), the 攻撃 bits
  (32 = assist magic) keep commands open. The marker's lifetime (周期 08 寿命 1) is the same as vanilla canto's
  SID_[e]歩行再移動[効果] (read after the action), so it likely survives. Still open: whether a status granted at
  timing 4 enters the +0x6D0 bitset before the check, and whether a magic heal's action type is in 0x748560's mask
  (3, 5, 6, 8, 9, 16, 18, 27). Diagnostic for the owner: SID_[e]FW_P_淑光[再付与] (表示 15) now has an icon, so it shows
  when its Lck roll grants the marker.
- package.sh release: 4 x problems [] 0, exit 0 (pkg80.log); synced to the ObeliskChamber mods folder. Not tested in game.

## Prestige: co-learned base tiers switched off once the prestige is owned (2026-12-07; owner: "why the prestige did not supercede the base" (Dante); fix approved: "approved on the fix")
- Cause (data checked; the code path that adds co-learned skills not traced): the ＋ / ＋＋ tiers of 6 prestige families
  are not learnset rows but 同時習得 of another skill (Dante 追加演出 / ＋ -> 戦場の作劇＋ / ＋＋; Fabio 闇の秘術＋ ->
  闇呼び＋＋; Guzaran 気分は上々 / ＋ -> 気分屋＋ / ＋＋; Urtand / Gates / Diego stance effects -> 応急手当＋ / 助太刀＋ /
  用心棒＋), so the learned-list supersede never replaces them and both showed (and likely both worked).
- prestige_data.py (backup .before_cotier.py): 'disable' (prestige SID added to 無効スキル, as already done for Fabio's
  闇呼び / ＋) on 13 rows: 戦場の作劇 / ＋ / ＋＋, 闇呼び＋＋, 気分屋 / ＋ / ＋＋, 応急手当 / ＋, 助太刀 / ＋, 用心棒 / ＋.
  Skill.bin diff: exactly those 13 fields; second run identical. Only the unit owning the prestige is affected.
- Not verified: whether a switched-off tier also disappears from the skill list (its effect stops: 0x849E00 treats a
  skill whose 無効スキル matches as not owned). Not tested in game.

## Enemy Shenlo / Baozi underworld look in Part 3 Ishmael-route cutscenes (2026-12-07; owner: "enemy shenlo is looking normal, check", 3_ISM_c03 pre-battle scene)
- Cause (data; the scene's actor PID not traced): the game gives the look through [AID_x, AID_x冥将] (the Ism timeline sets
  AID_x冥将 for the whole route). look_pid_fix.py had added !SID_x本人 / !PID_x to that group for the recruited unit
  (People tab, bath, dining), which also excludes the cutscene actor. In battle the enemy (PID_冥将_シンラ) keeps the look
  (the owner's battle screenshot shows the underworld portrait).
- p1rec/look_demo_fix.py: one more group [AID_x, AID_x冥将, デモ, !拠点, !テルマエ] on Shenlo's and Baozi's look rows, in
  Mods and Timeskip looks in Part 1 AssetTable. Backups p1rec/bak_lookdemo_main.bin / bak_lookdemo_ts.bin; idempotent;
  only those 2 rows differ. Not verified: that this scene carries the デモ tag, and that dining / bath scenes carry 拠点 /
  テルマエ (dining rows in the table use 拠点 + 食堂). Not tested in game.
- package.sh release (with the prestige change above): 4 x problems [] 0, exit 0 (pkg81.log); synced to the ObeliskChamber
  mods folder (no exefs change).

## Enemy levels in the owner's Part 3 fight explained; Hard buff HP only; Underworld Generals +10 -> +0 (2026-12-07; owner: "i have extra levels to off, why is this fight with enemies at level 133? My avg team lvl is 111" / "disable the stats boost except for HP, where does the +10 for shenlo come from?"; choices: "Hard multipliers", "Set to +0")
- Checked on the owner's latest Auto (ObeliskChamber save 000/Auto, 06:30; read only): top 10 army levels 116, 112,
  111 x3, 110 x5 = 111.1. Enemy Level Bonus: 因果報酬_レベル_8章以降 = 1 -> +0. Elite Enemies (3章以降) bought, state not
  stored (= ON), route clears present (Route_Ism, Route2_Seo), so the power score applies: level + 5 per class tier
  ahead + best weapon (forge, unique), computed from the save: top-10 power average 118.1. Shenlo (PID_冥将_シンラ)
  相対成長 +10 -> 128. The fight showed 133: 5 levels NOT explained (not traced; the save is not from that battle).
- Shenlo's +10: vanilla Person has 相対成長 0 on every 冥将 row; the mod's oldest base (in143, before this log) already
  had 10 on all 37. Origin not recorded.
- p1rec/hard_hp_only.py (backups p1rec/bak_hardhp/; idempotent; diffs vs backups): SID_FW_難易度_強化 Str / Mag / Dex / Spd /
  Def / Res -> x1.0 (HP x1.5 kept); the 37 冥将 Person rows 相対成長 10 -> 0. Exactly those cells changed. Run it after
  pack_switch_hard_data.py (that one rebuilds the row from an older backup).
- README Hard line: "HP ×1.5 (other stats are not multiplied)" (previous p1rec/README.before_hardhp.md).
- package.sh release: 4 x problems [] 0, exit 0 (pkg82.log); synced. Not tested in game.

## Personal rows: lower tiers hidden on every screen; Shenlo's map back to base-game level offsets (2026-12-07; owner: "you did not fix dante's personal skills? it shows 3 copies including prestige" / "i restarted the battle but enemies are still level 130+")
- Display cause: the unit's runtime list (+0x6F0) holds several tiers (Dante: learned base and prestige, plus ＋＋ from the
  equipped 追加演出＋); the mod's 2nd / 3rd personal rows list each. 無効スキル (the earlier fix) does not hide a row.
  The learned list of some saves keeps the base next to the prestige; why is not traced.
- ability_views_code.py (kind-10 walk 0x6D9940: battle window, Abilities menu, unit panel) and pslots.py (Stats page; row 0
  now always redrawn): a personal-type skill is skipped when the list has a higher 習得優先 (+0x6C) personal-type skill of
  the same tier group ([skill+0x18]+0x468). Display only. Previous versions .before_tierhide.py, IPS and records in
  bak_tierhide/. Walk stubs and FILL now in the 0xD00000 window (0x1500000 is full). No overlaps, no other script's words
  changed (0x15ECBF0 is pslots' own hook), reachable stub words walked clean, second run identical. Order as before.
- Levels, CORRECTION to the entry above: the Shenlo of that fight is PID_SC00_13_シンラ, not PID_冥将_シンラ. 118 (top-10 power
  average) + 15 = 133, nothing unexplained. Base game +5; the older mod base (in143) has a blanket +10 on 相対成長 of about
  2000 persons (EN 620, DN 237, SC00 180, SC30 146, others).
- sc0013_levels.py (backup bak_sc0013/): the 16 PID_SC00_13_* rows back to the base game's 3 / 4 / 5. The rest of the blanket
  +10 is unchanged, waiting for the owner.
- package.sh release: 4 x problems [] 0, exit 0 (pkg83.log). exefs changed: Set up needed. Not tested in game.

## Blanket +10 enemy level offset removed; prestige always supersedes (2026-12-07; owner: "1. Yes 2. Yes prestige always supersedes?")
- p1rec/enemy_offset_base.py (backup and row list bak_offset10/): 2003 Person rows 相対成長 back to the base game's value (each
  was exactly +10). Kept at +10: the player's summons (Leda's beast, Anatolia's two Titanis, PID_FW_召喚_マミー) and the five
  PID_竜化_* rows. Not touched: rows the base game has at a fixed level (duels, side stories) and the Part 1 map rows.
  Guest copies and neutral characters with the same +10 drop too.
- p1rec/prestige_supersede.py (backup bak_supersede/): all 130 lower tiers (種類 10 / 1) of the 89 prestige abilities now list the
  prestige in 無効スキル (83 added; 47 had it). No prestige grants or needs one of them (checked). Run after prestige_skills.py.
- Only those cells differ from the backups; second runs identical. package.sh release: 4 x problems [] 0, exit 0
  (pkg84.log); synced, no further exefs change. Not tested in game.

## Fianna's prestige: the second assist-magic use now opens (2026-12-07; owner: "fianna with prestige still cannot use white magic again even though it gets triggered")
- Cause (code): a spell cast from the magic list is action type 4 with action skill 0 (0x7930C0), so the 継続行動条件 / 攻撃 set on the
  18 spell rows in part 11 was never read; and 0x7484F0 ("the unit may go on") did not accept type 4.
- prestige_base3.py (previous .before_react.py): the 18 spell rows are back to empty fields 55 / 56; the marker SID_[e]FW_淑光[再]
  has 攻撃 32 and 配置確率 0xEC. Skill.bin backup bak_react/Skill.bin; only those cells differ; second run identical.
- fianna_react_code.py (in place; bak_react/base.ips, written.json; run after the other code scripts): 0x763E54 -> stub (after a
  spell, the marker is removed from the unit and becomes the action's skill); 0x748500 mask 0x368 -> 0x378. One extra cast per
  marker. The marker's 周期 08 runs out only in 0x7641A0, after this point; combat grants go to +0x550 (0x79A6C0 -> 0x6CC220).
- Second run identical. package.sh release: 4 x problems [] 0, exit 0 (pkg85.log); synced. exefs changed: Set up needed.
  Not tested in game.
- Owner's screenshots of Dante / Bertrand "still having 2" personal rows: the installed FILL stub (pslots.py), run in a small
  interpreter with their rows (same tier groups 46 / 39), lists only the prestige and the display row. The screenshots match the
  version before the 07:31 Set up; not confirmed, waiting for a recheck.

## Enemy growths lowered to 300 / 350 / 400, named enemies' +10 removed (2026-12-07; owner: "The level is fixed but enemies are having ridiculous stats"; choices "A bit stronger", "Remove it")
- Cause: the 2026-12-04 tiers (400 / 450 / 500 + class bonus about 90) against playable own growths of 245-445 (median 385).
- p1rec/enemy_growth_lower.py (backups bak_growthlower/; in place; idempotent): Job.bin generic growth of 124 classes -100 in total,
  same spread (41 x 300, 29 x 350, 54 x 400; Balor's dragon 400, Underworld Pillar 300); Person.bin 193 named enemies -10 per
  own growth, marker field 96 = 0. No other cell differs. Run after enemy_tiers.py. Original Difficulty keeps its values.
- Calculated (base + class + growth x level; not read in game), Lv 121: Swordmaster HP 157 (with x1.5), Str 96, Spd 124, Def 60;
  Shenlo (PID_SC00_13_シンラ) Mag about 159, Res about 142. 189 of the 193 named enemies still have the mod's older x1.2 on
  the base game's growths; not changed. Stats are set when a map's enemies are made: a battle in progress keeps the old ones.
- README "Enemies grow like your units" updated (previous p1rec/README.before_growthlower.md).
- Owner also asked to model Fianna on Sha Lan's personal (SID_引き留め役, PID_サラン): fianna_react_code.py already uses that
  mechanism (攻撃 32 on the action's skill); the owner's exe (07:31) predates it. No change.
- package.sh release: see pkg86.log; synced; no further exefs change. Not tested in game.

## Monsters back to 400 / 450 / 500; the older x1.2 on enemy growths removed (2026-12-07; owner: "Monsters shouldn't drop as they are not over leveled / Remove the 20% boost from older mod")
- p1rec/enemy_growth_lower.py extended (previous enemy_growth_lower.before_monsters.py; same backups bak_growthlower/). Both tables
  were first put back from those backups, then the script was run twice with the same result; no other cell differs.
- Job.bin: 39 monster classes (rank 0 except JID_無職) keep 400 / 450 / 500 (18 / 5 / 16); 85 others 300 / 350 / 400 (23 / 24 / 38).
- Person.bin: 325 non-monster rows without the roster flag whose own growths were the base game's x1.2 are back to the base
  game's values (named enemies, and soldier / bandit / mage rows such as PID_DN_*; list bak_growthlower/x12.json). Two of them,
  PID_WD_エスメラルダ代理 and PID_WD_ミカエラ代理, are placed on both sides.
- Kept at x1.2: 192 monster rows, and 86 rows placed only on the player's side (guests). Lyrah's dragon PID_SC00_14_ライラー竜
  counts as a monster and also keeps its +10, so 192 of the 193 named enemies lost the +10.
- README updated (previous p1rec/README.before_growthmonsters.md). package.sh release: see pkg87.log; no exefs change. Not tested in game.

## Enemy stats matched to the deployed army; power score switched off (2026-12-07; owner: "Redesign power rating - enemy's rating (stats total) should be dynamically matched with deployed army's average total rating, instead of adding 5 levels for unique weapons etc"; choices: scale stats, humans match / offsets on top / monsters not matched, stats with gear, gate as before)
- p1rec/army_match_code.py (base IPS in place; 542 words in 0xF00000-0xFFF000; bak_armymatch/ = base.ips, written.json, replaced.json,
  labels.json, Achievement backups; design and addresses in its docstring). Run after power_code.py and eshmel_level_code.py.
  To re-run either of those, put the word in replaced.json back first.
- The power stub's 0xEA448C 'cbnz w0' -> nop: the top-10 average uses plain levels (owner's save: 118 -> 111). Monsters get the
  lower level too; their stats are otherwise untouched.
- Only Str..Res counts as the rating; HP is scaled by the same ratio. Rival copies are matched as well. Enemies whose person has
  the roster flag are never changed (a command battle can move the player's real unit to the enemy side).
- Checked: hooks at unpatched words; the installed words run in an interpreter with fake units (targets reached within rounding,
  second run same, boon +20, turn 2 / Elite OFF no change, monsters / roster persons unchanged, x19-x29 and sp kept, spawn and
  command-battle paths). Second script run gives the same IPS (md5 f40c1c3f...).
- Not known: battlefield level offsets (deep dungeon floors) are not added on top; in the preparations the enemies still show
  their unmatched stats; a reinforcement uses the units on the map at that moment.
- Elite Enemies help text (elite_boon.py, previous .before_armymatch.py; only its text part was run) and README line updated
  (previous README.before_armymatch.md). package.sh release: see pkg88.log. exefs changed: Set up needed. Not tested in game.

## The x1.2 on guests' growths removed too (2026-12-07; owner: "Remove 20% on guests too (NOT army units)")
- p1rec/enemy_growth_lower.py (previous .before_guests.py): the 86 Person rows placed only on the player's side are back to the
  base game's growths (411 rows in all now). Only their growth cells changed; none has the roster flag, so no army unit changed.
  Monster rows keep theirs. Second run identical. package.sh release: see pkg89.log; no exefs change. Not tested in game.

## v1.8.7 released (owner 2026-12-07: "can you release it")
- GitHub release v1.8.7 (tag at 84dfccd, README 1.8.7), published 2026-12-07T16:13:28Z, latest:
  https://github.com/Tinkyup/tinkys-fw-overhaul-dev/releases/tag/v1.8.7
- Asset Tinkys.FW.Overhaul.v1.8.7.zip, 156319523 bytes (+6.3 MB = the new Layout/Battle.arc.zst); build log p1rec/pkg90.log:
  4 x "problems [] 0", exit 0.
- Notes: release/changelog_1.8.7.md. README: outdated Boons Double Bonus sentence removed from the Enemy Level Bonus entry.
- The 18 unpushed commits were rewritten to the GitHub noreply address before the push (same content; the old ones are kept
  locally in refs/original). Branch claude/zen-rubin-6lsua1 pushed; main not updated.

## Prestige replaces the base for Bertrand, Maxim, Goliath, Gates, Dante (2026-12-07; owner: "I leveled to 100 and Prestige Requiem is STILL not replacing or superseding Requiem Style")
- CORRECTION: the note that the owner's earlier screenshots predated the 07:31 Set up was wrong. They are from 07:40 / 07:41, and that
  build has the row hiding (its patched ranges match commit 6301526). The hiding did not work for these units.
- Save 007/Auto: these five have base and prestige both learned; the other prestige owners the game levelled have only the prestige
  (doubles on Lv 99 clear-data units come from edited saves). Their skill numbers are 3106-3126 (all in 3104-3135, one 32-bit word of the
  skill bitset). Tier data is right in every committed Skill.bin, by header +0x16 and by +0x10. No mod code found that writes the
  skill table. Root cause NOT found.
- New p1rec/tier_drop_code.py (base IPS in place, 217 words in 0xE00000-0xEFF000, bak_tierdrop/; design in its docstring): at the end of
  the unit skill list rebuild (0x6C86D4) the lower tiers are removed when the prestige is in the list, found by name hash; no tier
  group or fixed number used. Also covers SID_冒険王の英運 (same number range). Display and effects both read this list. Saves unchanged.
- Checked: installed words run in an interpreter with test lists (all 6 families, no prestige, unrelated personals, empty list, two
  hash-table sizes); x19-x30 and sp kept; second script run gives the same IPS. Not tested in game. exefs changed: Set up needed.
- Build log pkg91.log.
- Maxim (owner: "after swapping he cannot move, just can attack an enemy is in range"), traced, not changed: after Swap his Encore
  (攻撃 3) makes 0x7484F0 true, so 0x763EAC opens the command menu and the move-again check (0x763EF8 / 0x74A500) is never reached.

## Maxim's Prestige Blink: move up to 2 after Swap / Foul Play, then attack (2026-12-07; owner chose this over "move only" / "attack only")
- Cause: see the Maxim line above. The player's next state after an action is 0xD (menu) when Encore applies and 4 (choose a tile) only
  when it does not, so the canto from Prestige Blink was never offered before the attack.
- New p1rec/blink_move_code.py (base IPS in place, 137 words, stubs in 0xE00000-0xEFF000, bak_blinkmove/; design in its docstring; run
  any time after the other code scripts): with the Blink move status the game's own canto runs first, and the menu after it keeps the
  commands Encore opens. The move comes once per turn: a second Swap in the same turn opens the menu only, and there is no further
  canto after the attack. No free tile: menu at once, as before. AI-controlled units and auto battle: unchanged.
- Skill.bin: SID_[e]FW_P_瞬転[再移動2] 配置確率 0 -> 0xEB (marker the code looks for; also in prestige_data.py, previous version
  prestige_data.before_blinkmove.py). No other field changed (diffed against the backup). Text unchanged.
- Checked: installed words run in an interpreter together with the game's branch code 0x763EA8-0x763F54 (game functions faked): Swap,
  Swap twice, no free tile, Encore without the prestige, another unit's canto, auto battle, AI side. Second script run gives the same
  IPS. Not tested in game. exefs changed: Set up needed. Build log pkg92.log.

## v1.8.8 released (owner 2026-12-07: "hotfix to github")
- GitHub release v1.8.8 (tag at a296b17, README 1.8.8), published 2026-12-07T16:55:32Z, latest:
  https://github.com/Tinkyup/tinkys-fw-overhaul-dev/releases/tag/v1.8.8
- Asset Tinkys.FW.Overhaul.v1.8.8.zip, 156323183 bytes; build log p1rec/pkg93.log: 4 x "problems [] 0", exit 0.
- Contains tier_drop_code.py and blink_move_code.py (both not tested in game). Notes: release/changelog_1.8.8.md.
- Branch claude/zen-rubin-6lsua1 pushed; main not updated.

## Buccar's Prestige Duty: damage redirect (2026-12-07; owner: "can you make buccar's prestige a damage redirect?", "approve")
- Design approved: Buccar still takes 80% when attacked. Allies within 2 take half damage when attacked (was 80%); Buccar loses the
  other half after the combat (his Def / Res / 80% don't apply to it), never below 1 HP. At 1 HP the aura is off until he is healed.
- No vanilla redirect exists (all vanilla Skill help texts and the effect types in use were searched).
- Skill.bin: SID_[e]FW_P_守護騎士の務め[効果] value 80 -> 50, 配置確率 0xF3; [周囲] 配置確率 0xF2 (markers). No other field changed (diffed).
  Help text EN / CN. prestige_data.py (previous prestige_data.before_redirect.py), then help_wrap.py.
- New p1rec/duty_redirect_code.py (base IPS in place, 166 words, stubs in 0xE00000-0xEFF000, bak_redirect/; trace and design in its
  docstring; run any time after the other code scripts). Hooks 0x79AB1C (combat commit) and the aura readers 0x72EF68 / 0x72F72C / 0xEF73AC.
- Checked: installed words run in an interpreter: 16 combat cases (hits, miss, not triggered, floor, 1 / 2 / 0 HP, other army, Buccar in
  the combat, full log) and the 3 aura hooks. Second run of all scripts identical.
- Not tested in game. Not traced: whether Fortuna's rewind restores the HP of a unit outside the combat, when his map HP bar refreshes.
  The forecast does not show his share. exefs changed: Set up needed. Build log pkg94.log.
- Defense Stance for Buccar: asked by the owner, then replaced by Bulwark Stance (next entry).

## Buccar: new combat art Bulwark Stance (2026-12-07; owner: "give him bulwark stance - incoming damage reduced to 20%", "redirected damage - 50%", "approve last")
- Until his next phase he takes 20% damage when attacked; damage redirected to him by Prestige Duty is halved (rounded up). Infantry only
  (Castle Knight has 歩兵 + 重装), used on himself, no limit. Learned at armor rank 11 as an extra row after Defense Fend.
- New p1rec/bulwark_stance.py (backups bak_bulwark/): SID_FW_城壁の構え (clone of Defense Stance), SID_[e]FW_城壁の構え[効果] (clone of Dew of
  Protection, value 20, marker 配置確率 0xF4), text, Growth.bin. No other Skill row changed (diffed). Run help_wrap.py after it.
- duty_redirect_code.py (previous .before_bulwark.py): halves the redirected damage with the 0xF4 status; now 180 words.
- Saves: p1rec/bulwark_saves.py, records of Buccar that know Defense Fend get the art in the learned list (not equipped). 211 files in
  slots 000-007; snapshot check (nothing else changed). 007/Auto has no Buccar record. Output only: `000-007 Buccar Bulwark Stance.zip` next to the slots.
- Checked: interpreter cases with the stance; second run identical. Not tested in game. Set up needed. Build log pkg95.log.

## Skill limit 4096 -> 32768: third-party skill_limit patch merged (2026-12-07; owner: "analyze this increased skill limit patch and work the code into my mod so the mod's skill limit is also increased")
- Source: the owner's skill_limit.zip (GPL-3.0). Word lists, LICENSE and notes in p1rec/skill_limit/; none of its scripts were run.
- Checked: all 4655 old words match main.mem; the shipped .ips equals the word lists. Scan of the game for skill-field instructions
  not in the patch (ubfx 5/7, 12/7, 19/5, 24/5, bfxil 0/12): none. 504 #0xfff masks are not in the patch: none sits near a load of the
  skill table; the 20 in functions the patch touches are mastery-exp lookups (+0x1C, three of them read in full), name-hash buckets and one array page offset.
- New p1rec/skill_limit_code.py (bak_skilllimit/): 4647 of its words in the base IPS; the other 8 are replaced by undying_stock_code.py,
  whose moved masks are widened instead. 27 skill masks of our own scripts and the Gentler Burst test widened; 7 look-alike masks
  (outfit / animation name-hash buckets) left alone.
- **Order: run it LAST, after any other code script** (they still write #0xfff). package.sh now runs it with --check and stops if it was
  forgotten (previous package.before_skilllimit.sh).
- **New code reads a skill index with & 0x7fff**, not & 0xfff; a new skill mask's script must be added to OWN in skill_limit_code.py.
- skill_number_fix.py (previous .before_skilllimit.py): still fills the freed game numbers first; when they run out, numbers go above 4095.
  Skill.bin is unchanged (highest number 4095), so no skill above 4095 is in use yet.
- The separate skill_limit mod must not be installed next to this one (it would overwrite the 8 undying-stock words).
- License text in the pack (Licenses/), credit in the README. Before a public release the owner decides about the GPL-3.0 terms.
- Not tested in game. The patch's author lists battles with skills >= 4096 and EmblemWeave as untested. Set up needed. Build log pkg96.log.

## v1.9.0 released (owner 2026-12-07: "release it 1.9.0")
- GitHub release v1.9.0 (tag at 1a0a37c, README 1.9.0), published 2026-12-07T19:54:10Z, latest:
  https://github.com/Tinkyup/tinkys-fw-overhaul-dev/releases/tag/v1.9.0
- Asset Tinkys.FW.Overhaul.v1.9.0.zip, 156359048 bytes; build log p1rec/pkg97.log: 4 x "problems [] 0", exit 0.
- Contains the Prestige Duty redirect, Bulwark Stance and the skill_limit patch (none tested in game). The owner was told about the
  skill_limit patch's GPL-3.0 terms before asking for the release; license, credit and source are included. Notes: release/changelog_1.9.0.md.
- Branch claude/zen-rubin-6lsua1 pushed; main not updated.
- Owner after the release (2026-12-07), asked to test v1.9.0 (load a save, abilities, a battle, save and reload): "it worked". Not stated
  whether that includes Buccar's redirect / Bulwark Stance, rewind or an undying boss.

## Qi Mastery: Avo+40 -> +20 (Long and Gaitz); Gaitz's trigger icon (2026-12-07; owner: "Qi mastery is too OP", "approve (why gaitz does not have the icon flash when it's triggerd")
- New p1rec/qi_mastery.py (backups bak_qi/): SID_気の熟知 and SID_[e]FW_Gaitz 回避 40 -> 20, 引数0 '+20'; trigger % = Dex unchanged. Help text
  of Gaitz's display row EN / CN (hidden_display_data.py, previous .before_qi.py).
- SID_[e]FW_Gaitz had no name / icon and 表示 4 (the 13 rolled hidden skills made visible earlier did not include it): now the name,
  help and icon of his display row and 表示 7. Not tested in game.
- Same cause, not changed: 15 rolled second halves of unique class abilities (SID_[e]FW_ucls_*, 表示 4). Build log pkg98.log. No exefs change.

## Trigger icons for every mod ability with a Trigger % (2026-12-07; owner: "yes turn the flash on for all , should have icons too")
- The earlier count (15 second halves) was too low: it missed the "÷ 2" rolls and the shown first halves. Now 80 rows: 71 unique class
  ability rows of 57 units, plus Royal Guard (2 rows), Raksha's Veil, Killing / Prestige Angle (effective part), the extra rolls of Makeshift+ / ++ (3) and Menace+.
- New p1rec/trigger_flash.py (backup bak_flash/): 表示 bits 0 + 1 on; second halves take the icon of the ability's shown half (they had
  their source skill's icon). Only name / help / 表示 / icon fields differ (diffed). Second run identical.
- Game code: the +0x2F2 readers that test bits 0 / 1 (0x7B4F30, 0x7B5060, 0x7B74D4, 0x7B7C90, 0x7BA94C, 0x80DE10, 0x9253F0, 0x925520,
  0x9255D4, 0xE464FC, 0x1060120, 0x10F6EB8, 0x10FD398-0x10FDCB8, 0x1872D2C) look like battle / map presentation (read around each test, not
  every caller). The game's own rolled skills with the same effects have both bits set, or flash through a helper row.
- Unchanged, flash through a helper row: Python Technique, Direct Hit, Unifier's Majesty, Divine Forge.
- Run it again after any script that rebuilds those rows. Not tested in game. Build log pkg99.log. No exefs change.

## Icons: the bonds and the other personal-ability rows redesigned (2026-12-07; owner: "there are still icons that use duplicated other skills - like the bond icons?")
- The 2026-12-06 redesign skipped SID_[e] rows, so the display rows under Personal Abilities still borrowed icons (all bonds: Silver Maiden's).
- 86 new icons, same toolkit: iconjob/rd/bonds.py (23 bonds, one shared amber background) and personals.py (63). Partners whose bond has the
  same name share its icon. Preview: deliver195/icon redesign bonds and personals.png.
- iconjob/rd/install2.py (backups p1rec/bak_rdicons2/): textures IconRD_B00-22 / IconRD_P00-62 appended to Icon_System (668 -> 754, the 668
  unchanged, every name resolves); Skill.bin 表示アイコン of 98 display rows and 140 helper rows (second halves, status rows, hidden effects:
  now the icon of the ability with the same name). Only that field differs (diffed). Second run identical.
- Herald of the Games uses its own redesigned icon, Qi Mastery the game's Qi Mastery icon, Rampage the game's Rampage icon.
- Not changed: prestige abilities (icon of the skill they upgrade, as decided 2026-12-06), Bulwark Stance (the game's stance icon), Beckoned
  (the game's Confusion map icon), Abyssal Vigor's status row.
- Run install2.py again after hidden_display.py. If install.py is run again, delete bak_rdicons2/Icon_System.arc.zst first. Not tested in game. Build log pkg100.log. No exefs change.

## Fix: Original Difficulty, maps without a DispoN file still loaded no units (owner 2026-12-07; untested)
- Owner: Talimun's paralogue (SCXX_05) on Theodora's route: nothing spawns, automatic game over.
- Found (code): the fallback of pack_switch_dispos_code.py (DB) never runs, also after the 2026-12-04 index-14 fix: 0x66CC80
  always puts the requested path in its list first (0x66CCBC), without checking that the file exists, so the list is
  never empty. With Original Difficulty on, every map without a DispoN file loaded no units: SCXX_01 / 03 / 04 / 05 / 07,
  SC12_01, SC12_12, KL_01, KL_02, M000, M001, T001, Tr022E_2, Tr022E_4, and *_Display / test files (49 files in all).
- Fix (data): p1rec/pack_switch_dispos_data.py (previous .before_full.py) now writes every map file to DispoN: 41 identical
  to the normal set, 8 the mod doesn't ship from the base game; 171 files = the update's list. No code change (DB stays,
  does nothing; note added in pack_switch_dispos_code.py).
- package.sh release (pkg101): exit 0, 4 x problems [] 0; mods folder synced (49 files, no exefs change).
- NOT confirmed as the owner's cause: none of the 177 distinct saves readable on this PC has Original Difficulty bought
  (因果報酬_レベル_6章以降 absent; other boons are found by the same search), and none is from the failing battle. With the
  switch off this map loads Dispos/SCXX_05.bin, which this fix does not change.
- Update (same day): cause confirmed from the owner's save (another PC, slot 007 Auto: Theodora chapter 11, 1449/9/18, paralogue
  open): 因果報酬_レベル_6章以降 = 1, no 因果報酬_状態_6章以降 = Original Difficulty ON. No save edit needed. Sent as a small zip with
  only the DispoN folder (deliver195/Original Difficulty map fix.zip). Fix itself not yet tested in game.

## v1.9.1 released (owner 2026-12-07: "yes")
- GitHub release v1.9.1 (tag at 1872ee5, README 1.9.1), published 2026-12-07T22:33:28Z, latest:
  https://github.com/Tinkyup/tinkys-fw-overhaul-dev/releases/tag/v1.9.1
- Asset Tinkys.FW.Overhaul.v1.9.1.zip, 156648976 bytes; build log p1rec/pkg102.log: 4 x "problems [] 0", exit 0. Compared with the released
  1.9.0 zip: 49 DispoN files added; Skill.bin, Icon_System, Skill.msbt (USen / EUen / CNzh), README and CHANGES changed; no exefs change.
- Contains the Original Difficulty map fix, Qi Mastery +20, the trigger icons and the 86 new icons (none tested in game).
  Notes: release/changelog_1.9.1.md. Branch claude/zen-rubin-6lsua1 pushed; main not updated.

## Shields: coloured front accents take the unit colour, Silver and Da Mina (owner 2026-12-07: "silver shield does not follow unit color"; untested in game)
- Checked every Character/S model: the five generic shields only had a mask on the inner face (S_002: strap blocks), so the Silver Shield's
  blue front inlay and the Da Mina Shield's red trim never changed. Wooden and Bronze have no coloured accent on the front.
- p1rec/weapon_handle_models.py (previous .before_shieldfront.py): ACCENT = hue / chroma ranges per shield, added to the mask, lifted by their
  own mean brightness. S_003 and S_004 rebuilt from the game's files; S_000 / S_001 / S_002 output byte-identical to before. Script checks passed.
- No colour mask (game colours): S_005 Amulet, S_006 Resist, S_007 Agony, S_008 Juneau, S_099 Zephyrus, S_098 (Jasmine), S_306 (Soldier class).
  The game's own masks: S_322 / 322x / 322l, S_350, S_352, S_388, S_390 (armour / cavalry class shields). Not changed. Mock-ups of
  accents for Iron and S_005-S_099: deliver195/shield colours.png; waiting for the owner.

## Iron Shield: front emblems take the unit colour (owner 2026-12-07: "Just Iron"; untested in game)
- weapon_handle_models.py ACCENT gets S_001 (the orange discs and sun); S_001 rebuilt, S_003 / S_004 output unchanged. The other shields in
  the mock-ups (S_005-S_008, S_098, S_099) and S_306 keep the game's colours by the owner's choice. Build log pkg104.log. No exefs change.

## Counter at any range with a melee gauntlet: animation slots corrected, Tahonia and Mu (owner 2026-12-07: "Tahonia coiled strike when countering from more than 1 range with gauntlet there is no animations"; untested in game)
- The 2026-11-26 row AB_993FA_W5 only filled AttackR, assumed to be the ranged attack. It is the running strike (battle motion 走; clips
  have Signal_Hit, no Signal_Shoot). Clips with Signal_Shoot are AttackM* and AttackS*; the gauntlet rows have no AttackM clip.
- New p1rec/anyrange_gauntlet.py (backup bak_anyrange/): AttackM1-3 / MC and AttackS1-3 / SC = the advanced-class punches; AttackR empty again.
  Diff: only those 9 fields of that row; second run identical. Rings and guns keep their own clips (the AssetTable rows exclude them).
- Inferred from the clips and from Mars's range-2 case (2026-11-23), not from code: which of the two slot groups the game takes (both
  filled). Not known: how a punch clip plays from 2+ spaces. Build log pkg105.log. No exefs change.
- Found, not changed: Brave-Assist Stance and Caretaker Stance help says 2 spaces, the mod's ＋ tiers they grant reach 3; with the Lv 100
  prestige (already 3 spaces, switches the ＋ tier off) Patch-Up / Brave-Assist / Caretaker Stance add nothing.

## Tahonia and Mu: counters from 2+ spaces with a melee gauntlet use the running strike (2026-12-07; owner: "use running strikes for tahonia and mu long range counters?"; untested in game)
- p1rec/anyrange_gauntlet.py (previous .before_run.py): the 8 AttackM / AttackS slots of AB_993FA_W5 = AB_998FA_W5_AttackR (it has the Jump,
  RootMoved and Hit events). Criticals too, so no critical animation from 2+ spaces. Build log pkg106.log. No exefs change.

## Patch-Up / Brave-Assist / Caretaker Stance: +1 range on the base or the prestige ability (2026-12-07; owner: "approve on the stances (just make them add +1 range on whichever personal they have at the time - if have base then 2->3 if have prestige the 3->4)"; untested in game)
- New p1rec/stance_range.py (backups bak_stancerange/; run after prestige_data.py / prestige_skills.py; design in its docstring): 3 hidden
  rows SID_[e]FW_P_x[構え] (range 4, need the prestige row, switch its own range-3 aura off), granted by the stance's status next to the ＋ tier.
- WRONG, caused a crash (fixed 2026-12-08, see "Stance crash"): "必要 / 無効スキル only test the unit's skill bit set (0x849E00), so the two rows
  naming each other is no loop". Not checked: a
  passive with a minimum range (no game aura has one), so a 4-only ring was not used.
- Text EN / CN: "by 1 space", naming both abilities; 引数0 2 -> 3. Skill.bin diff: 3 new rows and 10 cells; 53 rows renumbered by
  skill_number_fix.py, pad still 4095. Second run identical. No save change needed. Build log pkg106.log. No exefs change.

## Finding: enemy Shadow Seekers / Tricksters are very hard to hit (2026-12-07; owner: "why are enemy shadow seekers and tricksters impossible to hit?"; nothing changed)
- Code: base Avo = attack speed + bonuses (0x79EFB8, 0x6E0970: Spd - weight over Str / 5); physical Hit = weapon Hit + Dex, magic Hit = weapon Hit +
  (Dex + Lck) / 2 (0x6E06E0).
- Job.bin: Shadow Seeker has the highest Spd of the rank-4 classes, Trickster the third; growths 80 / 70 (game 55 / 50). Mod's Nimble Avo +20 is a
  class skill, so enemies have it. Shadow Seeker enemies also have Evasion (Avo+100, Lck / 2 %).
- Elite Enemies (elite_code.py): a Lv 99+ enemy whose first weapon is a bow gets Great Sniper Evasion (狙撃大回避: Avo+100 in combat from 2+ spaces, always).
  About half of the Shadow Seekers on the maps carry a bow first. Every other bow class on foot gets it too.
- elite_code.py was started by accident while reading it: the IPS and bak_elite/written.json were restored from git (md5 c322252d, same as the last build).

## Enemy Avo: Great Sniper Evasion for named enemies only, enemy Evasion flat 10%, Nimble Avo +10 (2026-12-07; owner: "none of the normal no named enemies should get great sniper evasion. remove it from shadow seekers / evasion should trigger at a flat rate. nimble avo can stay, reduce it to +10"; Evasion choice: "10%, enemies only"; untested in game)
- p1rec/elite_code.py (previous .before_sniper.py): the bow role's Lv 99 skill only when the person has an own growth list (+0x130) or is in the boss
  table; 7 generic stand-ins (PID list STANDIN) excluded. The others get nothing at Lv 99 instead. 2549 words (2475 before), nothing
  outside the elite block changed. Order: skill_limit_code.py after it (done).
- New p1rec/avo_tuning.py (backups bak_avotuning/; design in its docstring): Great Sniper Evasion off on enemy Shadow Seekers (also bosses that Elite
  Enemies promotes to it); Nimble Avo 20 -> 10 (your units too); new SID_FW_敵_咄嗟の回避 (10%) in 7 classes' 敵軍スキル; an Evasion / Evasion+ an enemy
  learned itself also runs at 10% (its help still shows the Lck rate). Your units' Evasion unchanged. Original Difficulty: unchanged.
- Checked: the installed check walked with 13 persons (4 named get it, 2 generic and 7 stand-ins do not); data scripts run twice, same result.
- README Elite Enemies line updated. Build log pkg107.log. exefs changed: Set up needed.

## v1.9.2 released (owner 2026-12-08: "release")
- GitHub release v1.9.2 (tag at 615f776, README 1.9.2), published 2026-12-08T00:14:01Z, latest:
  https://github.com/Tinkyup/tinkys-fw-overhaul-dev/releases/tag/v1.9.2
- Asset Tinkys.FW.Overhaul.v1.9.2.zip, 156667175 bytes; build log p1rec/pkg108.log: 4 x "problems [] 0", exit 0. Compared with the released 1.9.1 zip: no file added or
  removed; IPS, AnimSet / Job / Skill.bin, shields S_001 / S_003 / S_004, Skill.msbt (USen / EUen / CNzh), README and CHANGES changed.
- Contains the shield colours, the long-range gauntlet counters, the stance ranges and the enemy Avo changes (none tested in game).
  Notes: release/changelog_1.9.2.md. Branch claude/zen-rubin-6lsua1 pushed; main not updated.

## Guests raised to the deployed army's average stats (2026-12-08; owner: "guest units are now too underpowered"; choice "Match to your army"; untested in game)
- Cause: yesterday's removal of the x1.2 on 86 guest rows (Str..Res growth median 330 -> 275, army units 335) and of +10 levels on 14 of them, while
  human enemies are matched to the army. Growths and levels stay as they are.
- p1rec/army_match_code.py (previous .before_guests.py; design in its docstring, point 5): 542 -> 600 words, new hook 0x74235C (player-side map
  row spawned). Raise only, target = the plain average (no level offset, no Enemy Level Bonus). Same gate as the enemies (Elite Enemies ON + a route
  clear). Persons with the roster flag are skipped, so a real character lent as a guest (PID without _SCxx_) is not raised either.
- Not done: army 3 (AI allies such as Klapka, citizens) on maps. In command battles every request that is not an enemy is covered.
- Checked: installed words in the interpreter (weak / strong guest, summon, own units, late arrival, deployment, Elite off, turn 2, boon +20,
  command battle types 0 / 2 / 3, registers kept); enemy results as before; no IPS word outside this script's changed. Order:
  skill_limit_code.py after it (done). README line added. Build log pkg109.log. exefs changed: Set up needed.

## v1.9.3 released (owner 2026-12-08: "release")
- GitHub release v1.9.3 (tag at 8dade3f, README 1.9.3), published 2026-12-08T00:25:39Z, latest:
  https://github.com/Tinkyup/tinkys-fw-overhaul-dev/releases/tag/v1.9.3
- Asset Tinkys.FW.Overhaul.v1.9.3.zip, 156668246 bytes; build log p1rec/pkg110.log: 4 x "problems [] 0", exit 0. Compared with the released 1.9.2 zip: only the IPS,
  README and CHANGES changed.
- Contains the guest matching (not tested in game). Notes: release/changelog_1.9.3.md. Branch claude/zen-rubin-6lsua1 pushed; main not updated.

## Tahonia's class ability Coiled Strike moved to Battlemaster (2026-12-08; owner: "move tahonia class ability to battlemaster"; untested in game)
- p1rec/tahonia_battlemaster.py (backups bak_tahbm/): marker SID_[e]FW_job_ジ・エターナル -> SID_[e]FW_job_バトルマスター on both rows, help tag [Battlemaster] /
  【战斗将领】, and the AssetTable row (main + Timeskip option) for the running strike on a counter from 2+ spaces now needs Battlemaster. Effects unchanged.
- Order: again after mars_dragon_data.py / lyrah_dragon_data.py (they rebuild Skill.bin / AssetTable.bin from older backups).
- Her recruit class was already Battlemaster. Saves not touched: where she is The Eternal the ability is off until she reclasses. Build log pkg111.log.
  exefs unchanged.

## README rewritten as a comparison with the base game (2026-12-08; owner: "rewrite readme comparing strictly to Vanilla/base game"; text only)
- No comparisons with older mod versions, no upgrade notes; the per-line "untested" tags became one sentence at the top that points here.
- Numbers compared with gd/x/GameData: Job.bin (growth totals, weapon types, class unlocks), Person.bin (growths, caps), Skill.bin, Item.bin, Variable.bin,
  Growth.bin learnsets, Reliance.bin recruit rows (Renown). The rest comes from this log.
- Outdated lines dropped or corrected: Priest growth "lowered" (base 50, mod 60); dismounted growths (same as mounted in the base game too); +10 growths (nearly
  every playable unit, not only added ones); Da Mina Crate (base contents; the Chaos Loot Crate has the big table); Part 2 lootboxes (gone since 1.7.7); Orpheus's voice;
  Solel without Thanatos; Lyrah's dark-only black magic; gods only at audiences; Majide's cape; Royal Guard's range.
- Finding: SID_FW_難易度_強化 (HP x1.5) is in every class's 敵軍スキル, and the class lists are picked by army, not by difficulty (2026-12-03 entry), so
  enemies should have HP x1.5 on every difficulty, not only Hard. The README says "enemies". Not tested in game; nothing changed.

## Enemy HP x1.5: Hard only, only with Original Difficulty OFF (owner 2026-12-08; untested)
- Found in code: the bonus never worked. Stat multipliers are summed only by 0x902540 (one caller, 0x6C8CA8), which takes skills with
  タイミング (Skill +0x73) == 2; SID_FW_難易度_強化 has 0 (so did the older SID_難易度_強化 edits). Its x1.25 / x1.2 stats (until
  2026-12-07) never applied either. Nothing in the skill loader changes +0x73. Corrects the finding in the README entry above.
- Not fixed through the skill: the class lists depend on the army, not the difficulty, and max HP would rise after current HP is set.
- p1rec/pack_switch_dispos_code.py (previous .before_hardhp.py; in place, 298 -> 332 words): new HPX, called after the Enemy Level
  Bonus on Hard (HC / HD) and for SID_難易度_無効 units when the difficulty byte is not 0 (IA / IB, which now also run with the boon
  at 0): Original Difficulty OFF and no roster flag -> half of the HP without gear is added to the stat block +0x1D4 (max 255);
  the game's HP fix-up then raises current HP. Roster persons are skipped so nobody joins with the bonus. Elite Enemies' stat
  matching scales HP from that raised value. IPS read back; only this script's words differ; second run identical.
- The skill row and the class entries stay in the data; they do nothing.
- README: HP line; the "hidden Hit +30 on Hard" claim removed (that grant is on the unused Lunatic branch, see 2026-12-07).

## Add-on for the RNC Classes Pack: growths and stat caps (owner 2026-12-08: "sure"; untested)
- addons/classes_pack_balance.py -> addons/Classes Pack Balance/ and addons/Classes Pack Balance.zip (separate from the pack, not in the
  release zip): a RuntimePatcher manifest that patches the pack's 14 Job rows: growth totals 60 / 80 / 100 / 140 by rank, stat caps 255 (the
  runtime writes 99), and the packed base-game enemy growths of the cloned class (fields 65 / 76).
- Compatibility with the five mods in Compatibility/ (RuntimePatcher 0.5.1, QoL, Classes Pack, Underworld Aura, FEFW_SE), read from files and
  code, not run: no clashing IDs or files; all plugins read the skill-index width from 0x849660. One shared hook address: FEFW_SE's
  map_phase_start 0x72923C = army_match_code.py's S1 (FEFW_SE has a check that skips it). Not changed.

## Enemy Shadow Seeker Spd growth 80 -> 50; Nimble Avo's name shows +10 (owner 2026-12-08: "enemy shadow seeker is still too overtuned"; untested in game)
- Owner's screenshot (Lv 122): Avo 171 = attack speed 151 + Swords Lv 3 10 + Nimble Avo 10. No Great Sniper Evasion: it is off on enemy Shadow
  Seekers (無効スキル) and this one has a sword (the Lv 99 bow skill needs a bow first). The hidden class list has Evasion (Avo+100, 10% when attacked).
- p1rec/avo_tuning.py (previous .before_ssspd.py): Job 60 80 -> 50 for JID_シャドーシーカー (generic enemies; base game 55; the points are not given to
  other stats, class total 400 -> 370); Skill SID_軽身回避＋２０ 引数 MID_SkillPlus_20 -> _10 (the effect was already +10). Only these two cells differ.
- Estimate for that enemy with Elite Enemies' matching: Spd about 110, Avo about 130, its other stats about 8% higher.
- Original Difficulty values (fields 65 / 76) unchanged. The Calamity has the same spread as the old one (Spd 80): not changed.

## Tahonia as a Battlemaster keeps her own outfit (owner 2026-12-08: "her default outfit is replaced by the class alt"; untested in game)
- The game's own AssetTable row [AID_タホウニア, JID_バトルマスター, !デモ, !拠点] -> CD_114y comes after her body row (CD_114) and replaced it in battle.
- p1rec/outfit_alt_data.py TAHONIA() (package time; previous .before_tahonia.py): the row also needs !デフォルト衣装, so CD_114y is her class outfit
  (button value 1) only. Cutscenes and the hub never used the row. No other character has such a row.

## Finding: stat matching in skirmishes and dungeons (2026-12-08; owner's question; nothing changed, not tested in game)
- Skirmish: all its units are put on the map at map start (0x727654 -> 0x73DF60 -> 0x744700), so the turn 1 hook 0x72923C covers them.
- Dungeon encounter: 0xDBC720 adds your party (0xED4230: type 0, +0x4C bit 0, the entries CV averages) and the enemies; 0xDBA6C0 builds each enemy with
  0x1051820, which holds the command battle hook 0x1052884. Monsters are not matched in either; the phantoms' 相対成長 (+10) is added on top.

## Monsters matched to your army too; enemy growths back to the base game's (owner 2026-12-08: "Make skirmishes and dungeons match stats too for enemies . You can restore all growths in that case"; untested in game)
- p1rec/army_match_code.py (previous .before_monsters.py; 611 words): enemies with a rank 0 class are matched as well, on every map (story maps too: with
  the base growths they would otherwise be far weaker than before). Only ever raised; skipped when their own Spd is 0 (Underworld Pillar).
  Your summons are still skipped. Gate unchanged (Elite Enemies ON + a route clear). Read back; only this script's words differ; second run identical.
- New p1rec/enemy_growth_restore.py (backups bak_growthrestore/): 120 Job rows (fields 56-63) and 196 Person rows (87-96) back to the base game's values.
  Not restored: Balor's dragon and the Underworld Pillar (no growths in the base game), Shadow Seeker Spd 35 (base 55; same share as the 50 before; that
  line moved here from avo_tuning.py, previous .before_restore.py), your summons. Run last, after enemy_tiers.py / enemy_growth_lower.py.
- Estimates at Lv 122 with an army average of 613 (unmatched with the old growths -> matched): wolf total 446 -> 613; small Atlas Bear Spd 135 -> 196; Roc Spd
  148 -> 185; large Titanis Def 163 -> 197; Giant HP 183 -> 255. Hard's HP x1.5 comes on top (max 255).
- Without Elite Enemies or a route clear, enemies are weaker than in 1.9.3. Army 3 (AI allies) is not matched, so its generic units are weaker too.

## Monsters matched to 70% of the army's average (owner 2026-12-08: "Match to -30%", taken as monsters only; untested in game)
- p1rec/army_match_code.py (previous .before_mon70.py): a rank 0 enemy's target is A x 70 / 100; level offsets and the boon still come on top, still only
  ever raised. Human enemies and guests keep 100%. Read back; only this script's words differ; second run identical.
- Estimates at Lv 122, average 613: total 429; wolf Spd 96, small Atlas Bear Spd 137, Roc Spd 130, large Titanis Def 138, Giant HP 180 (before Hard's x1.5).

## Matching by enemy type: monsters 80%, human enemies 90%, named / generals / bosses 100% (owner 2026-12-08: "make them 80% and make enemies with class 90% (named captains generals and bosses still 100%)"; untested in game)
- p1rec/army_match_code.py (previous .before_pct.py; 623 words): target = A x 80% for rank 0 classes, 90% for the others, 100% for persons marked 1 at +0x22E.
  Level offsets and the boon on top; monsters still only raised; guests 100%.
- New p1rec/enemy_named.py + named_enemies.json: marks 283 persons (Person field 96): SID_将星 / SID_大将星 / SID_撃破対象 in 強制スキル, or a name of their own.
  16 of them are in a monster class (Dagda, Lyrah's and Mars's dragons, the Atlas Bear boss, ...). 62 others with boss-like data but a soldier's name and no
  such skill (stand-ins for a missing character, for example) count as normal enemies. Order: enemy_growth_restore.py, then this.
- p1rec/enemy_switch_code.py (previous .before_marker.py): no longer subtracts +0x22E from own growths with Original Difficulty ON (the +10 is gone).
- Read back; only the two code scripts' words differ; second run identical.

## Stance crash: Patch-Up / Brave-Assist / Caretaker Stance with the prestige ability (owner 2026-12-08: "game crashes whenever someone uses aura extending art (diego with caretaker stance)"; fix untested in game)
- In the released 1.9.2 and 1.9.3. Crash log: 0x849E00 <-> 0x855580 until the stack was full. 0x849E00 also evaluates the own 必要 / 無効スキル of every
  listed skill the unit has; the prestige row and the stance's range-4 row named each other. Only with the Lv 100 prestige ability.
- p1rec/stance_range.py (previous .before_loop.py): the prestige row is now a marker (timing 0, no range) that co-learns the new hidden aura
  SID_[e]FW_P_x[周囲] (3 spaces); the stance's SID_[e]FW_P_x[構え] (4 spaces) switches that aura off. Same layout as SID_FW_P_闇呼び.
- Checked on the data with a model of 0x849E00, all three families: base 2, base + stance 3, prestige 3, prestige + stance 4. Skill.bin: 3 new rows,
  15 cells in the 3 prestige rows, skill numbers reassigned by skill_tiers_fix.py. Second run identical.
- New p1rec/skill_loop_check.py in package.sh (source and pack): stops the build on any such loop. Old Skill.bin: these three; base game: none; now: none.
  Build log pkg119.log. No exefs change.

## Arc weapons effective vs. undead (owner 2026-12-08: "can you make the arcs effective against undead"; untested in game)
- New p1rec/arc_undead.py (backup bak_arcundead/Item.bin; design in its docstring): SID_冥魔有効 (as Seraphim) added to 装備スキル of the 9 Arc weapons
  and their forged versions, 38 rows: マーズの熱剣, アウロラの星槍, ソレルの輝槍, ダグザの棍棒, クレールの大槌, イデアの弓, カーラの聖弓, スミルノスの雷甲, 風火輪.
- Not changed: the story-event Shining Spear (_SCXX_08), Arc shields / wand / accessories, Hero's Relics, dark weapons, Zalmoxis, Mahadu's Spear.
  Help texts unchanged: the game's physical weapons never name their effectiveness there.
- Item.bin diff: only those 38 cells; second run identical. README line added. Build log pkg120.log. No exefs change.

## Overblaze boosts of the Flame Lords at any HP (owner 2026-12-08: "some lords' overblaze bonus applies when they are full HP, why?" / "Keep x1.5 at any HP (meaning hit and avo bonus too)"; untested in game)
- Cause (code): permanent stat rows (timing 2) are added up by 0x902540 -> 0x903520, which only runs 0x849E00 (必要 / 無効スキル). 引数１ / 比較 / 引数２ are not
  tested there; outside combat only the growth sum tests them (0x6E99F0 -> 0x84A160). So the x1.5 of all 8 lords always ran for the whole Overblaze;
  the in-combat Hit+50 (Bertrand, Orchel) and Avo+50 (Leda) did need HP < 50%.
- New p1rec/overblaze_anyhp.py (backup bak_obanyhp/): HP condition removed from the 11 SID_[e]FW_OB_* rows (33 cells). README line changed.
- Same cause, found, not changed: Myson's Last Word (Lck x1.5 "HP <= 50%") always runs. Smyrnos's Channels (20 rows "Mag >= N", timing 2, Atk+1 each)
  probably always give +20: 0x902300 -> 0x902E60 has the same missing test; not traced whether weapon skills go through it.

## Diego: third personal Pinpoint Arrow / 精准之矢 (owner 2026-12-08: "halves enemies' avoid with arrow attacks and arts" / "apply a debuff on enemies so allies can take advantage of it too" / "approve diego"; untested in game)
- New p1rec/pinpoint_arrow.py (backups bak_pinpoint/; design in its docstring): 5 rows SID_[e]FW_Pinpoint*, SID_[e]FW_disp_Diego_arrow. With a bow: foe's Avo x0.5 in
  his combats; on a hit the foe keeps Avo x0.5 until his next phase (Encloser's duration). Not halved again while the debuff is on.
- Only PID_ディエゴ (強制スキル), so no save edits; his story / enemy copies don't have it. Entry also in hidden_display_data.py. Icon IconRD_P63, appended to
  Icon_System (iconjob/rd/personals.py, previous .before_pinpoint.py); the other textures unchanged.
- Checked in code: the combat Avo (0x79EE00) reads the permanent Avo multiplier (unit+0x2B0), filled from timing-2 rows like Numb's Hit. Not checked: a second strike
  in the same combat after the debuff lands (might count both halvings); Avo+100 effects before or after the halving.
- Skill.bin: 5 new rows, no other cell changed, skill numbers reassigned; second run identical. Build log pkg121.log (with the Overblaze change). No exefs change.

## Last Word and Smyrnos's Channels: conditions work (owner 2026-12-08: "1. make the condition work" / "2. yes"; untested in game)
- Confirmed: the equipped weapon's skills are in the unit's skill set (0x6C7714), so the Channels gave all 20 tiers (+20 Atk) at any Mag. Myson's Lck x1.5 always ran.
- New p1rec/cond_stats_code.py (bak_condstat/; design in its docstring): 34 words. 0x902EAC calls the game's condition-testing check 0x84A160; 0x6DF050 tests
  Myson's HP on every Lck read. Data: PID_ミュソン field 96 = 2, row SID_[e]FW_Myson_lastword Lck x1.0. enemy_named.py keeps the 2 (previous .before_lastword.py).
- Checked: read back, no other IPS word changed, second run identical, skill_limit_code.py --check ok. Until Set up is run on ObeliskChamber, Last Word does nothing.
- New p1rec/smyrnos_text.py: the English help names the Atk bonus (the Chinese one already did). Build log pkg122.log. exefs changed: Set up needed.

## v1.9.4 released (owner 2026-12-08: "after you fix 1 and 2 release")
- GitHub release v1.9.4 (tag at d9a722c, README 1.9.4), published 2026-12-08T04:14:40Z, latest:
  https://github.com/Tinkyup/tinkys-fw-overhaul-dev/releases/tag/v1.9.4
- Asset Tinkys.FW.Overhaul.v1.9.4.zip, 156675085 bytes; build log p1rec/pkg122.log: 4 x "problems [] 0", exit 0. Compared with the released 1.9.3 zip: no file added or
  removed; IPS, AssetTable / Item / Job / Person / Skill.bin, Icon_System, Skill.msbt (USen / EUen / CNzh), Item.msbt (USen / EUen), README and CHANGES changed.
- Contains everything since 1.9.3 (none tested in game). Notes: release/changelog_1.9.4.md. Branch claude/zen-rubin-6lsua1 pushed; main not updated.

## Direct Hit also gives Hit +30 / +40 / +50 on its own Str roll (owner 2026-12-08: "add to direct hit effect: separate str roll, hit +30/40/50"; untested in game)
- New p1rec/direct_hit_hit.py (backups bak_directhit/): rows SID_[e]直撃[命中], （改）, （極）, clones of the game's SID_[e]勝利の風[命中] (timing 8, roll of 100 < Str), in each
  tier's 同時習得スキル, so no save edits. Same condition as the damage (SID_魔腕使用): Earthen Throw, Earthen Hurl, Dazzling Comet. Dazzling Comet and the Overblaze
  versions always hit anyway. New help texts (EN / CN). The story copies PID_SC00_05 / SC11_12 / SC14_13_セオドラ have Direct Hit and get it too.
- Not checked: whether the name shows twice when both rolls succeed. Second run identical. Build log pkg123.log. No exefs change by this script.

## Smyrnos's Channels: average of Str and Mag, half physical / half magical damage (owner 2026-12-08: "combined str and mag" / "split the damage output" / "B"; untested in game)
- New p1rec/channels_code.py (bak_channels/; design in its docstring): 122 words. Physical attacks: Atk (Str + Mag) / 2 + Mt, damage Atk - (Def + Res) / 2. Thoron
  Gauntlet and other attacks that count as magical: as before, with Atk+1 per 5 Mag (the 20 ThunderFist rows: 物攻 1 -> 0, 魔攻 kept). Gambits unchanged.
- Checked with a small interpreter over the patched code (stat getter and attack type stubbed): Str 30, Mag 40, Mt 21 vs. Def 30 / Res 20 = Atk 56, damage 31; all four
  Channels; other weapons, magical attacks and gambits as before. No other IPS word changed; second run identical; skill_limit_code.py --check ok.
- Effects that change the foe's defence for one attack count half here. Not checked: whether a detailed forecast panel still lists only Def.
- Weapon and Thoron Gauntlet help rewritten (EN / CN). Order: after smyrnos_text.py. Build log pkg124.log. exefs changed: Set up needed.

## Leda's Overblaze Avo+50 when she can't counter (owner 2026-12-08: "Leda did not get the overblaze boost when she uses control over blaze to enter over blaze"; untested in game)
- Her SID_[e]FW_OB_Leda_combat needed own strikes (1026 >= 1 on 対象 3), so it was off in any combat where she can't strike. New p1rec/overblaze_leda_avo.py
  (bak_obledaavo/): tests the foe's strikes, as the game's Steadfast. One cell.
- Checked in code: Manage Blaze / Underworld Madness (効果 34) and a filled gauge (効果 33) both enter through 0x6CCF50 -> 0x6CBD20, which adds SID_ブレイズ中 and
  refreshes the stats (0x6CF3B0 -> 0x6C60F0). No difference found for Cha x1.5. Not confirmed that the Avo is what the owner missed.
- Same test, not changed: SID_[e]FW_Anatolia (Meridian Surge, Avo+15 / Atk+4). Build log pkg125.log. No exefs change by this script.

## Leda's Overblaze Avo+50 is a permanent bonus (owner 2026-12-08: "shouldn't her avoid get a flat +50 ?"; untested in game)
- p1rec/overblaze_leda_avo.py rewritten (replaces the foe's-strikes condition above): the row is timing 2 without conditions, like the game's Celestial Flow. Shown on
  the stat screens, counts in every combat during Overblaze. Read in code: unit+0x2AC, used by the screens and by 0x79EE00.
- Bertrand's and Orchel's Hit+50 are still in-combat rows. Build log pkg126.log. No exefs change by this script.

## Bertrand's and Orchel's Overblaze Hit+50 are permanent bonuses too (owner 2026-12-08: "what about bertrand and orchel's hit +50 bonuses?" / "when they exit overblaze, their stats should revert back to normal"; untested in game)
- p1rec/overblaze_leda_avo.py renamed overblaze_flat.py, now all three rows: timing 2, no condition but SID_ブレイズ中.
- Checked in code: leaving Overblaze (0x6CC640) removes SID_ブレイズ中 and rebuilds all permanent bonuses from zero (0x6CF3B0), so every Overblaze boost ends with it.
  After Underworld Madness a Burst doesn't end Overblaze (base game), so the boosts stay. Build log pkg127.log. No exefs change by this script.

## Overblaze Blaze Arts of Anatolia, Cai and Orchel always hit (owner 2026-12-08: "make the overblazed blaze arts always hit for Anatolia, Cai and Orchel"; untested in game)
- New p1rec/overblaze_sure_hit.py (backups bak_obsurehit/; design in its docstring): SID_必中攻撃 on Cai's two （バースト） rows and SID_冥炎星, Orchel's SID_シュトラール /
  SID_ランツェ, Anatolia's 9 Dragon Strike stages with threshold >= 6. Help says "Guaranteed to hit." (EN / CN).
- SID_SC* copies untouched; the story-map person PID_SC13_12_カイ also holds SID_冥炎弾（バースト） and gets it. Second run identical. Build log pkg128.log.

## Gilchris's King's Order: no menu afterwards, Dance effect (owner 2026-12-08: "Gilchris king's order has a stall and looks a bit off"; untested in game)
- New p1rec/kings_order_fix.py (backup bak_kingsorder/): SID_FW_王命 攻撃 3 -> 0, 命中エフェクト MartialArts_StatusUP_00 -> Rod_Dance (the game's Dance).
- Read in code: 攻撃 3 without 継続行動条件 always reopened his command menu after the skill (0x7484F0 / 0x749320). Not confirmed that this is the stall the owner saw.
- Side effect: he can't attack after King's Order any more (its help never offered that). Build log pkg128.log.

## Beckoned units vanish like the mummies (owner 2026-12-08: "Lyrah beckoned units should vanish like the mummies after 3 rounds"; untested in game)
- p1rec/beckon_code.py (previous .before_life.py, IPS before: bak_beckon/ips.before_life.ips): after the Transfer the unit gets +0x829 = Lyrah's index and SID_召喚寿命, so
  the game's own summon timer removes it. The old countdown stays as the one-at-a-time gate and fallback. 0x772840: persons without a 帰還エフェクト use Bmap_Summon_Destory.
- Side effect: it also vanishes when Lyrah falls or leaves (0x75BC00), like the mummies. skill_limit_code.py now expects 2 skill masks in beckon_code.py.
- Checked by running the patched words in a small interpreter (game calls stubbed); second run identical; skill_limit_code.py --check ok. Build log pkg128.log. Set up needed.

## Summons match the summoner's rating (owner 2026-12-08: "Mummy and sand battalion summons should match to 80% self rating, while the hunking help and summon of leda's overblaze should match to 100% self rating"; untested in game)
- New p1rec/summon_match_code.py (bak_summonmatch/; design in its docstring): 116 words, hook 0x75F43C. Target = the summoner's Str..Res total with gear at the cast x %;
  HP..Res of the summon scaled by one ratio (1/4 .. 8), up or down. No boon gate, any side. % in Person.bin field 96 (enemy_named.py, previous .before_summon.py), 4 cells.
- Checked in a small interpreter: summoner total 217 -> 173 / 174 (80%, scaled up / down), 217 (100%); other persons unchanged. Build log pkg128.log. Set up needed.
- Order: after beckon_code.py, then skill_limit_code.py.

## Guarding pose during defensive stances (owner 2026-12-08: "when unit uses defensive stances, they should enter guarding idle animation until the effect is over"; untested in game)
- New p1rec/stance_idle_code.py (bak_stanceidle/; design in its docstring): 117 words. 0x81F600: a unit with the status of Defense / Resist / Bulwark Stance idles in GuardLoop
  on the map (Omen and Break go first, low HP after). 0x820128: GuardLoop can be replaced by a normal idle. 0x6E0F64: idle refresh when a status runs out at phase start.
- The arts need infantry; the base game has GuardLoop clips for all foot weapon types. Patch-Up / Brave-Assist / Caretaker Stance and Clear Mind are not included.
- Checked in a small interpreter; second run identical; skill_limit_code.py --check ok. Build log pkg128.log. Set up needed. Order: after summon_match_code.py, then skill_limit_code.py.

## King's Order skips the battle scene (owner 2026-12-08: "make king's order skip animation like the other order skills"; untested in game)
- p1rec/kings_order_fix.py: SID_FW_王命 表示 7 -> 3, as all order arts (号令). Read in code: without bit 4 a skill of this kind is played on the map (0x7B3D50, 0x7B755C:
  0x7BAA40 with w1 = 1 = no battle scene; the "Charge No Battle Scene" entries above have that value the wrong way round).
- It had a battle scene but no 戦闘モーション, a likelier cause of the stall than the reopened menu. One cell; second run identical. Build log pkg129.log. No exefs change.

## Lechner immune to curse and Burst (owner 2026-12-08: "Lechner has burst effects, he should not be affected by curse"; untested in game)
- New p1rec/lechner_curse_immune.py (bak_lechcurse/): PID_レヒネル 強制スキル += SID_汚染無効 (gauge gain x0 from cursed weapons and arts, 0x6CD760 / 0x6CD880),
  SID_バースト無効 (cannot Burst), both as Eishet / Yanjin, and SID_増強無効_バースト (no max-HP loss from Bursts he already had, 0x6DF11C). Enemy Lechners unchanged.
- Forced skills, so no save edits. One cell; second run identical. Build log pkg130.log. No exefs change.

## Option folder "Divine Glow Follows Colors" (owner 2026-12-08: "Can divine class particle effect take the unit's color like the mount"; untested in game)
- New p1rec/divine_glow.py (design in its docstring). Romfs: Effect/Particle/ModelSet.ptcl, the three colour constants of the six green Model_Legend_* sets -> white (108 bytes); the _Red sets untouched.
- Code (141 records): 0x1115304 -> stub that tints those particles (emitter +0xD0) with the unit's first colour, brightest channel scaled to 1; the game's green if there is no colour.
- Only AssetTable's オーラ詳細 uses these particles (ZView, Combat, Hub, Demo), so cutscene models in a divine class get the colour too. The classes' critical-attack effects (CombatBtlAttackC4xx) are not changed.
- Checked in a small interpreter (normal, _Red, other effects, no colour; registers kept); second run identical; skill_limit_code.py --check ok. Build log pkg131.log. Set up needed.

## Cavalier mount colours (owner 2026-12-08: "armor plates secondary, cloth secondary, glow primary, dissolve edge primary"; untested in game)
- New p1rec/cavalier_cloth_colour.py: CD_298 / CD_298m colour mask, cloth moved from the red channel (first colour) to the green one (second colour), where the plates already are. All 12 mips; nothing else in the files changed.
  Run after w_armor/armor_colour.py. The rider's armour and cape are not changed (plates second colour, cape first).
- cavalier_glow.py: DissolveEdgeColor from the first colour (3 instructions changed, same addresses). Glow was already the first colour. Set up needed. Build log pkg132.log.

## Eshmel's primary and secondary colours swapped (owner 2026-12-08; untested in game)
- New p1rec/eshmel_swap.py (bak_eshswap/): the two AssetTable rows AID_イシュマール 男 / 女: primary F0F7F9 -> gold FFD54A, secondary gold -> F0F7F9; both AssetTable.bin files. Second run identical.
  eshmel_colors.py restores an old backup: don't run it again. The fixed scene rows are unchanged. Build log pkg132.log. No exefs change.

## Cavalier rider colours match the mount (owner 2026-12-08: "Rider armor plate and cape should also match, same as glow and dissolve edge"; untested in game)
- New p1rec/cavalier_rider_colour.py (bak_cavrider/; run after w_armor/armor_colour.py): CD_426a-d / 427a-b colour mask, cloth and cape from the first colour to the second, where the plates already were. Only that texture changed.
- Glow and dissolve edge: cavalier_glow.py already reaches the mounted rider (read in code: 0x10A28D0 runs the colour routine on each of the unit's part objects, body and horse armour separately; this answers the 1.4 "not known").
  On foot it did not: its marker is now also on the two dismounted rows (JID_ザ・キャバリアー下馬 男 / 女, !デモ), both AssetTable.bin files. No code change.
- Not changed: the generic soldiers' helmets (AC_426a / 427b, material Mat_Acc: plume first colour, green glow); Bertrand's own scar and tattoo colours replace the marker, so his glow stays green.
  A glowing personal outfit (Mat_Dress) worn while the dismounted Cavalier row applies would take the colour too; not checked whether one exists. Build log pkg133.log.

## Divine classes: armour glow in the particles' colour (owner 2026-12-08: "Change the other divine classes glow to match the particle effect colors"; untested in game)
- divine_glow.py (option folder "Divine Glow Follows Colors", now 302 records): second hook 0x10A7420 -> when the body model is CD_412-429 (the names that pick the green particles in AssetTable アセット情報), the Mat_Dress / Mat_Acc
  materials of each part get EmissionColor = the unit's first colour, same conversion as the particles. No marker needed, so with this folder on it also covers Bertrand, the generic soldiers' helmets and the Cavalier (rider and horse).
- Black first colour: stays green, like the particles. The _Red particles belong to CD_170 / 174 / 177 / 001x, whose armour glow is already red: unchanged. DissolveEdgeColor not written here (only cavalier_glow.py does).
- Nothing else found in code that writes a character's EmissionColor (the other references to the string set up scenery materials). Map-drawn models use the same routine: not checked whether the glow shows there.
- Checked in a small interpreter (names in and out of range, helmet, weapon, black, empty; registers kept); second run identical; skill_limit_code.py --check ok. Build log pkg134.log. Set up needed.

## The other seven divine classes follow the Cavalier (owner 2026-12-08: "the other 7 divine classes should follow cavalier - armor cloth secondary, glow dissolve primary"; untested in game)
- Asked which parts and told the size (about +190 MB): owner chose "Dark plates + cloth", gold / bronze stays.
- New p1rec/divine_armor_colour.py (main mod): CD_412-423, 428, 429, 44 models built from the game update's files; only the colour mask and base colour textures change. Everything the game tinted (first / second / third colour)
  -> second colour; dark plates join it and are lifted so the tint shows, as on the Cavalier; also The Avatar's cream robes and grey parts and The Trident's red cloth. Gold, bronze and crystals unchanged. 'preview FILE' draws the textures.
- divine_glow.py: the armour stub also writes DissolveEdgeColor = the first colour (option folder "Divine Glow Follows Colors"). Interpreter tests and skill_limit_code.py --check ok; second run identical. Set up needed.
- Not changed: the generic soldiers' helmets (AC_412a-429b) keep their own plume / plate colours. Build log pkg135.log.

## Divine classes: contrast back, generic soldiers' helmets recoloured (owner 2026-12-08: "I don't want less contrast", "Recolour generic soldiers helmets"; untested in game)
- divine_armor_colour.py: the parts the game tinted no longer all share the second colour. Main cloth and dark armour stay second; the parts that had another colour take the first (The Apsaras / The Trident: first and third,
  the classes where the game already tints body parts with the third colour as cloth); The Blade's lace hem first. Table MAP in the script. The Cavalier itself (owner's own table) is unchanged.
- 14 helmets of generic soldiers, Character/AC/412a-421b, 426a-429b: same rule; Cavalier helmets plume and plates second colour. 422a / 423b (Trident) unchanged: their cloth keeps the first colour like the body's. No exefs change. Build log pkg136.log.

## v1.9.5 released (owner 2026-12-08: "release")
- GitHub release v1.9.5 (tag at 4986115, README 1.9.5), published 2026-12-08T15:15:31Z, latest:
  https://github.com/Tinkyup/tinkys-fw-overhaul-dev/releases/tag/v1.9.5
- Asset Tinkys.FW.Overhaul.v1.9.5.zip, 365548451 bytes; build log p1rec/pkg137.log: 4 x "problems [] 0", exit 0. Compared with the released 1.9.4 zip: no file removed; added the
  divine class bodies and helmets and the folder "Divine Glow Follows Colors"; 21 changed files, all from the entries above.
- Contains everything since 1.9.4 (none tested in game). Notes: release/changelog_1.9.5.md. Branch claude/zen-rubin-6lsua1 pushed; main not updated.

## Lechner, Mars, Fortuna: primary and third colours swapped (owner 2026-12-08: "swap their primary and tertiary"; untested in game)
- New p1rec/colour_swap13.py (bak_swap13/): AssetTable rows AID_レヒネル (373332 <-> 6A58A2), AID_マーズ (344C64 <-> A85643), AID_フォトナ (CF885A <-> EBEB70), both AssetTable.bin files, 18 bytes each. Second run identical.
- The fixed scene rows are unchanged. Their own outfits have no colour mask for the unit colours (the masks in CD_004 / CD_008 are body markings, Skin_Make). Build log pkg138.log. No exefs change.

## Divine glow folder: blue-green at the faint ends of the particles (owner 2026-12-08: "why do they have a bit of blueish green at the end of their glows"; fix untested in game)
- Likely cause: the particles' texture laser_smoke_noise_rainbow_00 is coloured (blue faint areas, coloured fringes). The game's pure green tint hid that; the white constants + unit colour let it through. Shader itself not read.
- divine_glow.py: that texture in the folder's ModelSet.ptcl -> grey, from its green channel (what the game's green showed); alpha unchanged; mean error 1.5 / 255. The _Red sets in the file share the texture: still red, slightly different brightness pattern.
- The code patch is byte-identical. Second run identical. Build log pkg138.log. No exefs change.

## Divine classes: cyan paint under the glow lines takes the primary colour (owner 2026-12-08, screenshot of the Cavalier's mount: "there is still this uneveness in the glow"; untested in game)
- Cause: the armour glow shimmers in patches; where it fades, the base colour texture shows, and it is painted cyan there (mount: median 64DDE4). This is what the owner saw, not the particle texture of the entry above (that change stays).
- New p1rec/glow_lines_colour.py (main mod): that paint -> grey in _BC, first colour in _CM. 68 models: CD_298 / 298m, 426a-d, 427a-b, the 44 bodies and 14 helmets of divine_armor_colour.py, AC_422a / 423b (new in the mod).
  Run last, after the other divine / Cavalier colour scripts. Second run skips all; on three models checked, every byte outside the two textures is the game's.
- The shimmer itself is unchanged, so lit and faint patches still differ in brightness. Without the glow option folders the glow stays green and its faint patches now show the primary colour instead of cyan.
- Build log pkg139.log. No exefs change.

## v1.9.6 released (owner 2026-12-08: "continue and push to release")
- GitHub release v1.9.6 (tag at 21267f3, README 1.9.6), published 2026-12-08T19:36:06Z, latest: https://github.com/Tinkyup/tinkys-fw-overhaul-dev/releases/tag/v1.9.6
- Asset Tinkys.FW.Overhaul.v1.9.6.zip, 366306878 bytes; build log p1rec/pkg140.log: 4 x "problems [] 0", exit 0. Compared with the released 1.9.5 zip: nothing removed, AC_422a / 423b added, 70 changed files, all from the entries above.
- Contains the three changes since 1.9.5 (none tested in game). Notes: release/changelog_1.9.6.md. Branch claude/zen-rubin-6lsua1 pushed; main not updated.
- File size (owner: "Is it possible to reduce file size"): divine bodies 198.5 MB, Cavalier + mount 44.2, weapons 39.8, other bodies 31.3 (CD) + 8.6 (BD), helmets 11.0. zstd level 22 gains nothing. Possible: put the recoloured textures in shared .bntx files
  and ship .matb files that name them instead of whole bodies. The texture getter 0xB4A960 (path, name) loads path + '.bntx', but whether the .matb loader does the same was not read, and the character materials sampled only do this with character_default. Not tried.

## Dyan: front of his own outfit's collar lowered (owner 2026-12-08: "Dyan face clips into his neck piece of his outfit"; untested in game)
- Which outfit: not confirmed by the owner; taken as his own (CD_133). Posed with the game's clips (chest bone as reference), his chin / jaw cut the collar's front panel and front wires; class bodies: only Shadow Seeker checked, at rest, no contact.
- CD_133 has no hideable part, so the (-A) / (-B) rows can't help. New p1rec/dyan_collar.py: front of the collar up to 3.5 cm lower and 1.5 cm further out (CD_133_Dress, ShadowModel: positions, normals, tangents); all else is the game's. Second run identical.
- 355 poses (sword / bow clips 372MA, 998MA, 999MA without hit and dodge): 163 touched the collar before, 19 after, all in fast moves (mostly the parries). The model is also used in his story scenes. No exefs change.

## Enemy HP x1.5 boon (owner 2026-12-08: "create a boon switch that toggles enemies HP *1.5 on/off"; untested in game)
- New p1rec/enemy_hp_boon.py (bak_enemyhp/): Reward.bin 因果報酬 kind 69 (key 9章以降), one free row after the Enemy Level Bonus; Achievement USen / CNzh name + help. Other rows unchanged except their position. Run after enemy_level_boon.py (its check now accepts this row).
- Not bought or ON = x1.5 as before (like the recruit switches); bought and OFF = no bonus. To turn it off: buy it (free), then switch it OFF. Still Hard only, and Original Difficulty ON still removes it.
- fwsw.off_sub reads 因果報酬_状態_9章以降; pack_switch_dispos_code.py (previous .before_hpboon.py; 332 -> 385 words): HPX also skips when it is 1. IPS read back, only this script's words differ; second run identical; skill_limit_code.py --check ok. Set up needed.

## Divine classes: critical-attack effects in the unit's colour (owner 2026-12-08: "Divine class crit animation still takes particle effects that are green ish , can you make it match unit's primary color?"; untested in game)
- p1rec/divine_glow.py extended (its docstring has the details); same option folder 'Divine Glow Follows Colors', now with nine CombatBtlAttack*C4xx.ptcl files (about 21 MB). ModelSet.ptcl unchanged. Set up needed.
- All 39 effects the divine AttackC / AttackSC / AttackMC clips start. 269 green colour sets -> grey + tint, 17 green lights, 35 coloured textures -> their green channel; 60 emitters (white, black, rocks, dust, cracks) keep their own colour. No colour table, animation or timing changed.
- Four new hooks: 0x10ABCF8, 0x10AC118 (tint), 0x5BBFA8 (per-emitter opt-out, by a marker byte that is 0 in all 738 particle files of the game), 0xBEB248 (light colour). Read back from the IPS.
- Not checked: how each shader uses the coloured textures (assumed to multiply the colour). If one looks too weak or too strong in game, take its texture out of GREY.

## Eshmel: primary colour = his eye yellow (owner 2026-12-08: "Eshmel's primary color should be brighter and match his eye color"; untested in game)
- New p1rec/eshmel_eye.py (bak_esheye/): AssetTable [AID_イシュマール, 男 / 女] マスク０ FFD54A -> FFFF87 in both AssetTable.bin files (4 bytes each). FFFF87 is the bright part of his iris (HD_Ism*_EBC); the iris also has orange F7CF87 and teal 5FB3B3. Run after eshmel_swap.py.

## Waist hoops follow the skirt: Mu, Olympia, Noctula, JID_バトルモンク bodies (owner 2026-12-08: "look into all potential clipping of the models like olympia and mu's waist metal cage on top of their skirt train"; untested in game)
- Cause: the hoops hang from the hips / spine (cloth chains Ql / Qr, colliding with the legs only), while the game's clips lift the skirt with Jnt_C_SkirtA0..H0 (up to 100 degrees in runs), so the skirt goes through the metal.
- New p1rec/waist_cage.py (+ bindpose.py): hoop vertices now follow the side skirt bones SkirtC0 / F0 (lower links of the blade on CD_050y: skirt cloth joint Sk_20 / Sk_50), turned out 6 degrees and moved out 1.5 cm (at most 6 cm at the far end). They no longer swing on their own.
  CD_048y, 050, 050y, 090y, 376a-d, 377a / b / x, from the game dump; second run identical. About 41 MB of new files. The same models are used in story scenes. No exefs change.
- Share of the metal inside the skirt, posed with the game's clips (67-100 poses each, no cloth simulation): Mu 19% -> 3%, Olympia 27% -> 4%, her Part 3 outfit 23% -> 2%, Noctula 12% -> 2%, 377a 15% -> 1%, 376a 6% -> 0% (female clips). Left over: mostly fast runs.
- Survey: the 807 models named in AssetTable.bin; only those with skirt bones are tested, for parts near the hips that are outside the skirt at rest and inside it in motion (10 poses). Not covered: capes, hair, weapons, arms, legs through skirts, necks.
  Also flagged, not changed (small parts that the game's cloth simulation moves, so the posed test is less reliable): female Trident CD_423a / b front tassel (47-49%), Bonaparte CD_042y side ties, Ron CD_144 belt cord, young Leda CD_023w bow, CD_107q, Goliath CD_029 rear chain piece, Cai CD_017y pouch, Majide (AID_マジーデ) CD_095 wrist chain, Dancer CD_381 wrist veils.
  CD_412b gave a hand / finger hit, not looked at.

## v1.9.7 released (owner 2026-12-08: "push to 1.9.7", cage fix included: "yes it should", then "push it")
- GitHub release v1.9.7 (tag at 672c2ec, README 1.9.7), published 2026-12-08T21:07:56Z, latest: https://github.com/Tinkyup/tinkys-fw-overhaul-dev/releases/tag/v1.9.7
- Asset Tinkys.FW.Overhaul.v1.9.7.zip, 432544075 bytes; build log p1rec/pkg143.log: 4 x "problems [] 0", exit 0. Compared with the first 1.9.7 draft zip: nothing removed, the 11 waist hoop models added, only CHANGES.md changed.
- Contains the five changes since 1.9.6 (none tested in game). Notes: release/changelog_1.9.7.md. Branch claude/zen-rubin-6lsua1 pushed; main not updated.

## Part 2: Master and Divine rows in the exam and reclass views (owner 2026-12-08: "in part 2 the classes only have 3 rows"; untested in game; after 1.9.7)
- Both menus take their rows from 0x96C600 (highest 兵種_表示_* that is set); no Part test in it or in the list builder 0x1613460. The switches were only
  written by the hub stub (orpheus_roam_code.py) and the Variable.bin 条件. The save with three rows was not found: every Part 2 save on the owner's PC
  stores 許可 / 表示 最上 / 神将 = 1, so why they were off there is not known.
- p1rec/part2_class_rows_code.py (base IPS, in place, 158 words, bak_part2rows/written.json): 0x96C610 -> stub. In Part 2, while a 表示 switch is 0: FW_周回 set,
  or both 許可 switches set, or the hub stub's NG+ test (both boons on, a route-clear roster; also writes FW_周回 = 1) -> 許可 / 表示 最上 / 神将 = 1.
  Parts 1 and 3 unchanged. Second run gives the same IPS; all 17348 earlier records unchanged. Re-run after scripts that rebuild the base IPS.
- Preview models: the five records of classchange_preview_code.py drop the Part test altogether (present in the IPS), so they cover Part 2.
- Not changed: no shop sells a license with a Part 2 condition (all rows are 1部 or 3部).
- RNC Classes Pack: the menus list every class with Job +0x1F8 set up to the highest row, whatever the unit's default class list says. The pack's
  classes are not in our 前期 / 後期デフォルト兵種 lists.

## Part 2: license sellers in NG+ (owner 2026-12-08: "add licenses to a Part 2 shop", NG+ only; untested in game; after 1.9.7)
- p1rec/part2_licenses.py (backup bak_part2lic/Item.bin): Item.bin 帝都ダグシオン_手形屋 +4 rows ['2部','FW_周回'], copies of the Part 1 rows with unlimited stock
  (在庫数 0 / 章補給 0; owner: "make the licences stock infinite for the part 2 sellers"). Other shops and tables compared: unchanged.
- HubDispos/Hub_200.bin (war camp, chapters 2-4) and Hub_Btl_012.bin (Megaera, chapter 1) are new in the mod: the update's files plus one row each, Dagsion's
  license seller beside the exam proctor, only while FW_周回 is set. All other rows compared: unchanged. Hub_Btl_409 and Dagsion in Part 2 have no proctor: no seller.
- Read in code: the access check 0x101B140 has no Part test for Shop and ends in the same shop lookup as the drink vendor both places already have.
- Not checked: the two spots on screen. Saves without the two NG+ boons (the owner's Theodora Part 2 chapter saves) have no FW_周回: no seller there.

## Faster Renown, Better Gifts, favorite / disliked gifts in the Gifts help (owner 2026-12-08: "Faster Renown : approved", "Better gifts: approved - can you make it so it lists each unit's favorite gifts and disliked gifts"; untested in game; after 1.9.7)
- p1rec/gift_renown.py (backups and base records in bak_gifthelp/); the docstring has the details. Re-run after changes to Profile.bin, gift items or
  System_Hub.msbt, and after scripts that rebuild the base IPS. Second run gives the same files. Set up needed.
- New option folder 'Faster Renown' (5 words): 0x8B8A34, the entry of the Renown gain routine (15 callers), doubles positive gains. Proposed as "each level
  needs half the points"; not done in the table, because an old save would jump levels on loading and lose the skipped levels' rewards and unlocks
  (they are only written when a gain changes the level, 0x7188A0). Same speed. Quest reward lists still show the undoubled number.
- New option folder 'Better Gifts' (1 word): 0x102623C doubles the points of a given gift. Best 65 -> 130, normal 40 -> 80, birthday 70 -> 140 (before the
  gift's own grade bonus), disliked stays 0. With Supports x2 the two multiply.
- Read in code (0x981DE0): a named favorite and any gift of a liked type (more liked than disliked tags) give the same points.
- Base mod: 0xEB2804 -> stub (39 words): the help box of the Gifts command shows the active profile's favorites and dislikes. 212 new texts each in
  System_Hub USen / CNzh; the 573 others compared: unchanged. Other languages keep the game's help. At most 3 lines of 36 (EN) / 16 (CN).
  Favorites that did not fit are left out for 11 people in English and 2 in Chinese (the script prints them). Not checked: the box on screen.

## New ways to clear miasma in battle (owner 2026-12-08: "create new ways to remove miasma like Eshmel's blaze arts"; "1. keep vanilla 2. A yes add; B No; C yes; D yes (what effect you plan to take, fortify?)"; untested in game; after 1.9.7)
- p1rec/miasma_clear.py (backups bak_miasma/; the docstring has the details). Data and texts only, no exefs change. Second run gives the same files;
  format_check 0 problems. Miasma's own effects and Restore are unchanged.
- Read in code: 0x7641A0 (a unit's action ends) runs every row with timing 21 in the unit's full skill list, permanent or temporary -> 0x91ACC0 places the
  row's terrain around the unit. An item of 用途 5 adds its 付与スキル through 0x6CC220 (0x8BA440); 周期 08 runs out only after the placement.
- A: 24 help texts get "Clears miasma."; 12 shared by a Blaze Art's normal and Overblaze row get "In Overblaze, clears miasma." (only the Overblaze row
  does); Ruler's / Storm Awakening (Overblaze) get their own line. Flash / Reason Awakening: no room (3 full lines). 10 gambit texts are shared with
  battalions' gambits that don't clear it, so the clearing rows have new labels <label>_FWMz (USen / CNzh; other languages show no help there).
- C: SID_[e]FW_瘴気払い (hidden, permanent) in 強制スキル of PID_ソレル / PID_オルフェウス; text in their display abilities (hidden_display_data.py too).
  Not on the story copy PID_SCXX_08_ソレル.
- D: IID_FW_瘴気払いの水 Purifying Water, last row of 帝都ダグシオン_道具屋, ['3部'], 500, unlimited. Effect Reserve_RodCircle_Start (Fortify's cast circle, with
  its sound), played by the same routine as Fortify's own. One use. Only usable in battle (0x6EAC70).

## Class abilities also work in a paired class; Twin Tomes opens both magic types (owner 2026-12-08: list, additions, "approve"; untested in game; after 1.9.7)
- p1rec/class_pairs.py (backups bak_clspair/; the docstring has the details, the U table has every unit). 72 units, 23 class pairs; a unit keeps its ability only
  in the classes named in its help tag. Second run gives the same files; format_check 0 problems. Saves not touched.
- Pairs: Battlemaster, Castle Knight, Blacksmith + The Eternal; Druid, Wiseman, Awakened (Shenlo), Valkyrium, Badhbh Cath, Trickster (Talimun) + The Avatar; Shadow
  Seeker, Bow Knight, Bow Adept, Trickster (Anna) + The Calamity; Sentinel + The Trident; Great Knight, Orichaldia, Seere, Caladrius + The Cavalier; Dancer + The
  Apsara; War Monk + The Godhand; Swordmaster + The Blade; Anatolia: Awakened + The Avatar + The Godhand; Eshmel: The Cavalier + Sentinel + The Trident.
  From the divine side: Eishet (Battlemaster), Yanjin / Lyrah (Druid), Lechner (Shadow Seeker), Long (War Monk).
- Each pair has an empty marker SID_[e]FW_job_<class>＋<class> on both classes (dismounted rows too). The markers took over 23 of the 32 unused SID_FW_cls_* rows, so no
  skill number changed (highest still 4095); 9 of those rows are left. Lyrah's dragon-form part has no class marker and is as before.
- Tahonia's running strike (AssetTable, main + Timeskip option) also for The Eternal.
- Twin Tomes: black and white magic uses x2, and both types usable. p1rec/twin_tomes_code.py (bak_twintomes/; 521 words; after the other code scripts, then
  skill_limit_code.py): where the game reads a class's weapon value, black / white magic counts as 0 (usable) for Nydine while the class has her marker. In practice: black
  magic in The Cavalier. Checked in a small interpreter (882 cases, registers kept), no other IPS word changed, second run identical. Set up needed.
- Read in code: magic-use multipliers don't add up, the highest counts (0x85E9A0). Twin Tomes and Supply Line say so. In The Avatar (x3) Supply Line's x2 adds nothing.
- Not checked: Nydine's black magic animation on The Cavalier's mount; whether hub training offers her black magic there (0x94FF3C is not changed); whether Talimun's
  "durability cost 0" also saves magic uses.
- package.sh not run for this entry.
