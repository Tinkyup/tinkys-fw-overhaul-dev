## Tinky's FW Overhaul 1.9.0

### Changes
- Buccar's Prestige Duty now redirects damage. Allies within 2 spaces take half damage when attacked, and Buccar takes the other half after the combat. It always leaves him with at least 1 HP, and it stops while he is at 1 HP. He still takes 80% damage when he is attacked himself.
- New combat art for Buccar: Bulwark Stance (Infantry). Until his next phase he takes 20% damage when attacked, and damage redirected to him is halved. He learns it at his last armor skill rank, together with Defense Fend.
- The game's skill limit is raised from 4096 to 32768, to make room for more abilities. Saves keep the same format.

### Notes
- ObeliskChamber players: run Set up again after updating, because the code patch changed.
- Don't install the separate `skill_limit` mod next to this one: it is already included, and the two overwrite each other's code.
- If you use Gentler Burst for Normal Units, update that folder too.

### Credits
- Skill limit: the `skill_limit` patch, licensed under GPL-3.0. The license is in the `Licenses` folder. Source: `p1rec/skill_limit/` and `p1rec/skill_limit_code.py` in this repository, at this release's tag.
