## Tinky's FW Overhaul 2.0.0c

### Updated December 16
If you downloaded 2.0.0c earlier, download the ZIP again to get these fixes.

- **Protect** now handles both running animations when the guard arrives. Guards approaching from the left or right leave more room for the ally when an enemy attacks from above or below.
- **Backstab** now records the defeated enemy’s equipped weapon before combat effects expire and sends it to the item acquisition popup alongside regular drops.

The [updated gameplay source](https://github.com/Tinkyup/tinkys-fw-overhaul-dev/tree/01a90c021ab51c86b162baf2445ccaa23c6760c4) includes both fixes. GitHub’s automatic source archives still correspond to the original tag.

### Combat and commands
- **Dual Wield** pairs a weapon and an attack spell in either order, or two different attack spells. The first pick locks in the opening attack. Each critical hit uses its own attack animation.
- **Protect** uses the guard’s defensive stats for blocked damage. The guard takes position sooner in side-on melee attacks, faces the enemy during counters and leaves more space for the protected ally.
- **Backstab** brings the attacker back into view as combat begins and keeps them visible during EXP. Stolen weapons now use the normal battle loot queue.
- **Duel** checks adjacent enemies and requires a live opposing partner before treating a previous duel as active.
- **Repair** has a shorter hammer animation with retimed sounds and effects.

### Character changes
- **All-class commands** give Ultand Pray, Bertrand and Gladius Duel, Maxim Backstab, and Goliath War Cry.
- **Orchel’s Prestige Sturdy** multiplies Def and Res by 1.25.
- **Fortuna’s Prestige Dance** multiplies all nine stats by 1.25 for the current phase and restores 30 HP to the target and adjacent allies.
- **Bertrand’s Prestige** replaces both lower tiers of Requiem Style. Leda, Bertrand, Cai, Orchel and Dietrich keep their Prestige skills during Overblaze.
- **Credna’s Mallet** is effective against armored foes at every upgrade level, from base through +3.

### Installing
Use the full ZIP with game update 131072. ObeliskChamber players should run **Set up** again after updating.
