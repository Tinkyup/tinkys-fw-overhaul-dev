# New unit checklist

Everything a regular recruit has in the 1.2 game files. `XXX` is the unit's 3-letter voice code (Person 識別子), `N` its name in the tables.
Check a unit with `native12/unit_audit.py --units XXX`. It covers the lines marked (auto).

## 1. Unit data

- [ ] Person row: PID, MPID name, voice code, serial number, class list (auto: starting items, learnset)
- [ ] Person overlay rows (Person_P0/P1/P2) changed too: in 1.2 they replace the main row
- [ ] Learnset LID_N: personal ability at Lv 1, 20, 35 and 100 (auto). **Owner approves abilities and learnsets first**
- [ ] Personal growths: the game's own value +10 in all nine stats, HP to Charm (auto). A unit without game growths, or with other values, needs the owner's OK and a line in README.md. Accepted: Nomved +20 (owner, 2026-12-29)
- Not needed: growth list GLID_N and 自動成長適用技能. They are empty for some of the game's own recruits too
- [ ] Class ability SID_FW_ucls_N and hidden SID_[e]FW_ucls_N, with icon and help text (auto: exists)
- [ ] AssetTable: AID row, face info FID_ with the voice code, bath looks テルマエ：, class outfit limits (Costume 衣装制限). FaceSet and AnimSet entries

## 2. Profile and bonds

- [ ] Profile PRF_N: birthday, height, career years 年, scout intro, fast-travel help, facility id, seniors 目上対象 (auto)
- [ ] Profile: title, career 001-010, hobby, likes, dislikes, tastes, theatre moods, gifts
- [ ] Profile rows for Part 2 and Part 3, if the unit is there in those parts
- [ ] Reliance: support list RID_N (auto), at least 5 support bonuses 特殊支援 (auto), bond row
- [ ] Ending: solo ending, display order (auto: row and text)

## 3. World and hub

- [ ] Variable: ファストトラベル_N, 面識_N, PID_N_D, PID_N_R (auto). MS限定_健在_ and エンディング_相手選択_ only do something where a table names them
- [ ] HubDispos placement, Situation row, perch questions PCHQ_N, facility reactions キャラ反応_N (auto)
- [ ] GmapEvent 待機会話: parent row keyed by the voice code, child rows for each MID_Gmap_Fix and MID_Gmap_Banquet line (auto: linked). A row in GmapEvent_P2 (Jurah, Smyrnos, Anna) replaces the main one
- [ ] Tutorial_P2 加入_N tip (auto), Timeline permission strings
- [ ] JobIntro.bin: cast rows for the title screen demo, built by jobintro_table.py (auto)
- [ ] Scout row and scene, recruit switch in Reward (MATID_Reward_FW_Recruit_NN) with its text

## 4. Texts: USen, the same in EUen, CNzh

- [ ] Name (MPID), class ability and personal ability names and help
- [ ] Scout, ScoutInfo, Roster, LikesDislikes, GiftReaction, System_Facility help (auto)
- [ ] Arena_Train, Bird, Classchange, Levelup (Min, Max, Skill), Meal, Serve, Stage_Act, Stage_Watch, Thermae (auto)
- [ ] Die (DIE and RETREAT), Gmap_CaptureAnimal, Gmap_Explore, Gmap_Wait, Ending (auto)
- [ ] Month chats LG_1_M02-M12, LG_2_M01-M04, LG_3_M02-M06 for the months after the unit joins (auto lists all)

## 5. Voice: EN and JP

- [ ] Every clip has all of: a cue in the sound bank, an entry in V_EN.bin / V_JP.bin, and an .opus and .lips file
- [ ] Every voiced line plays something. Lookup order: the line's reference, then V_EN_<line> if that name is listed, then PartVoice.
      A listed name without a file blocks PartVoice, so give it a file (unit_gaps_voice.py), or set a reference (auto)
- [ ] Battle clips V_EN_AV_XXX0_: Attack_L/H/LF/HF, Critical, Damage_L/H/D, Dodge, Select_A/B/C, WinN, WinP, Cheer, Strategy, Thanks (auto)
- [ ] A unit with a dragon form: its FID_ row names a second voice (Mar2, Lyr2, Nom2) with 30 clips per language
- [ ] The _Senior versions of Cheer, Strategy_Join and Thanks (auto)
- [ ] 40 reaction clips V_EN_PTV_XXX0_01-40. With fewer, lines may only name the numbers that exist (auto)
- [ ] Defeat, retreat, level-up, skill level-up and class change recordings, or a reference to another clip (auto)

## 6. Dungeon encounter assist (Link)

- [ ] Call and Call_Senior: played by the unit that asks for help (auto)
- [ ] Response and Response_Senior: played by the partner (auto)
- [ ] No recordings: add the unit to the substitution table (routine 0x1919DC4), which plays Strategy_Join and Thanks.
      This only works if those two clips have audio files. A code change needs Obelisk Set up afterwards
- [ ] Unit has its own recordings: add it to OWN in link_voice.py and give it Call / Response cues, or they are never heard
- [ ] Reliance 連携掛合 named calls, for pairs that have recorded names (optional)

## 7. Optional: not every regular recruit has these

- [ ] Support conversations C/B/A/S and the S camera, paired endings, "one lost" ending
- [ ] Facility pair lines, looks five years later, horse check rows

## 8. Before it ships

- [ ] unit_audit.py shows no gap that is not explained in CHANGES.md
- [ ] Heard in game, EN and JP: battle, assist as caller and as partner, level-up, defeat, and one hub activity
- [ ] Saves updated if loadouts changed, CHANGES.md entry written
