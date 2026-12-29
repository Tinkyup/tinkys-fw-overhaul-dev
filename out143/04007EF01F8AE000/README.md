# Tinky's FW Overhaul

**Version: 2.0.5**

### New in 2.0.5

- Change Look is available under Assign in Inventory and on the class change and exam screens. Use the class screen for a live 3D preview. Outfits and headgear leave your inventory and stats alone.
- Four extra outfits use unit colours. Bow quivers and Gladius sheaths follow the weapon grip colour.
- Jurah, Smyrnos, Aurora, Mars, Credna and Kalla gain personal abilities and discounts on their own blessings. Each can invoke their own blessing for free once per map.
- This pack still targets game update 131072. It includes selected features from 1.2.

### New in 2.0.4

- Added goodies.

### New in 2.0.3

- Fixed Protect hiding other units on the map when Simple Animations is on. Full combat scenes still hide bystanders during the block.

### New in 2.0.2

- Equip multiple rings, staves, wands and other accessories together. Equipping another shield still replaces the first. Inventory capacity stays the same.
- Dual Wield preserves both attack choices through Fortuna’s rewind. If the stored pair is incomplete, normal Attack remains available without a free follow-up.
- Backstab skips monster, siege and other enemy-only weapons. Regular loot drops are unchanged.
- Lind and Lyrah gain Burst immunity. Lind’s hair sits closer to his cape when mounted.
- Added voice reactions for Eshmel’s idle observations and repaired missing audio for perch questions. Restored dialogue reactions for Churness, Chiara and Orpheus.

### New in 2.0.1

- Lind joins with **Monoceros Nero**. His recruitment requirements are listed below.
- Nero has Paired Magic-Sight, Paired Miracle and Canto. At maximum bond, Nero adds 10 percentage points each to Strength and Magic growth and 5 to Luck growth.
- Look for Nero at **Oleance Plains**, **Desert Escapeway** and **Daimos Plateau**. Each has a 10% chance of Nero, 80% Wild Horse and 10% of the original rare mount.
- In Part 3, Cai sells Nero for 15,000 gold on Monday, Wednesday, Friday and Sunday. Enable Mount Deeds for purchases.
- Back up existing saves before upgrading. Lind expands the support roster from 89 to 90. This ZIP does not migrate old save files.

An overhaul of classes, skills, recruitment and difficulty for Fire Emblem Fortune's Weave. Dozens of story characters become recruitable, all eight Flame Lords join as main lords in Part 3, and enemies scale with your army.

This file describes the mod **compared with the unmodified base game**. "Base" in the tables means the base game. Not everything listed here has been tested in game; `CHANGES.md`, the technical log, says what has and what hasn't.

---

## Installation

The title ID folder is `04007EF01F8AE000`.

1. Copy the whole `04007EF01F8AE000` folder into your mod directory:
   - **Emulator:** the game's mod folder (right-click the game → Open Mod Data Location). Each subfolder appears as a separate mod you can turn on or off.
   - **Console (Atmosphère):** for data changes, put `Mods/romfs` at `atmosphere/contents/04007EF01F8AE000/romfs`. For code patches, put each patch folder's `exefs/*.ips` file in `atmosphere/exefs_patches/<any folder name>/`.
2. **`Mods`** is the main mod and is required. Keep its `exefs` and `romfs` together.
3. Keep **`Enemy Levels Whole Army`** and **`Enemy Copies Not Deployable`** on too: this file assumes both.
4. Every other folder is optional (see *Optional folders*).
5. Code patches only work with the game build matching the `.ips` file name (`DB93B0125F48…`).

**Saves:** a separate save pack has a Lv 50 army in every chapter-start save and the clear data. You don't need it to play the mod.

---

## New Boons of Salvation

These are added to the Boons of Salvation menu at the Obelisk.

| Boon | Cost | What it does |
|---|---|---|
| **Original Difficulty** | Free | ON gives you the base game's enemies: no HP bonus, no added class skills or boss skills, base growths and caps of 99, base AI, base dungeon patrols, and base-size skirmishes. Off by default. Your own units keep the mod's changes. Applies from the next map. |
| **Growth Method** | Free | Use Left, Right or Confirm to cycle Fixed, Mixed (default vanilla rules) and Random (fresh game RNG seed per level). Remove any old FixedGrowths folder before setup. |
| **Enemy Level Bonus** | Free | Extra levels for enemies on Hard, from +0 to +20 (Left / Right or A to change). **It is +5 until you change it**, also with Original Difficulty ON. The base game adds no levels on Hard; for that, set it to +0 or switch it OFF. |
| **Enemy HP x1.5** | Free | Enemies on Hard have 1.5 times their HP. **It is on until you turn it off**: buy it, then switch it OFF. It does nothing while Original Difficulty is ON. Applies from the next map. |
| **No Level Cap** | 10000 karma shards | Your units can level past 99, up to 255. |
| **Elite Enemies** | 1000 karma shards | Stronger enemies for New Game+. See *New Game+*. |
| **Clear Data Carry-Over** | Free | Characters join with their record from your clear data. See *New Game+*. |
| **Recruit: \<name\>** | Free | One switch for each of 32 added recruits, Lind and Nomved included. OFF makes that unit Not Recruitable and removes the Dagsion spot this mod gave them. |

---

## Classes and stats

- **Class growth bonuses** are raised so that every class of a tier has the same total (HP to Cha):

  | Tier | Base | Mod |
  |---|---|---|
  | Beginner and Intermediate | 0 to 50 | 60 |
  | Advanced (and Charioteer) | 25 to 90 | 80 |
  | Dancer, Blacksmith, Caladrius, Elephant Rider | 60 to 90 | 100 |
  | Master | 35 to 90 | 100 |
  | Divine | 95 to 120 | 140 |

- **Unit growths:** nearly every playable unit has +10 in every growth rate. Fortuna, Maria, Solel, Lyrah and Orpheus have growths of their own.
- **Stat caps** are 255 instead of 99.
- **Bonuses from items and abilities** can add up to 99 to a stat instead of 10.
- **Class growth paths:** three classes get a skill like Elephant Rider's Path, which raises growths from level 45.
  - *Caladrius's Path:* HP+5, Str+10, Mag+15, Spd+10, Res+10. It replaces Caladrius's Combat Arts +1.
  - *Dancer's Path:* Dex+10, Spd+15, Lck+10, Cha+15.
  - *Blacksmith's Path:* HP+5, Str+15, Mag+15, Dex+15.
- **Nimble Avo +10** is a new class skill of Shadow Seeker and Trickster.
- **Weapon types classes can newly use:**
  - White magic: Caladrius, Badhbh Cath, Blacksmith, Dancer, The Apsara, The Cavalier.
  - Black magic: Dancer, The Eternal.
  - Swords: Valkyrium. Lances: Battlemaster.
  - Gauntlets: Badhbh Cath. While mounted, only ranged ones (Qiankun Circle, Windfire Rings, Salamander, Cerberus), with their own pegasus animations.
- **Class unlocks:** 19 classes don't need their story unlock and aren't hidden by route: Ranger, Dancer, Guardian, Blacksmith, Cataphract, Troubadour, Caladrius, Dragoon, Elephant Rider, Swordmaster, High Savant, Bow Knight, Trickster, War Monk, Awakened, Great Knight, Seere, Valkyrium and Badhbh Cath. Master classes still open in Part 3 (earlier in New Game+).
- **Squads** hold up to 12 units instead of 8.

### Experience

- **Catch-up EXP:** +20% per level a unit is below its foe, up to 500% (base: +10%, up to 300%).
- **Low-level units** get 300% EXP at Lv 1, falling to 100% at Lv 21 (base: 150% at Lv 1, 100% at about Lv 11).
- **Early chapters** don't stop units above a set level from gaining EXP.
- **Late recruits:** units that are auto-levelled when they join get full growths (base: 70% or 80%). Late recruits gain at least 2 stats per level-up, like everyone else.

---

## Class commands

New in 2.0.0. Each class path gets its own command in the unit menu.

| Command | Classes | What it does |
|---|---|---|
| **Riposte Stance** | Sword classes (e.g. Swordmaster, Shido, The Blade) | Until the unit's next phase, it takes half damage and gets Avo +10 and Crit +10. |
| **War Cry** | Axe classes (e.g. Battlemaster, The Eternal) | Foes within 2 spaces get Atk -5 and Spd -25% until the unit's next phase, and they go after the unit. One War Cry per army each turn. |
| **Duel** | Fist classes (e.g. War Monk)<br>Bertrand and Gladius in all classes | Mark an adjacent foe. It and the unit can only attack each other until one falls. Hit, Crit and Avo +5 per turn, enemy phases included. |
| **Protect** | Armored classes (e.g. Great Knight, Castle Knight, Cataphract, Guardian, Sentinel), The Trident | Pick an adjacent ally. Until your next phase, the unit steps in and takes the hits aimed at that ally, at half damage. |
| **Aim** | Bow classes (e.g. Sniper, Bow Adept, Bow Knight, Forest Knight) | Hit +10 and one random effect on the unit's next attack: effective damage (25%), Immobilize (50%) or halved Spd (25%). Lost if the unit is hit first. |
| **Channel** | Black magic classes (e.g. Druid, Ovate, Valkyrium, Troubadour, The Avatar), Badhbh Cath | Mag x2 for the unit's next magic attack. That attack uses 5 times as many tome uses. |
| **Pray** | White magic classes (e.g. Seere, Wiseman, The Avatar), The Trident<br>Ultand in all classes | Restores 30 HP to allies within 2 spaces and doubles their Ddg through their next combat. |
| **Repair** | Blacksmith; Credna in any class except while mounted or flying | Restores 10 uses to an adjacent ally's equipped weapon (not magic). |
| **Energize** | Awakened | Moves up to 5 uses from the unit's equipped magic to an adjacent ally's equipped magic (up to its max). The ally must have magic equipped; the two tomes don't need to match. |
| **Dance** | Dancer | Now a command of its own in the unit menu. |
| **Backstab** | Rogue, Ranger, Shadow Seeker, Trickster<br>Maxim in all classes | The unit fades out on the map and foes can't target it. It fades in as combat begins. Its next attack is a guaranteed critical hit, halves the foe's Spd on hit, and takes the foe's weapon on a kill. |
| **Soar** | Wing Soldier, Celestial Trooper, Badhbh Cath | The unit flies high. Foes can't target it until its next phase, and it can't counter meanwhile. |
| **Rev Up** | Armored Ornius Rider, Bardinger, Orichaldia, The Cavalier, Light Cavalry | Spd x1.25 and Mov +1 until the unit attacks. That attack gets Atk +1 for each space moved that turn. |
| **Bau Cry** | Dragoon, Bau Lord | Confusion (no counterattacks) on foes in a cone in front of the unit. Trigger % = Str. |
| **Dual Wield** | Caladrius, High Savant | Choose a weapon and an attack spell in either order, or two different attack spells. The unit uses them in order on its next attack. After a weapon pick, weapons are greyed out. |

Backstab, Rev Up and Dual Wield last until the unit attacks with them, and can't be used again before that.

---

## Skills

- **Unique class abilities:** every unit has one of its own, tied to one class. For 73 units it also works in a paired class (Anatolia and Eshmel: two), such as Battlemaster and The Eternal or Druid and The Avatar. It is active only in those classes, and its description names the one the unit is in. Examples:
  - Halvin, Battlemaster / The Eternal, *Tumbler's Exit:* move 3 after combat; a kill grants Crit+20 for the next combat.
  - Tahonia, Battlemaster / The Eternal, *Coiled Strike:* counter at any range (Str %); criticals deal +12 damage.
  - Nydine, Caladrius / The Cavalier, *Twin Tomes:* guaranteed to hit (Mag %); can use black and white magic, with twice the uses (doesn't stack with the class's own).
  - Fortuna, The Apsara, *Time Slip:* attacks first in the enemy's phase; follow-ups come before the counter.
- **Prestige abilities:** 90 units learn a stronger version of their own ability at Lv 100. It replaces the lower versions and needs the No Level Cap boon. Example: Buccar's *Prestige Duty* halves the damage allies within 2 spaces take, and Buccar takes the other half.
- **Trigger rates follow stats.** Most abilities with a fixed chance in the base game use a stat instead:

  | Ability | Base | Mod |
  |---|---|---|
  | Diadems | 3% to 25% | Lck ÷ 2 |
  | Evasion / Evasion+ | 3% / 5% | 20% / 30% |
  | Aegis / Pavise | 20% | Res / Def |
  | Counterflurry | 20% | Dex |
  | Go No Sen / Sen No Sen | 25% | Str / Dex |
  | Strength, Dexterity, Luck, Defense and Magic Fend | half the stat | the full stat |

  The trigger gems (Wander, Bolt, Scourge, Miracle and so on) work the same way.
- **Weapon proficiency skills** are about twice as strong. For example, the levels that gave Hit +3 / +5 / +7 / +10 give +5 / +10 / +15 / +20, and the "faire" skills give Atk+5 instead of +3.
- **44 class mastery skills** are stronger. For example, the Divine skills give +15 instead of +10, and Countershot triggers at 75% instead of 50%.
- **Wider support skills:** skills that helped adjacent allies reach 2 spaces, and versions that reached 2 reach 3. The three stances (Patch-Up, Brave-Assist, Caretaker) add 1 more space.
- **Great Sniper Evasion** works from 2 spaces away instead of 3.
- **Bath effects** are three times as strong for flat bonuses.
- **Qi Mastery** gives Avo+20 instead of +40.
- **Personal skills:**
  - Added or replaced: Anna's *Sleight of Hand*, Jurah's *Frozen Mirror*, Kalla's *Huntress's Grace*, Credna's *Divine Hurdle* and others.
  - Improved: Dante's *Stage Directions*, Guzran's *Top Form*, Majide's *Fear Nothing*, Maxim's *Blink of an Eye* and others.
  - Mars's *Warrior's Eyes* also gives swords Rng+1.
  - Many units get upgraded versions, which replace the earlier one instead of stacking.
- **Story abilities and bonds:** units have an always-on ability drawn from their backstory, and many have a bond with another unit (for example Peter and Cai, Olympia and Leda, Maxim and Bertrand).
- **Mars's dragon form:** once per map, when he is below a third of his HP at the start or end of a phase, he becomes his dragon for 3 turns with his own stats.
- **Buccar's *Bulwark Stance*:** a new combat art. Until his next phase he takes 20% damage when attacked.
- **Defensive stances:** a unit in Defense, Resist or Bulwark Stance holds a guarding pose on the map until the effect ends.
- **Eshmel, Hong Hua and Troy** also learn skills at ranks D and C in skill types that start at B or A in the base game.
- **Diego** has a third personal ability, *Pinpoint Arrow*: with a bow, the foe's Avo is halved during combat. If he hits, it stays halved for everyone until his next phase.
- **Theodora's** *Direct Hit* also gives Hit +30 / +40 / +50, rolled separately from the damage (Str %).
- **Where you see them:** the Stats page and Abilities menu show up to 3 personal and 4 class abilities (base: 1 and 3). Added abilities have their own icons and text in English and Chinese.

### Flame Lords

- **Blaze Arts** that the base game unlocks through the story are learned by level, all by Lv 35. Dietrich still needs the Ink-Black Wen for his.
- **Anatolia's Dragon Strikes** are more accurate, and her and Eshmel's arts work outside their story chapters. Eshmel's *Light of Salvation* reaches 4 spaces instead of 2.
- **Overblaze** adds a boost at any HP, on top of the usual +3 to all stats. It ends when the unit leaves Overblaze:

  | Lord | Bonus |
  |---|---|
  | Cai | Mag ×1.5, Spd ×1.5 |
  | Theodora | Str ×1.5, Def ×1.5 |
  | Bertrand | Str ×1.5, Hit +50 |
  | Orchel | Mag ×1.5, Hit +50 |
  | Leda | Cha ×1.5, Avo +50 |
  | Talimun | Mag ×1.5, Lck ×1.5 |
  | Anatolia | Mag ×1.5, Res ×1.5 |
  | Dietrich | Dex ×1.5, Spd ×1.5 |

- **Guaranteed hits in Overblaze:** Anatolia's Dragon Strikes and the attacking Blaze Arts of Cai and Orchel can't miss.
- **In Overblaze**, these eight lords ignore the foe's Underworld Boon and Offset Curse.
- **Leda's summoned beast:** its claw has Mt 24, Hit 100, Crit 25 (base: 12, 85, 10) and Giant Slalom has Mt 24 (base: 14). It still lasts 3 turns.
- **Anatolia's summons** (Sandstorm Battalion, Hulking Help) have better weapons.
- **Summons match their summoner:** Str to Res add up to 80% of the summoner's current total with gear for Sandstorm Battalion and Drowned Legion, and 100% for Hulking Help and Leda's beast. HP scales along.

---

## Recruitment

### Who you can recruit in Part 1

Talk to them in Dagsion. They join at Lv 1, usually in a starting class; the gods, Fortuna, Eishet, Solel and Lyrah come in their divine class.

| Requirement | Units |
|---|---|
| Renown 10 | Hong Hua, Troy, Creek, Nathan, Tahonia, Anna, Klapka, Aswan, Long, Gilchris, Lechner, Shenlo, Churness, Chiara, Baozi, Dyan, Cleobulus, Myson |
| Renown 10, after Eishet joins | Yanjin |
| Renown 10 and Voice Log No. 006 | Orpheus |
| Renown 11 | Cai, Dietrich, Leda, Talimun, Orchel, Anatolia, Centurio, Gladius (as Cruaidín; on Bertrand's route from chapter 12), Nomved (in the temple from the Grand Festival) |
| Renown 12 | Theodora, Fortuna, Maria (Mahna), Mars, Smyrnos, Jurah, Kalla, Credna |
| Renown 12 and support level 3 | Eishet |
| Renown 12 and support level 5 | Eshmel |
| Solel's Permission (from Anna's paralogue) | Bertrand, Castor, Aurora |
| New Game+ only | Solel, Lyrah |
| Part 3, New Game+ only | Lind, near the Dagsion weapon shop |

- **When:** most added recruits walk around Dagsion from the Grand Festival (1 March 1449).
- **The gods** can be recruited after an audience in their temple: Mars on Tuesday, Smyrnos on Wednesday (from 8 May), Jurah on Thursday, Kalla on Friday, Credna on Saturday, and all of them on Sunday. Credna has no audiences in the base game.
- **Castor and Bertrand** are in their cells. The sewer and the underground arena are open on every route.
- **Orpheus** left six Voice Logs, one in each Grand Megalith dungeon, in front of the Megalith chamber door. They appear in order: Katarina, Hannibal, Hypatia, Cassiopeia, Ptolemaios, Magellan. Bring him the last one.
- **Starting this mod on an existing save:** the story opens recruiting for each character only once, in February-March of Part 1. If your save is past that, turn on `Recruit Without Story Switch`.

### What the added units do

- **Maria:** a Dancer with her own songs, which can be followed by an attack (*Improvised Encore*).
- **Long:** a gauntlet fighter. *Qi Gong* makes his follow-up magical, *Reversing Palm* inflicts Str/Mag Shift, and he has his own self-healing spell.
- **Eishet:** dark magic and axes, healing from the damage she deals. New spells: *Drowned Legion* (summons three mummies) and *Abyssal Vigor* (Str+8).
- **Yanjin:** a dark mage who hardens after combat and can survive lethal damage. Next to each other, Yanjin gets Avo+50 and Eishet Prt/Rsl+10.
- **Gilchris:** *Royal Guard* can halve damage for him and allies within 2 spaces (Def %). *King's Order* lets allies within 2 spaces act again, once per map.
- **Lechner:** gains Mov with each kill, slows foes he hits and can move after combat. Cursed weapons don't fill his Blaze gauge and he can't Burst.
- **Shenlo:** a fist fighter who knows all eight Kunlun spells, two of which the base game never hands out.
- **Churness and Chiara:** twins who get Hit and Avo beside each other and beside allies.
- **Baozi:** stops foes from following up when he attacks first, and can halve their Def.
- **Dyan:** attacks first with Hit+20 and Crit+10, and lowers Spd with swords.
- **Orpheus:** Def/Res ×1.5 for himself and allies within 5 spaces, and he may act again after healing. After he acts, miasma within 2 spaces of him disappears.
- **Cleobulus:** a mage who gives allies within 2 spaces Mag+5. **Myson** lowers the Hit of foes within 2 spaces and can halve damage.
- **Gladius:** *Blows, Not Words* (Lv 20 and 35) gives Avo and Crit when the foe attacks first. He has bonds with Bertrand and Mars.
- **Nomved:** a Bishop with a Healing Staff. *Stillness* gives Res+10% and Avo+15 at or above half HP, its Prestige version Def+10%, Res+20% and Avo+25 at any HP. *Rite of Mercy* (Lv 20 and 35) makes his healing magic also restore 10% / 20% of the ally's max HP. As Wiseman or The Avatar his healing magic gets Rng+1 and allies within 2 spaces get Res+8%. *Father's Blessing:* within 2 spaces of Ninae he gets Avo+15 and his healing magic restores +10 HP, and Ninae gets Atk+4 and Prt/Rsl+5. He has bonds with Ninae, Orchel, Diego, Loretta and Credna.
- **Solel:** lances and white magic. He survives a lethal hit at 1 HP (if he had 2 or more), restores HP every turn, gives allies within 2 spaces Hit/Avo+10, and can learn to halve the foe's Hit. After he acts, miasma within 2 spaces of him disappears.
- **Lyrah:** dark magic that can confuse foes.
  - *Dragon form:* once per map, a lethal hit leaves her at 1 HP, and she then becomes a dragon with full HP for 3 turns.
  - *Beckoning:* makes a non-boss foe fight for you under AI control for 3 turns, then it vanishes like a summon. It also vanishes if Lyrah falls. One foe at a time.

### Clearing miasma in battle

- **Purifying Water** (500 gold, Dagsion's item shop in Part 3): any unit can use it. When that unit's action ends, miasma within 2 spaces disappears.
- **Solel** and **Orpheus** do the same after every action.
- The help text of Blaze Arts and gambits that clear miasma says so (English and Chinese).

### Life with the added units

- They have gifts, likes and dislikes, bonds, dining, bath, theatre and monthly talks, in English and Chinese. Lines use clips of their own voices where the game has any; Churness and Chiara are silent.
- The **Gifts** command's help box lists that person's favorite gifts and dislikes (English and Chinese). When space runs out, a favorite is left out.
- 26 units that have no ending in the base game get one. The gods use the game's own unused texts.
- **Bonaventure** opens his drill menu when you talk to him in Parts 1 and 3 (needs `Drills In Every Part`).
- **Perch:** the added units react to Eshmel's song with a voice clip and an expression.

### Part 3

- **Lind** can be recruited in Dagsion during free time with a cleared route and both **Elite Enemies** and **Clear Data Carry-Over** on. He joins at Lv 1 as a High Savant with Angela, a Magic Staff and Monoceros Nero. The boons control the offer. Switching them off later does not dismiss him.
- Lind has the standard +10 percentage points to all nine personal growths. Return Blade adds 15% of Magic to sword attacks and 15% of Strength to magic attacks. The bonus rises to 20% at Lv 35 and 25% at Lv 100. Prestige also restores 20% of damage dealt as HP.
- At Lv 20 Lind learns Last Rites, an equippable skill granting Hit +15 and Crit +10 against wounded foes. At Lv 35, Last Rites+ grants the same bonus independently against poisoned foes. Both effects stack for Hit +30 and Crit +20. As a High Savant, Grave Vigil lets him strike first when able to counter below half HP and raises Diadem of Revival's activation rate from half his Luck to his full Luck while below half HP.

- **All eight Flame Lords** join as main lords; you don't have to clear each lord's route first.
- The gods, Anna, Maria and the other added recruits carry over from the clear data like normal recruits.
- Flame Lords and their retainers never turn hostile.
- Units keep their own mounts when the story moves them in or out of the army, including in the Dagda battle.

---

## Enemies and difficulty

**Original Difficulty** turns the enemy changes off, with two exceptions: levels on story maps and in skirmishes still follow your army (up to 99), and the Enemy Level Bonus still counts. The changes under *Battle setup* are about your side and always apply.

- **Levels follow your army.** The base game also uses the average of your 10 highest-level units, but holds it inside a range for each chapter. The mod removes that range.
  - Side stories, strongman duels, skirmishes and every dungeon visit scale as well.
  - Enemies can go past level 99, up to 255.
- **HP ×1.5 on Hard** (up to 255), only while Original Difficulty is OFF. The Enemy HP x1.5 boon turns it off. Normal has no HP bonus, like the base game. Characters who can join your army don't get it.
- **Growths:** enemies have the base game's growths, with three exceptions: generic Shadow Seekers have Spd 35 (base: 55), and the Balor dragon and the Underworld Pillar have growths (base: none).
- **Class skills:** enemies in intermediate classes get one extra skill and those in higher classes two, by class (for example Counterflurry and Dexterity Fend for Swordmasters).
- **Evasion** triggers at a flat 10% for enemies.
- **Hard bosses:** every chapter boss has one extra skill that fits their class.
- **Potions:** Generals, Commanders and bosses carry one healing item and drink it at 74% HP or less. It isn't dropped.
- **Smarter AI:**
  - 119 enemies use the combat art of their weapon, their battalion's gambit or their healing staff.
  - Every general and commander who fights on foot (the enemies marked with a medal) leads a battalion.
  - Most enemies that wait for you to come in reach also move out from turn 4. Bosses and guards stay.
  - Thief and pegasus-type enemies go for your weakest unit.
- **Skirmishes** have 10 enemies (base: 4 to 6).
- **Dungeon patrols** always have 5 enemies of mixed types (base: 1 to 5, often all alike). Story hordes and the prologue dungeon stay as they are.

### Battle setup

- **Skirmishes:** you deploy 8 units (base: 6).
- **Story maps:** maps with deployment spots have 4 more, and large units have large spots in Parts 1 and 2 and in side stories.
- **Guest copies of your characters** take your own unit's class, level, stats, items and skills if that character is in your army. EXP and items they gain aren't passed back.
- **No double deployment:** if a character's enemy version is on the map, you can't deploy your own copy until the battle ends.

---

## New Game+

The game counts as New Game+ while **Elite Enemies** and **Clear Data Carry-Over** are both ON and your clear data holds a cleared route. Elite Enemies itself only needs the cleared route.

**In New Game+:**
- Solel (at the Summit) and Lyrah (in the eastern streets) can be recruited from chapter 1. Before the route's recruiting day this needs `Recruit Without Story Switch`.
- Master and divine classes and their exams are open in Parts 1 and 2, and exams have no level requirement.
- The Dagsion certification vendor sells every license from the start.
- Part 2: the exam and reclass menus show the Master and Divine rows, and a license seller with unlimited stock stands beside the exam proctor in the war camp (chapters 2 to 4) and in Megaera (chapter 1).
- The Flame Lords have their Blaze relics from the start, except Dietrich, who gets his from the story.

**Elite Enemies:**
- **Stats match your team.** At the start of turn 1, every enemy's Str-to-Res total is matched to the average of the units you deployed, gear included, and HP scales with it: 100% of it for named enemies, generals and bosses, 90% for every other enemy, monsters included. Monsters are only ever raised, and the Underworld Pillar is left alone. Map level offsets and the Enemy Level Bonus count on top. Reinforcements, skirmishes, dungeons and command battles are matched too. An enemy that leads a battalion also has its Charm matched to your team's average Charm by the same percentages.
- **Guests match too:** a guest below that average is raised to it, never lowered.
- **Classes:** at least intermediate from Lv 20, advanced from Lv 35, master from Lv 45. Named characters with their own level list keep their class.
- **Weapons:** bronze from Lv 5, iron 15, Da Mina 30, silver 40, then silver +1 / +2 / +3 at 50 / 55 / 60. Unique weapons and drops stay.
- **Skills:** one more at Lv 50, 75 and 99, by role:

  | Role | Lv 50 | Lv 75 | Lv 99 |
  |---|---|---|---|
  | Foot fighters | Str +3 | Pursuit Defense | Relentless Pursuit |
  | Armour | Def +5 | Strength Fend | Pavise |
  | Archers | Hit +20 | Countershot | Great Sniper Evasion (named enemies only, never Shadow Seekers) |
  | Mages | Mag +2 | Magic Fend | Counterflurry |
  | Priests and healers | Res +5 | Magic Fend | Aegis |
  | Cavalry and fliers | Spd +3 | Crit Defense | Narrow Defense |
  | Monsters | Max HP +10 | Defense Fend | none |

  Dungeon encounters and enemy groups on the world map get the same classes, weapons and skills.

- **Rival copies:** enemy versions of your characters use that character's best record from your clear data.
- **Bosses** have one more HP stock and drop their main weapon unless it is unique.
- **Karma shards:** ×20 after each story chapter (20 becomes 400), and 400 for a paralogue (base: none).

**Clear Data Carry-Over:** in Parts 1 and 2, when a character joins your side, they take their highest-level record from any cleared route (level, stats, skills, class, items), if it is higher. Guest copies do too. Characters already in your army aren't changed.

**The clear data itself** (always on):
- Units keep their items, mount and battalion in it. In the base game each is left with a single weapon.
- Beating the game also records your Part 3 army, which the base game never does.

---

## Shops and items

- **Smyrnos's Channels** use the average of Str and Mag, and half of the damage is physical, half magical. *Thoron Gauntlet* is still fully magical and gets Atk+1 for every 5 Mag (max +20).
- **Arc weapons are effective against undead:** Smoldering Sword, Star Spear, Shining Spear, Dagda's Club, Credna's Mallet, Idah's Bow, Kalla's Bow, Smyrnos's Channels and Windfire Rings, forged versions included.
- **Forged weapons last longer:** 20% to 100% more durability, depending on the forge level.
- **Ugo's Bow** weighs 10 instead of 50.
- **Dagsion shops** also sell Da Mina weapons (from chapter 9), the Da Mina Shield (10), and the Magic Staff and Healing Staff (11). Outside New Game+, the certification vendor sells 5 Master Licenses per chapter from chapter 10.
- **Stat juices:** the Dagsion drinks stand trades ingredients for ten juices that raise a stat permanently.
- **Paralogues** also give a lord's weapon: Cai, Theodora, Leda, Bertrand, Talimun and Orchel.
- **Anna** brings an Elephant Rider certification when she joins.
- **Da Mina Smithy Box** can give any gear in the game, enemy-only relics included. So can the new **Chaos Loot Crate**, sold by Talimun and Anna in Part 3.
- **Cai's route:** the desert and the checkpoints closed to Cai in Part 1 are open. Their renown and side-quest requirements still apply.
- **Part 3 sellers:** once they are in your army, these units trade at the Summit on some days and wherever they wander on the others. Anna is always at her shop, Credna sells in the temple, and Fortuna trades at the perch.

  | Unit | Sells | Needs folder |
  |---|---|---|
  | Cai | Mounts | `Mount Deeds` |
  | Theodora | Battalions | `Battalion Contracts` |
  | Dietrich | Hidden combat arts for Magic Echo Shards; 100 shards for a gift | `Authority Manuals`, `Echo Bundles` |
  | Tialla | Authority arts, for books | `Authority Manuals` |
  | Anatolia | Salamander, Cerberus, Kunlun magic and qi skills, for ingredients | `Authority Manuals` |
  | Fortuna | 50 karma shards for a gift | `Echo Bundles` |
  | Orchel | Orichalcum and other rare metals, for Magic Echo Shards | |
  | Fabio | Dark tomes | |
  | Talimun | Crates | |
  | Credna | Forging metals | |
  | Esmeralda, Majide, Mu, Leda | Fish, meat, plants, leaves | |
  | Anna | Stat boosters, rings, amulets, gems and manuals, changing daily | |

---

## Looks

- **Change Look** saves choices per unit. Up and Down select Accessories, Extra or Basic. Left and Right cycle choices. Changing Basic clears Extra. Press A to review, then A to apply. B goes back or cancels.
  - Alternate looks: Benditz without his eyepatch, Tahonia's body double, Majide with a cloak, Shenlo as the Herald of Death, Bertrand as King of Brezarant, and Orchel unmasked.
  - Until you press it, units show their Part 1-2 look in Parts 1-2 and their Part 3 look in Part 3. Lyrah always shows as Lyrah unless you pick Raksha.
- **Class previews:** the 3D preview also shows master and divine classes in Parts 1 and 2.
- **Unit colours:** weapon grips, the front of the Iron, Da Mina and Silver Shields, and the divine classes' armour follow the unit's colours. The main cloth and dark armour of the divine classes take the secondary colour, accents the primary or third colour, and the paint under the glowing lines the primary; gold and bronze parts keep theirs.
- **Capes** are worn in every mounted class and rest on the mount.
- **Rider outfits:** most units with a skirt, train, long coat or wide trousers have a rider version of their normal outfit, so it doesn't go through the mount. Belts, armor and ornaments at the hips stay; the cloth below is shorter, over riding trousers or the outfit's own legwear. A few have only a shorter cape. It shows by itself in every mounted class, flying ones included, and stays on when the unit dismounts in battle. The Outfit button's options stay the same. In the hub, dungeons and scenes the outfits look as before.
- **Animations:** Ludia and Creek use the Bardinger lance stance as Orichaldia, and Yanjin keeps the Diviner motions as The Avatar.

---

## Tutorials

- **Skip Part 1 tutorials**: the first tutorial of a Part 1 chapter asks "Skip this chapter's tutorials?". Choose Yes to go straight to the chapter's free time. You still get what the skipped tutorials give: gold, items, quests and their rewards, recruits, and the world-map commands they unlock. Choose No to play them as normal; some tutorials later in the chapter then ask "Skip the tutorial?" on their own.
  - Dietrich, chapter 4: renown, the Blade Clash map tutorial, scouting (Yang Jie joins; you get the Rustic Ghosh) and Boost Combat Arts (Magic Echo Shards).
  - Dietrich, chapter 5: Training (300 gold), the Certification Exam (Beginner License; reclassing opens), and the bounty board: "Dread Warrior Challenge: Borges" is accepted and completed at once, so there is no Nigria Mine trip. Dietrich still learns Hidden Soulrend from it.
  - Dietrich, chapter 6: the Vandahl Trading Company and the Explore map tutorial. Chapter 7: Teach Secrets.
  - Cai, chapter 3: renown, "Lost Hair Clip" (accepted and completed at once, no Nigria Mine trip), the map tutorials and scouting (Guzran joins; you get the Mature Ghosh).
  - Cai, chapter 4: the Vandahl Trading Company, the Explore map tutorial, and the lesson intro at the start of free time.
  - Cai, chapter 5: the stable, the lure and capture map tutorial (you still get the Goby Leftovers; nothing is captured for you), Training and the Certification Exam.
  - Cai, chapter 6: the field: "Vegetables for Saramis Guests" is accepted and you get the Leftover Coffee Berries. Nothing is planted for you.
  - Theodora, chapter 4: Training and the Certification Exam. The battalion tutorial then skips its talks, but you still get the Novice Hunters, assign them and fight the battle.
  - Theodora, chapter 5: "Send Supplies: Caltrop Flowers" (you get the 5 Caltrop Flowers, and they are handed in at the start of free time), the Explore and Dispatch map tutorial (the Priest Trainees still join), "Send Supplies: White Trout" accepted, and scouting (Sofia joins now; you get the Saraminian Sweets).
  - Theodora, chapter 6: the Vandahl Trading Company and the recruiting map tutorial (the Rookie Soldiers join). Chapter 7: the barracks intro at the start of free time.
  - Leda, chapter 4: scouting (Catania joins now; you get the Red-Rose Bouquet), "Dance at the Tavern" (completed at once), "Dance for Yaaman" accepted, and the show and Explore map tutorials.
  - Leda, chapter 5: Training and the Certification Exam. Chapter 6: the Vandahl Trading Company.
  - Chapters with only one tutorial (Dietrich 7, Theodora 7, Leda 6) ask "Skip the tutorial?" instead.
  - With Yes, the world map still opens for a moment so that new places and routes appear. Skipped tutorials are not added to the Tutorials menu.

---

## Optional folders

Each of these is a separate folder that you can turn on or off. "Instead of" compares with the base game.

| Folder | What it does |
|---|---|
| `Enemy Levels Whole Army` | Enemy levels scale with your army everywhere and update live. **Keep this on.** |
| `Enemy Copies Not Deployable` | Units whose enemy copy is on the map can't be deployed until the battle ends. **Keep this on.** |
| `7 Blessings` | You can choose up to 7 god blessings instead of 4. |
| `Mounts Battalions Any Route` | Mounts and battalions work on every route, not only Cai's and Theodora's. |
| `9 Squads Part 3` | 9 squads in Part 3. |
| `Build Str per 4` | Build = Str ÷ 4. |
| `Blaze Never Banned` | Blaze is never banned. |
| `Gentler Burst for Normal Units` | Units that can't Overblaze lose 20/40/60% max HP from Burst instead of 30/60/90%. |
| `Outfit Unlock` | Unlocks outfit changes. |
| `World Map Move 5` | Base world-map movement is 5 per turn instead of 3. |
| `Bladering Power Boost` | Blade power pool is 200 and recharges 25 per turn. |
| `More Idle Events` | World-map idle events happen 40% of the time instead of 15%. |
| `Better Exploration Finds` | Exploration results: Perfect 40%, Good 55%, Bad 5% instead of 5 / 70 / 25. |
| `Bath Success 50` | The bath's success roll is 50% instead of 10%. |
| `Better Training Odds` | Training result weights: best 50, good 35, normal 15 instead of 10 / 30 / 60. |
| `More Skirmishes` | Up to 80 enemy forces can appear on the world map instead of 50. |
| `Recruit Without Story Switch` | **Needed for saves past February-March of Part 1.** Recruiting doesn't wait for the story's one-time switch for each character. Side effect: a lord's own retainers, whom the story normally blocks until they join by themselves, can be recruited early if you meet their other requirements. |
| `Cheaper Merges` | Unit merge cost is 100 instead of 300. |
| `Boons Not Gated` | Boons of Salvation don't need a number of game clears, in the menu and when buying. |
| `Boons Double Bonus` | Every Boon of Salvation level gives twice its listed bonus, and the menu shows the doubled number. |
| `Prologue Original Levels` | Hong Hua and Troy join at their original levels (40 and 45) during the prologue; when recruited in Part 1 they still join at level 1. Only affects a playthrough from before they join. |
| `Part 3 Trio From Clear Data` | When Part 3 begins, Eshmel, Hong Hua and Troy take over their record from the Part 2 clear data (levels, stats, learned skills, class, items, mount/battalion), using the game's own clear-data merge. Only if a record for them exists in one of the eight route rosters; otherwise nothing happens. Runs once, at the change into Part 3. |
| `Mount Deeds` | Needed for Cai's mount shop (Part 3, wealthy district). A mount deed bought from Cai turns into a new mount in your stable instead of going to the convoy. Without this folder the deeds are just items that do nothing. |
| `Battalion Contracts` | Needed for Theodora's battalion shop (Part 3, wealthy district). A contract bought from Theodora turns into that battalion in your army's battalion list instead of going to the convoy. Without this folder the contracts are just items that do nothing. Can be used together with `Mount Deeds`. |
| `Authority Manuals` | Needed for Tialla's manuals (Part 3). Lets a unit use a manual to learn its authority art for good, the same way the game's dark-magic tomes teach a spell. Without this folder the manuals are greyed out. |
| `Echo Bundles` | Needed for Dietrich's and Fortuna's gift trades. A seller line can only hand over one item, so those lines hand over a carrier item; this patch turns it into what it stands for at purchase: 100 Magic Echo Shards (Dietrich) or 50 karma shards (Fortuna at the perch). It also makes a Magic Echo Rock or Stone bought from a seller become its shards. Without the folder the carrier stays in the bag. |
| `Crates Roll When Opened` | Optional. In the base game a crate's content is decided when you obtain the crate, so reloading never changes it. With this folder the content is rolled at the moment the crate is opened, so saving before opening and reloading gives a new roll. Applies to every crate. |
| `Drills In Every Part` | Needed for Bonaventure's menu in Parts 1 and 3. The base game greys Training Drills and Group Drills out outside Part 2; this removes that Part check for those two, and leaves Group Service out of the menu outside Part 2. Part 2 is unchanged. |
| `Drill Level Formula` | Optional. Training Drills target level becomes the average of the 3 highest unit levels (rounded down), clamped 1-99, instead of (average of the top 12) - 2. Applies wherever drills are run, Part 2 included. |
| `Cavalier Horse Glow Follows Colors` | The Cavalier's horse armour and rider armour glow in the unit's primary colour instead of the fixed green, and so do their dissolve edges. |
| `Divine Glow Follows Colors` | The glowing particles, the armour glow, the dissolve edge and the critical-attack effects of the divine classes take the unit's primary colour instead of the fixed green. |
| `Screen Space Reflections` | Optional graphics patch. The base game uses screen space reflections only in some scenes (32 battle maps, 13 Dagsion and hub scenes, 7 others). This turns them on in every scene; scenes that had none use a reflection distance of 100 (the game's own scenes use 50-150). It also turns on the water reflections the game has but never draws. Costs performance; remove the folder if a scene looks wrong or slows down. |
| `Faster Renown` | Every Renown gain is doubled (losses are not). |
| `Better Gifts` | Gifts give twice the support points. Can be used together with `Supports x2`. |
| `Supports x2` | Supports build twice as fast: every support gain is doubled (losses are not doubled). |

---

## Known caveats

- In the Part 0 map SC00_05, Eshmel summons Cai, Dietrich, Leda and Theodora as enemies no matter what. Because of that, those four can't be deployed in that map.
- Stats above 99 may not fit the status screen's two-digit boxes.
- Cutscenes are untouched, except for Maria's.
- The mod includes the `skill_limit` patch (up to 32768 skills). Don't install the separate `skill_limit` mod next to it: the two overwrite each other's code.

## Credits

- `skill_limit` patch (skill limit 4096 to 32768), licensed under GPL-3.0: see `Licenses/skill_limit GPL-3.0.txt`. Its source and the changes made for this mod are in this project's GitHub repository, `p1rec/skill_limit/` and `p1rec/skill_limit_code.py`.
