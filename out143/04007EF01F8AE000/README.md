# Tinky's FW Overhaul

**Version: 1.9.3** · previous release: 1.9.2

An overhaul of classes, skills, recruitment and difficulty for Fire Emblem Fortune's Weave. Maria becomes playable, many story characters can be recruited, all eight Flame Lords join in Part 3, and enemies scale with your army.

Changes marked *(untested)* have not been checked in game yet. `CHANGES.md` has the full technical log: every table, field and code address that was changed.

---

## Installation

The title ID folder is `04007EF01F8AE000`.

1. Copy the whole `04007EF01F8AE000` folder into your mod directory:
   - **Emulator:** the game's mod folder (right-click the game → Open Mod Data Location). Each subfolder appears as a separate mod you can turn on or off.
   - **Console (Atmosphère):** for data changes, put `Mods/romfs` at `atmosphere/contents/04007EF01F8AE000/romfs`. For code patches, put each patch folder's `exefs/*.ips` file in `atmosphere/exefs_patches/<any folder name>/`.
2. **`Mods`** is the main mod (game data and text) and is required.
3. Every other folder is an **optional code or data patch**. Turn them on or off as you like (see *Optional patches* below).
   - The two **required code patches** are `Enemy Levels Whole Army` and `Enemy Copies Not Deployable`. Keep them on to get the behavior described in this file.
4. Code patches only work with the game build matching the `.ips` file name (`DB93B0125F48…`).

**Switch (Boon of Salvation):** one version for everything. A free switch sits in the Boons of Salvation menu at the Obelisk, right after Clear Data Carry-Over. Get it once (0 karma shards), then turn it on or off whenever you like. Changes apply from the next map or scene. Outfits are chosen per unit with the outfit button instead (see below).
- **Original Difficulty:** enemies as in the base game: no Hard stat bonuses, no enemy class skills, no extra skill for Hard bosses, base-size skirmish forces and maps, and none of the enemy AI changes below. Enemies also go back to the base game's growth rates and their level and stat caps of 99; your units' growth rates stay the mod's. Off (default): everything under *Enemies and difficulty*.

If you used an earlier version, delete its `Timeskip looks in Part 1`, `Hard Enemies +10 Levels`, `Perch Voices`, `Class Abilities Follow Class`, `Keep Own Mount` and `Dining Invite Anyone` folders (the last four are now part of the main patch).

**Saves:** a separate save pack has a Lv 50 army in every chapter-start save and the clear data. You don't need it to play the mod.

---

## Classes and growth

- **Dismounted classes** have the same growth rates as their mounted versions.
- **Charioteer** growths are raised to 80. **Priest's** growth total is lowered to 60.
- **Class growth paths:** like Elephant Rider's Path, three classes gain growth from level 45: *Caladrius's Path* (HP+5, Str+10, Mag+15, Spd+10, Res+10), *Dancer's Path* (Dex+10, Spd+15, Lck+10, Cha+15) and *Blacksmith's Path* (HP+5, Str+15, Mag+15, Dex+15). Caladrius no longer has Combat Arts +1 *(untested)*.
- **Every class is a default class** for every unit. Units keep their default outfit in every class unless you pick another look with the outfit button.
- **Class abilities:** every unit has its own unique class ability, shown under the class category, for its signature class (the class it has in the save pack). Each combines two mechanics picked for that character, e.g. Halvin as Battlemaster *Tumbler's Exit* (move 3 after combat; a kill grants Crit+20 for the next combat), Fortuna as The Apsara *Time Slip* (attacks first on enemy phase; follows up before the counter), Anatolia as Awakened *Meridian Flame* (extra Blaze Gauge when attacking; Avo aura). It stops working if the unit changes class *(untested)*.
- **White magic** can be used by Caladrius, Badhbh Cath, Blacksmith and The Cavalier. **Dancer** can use black magic. Badhbh Cath can also use gauntlets and Valkyrium swords.
- **Mounted gauntlets:** a mounted Badhbh Cath can only equip ranged gauntlets (Qiankun Circle, Windfire Rings, Salamander, Cerberus) and attacks with the pegasus throw (rings) or the infantry gun-shooting motion spliced onto the pegasus rider (Salamander, Cerberus, Breidablik; the Salamander/Breidablik crit has her leap off the saddle and flip) *(untested)*.
- **Stat caps** are raised from 99 to 255 for playable units and for enemies.
- **Build** comes from Str ÷ 4 instead of Str ÷ 5 (code patch, `Build Str per 4`).
- **Class abilities follow the class:** each unit's unique class ability is taken off the unit while it is in another class and comes back when it returns to its designated class *(experimental)*.

## Skills

- **Class masteries:** 44 mastery skills are buffed. All proficiency-level abilities are buffed too.
- **Wider range:** skills that used to affect adjacent allies now reach 2 spaces.
- **New or changed personal skills**, including:
  - Anna's *Sleight of Hand*;
  - Jurah's *Frozen Mirror*;
  - Kalla's *Huntress's Grace* (her own version of Great Sniper Evasion);
  - Credna's *Divine Hurdle* (her own version of Hurdle);
  - Mars's ranged sword;
  - Dante's *Stage Directions*;
  - Guzran's *Top Form* and *Unkillable*;
  - Majide's *Fear Nothing*;
  - Maxim's *Blink of an Eye*;
  - Orchel's *Devotee*.
- **68 hidden story skills:**
  - always-on perks drawn from each character's backstory;
  - two-way partner bonuses (for example Peter–Cai, Olympia–Leda and Maxim–Bertrand);
  - skills with a trigger flash when they fire.
- **Personal skill upgrades:** they replace the base skill instead of stacking, and the stat bonus cap is raised.
- **Flame Lords' Blaze Arts:**
  - Story-only arts are learned by level, all by Lv 35.
  - Anatolia's Dragon Strike line and Eshmel's arts work outside their story chapters.
- **Overblaze below 50% HP** gives an extra boost on top of the usual +3 to all stats *(untested)*:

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

- **Overblaze also cancels the enemy's Underworld Boon and Offset Curse** *(untested)*.
- **Summon spells** are stronger *(untested)*: the three Titanis of Sandstorm Battalion, the large Titanis of Hulking Help and the three mummies of Eishet's Drowned Legion have their own bases and growths and a stronger weapon (Mt 15 / 24 / 12, with Crit).
- **Leda's summoned beast** is much stronger *(untested)*:
  - its stats and growths are much higher;
  - its claw has Mt 24, Hit 100 and Crit 25;
  - Giant Slalom has Mt 24.
- **Text:** English and Chinese text and icons for every new skill.

## Units and recruitment

- **Maria** is a playable Dancer with her own songs, learnset, abilities (*Moonlit Refrain*, *Improvised Encore*) and look.
- **Fortuna** is a gold recruit.
- **Long** is recruitable (Dagsion, Tuesdays, Renown 10): a gauntlet fighter with *Qi Gong*, *Reversing Palm* and his own self-healing spell *(untested)*.
- **Eishet** (The Eternal) and **Yanjin** (The Avatar) are recruitable (Dagsion, Thursdays, Renown 10). Both use dark magic; Eishet also has two new dark spells (*Drowned Legion* summons three mummies, *Abyssal Vigor* gives herself Str+8). While the two stand next to each other Yanjin gets Avo+50 and Eishet Prt/Rsl+10 *(untested)*.
- **Gilchris** (Great Knight) and **Lechner** (The Calamity) are recruitable (Dagsion, Mondays, Renown 10). Gilchris halves damage with an ally next to him and can order an adjacent ally to act again once per map; Lechner gains Mov with every foe he defeats, slows foes he hits and can move after combat. Squads hold up to 12 units. The Cavalier's armour plates, on the rider and the horse, now take the unit's secondary colour.
- **Shenlo** (Awakened; Tuesdays), **Churness** (Shadow Seeker) and **Chiara** (Bow Adept; both Saturdays) are recruitable in Dagsion at Renown 10. Shenlo fights with fists and knows all eight Kunlun spells; the twins get Hit / Avo beside each other and beside allies. **Cleobulus** now joins as a Druid and **Myson** as a Dancer, each with a personal skill and a Lv 20 / Lv 35 skill *(untested)*.
- **Baozi** (War Monk; Saturdays), **Dyan** (Shadow Seeker; Tuesdays) and **Orpheus** (Wiseman; every day from the Grand Festival until he joins) are recruitable in Dagsion at Renown 10. Baozi fights best alone and stops foes from following up; Dyan strikes first with Hit / Crit and gains Crit with an ally near; Orpheus holds firm on the enemy's turn and may act again after healing. Orpheus has no voice.
- **Gladius** is recruitable in Part 1 as Cruaidín (Dagsion, Wednesdays, Renown 11; on Bertrand's route from chapter 12). He joins at level 1 as Shido; his class ability *Gladiator's Finish* works in Swordmaster. He learns *Blows, Not Words* at Lv 20 (if the foe attacks first: Avo+20, Crit+10) and *Blows, Not Words+* at Lv 35 (Avo+30, Crit+20, Atk+5), and has hidden bonds with Bertrand (*Same Teacher*: within 2 spaces, Gladius Crit+20, Bertrand Hit+20 Avo+10) and Mars (*Giant Hunters*: Gladius Def ×1.5, Mars Str ×1.5). Stat caps 255. Part 1-2 monthly talks and his reaction voice clips *(untested)*.
- The added recruits join at level 1 in the starting class of their own default list: Yanjin, Shenlo, Cleobulus and Myson as Shaman; Gilchris as Soldier; Lechner as Hunter; Churness and Chiara as Hunter; Baozi and Dyan as Gladiator; Orpheus as Diviner; Eishet stays The Eternal. Each one's class ability switches on when they reach the class named in its description.
- Recruits that used to join with Silver +3 weapons (Gilchris, Churness, Chiara, Baozi, Dyan, Orpheus) now join with iron ones. Eishet, Shenlo and Lechner keep their own unique weapons.
- **Orpheus** is in his data form in Dagsion until he joins: he walks Dagsion from his own spot every day and is no longer put at the random free-roam spots before joining; after joining he has his normal look, as in battles and menus *(untested)*. He is searching for Anatolia. He left six **Voice Logs** (No. 001-006), one glowing pickup spot on the path in front of the Megalith chamber door in each Grand Megalith dungeon, appearing in order (each one only after the previous log has been picked up): Katarina 001, Hannibal 002, Hypatia 003, Cassiopeia 004, Ptolemaios 005, Magellan 006. Each log's description is one step of his search. He joins when you bring him No. 006; the game's recruit table can only ask for one kind of item.
- **Eishet** needs Renown 12 and support level 3. **Yanjin** only shows up in Dagsion, and can only be recruited, once Eishet has joined.
- **Solel** (The Trident) and **Lyrah** (The Avatar) are **NG+ only**: they appear in Part 1 Dagsion only while both the Elite Enemies and Clear Data Carry-Over boons are on and your clear data holds a route clear, and are recruited by talking to them. Their recruit check reads the same NG+ test, so they cannot be recruited in a first playthrough. Lyrah is her own character in the game data, separate from the story's Raksha, so she keeps her name, unmasked look, profile and likes in Part 1, and the story's Raksha and her scenes are the game's own again. With NG+ on, both can be recruited from chapter 1 (renown, the recruiting date and meeting them first are not required; before the route's recruiting day the folder "Recruit Without Story Switch" is needed). Solel stands at the Summit, in front of the two guards who block the way on, Lyrah in the eastern streets in her own unmasked look *(untested)*.
  - **Solel:** Diadem of the Augur (game); personal *Divine Protection* (at 2+ HP, a lethal hit leaves him at 1 HP); Dagda's dragon ability *Overflowing Soul* (restores HP at the start of his phase); personal *Herald of the Games* (Hit+10, Avo+10 to allies within 2 spaces); *Divine Awakening* (Str/Mag/Dex/Spd/Lck/Def/Res +5) learned at Lv 1 and equippable; Augury / Augury+ at Lv 20 / 35 (halves the foe's Hit, Lck ÷ 2 / Lck); class ability *Imperial Decree* in The Trident (attacks first on the enemy's turn at Lck ÷ 2, Res+3 to allies within 2 spaces); Learn set: lance arts, a full white-magic pool from Heal to Warp, Aura and Thanatos.
  - **Lyrah:** personal Diadem of the Fanatic (game); Puppet Strings / Puppet Strings+ at Lv 20 / 35 (a magical hit inflicts Confusion, Cha ÷ 2 / Cha); class ability *Beckoner's Embrace* in The Avatar (full HP after defeating a foe and Def/Res Shift on a magical hit, both Cha ÷ 2); hidden *Raksha's Veil* (half damage when attacked at Cha, Mag+4, Res+4); *dragon form*: once per map, a hit that would defeat her leaves her at 1 HP, and at the end of that phase she becomes her dragon with full HP, her own stats and a breath attack (Mt 20, range 1-2) for 3 of her turns. Learn set: the strongest black magic (Bolganone, Banshee Θ, Luna Λ, Ice Blade, Death Γ, Excalibur, Sagittae, Thoron, Bolting, Agnea's Arrow, Fimbulvetr Night, Drowned Legion), no Kunlun magic. Her unique spell *Beckoning* (black magic rank 9; clone of Berserk: Hit 60, range 1-10, 1 use) marks a foe; when the phase ends or the next one begins, a marked non-boss foe joins the ally (green) army under AI control. Casting uses Berserk's spell effect. After 3 turns it takes lethal damage at the start of its own phase (the game's own Poison-type damage, so the normal defeat should play); if it survives that, it is removed from the map (no animation) at the next Player Phase start. Only one beckoned unit at a time *(untested)*.
  - Supports: Solel with Fortuna, Anna, Eshmel and all the gods; Lyrah with Dietrich, Mahna, Baozi, Eishet, Hong Hua, Shenlo and Yanjin. Every line family has text in English and Chinese, with short voice clips from their own story lines.
- **Recruits added in an update:** the story switches each character to "can be recruited" only once, early in Part 1 (February-March). A save already past that point shows characters added later as Not Recruitable. Turn on the `Recruit Without Story Switch` code patch to fix that.
- **Endings for every added unit** *(untested)*: the epilogue now has an ending for each of the 26 units this mod made recruitable that the base game left out (its own recruits, the gods, Solel, Fortuna, Lyrah, Mahna, Anna, Castor, Cleobulus, Myson, Gladius). The gods use the base game's own unused texts; the others are new, in English and Chinese.
- **Hub life for every added unit:** Cleobulus, Myson, Fortuna, Castor, Maria, Long, the gods, Aurora, Anna, Klapka, Tahonia and Gladius have their own Dagsion spot and schedule, facility lines (dining, bath, theatre, tasks), gift reactions, likes and dislikes, and defeat / retreat lines, written to match the game's own recruits *(untested)*. Cleobulus keeps his village days (Ribeira, Fina, Kassite) and is in Dagsion otherwise; Myson travels with him.
- **Monthly talk for every added unit:** all 29 added units have a camp chat in every month of Parts 1-3 (Eshmel: Parts 1-2), written from each character's own story dialogue, with a portrait expression and a short voice clip on every line. Exceptions: Churness, Chiara and Orpheus have no usable voice in the game, so their lines are silent *(untested)*.
- **Growths** of every added unit are the game's own value +10.
- **No Level Cap boon** *(untested)*: a new Boon of Salvation, `No Level Cap` (10000 karma shards), listed above the recruit switches. Buy it and units keep leveling past 99, up to level 255. Switch it OFF to go back to the level 99 cap.
- **Elite Enemies boon (New Game+)** *(untested)*: a Boon of Salvation, `Elite Enemies` (1000 karma shards), listed after `No Level Cap`. Bought and ON, and only when your clear data holds at least one route clear, story-map enemies (bosses included) get better as their level rises:
  - **Class:** at least intermediate from Lv 20, advanced from Lv 35, master from Lv 45, along the game's own enemy class paths for their weapon (e.g. a sword Warrior becomes Swordfighter, Shidou, then Swordmaster). Never lowered, never divine, never a new mount. Named characters with their own level list keep their class (it already rises with level).
  - **Weapons:** bronze from Lv 5, iron 15, Da Mina 30, silver 40, then silver +1 / +2 / +3 at Lv 50 / 55 / 60 (throwing weapons: Short Axe, Sagaris; Short Spear, Slend Spear; tomes: Bolganone and the like at 30). Monster attacks follow the game's own bronze / iron / silver steps. Unique and special weapons and dropped items are not changed.
  - **Rival copies:** enemy versions of your characters (enemy Cai on Theodora's route, Leda's team in the festival bout, Bertrand and so on, on story maps and in encounter fights) take that character's best record from your clear data: its stats, items and skills, and its class when that class is not of a lower tier than the copy's own (in Part 3 they keep their own class). They keep their own boss role, and if the map wants them higher than your record, they get the extra levels' worth of stats on top. Their items are not dropped. Not in the prologue.
  - **Skills by level:** enemies (bosses included) gain one skill at Lv 50, a second at Lv 75 and a third at Lv 99, by role: foot fighters Str +3 / Pursuit Defense / Relentless Pursuit; armour Def +5 / Strength Fend / Pavise; archers Hit +20 / Countershot / Great Sniper Evasion (named enemies only, never Shadow Seekers); mages Mag +2 / Magic Fend / Counterflurry; priests and healers Res +5 / Magic Fend / Aegis; cavalry and fliers Spd +3 / Crit Defense / Narrow Defense; monsters Max HP +10 / Defense Fend.
  - **Boss HP stock +1:** every boss, and every other named enemy that has HP stock (Part 3 lords, Part 2 commanders, paralogue leaders such as Yasin and Viniquius), has one more HP stock than in the base game (none -> 1, 1 -> 2, 2 -> 3). They also drop their main weapon (boss spoils).
  - **Paralogue karma:** clearing a paralogue gives 400 karma shards (the base game gives none for paralogues).
  - **Boss spoils:** each boss drops its main weapon (the first weapon of its map entry, after the weapon ladder), unless it is a unique weapon.
  - **Karma Bounty:** the karma shards the game gives after each story chapter are x20 (20 -> 400; the late Part 3 chapters 25 / 30 -> 500 / 600), up to the game's 99,999 cap.
  - **Enemy stats match your team** *(untested)*: when a map's first turn starts, every human enemy's Str-to-Res total is set to the average total of the units you deployed (as their status screens show it, gear included). Their HP and stats all scale by the same factor, so each class keeps its strengths. A map's level offsets and the `Enemy Level Bonus` boon add (or, for enemies set below your level, take away) that many levels' worth of stats. Reinforcements are matched when they arrive, command-battle enemies to your party. Monsters, and enemies that are the playable character itself, are not matched. Enemy levels follow the plain average level of your top 10 units; class and weapons no longer add levels.
  - **Guests match your team too** *(untested)*: a guest on your side whose stats are below that average is raised to it (never lowered), at the first turn, on arrival and in command battles. Your own units, summons and computer-controlled allies on maps are not changed.
- **Enemy Level Bonus boon** *(untested)*: a free Boon of Salvation, `Enemy Level Bonus`, listed after `Original Difficulty`. It sets the extra levels Hard enemies get (the base game gives Hard enemies no extra levels): press Left / Right (or A) on it to change it by 1, from +0 to +20 (A wraps from +20 back to +0). Until you change it, it stays at +5. Switched OFF it is +0. Its levels raise the enemy's shown level and give the stats of that many level-ups; it also reaches units the game leaves out of difficulty changes (such as wild monsters), in story maps, skirmishes and dungeons. It works the same with Original Difficulty on or off, and applies to enemies placed after the change (restart a map to see it).
- **Clear Data Carry-Over boon** *(untested)*: a Boon of Salvation, `Clear Data Carry-Over` (free), listed after `Elite Enemies`; it replaces the old optional code folder of the same name (delete that folder if you installed it). Bought and ON: in Parts 1 and 2, whenever the game makes a new unit of a character for your side (the route's starting lord, units placed on a chapter's map, story joins and recruits in Dagsion), that unit takes the character's recorded unit from a route clear (level, stats, skills, class, items) if the record is higher level. Every route clear is searched (the Part 3 clear included) and the unit's highest-level record is used. Guest copies of a character on a map or in a command battle (for example Castor in Cai's early maps and in Cai's early command battle) take that character's record too. They keep the abilities and combat arts they had equipped in the clear data (the game would otherwise pick them automatically; this part is always on and also applies to the game's own clear-data joins). Characters already in your army are not changed. Uses the game's own clear-data join and merge. Untested.
- **No EXP lock in early chapters:** the early chapters of each route set a level cap that stopped any unit above it from gaining EXP. It is switched off.
- **Recruit switches** *(untested)*: the Boons of Salvation menu has a `Recruit: <name>` line for 30 of the units this mod makes recruitable (its own recruits, the gods, Hong Hua, Troy, Eshmel, Centurio, Tahonia, Mahna, Anna, Klapka, Aswan, Gladius). Receive it (free) and switch it OFF: the unit shows as Not Recruitable and loses the Dagsion spot this mod gave them; anyone the base game already places in Part 1 stays where the base game puts them. ON or untouched means they can be recruited as usual. The choice is stored with your boons, so it carries across routes.
- **Part 1 recruiting:** talk to lords, gods and other story characters in Dagsion to recruit them.
  - The units with a `Recruit: <name>` switch walk around Dagsion from the opening of the Grand Festival (1 March 1449), not from February, and a unit whose switch is OFF does not appear in Dagsion at all, neither at its own spot nor at the random free-roam spots, until it is in your army *(untested)*. Mahna and Ganshin's own spots keep their old timing (no free condition slot; Ganshin already waits for Eishet to join).
  - Gods wait at their temples: Mars, Smyrnos, Jurah and Kalla are recruited inside, on their throne (on audience days the audience is held there instead); Credna stands outside her temple on Saturdays until her throne opens on 28 September 1449; Aurora stays at her own spots. Castor and Bertrand are in their cells.
  - The sewer and the underground arena are open on every route.
  - Gifts, bonds, dining, the bath and the theatre work for the new recruits.
- **All 8 Flame Lords join as main lords in Part 3.** Gods, Anna and Maria carry over into Part 3 like normal recruits.
- **Recruits join:**
  - at Lv 1 with their original (earliest) weapon ranks, in their original class with their original items;
  - gods and Fortuna come in their god class with their signature gear.
- **Part 3 Dagsion:** Mars, Smyrnos, Jurah, Credna and Kalla stand at their own fixed spots; the other added recruits roam *(untested)*.
- **Paralogues** give each lord's personal weapon (Cai, Theodora, Leda, Bertrand, Talimun, Orchel) *(untested)*.
- **Supports** build at the normal speed by default; the optional `Supports x2` folder doubles it.
- **Anna** brings an Elephant Rider certification when she joins and switches on the War Elephant unlock flag *(untested)*. She can be recruited and gifted in Part 1 (Dagsion, Fridays, Renown 10).
- **Other fixes:**
  - The late-recruit level-up penalty is removed.
  - Supports work again.
- **Scripted guests** *(untested)*: when a story map puts a guest copy of a character on your side and that character is in your army, the copy takes your unit's class, level, stats, items and skills as the map starts. If the character isn't in your army, the guest copy fights as in the base game. The copy keeps its identity, so the map's own events (talks, scripted moves, defeat conditions) still work; EXP and items it gains in that map are not passed back to your unit. Covers every route's story maps and the non-map encounter fights (command battles: their starting guests, team lists and script-added guests); not the prologue.
- **Lords and retainers** never appear as hostile.
- **No duplicate deployments:** if an army unit's enemy version actually spawns on the map (for example Castor on Cai's route), you can't deploy that unit. It becomes available again after the battle *(code patch, untested)*.

- **Master Licenses:** the Dagsion certification vendor sells 5 Master Licenses in Part 1 (from chapter 10), back to 5 every chapter *(untested)*.
- **Clear data keeps your units' gear** *(untested)*: at the end of Part 2 the game used to send every unit's items to the convoy and hand each one a single weapon (Da Mina +1 and the like) *before* writing the clear data, so the clear data only held that weapon. Now the clear data is written first, with each unit's items, mount and battalion, and units that got a record keep their items instead of handing them in, so nothing is duplicated (units the game never records still hand in). The battalions the game lent you at the start of Part 2 are still returned, right after the clear data is written. In Part 3, units joining from the clear data keep their recorded items: "Level up and recruit", the flame lords' join before the Dagda battle and their later join prompts only raise level and stats (and the game's own class change), with no automatic-levelling weapon. The game's lord-weapon step still runs for the lords (if their lord weapon is in storage it is moved to them, plus a Concoction; only with at least 2 free item slots). Not changed: those joins can still swap the battalion for the game's automatic-levelling battalion, and a mount is only changed when the unit's class no longer matches its mount type. Routes cleared on earlier versions recorded only the single weapon.
- **Part 3 in the clear data** *(untested)*: when you beat the game, your army (each unit with its items, mount and battalion; no squad numbers) is written into the clear data's Part 3 slot (the game has the slot but never fills it), right before the game returns you to before the final battle and saves the Auto file. Your army is also written there once when Part 3 begins. Carry-Over can then use your Part 3 levels and gear. Clear data from earlier runs is not changed.
- **NG+ classes:** while the NG+ test holds (Elite Enemies and Clear Data Carry-Over boons on, a route clear in your clear data), master and divine classes are opened in Part 1 through the game's own class permission switches *(untested)*.
- **NG+ exams and licenses:** in NG+ certification exams have no level requirement (Ideal Lv 1), master and divine exams are open in Parts 1-2, and the Dagsion vendor sells Beginner, Intermediate, Advanced and Master Licenses from the start. The NG+ state is kept in your save.
- **Catch-up EXP:** a unit below the enemy's level gets +20% EXP per level of difference (up to 500%), and low-level units get up to 300% EXP from their own level (Lv 1), falling to 100% at Lv 21.
- **Shops:** the Dagsion Armory and Item Shop keep every base-game row as it is (bronze and iron on the game's own chapters); new rows at the end add the Da Mina weapons from chapter 9, the Da Mina Shield from chapter 10, and the Magic Staff and Healing Staff from chapter 11 *(untested)*.
- **Bonaventure** opens his drill menu (Training Drills, Group Drills) when you talk to him anywhere in Dagsion, at his own spot, wherever he wanders, or after his March pair talk with Tobias, in Parts 1 and 3 *(untested)*. Outside Part 2 the drills need the `Drills In Every Part` folder.
- **Top crates:** the Da Mina Crate and Da Mina Smithy Box can give any gear in the game, including enemy-only relics *(untested)*.
- **Own mounts kept:** the flame lords enter the Part 3 Dagda battle on the mount they had equipped, with its support, instead of the class default. A unit that leaves the army or comes back keeps its mount, and the mount stays theirs in the party's mount list; swapping or removing a mount in the stable and changing class work as in the base game.
- **Dining:** the dining menu also lists army units the game normally leaves out because they are in its separate "away" group *(experimental)*.

## Enemies and difficulty

- **Enemy levels follow your army:**
  - Story battles and skirmishes in every part use the average of your 10 highest-level units.
  - Dungeon encounters follow it too on every visit: the average of your 10 highest-level units plus the dungeon's own small bonus (+0 to +5), instead of a fixed level outside the story visits. With Original Difficulty ON, dungeons keep the game's levels.
  - They update as your army changes, and the world map shows the real level *(code patch, untested)*.
- **Smarter enemies** *(untested)*: enemies now use the combat art of the weapon they carry (Killing Edge, Longbow, Levin Sword and the rest), enemies with a battalion use its gambit (and their arts), and staff carriers heal their allies. 119 enemies across 38 maps; no new skills or items were handed out.
- **Enemies no longer wait forever** *(untested)*: on story and side-story maps, enemies that held position until you came in reach now also move out from turn 4, like the game already does on some maps (bosses, guards, escaping and area-locked enemies keep their orders).
- **Enemies grow like your units** *(untested)*: generic enemies (anyone without their own growth rates: soldiers, monsters, guests) grow at a total of 300 to 400 (monsters 400 to 500) across HP to Res, in their class's own spread, plus the class bonus. The total follows the class: base classes 300, first promotions 350, top and unique classes 400; small monsters 400, flying monsters and dragons 450, large monsters 500 (Balor's dragon 500, the Underworld Pillar 400). Before, the game's generic tables totalled about 260-300, so high-level enemies stayed weak (e.g. Lv 53 sea monsters). Named enemies use the base game's growth rates; characters you can field are not changed. The SL_01 wolves keep their designed growths.
- **Enemy level cap** *(untested)*: enemies can go past level 99, up to 255, with or without the No Level Cap boon. Your units still follow the boon.
- **Captains carry potions** *(untested)*: every General, Commander and boss carries one healing item that scales with the story (Vulnerary early in Part 1, Concoction later in Part 1 and in Part 2, Elixir late in Part 3; Commanders one step up) and drinks it at 74% HP or less. It is not dropped.
- **Hard bosses:** every chapter boss gets one extra skill on Hard that fits their class (e.g. Relentless Pursuit for swordsmen, Great Sniper Evasion for archers) *(untested)*.
- **Hard difficulty:**
  - enemies get HP ×1.5 (other stats are not multiplied); extra levels come from the `Enemy Level Bonus` boon (+5 unless you set it; raises the shown level and the stats);
  - the hidden Hit +30 is removed.
- **Strongman duels and side stories** scale with your army too.

## Tutorials

- **Skip Part 1 tutorials** *(untested)*: the first tutorial of a Part 1 chapter asks "Skip this chapter's tutorials?". Choose Yes to go straight to the chapter's free time. You still get what the skipped tutorials give: gold, items, quests and their rewards, recruits, and the world-map commands they unlock. Choose No to play them as normal; some tutorials later in the chapter then ask "Skip the tutorial?" on their own.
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

## Items and looks

- **Outfit button (class change and exam screens):** each unit cycles through class outfit → own Part 1-2 look → own Part 3 look (for characters who have one) → alternate look (for 6 characters: Benditz without his eyepatch, Tahonia's body double, Majide with her cloak, Shenlo as the Herald of Death, Bertrand as King of Brezarant, and Orchel unmasked in her Part 1 outfit) → back to class outfit. The first press gives the class outfit. Before you press it, and in class outfit, a unit shows its Part 1-2 look (head) in Parts 1-2 and its Part 3 look in Part 3; cutscenes follow the Part the same way. Part 1-2 / Part 3 looks: Eshmel hooded / normal, Gladius as Cruaidín / unmasked, Credna masked / unmasked, Orchel masked in her Part 1 outfit / her Part 3 outfit, Maria in her Part 1 dress / as Martila. Playable Lyrah: class outfit → Raksha → Lyrah; she shows as Lyrah in every Part unless you pick Raksha. The 3D preview now shows master and divine classes in Parts 1-2 too.

- **Items:**
  - Weapons last longer.
  - New item: *Solel's Permission*.
  - In Part 2, lootboxes replace the weapons you used to get each chapter.
- **Weapon handles:** the generic weapons of every tier (Wooden, Bronze, Iron, Da Mina, Silver: swords, lances, axes, bows, gauntlets and shields) take the unit's primary colour on the grip, like the class mounts' armour. 73 more swords, lances, axes, bows and gauntlets with a wrapped grip or shaft do too *(untested)*.
- **Capes on mounts** *(untested)*: capes are worn in every mounted class; the Guardian body's cape uses Eshmel's cloth setup, and the Ornius birds and their armour have fitted colliders so a rider's cape rests on the bird instead of passing through it.
- **Animations:** Ludia and Creek use the Bardinger lance stance as Orichaldia (their capes no longer take the spear); Yanjin keeps his Diviner motions as The Avatar *(untested)*.
- **Character looks:**
  - Eshmel is hooded in Parts 1 and 2 and unhooded in Part 3 (the game's own rule).
  - Eshmel keeps his look when he is recruited without carry-over (he showed as a generic unit with a helmet portrait): he takes your saved avatar look, or the game's own default look if there is none *(untested)*. An Eshmel already saved with the generic look stays that way.
  - Majide always wears his cape.
  - Castor and Maria have fixed looks.
  - Maria uses her own idle poses only with magic or nothing equipped; with a sword, lance, axe, bow or gauntlet, and after a song or dance, she uses the standard idles *(untested)*.
  - Maria's song animation plays with any weapon equipped (it only played with nothing but a moonstone) *(untested)*.
- **Perch:** when Eshmel observes a unit as the bird, units react with a voice clip and an expression. Units without a bird clip of their own (most of the added units) pick one of their own happy voice clips at random each time, the way the game's bird clips work, so their voice and expression vary like everyone else's. The added units also animate while they talk, like the game's own.
- **Maps:** large deployment spots on maps in Parts 1 and 2 and on the side-story maps. Every map with deployment spots also has 4 extra normal spots, each checked against the map's terrain *(untested)*. **Skirmishes** have 8 deployment slots instead of 6 *(untested)*.

---

## Optional patches

Each of these is a separate folder. Turn each one on or off independently.

| Folder | What it does |
|---|---|
| `Enemy Levels Whole Army` | Enemy levels scale with your army everywhere and update live. **Recommended.** |
| `Enemy Copies Not Deployable` | Units whose enemy copy is on the map can't be deployed until the battle ends. **Recommended.** |
| `7 Blessings` | You can choose up to 7 god blessings instead of 4. |
| `Mounts Battalions Any Route` | Mounts and battalions work on every route, not only Cai's and Theodora's. |
| `9 Squads Part 3` | 9 squads in Part 3. |
| `Build Str per 4` | Build = Str ÷ 4. |
| `Blaze Never Banned` | Blaze is never banned. |
| `Gentler Burst for Normal Units` | Units that can't Overblaze lose 20/40/60% max HP from Burst instead of 30/60/90%. |
| `Outfit Unlock` | Unlocks outfit changes (data patch). |
| `World Map Move 5` | Base world-map movement is 5 per turn instead of 3 (code patch). |
| `Bladering Power Boost` | Blade power pool raised to 200 and recharge raised to 25 per turn (one code patch; replaces the two separate Blade Power folders from 1.1). |
| `More Idle Events` | World-map idle events happen 40% of the time instead of 15% (code patch). |
| `Better Exploration Finds` | Exploration results: Perfect 40%, Good 55%, Bad 5% instead of 5 / 70 / 25 (code patch). |
| `Bath Success 50` | The bath's success roll is 50% instead of 10% (code patch). |
| `Better Training Odds` | Training result weights: best 50, good 35, normal 15 instead of 10 / 30 / 60 (code patch). |
| `More Skirmishes` | Up to 80 enemy forces can appear on the world map instead of 50 (code patch). |
| `Recruit Without Story Switch` | **Needed for saves past February-March of Part 1.** Recruiting no longer waits for the story's one-time per-character switch, so characters this mod adds later can be recruited (code patch, untested). Side effect: a lord's own retainers, whom the story normally blocks until they join by themselves, can be recruited early if you meet their other requirements. |
| `Cheaper Merges` | Unit merge cost is 100 instead of 300 (code patch). |
| `Boons Not Gated` | Boons of Salvation no longer need a number of game clears, in the menu and when buying (code patch). |
| `Boons Double Bonus` | Every Boon of Salvation level gives twice its listed bonus, and the menu shows the doubled number (code patch). |
| `Prologue Original Levels` | Hong Hua and Troy join at their original levels (40 and 45) during the prologue; when recruited in Part 1 they still join at level 1 (code patch, experimental). Only affects a playthrough from before they join. |
| `Part 3 Trio From Clear Data` | When Part 3 begins, Eshmel, Hong Hua and Troy take over their record from the Part 2 clear data (levels, stats, learned skills, class, items, mount/battalion), using the game's own clear-data merge. Only if a record for them exists in one of the eight route rosters; otherwise nothing happens. Runs once, at the change into Part 3. Untested. |
| `Mount Deeds` | Needed for Cai's mount shop (Part 3, wealthy district). A mount deed bought from Cai turns into a new mount in your stable instead of going to the convoy. Without this folder the deeds are just items that do nothing. Untested. |
| `Battalion Contracts` | Needed for Theodora's battalion shop (Part 3, wealthy district). A contract bought from Theodora turns into that battalion in your army's battalion list instead of going to the convoy. Without this folder the contracts are just items that do nothing. Can be used together with `Mount Deeds`. Untested. |
| `Authority Manuals` | Needed for Tialla's manuals (Part 3). Lets a unit use a manual to learn its authority art for good, the same way the game's dark-magic tomes teach a spell. Without this folder the manuals are greyed out. Untested. |
| `Echo Bundles` | Needed for Dietrich's and Fortuna's gift trades. A seller line can only hand over one item, so those lines hand over a carrier item; this patch turns it into what it stands for at purchase: 100 Magic Echo Shards (Dietrich) or 50 karma shards (Fortuna at the perch). It also makes a Magic Echo Rock or Stone bought from a seller become its shards. Without the folder the carrier stays in the bag. |
| `Crates Roll When Opened` | Optional. In the base game a crate's content is decided when you obtain the crate, so reloading never changes it. With this folder the content is rolled at the moment the crate is opened, so saving before opening and reloading gives a new roll. Applies to every crate. Untested. |
| `Drills In Every Part` | Needed for Bonaventure's menu in Parts 1 and 3. The base game greys Training Drills and Group Drills out outside Part 2; this removes that Part check for those two, and leaves Group Service out of the menu outside Part 2. Part 2 is unchanged. Untested. |
| `Drill Level Formula` | Optional. Training Drills target level becomes the average of the 3 highest unit levels (rounded down), clamped 1-99, instead of (average of the top 12) - 2. Applies wherever drills are run, Part 2 included. Untested. |
| `Cavalier Horse Glow Follows Colors` | The Cavalier's horse armour glows in the unit's primary colour instead of the fixed green, and its dissolve edge uses the unit's secondary colour. |
| `Screen Space Reflections` | Optional graphics patch. The base game uses screen space reflections only in some scenes (32 battle maps, 13 Dagsion and hub scenes, 7 others). This turns them on in every scene; scenes that had none use a reflection distance of 100 (the game's own scenes use 50-150). It also turns on the water reflections the game has but never draws. Costs performance; remove the folder if a scene looks wrong or slows down. |
| `Supports x2` | Supports build twice as fast: every support gain is doubled (code patch; losses are not doubled). |
| `FixedGrowths` | Every level-up uses fixed growth instead of random growth (see its own README). |

**Stats page, fourth class ability row (experimental):** `Mods` now also contains `exefs` (a code patch) and `romfs/Layout/Common.arc.zst`. The two belong together: they add a fourth row under Class Abilities on the Stats page so a unit's unique class ability no longer covers an equipped ability. Keep both or remove both.

**Three personal ability rows (experimental):** the same two files also give the Stats page three rows under Personal Abilities (a unit's 2nd and 3rd personal-type abilities show there instead of being hidden), and the Abilities menu lists up to three personal abilities. Units with one personal ability look as before on the Abilities menu; on the Stats page the rows below move down two rows. **Hidden abilities** (every unit's own hidden ability and partner bond, merged into one row per unit for bonds) now show in those rows under the personal ability on the Stats page, with their own icon, name and description, in English and Chinese. Overblaze boosts are not listed. Rows are filled in order: personal abilities first, then hidden abilities, up to three rows; a unit with more than three shows the first three. Lechner learns *Blink of an Eye* (Lv 15) as an equippable ability instead of a second personal ability, so his rows show Off the Leash, his bond with Gilchris and Blood Scent; his record in the included saves is updated *(untested)*.


---

## Known caveats

- In the Part 0 map SC00_05, Eshmel summons Cai, Dietrich, Leda and Theodora as enemies no matter what. Because of that, those four can't be deployed in that map.
- Leda's beast still lasts 3 turns.
- Stats above 99 may not fit the status screen's two-digit boxes.
- Cutscenes are untouched, except for Maria's.
- The mod includes the `skill_limit` patch (up to 32768 skills). Don't install the separate `skill_limit` mod next to it: the two overwrite each other's code.

## Credits

- `skill_limit` patch (skill limit 4096 to 32768), licensed under GPL-3.0: see `Licenses/skill_limit GPL-3.0.txt`. Its source and the changes made for this mod are in this project's GitHub repository, `p1rec/skill_limit/` and `p1rec/skill_limit_code.py`.
