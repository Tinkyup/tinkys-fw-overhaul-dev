## Tinky's FW Overhaul 2.0.0 (test build)

A test build of 2.0.0. Compared with 1.9.9g.

### New: class commands
Each class path gets its own command in the unit menu. The README has the full table.
- **Riposte Stance** (sword classes): half damage taken, Avo +10 and Crit +10 until the unit's next phase. The unit holds a guard stance on the map.
- **War Cry** (axe classes): foes within 2 spaces get Atk -5 and Spd -25% and go after the unit. One War Cry per army each turn.
- **Duel** (fist classes): mark an adjacent foe. The two can only attack each other until one falls. Hit, Crit and Avo +5 per turn, enemy phases included. The unit shouts its battle cry.
- **Protect** (armored classes, The Trident): pick an adjacent ally. The unit steps in front of that ally and takes the hits aimed at it at half damage until your next phase, with its own guard scene and a "Blocked!" pop-up. Enemies don't see the guard in advance.
- **Aim** (bow classes): Hit +10 and one random effect on the next attack (effective damage, Immobilize or halved Spd). The unit holds its bow drawn while Aim lasts.
- **Channel** (black magic classes, Badhbh Cath): Mag x2 for the next magic attack, at 5 times the tome uses.
- **Pray** (white magic classes, The Trident): restores 30 HP to allies within 2 spaces and doubles their Ddg through their next combat.
- **Repair** (Blacksmith): restores 10 uses to an adjacent ally's equipped weapon, with a forge hammering animation.
- **Energize** (Awakened): moves up to 5 uses from the unit's equipped magic to an adjacent ally's equipped magic, up to its max. The ally must have magic equipped. The unit pushes a flow of light into the ally.
- **Dance** (Dancer): now a command of its own in the unit menu.
- **Backstab** (Rogue, Ranger, Shadow Seeker, Trickster): the unit vanishes and can't be targeted. Its next attack is a guaranteed critical hit and halves the foe's Spd, and a kill takes the foe's weapon. It reappears in a cloud of smoke.
- **Soar** (Wing Soldier, Celestial Trooper, Badhbh Cath): the unit flies up and can't be targeted (or counter) until its next phase.
- **Rev Up** (Armored Ornius Rider, Bardinger, Orichaldia, The Cavalier, Light Cavalry): Spd x1.25 and Mov +1 until the unit attacks, and that attack gets Atk +1 per space moved. The mount rears up.
- **Bau Cry** (Dragoon, Bau Lord): Confusion on foes in a cone in front of the unit, with a sand blast.
- **Dual Wield** (Caladrius, High Savant): pick a weapon to equip, then a tome. On its next attack the unit strikes with the weapon, then casts the tome.
- Backstab, Rev Up and Dual Wield last until the unit attacks with them and can't be used again before that.

### Other changes
- Credna can use Repair in any class, with the forge hammering, except while mounted or flying.
- Added recruits now join with their own starting items. Before, units such as Maria and Fortuna joined with nothing when scouted.
- Starting gear: Credna brings Credna's Mallet, Orpheus brings Salamander, and Hong Hua also brings a Magic Staff.

### Notes
- Everything from 1.9.9g is included.
- This is a test build. Please report anything that looks wrong.
- ObeliskChamber players: run Set up again.
