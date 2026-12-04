"""Tier family key for skill_tiers_fix.py / skill_number_fix.py / tier_groups.py (owner 2026-12-04, prestige abilities).
A family is the rows sharing one 名前 (name label) with 習得優先 > 0. A prestige ability has its own name ("Prestige Brio")
but belongs to its base's family, so the game replaces the base with it (traced: 0x6ff7c0 / 0x8535ac). FAMILY maps each
prestige SID to its base SID (prestige_data.py); famkey() returns the base's 名前 for those, else the row's own 名前."""
try:
    from prestige_data import FAMILY
except ImportError:
    FAMILY = {}
def famkey(S, k):
    b = FAMILY.get(k)
    return S.get(b, 0) if b and b in S.rows else S.get(k, 0)
