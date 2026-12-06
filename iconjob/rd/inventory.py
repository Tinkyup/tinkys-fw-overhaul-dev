"""Icon redesign inventory (owner 2026-12-06: "redesign all abilities' icons that used borrowed icons"; pilot approved:
"Pilot looks good finish the rest"). Mod Skill.bin rows with a name (not SID_[e]) whose shown icon belongs to another
ability: 表示アイコン names a vanilla icon that the row's own vanilla base skill (same stem without FW_ / P_ / ＋ / [h] /
（unit）) does not use, or a generic Icon_System icon. Rows of one family (base, ＋, ＋＋, P_ prestige, [h]) share one
design. Writes rd/inventory.json: [{key, rows, kind, name, help, src, sys}] (src = current icon texture name as stored in
the archive, sys = True if it is in Icon_System.arc)."""
import sys, re, json, collections
sys.path[:0] = ['/home/claude', '/home/claude/iconjob', '/home/claude/work72']
from sk import SK
import msbtx
from bntxmerge import unsarc, textures
R = '/home/claude/out143/04007EF01F8AE000/Mods/romfs/'; U = '/mnt/user-data/uploads/131072/romfs/Layout/Textures/'
M = SK(R + 'GameData/Skill.bin'); V = SK('/home/claude/gd/x/GameData/Skill.bin')
def names(p):
    d, doff, s, e = unsarc(p); return {t.name.decode() for t in textures(bytes(d[doff + s:doff + e]))}
SKN = names(U + 'Icon_Skill.arc.zst'); SYN = names(U + 'Icon_System.arc.zst')
def msg(lang):
    m, _ = msbtx.load(R + 'Msg/%s/Skill.msbt.zst' % lang); return {l: m.texts[i].decode('utf8', 'replace').rstrip('\0') for l, i in m.labels.items()}
T = msg('USen')
def clean(t): return re.sub(r'\x0e.{0,6}', '#', t, flags=re.S).replace('\x0f', '').rstrip('#')
def stem(k): return re.sub(r'(\[h\]|（[^）]*）|[＋+]+)+$', '', re.sub(r'^SID_(FW_)?(P_)?', '', re.sub(r'\[h\]', '', k)))
def vicon(k):   # effective icon of a vanilla row
    v = V.get(k, 154)
    return v or ('IconSkill_' + k if 'IconSkill_' + k in SKN else None)
vstem = collections.defaultdict(set)
for k in V.rows:
    if k and not k.startswith('SID_[e]'): vstem[stem(k)].add(vicon(k))
fams = collections.OrderedDict()
for k in M.rows:
    if not k or k in V.rows or k.startswith('SID_[e]') or not M.get(k, 0): continue
    ic = M.get(k, 154)
    if not ic: continue                                 # own IconSkill_<SID> (path icons) or none
    if ic in vstem.get(stem(k), set()): continue        # same icon as its own vanilla base skill
    sysicon = ic + '^q' in SYN
    if not sysicon and ic not in SKN: print('unknown icon', k, ic); continue
    key = stem(k)
    f = fams.setdefault(key, dict(key=key, rows=[], kind=M.get(k, 8), name=clean(T.get(M.get(k, 0), '')), help='', src=ic + ('^q' if sysicon else ''), sys=sysicon))
    f['rows'].append(k)
    h = clean(T.get(M.get(k, 2) or '', ''))
    if h and not f['help']: f['help'] = h
    if M.get(k, 8) == 2: f['kind'] = 2
MERGE = {'宣告者': 'Solel_herald'}   # SID_FW_P_宣告者 is the prestige row of SID_FW_Solel_herald
for a, b in MERGE.items():
    if a in fams and b in fams: fams[b]['rows'] += fams.pop(a)['rows']
out = list(fams.values())
json.dump(out, open('/home/claude/iconjob/rd/inventory.json', 'w'), ensure_ascii=False, indent=0)
print('families', len(out), 'rows', sum(len(f['rows']) for f in out), collections.Counter(('art' if f['kind'] == 2 else 'ability', f['sys']) for f in out))
