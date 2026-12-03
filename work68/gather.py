import sys,re,json,struct; sys.path.insert(0,'/home/claude'); sys.path.insert(0,'/home/claude/gd')
exec(open('/home/claude/work53/survey.py').read())
import msbtx,zstandard
r=zstandard.ZstdDecompressor().decompress(open('/tmp/zz/Stat_Triggers_v4/romfs/Msg/USen/Skill.msbt.zst','rb').read(),max_output_size=1<<26)
M=msbtx.Msbt(r)
def txt(l):
    if l not in M.labels: return None
    b=bytes(M.texts[M.labels[l]]); out=[];i=0
    while i+1<len(b):
        c=b[i]|b[i+1]<<8
        if c==0x0e:   # control tag: skip group,type,size,params
            sz=b[i+6]|b[i+7]<<8; out.append('{x}'); i+=8+sz; continue
        if c==0: break
        out.append(chr(c)); i+=2
    return ''.join(out).replace('\n',' ')
sf,ss=load(PKG+'Skill.bin'); si=ss.inst[0]; st=ss.types[si['type']]
SK={}
for r_ in range(si['count']):
    o=si['rows']+st['rs']*r_; k=key(sf,o)
    if k: SK[k]=dict(type=cell(sf,o,st['fields'][8]),name=cell(sf,o,st['fields'][0]),help=cell(sf,o,st['fields'][2]),args=cell(sf,o,st['fields'][3]),o=o)
EN=json.load(open('/home/claude/repo/fefw-editor/skill_ids.json'))
units=[]
for pid,o in prow.items():
    st_=cell(pf,o,PF['身分'])
    if not st_ : continue
    lids=cell(pf,o,PF['技能習得']) or []; forced=cell(pf,o,PF['強制スキル']) or []
    name=next((u['name'] for u in U.values() if u.get('pid')==pid),None)
    learn=[]
    for L in lids:
        if L=='LID_汎用': continue
        for l,ty,sk in LID.get(L,[]):
            if ty==0: learn.append((l,sk))
    units.append(dict(pid=pid,name=name,status=st_,forced=forced,learn=learn))
json.dump(dict(units=units),open('units.json','w'),ensure_ascii=False,indent=0)
print(len(units),'units with status>0'); print(sorted(set(u['status'] for u in units)))
used=set(s for u in units for s in u['forced'])|set(s for u in units for l,s in u['learn'])
info={}
for s in used:
    d=SK.get(s,{}); info[s]=dict(type=d.get('type'),en=txt(d['name']) if d.get('name') else None,help=txt(d['help']) if d.get('help') else None,args=d.get('args'))
json.dump(info,open('skills.json','w'),ensure_ascii=False,indent=0)
print('distinct skills',len(info))
