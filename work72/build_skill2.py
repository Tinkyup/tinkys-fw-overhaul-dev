import sys,json; sys.path.insert(0,'/home/claude/work72'); from sk import SK
s=SK('/home/claude/work72/Skill_stage1.bin')
A,H,C,D,S,R,G=3,1,8,12,30,119,120
ATK=lambda k,v:(s.num(k,57,v),s.num(k,58,v))
NEW={}   # unit -> [(level, sid)]
def up(base,new,prio,**kw):
    s.clone(base,new); s.sptr(new,H,'MID_Plus'); s.num(new,D,prio)
    for j,v in kw.get('nums',{}).items(): s.num(new,j,v)
    if 'args' in kw: s.strs(new,A,kw['args'])
    return new
def lvl(unit,*pairs): NEW.setdefault(unit,[]).extend(pairs)
def helper(src,new,req,nums=None):
    s.clone(src,new); s.num(new,C,0); s.num(new,140,4); s.num(new,D,0); s.nested(new,S,req)
    for j,v in (nums or {}).items(): s.num(new,j,v)
    return new
# --- Aswan: bow Hit+20 plus Atk/Crit
s.num('SID_弓姫',D,1)
a1=up('SID_弓姫','SID_弓姫（改）',2,nums={57:3,58:3,63:10}); a2=up('SID_弓姫','SID_弓姫（極）',3,nums={57:5,58:5,63:15})
lvl('Aswan',(20,a1),(35,a2))
# --- Castor (Windstorm is a forced skill, so upgrades add the difference: total 20 / 25)
c1=up('SID_暴風','SID_暴風（改）',2,nums={61:5,62:5},args=['+20']); c2=up('SID_暴風','SID_暴風（極）',3,nums={61:10,62:10},args=['+25'])
lvl('Castor',(20,c1),(35,c2))
# --- Centurio: Sturdy Corundum + Def (static helper)
s.num('SID_鋼玉の守護',D,1)
for nm,p,v,l in (('SID_鋼玉の守護（改）',2,3,20),('SID_鋼玉の守護（極）',3,5,35)):
    up('SID_鋼玉の守護',nm,p); hh=helper('SID_重量級の戦士','SID_[e]%s[守備]'%nm[4:],[[nm]],{81:v})
    s.num(hh,38,0); s.val(hh,0) if False else None; s.strs(hh,A,[]); s.strs(nm,R,[hh]); lvl('Centurio',(l,nm))
# --- Smyrnos: Dilute Magic + Res (static helper)
s.num('SID_大魔結界',D,1)
for nm,p,v,l in (('SID_大魔結界（改）',2,3,20),('SID_大魔結界（極）',3,5,35)):
    up('SID_大魔結界',nm,p); hh=helper('SID_重量級の戦士','SID_[e]%s[魔防]'%nm[4:],[[nm]],{82:v})
    s.num(hh,38,0); s.strs(hh,A,[]); s.strs(nm,R,[hh]); lvl('Smyrnos',(l,nm))
# --- Tahonia: gauntlet art Atk
s.num('SID_ピュトーンの流儀',D,1)
t1=up('SID_ピュトーンの流儀','SID_ピュトーンの流儀（改）',2,nums={57:3,58:3}); t2=up('SID_ピュトーンの流儀','SID_ピュトーンの流儀（極）',3,nums={57:5,58:5})
lvl('Tahonia',(20,t1),(35,t2))
# --- Klapka: Spirit of Silver max +15, then Def+2 per combat (max +16)
s.num('SID_銀の精神',D,1)
for nm,p,per,mx,l in (('SID_銀の精神（改）',2,1,15,20),('SID_銀の精神（極）',3,2,8,35)):
    up('SID_銀の精神',nm,p,args=['+%d'%per,'+%d'%(per*mx)]); ef='SID_[e]%s[効果]'%nm[4:]
    s.clone('SID_[e]銀の精神[効果]',ef); s.num(ef,81,per); s.num(ef,49,mx); s.strs(ef,A,['+%d'%per]); s.strs(nm,G,[ef]); lvl('Klapka',(l,nm))
# --- Headlong Rush (Nathan, Anna) and Steady Hands (Creek)
s.num('SID_猪突猛進',D,1); s.num('SID_冷静沈着',D,1)
h1=up('SID_猪突猛進','SID_猪突猛進（改）',2,nums={65:4,61:15},args=['+4','+15']); h2=up('SID_猪突猛進','SID_猪突猛進（極）',3,nums={65:5,61:20},args=['+5','+20'])
lvl('Nathan',(20,h1),(35,h2)); lvl('Anna',(20,h1),(35,h2))
k1=up('SID_冷静沈着','SID_冷静沈着（改）',2,nums={65:4,62:18},args=['+4','+15']); k2=up('SID_冷静沈着','SID_冷静沈着（極）',3,nums={65:5,62:23},args=['+5','+20'])
lvl('Creek',(20,k1),(35,k2))
# --- Jurah: Goddess's Grace copies (heal after combat 10 / 20)
j1=up('SID_女神の恩寵','SID_女神の恩寵（ジュラ）',1,args=['10']); s.sptr(j1,H,''); s.val(j1,10)
j2=up('SID_女神の恩寵','SID_女神の恩寵（ジュラ極）',2,args=['20']); s.val(j2,20)
lvl('Jurah',(20,j1),(35,j2))
# --- Kalla: Great Sniper Evasion + Atk
s.num('SID_狙撃大回避（カーラ）',D,1)
q1=up('SID_狙撃大回避（カーラ）','SID_狙撃大回避（カーラ改）',2,nums={57:3,58:3}); q2=up('SID_狙撃大回避（カーラ）','SID_狙撃大回避（カーラ極）',3,nums={57:5,58:5})
lvl('Kalla',(20,q1),(35,q2))
# --- Credna: Predictive Sense Hit+30, then +Atk3
s.num('SID_夜光',D,1)
p1=up('SID_夜光','SID_夜光（改）',2,nums={61:30},args=['+30']); p2=up('SID_夜光','SID_夜光（極）',3,nums={61:30,58:3},args=['+30'])
lvl('Credna',(20,p1),(35,p2))
# --- Theodora: Direct Hit +15 / +20 (helpers now also require their own main skill)
s.num('SID_直撃',D,1); s.nested('SID_[e]直撃[効果]',S,[['SID_魔腕使用','SID_直撃']])
for nm,p,v,l in (('SID_直撃（改）',2,15,20),('SID_直撃（極）',3,20,35)):
    up('SID_直撃',nm,p,args=['Str','+%d'%v]); ef='SID_[e]%s[効果]'%nm[4:]
    s.clone('SID_[e]直撃[効果]',ef); s.num(ef,57,v); s.strs(ef,A,['Str','+%d'%v]); s.nested(ef,S,[['SID_魔腕使用',nm]]); s.strs(nm,R,[ef]); lvl('Theodora',(l,nm))
# --- Dietrich: Bestial Impulse +4 per combat (20), Murderous Intent Crit+25 (35)
s.num('SID_獣の衝動',D,1); s.nested('SID_[e]獣の衝動[付与]',S,[['SID_獣の衝動']])
b1=up('SID_獣の衝動','SID_獣の衝動（改）',2,args=['+4'])
ga=s.clone('SID_[e]獣の衝動[付与]','SID_[e]獣の衝動（改）[付与]'); gb=s.clone('SID_[e]獣の衝動[効果]','SID_[e]獣の衝動（改）[効果]')
s.nested(ga,S,[[b1]]); s.strs(ga,G,[gb]); s.strs(ga,A,['+4']); s.num(gb,63,4); s.strs(gb,A,['+4'])
s.strs(b1,R,[ga,'SID_[e]獣の衝動[解除]','SID_[e]獣の衝動[無効付与]'])
s.num('SID_殺意',D,1); m2=up('SID_殺意','SID_殺意（極）',2,nums={63:25},args=['+25'])
lvl('Dietrich',(20,b1),(35,m2))
# --- Talimun: Winds of Victory Hit/Avo+25 at 35
s.num('SID_勝利の風',D,1)
s.nested('SID_[e]勝利の風[命中]',S,[['SID_勝利の風']]); s.nested('SID_[e]勝利の風[回避]',S,[['SID_勝利の風']])
w2=up('SID_勝利の風','SID_勝利の風（極）',2,args=['+25','+25'])
wh=s.clone('SID_[e]勝利の風[命中]','SID_[e]勝利の風（極）[命中]'); wa=s.clone('SID_[e]勝利の風[回避]','SID_[e]勝利の風（極）[回避]')
s.num(wh,61,25); s.num(wa,62,25); s.nested(wh,S,[[w2]]); s.nested(wa,S,[[w2]]); s.strs(w2,R,[wh,wa])
lvl('Talimun',(35,w2))
# --- Cai: Flamekeeper for himself only at 20 (the real one at 35 outranks it)
f1=s.clone('SID_冥炎の主','SID_冥炎の主（自身）'); s.num(f1,D,1); s.strs(f1,G,[]); s.num(f1,10,0); s.num(f1,46,0); s.num(f1,47,0)
s.num('SID_冥炎の主',D,2); lvl('Cai',(20,f1))
# --- Aurora: Blinking Star+ (Shld 4 / undead 8) and ++ (5 / 10)
def aurora_up(nm,p,allv,und,l):
    up('SID_神秘の加護',nm,p); s.nested(nm,33,[]); s.num(nm,59,allv); s.num(nm,60,allv); s.strs(nm,A,['+%d'%allv])
    hh=s.clone('SID_[e]神秘の加護[冥魔]','SID_[e]%s[冥魔]'%nm[4:]); s.nested(hh,S,[[nm]]); s.num(hh,59,und-allv); s.num(hh,60,und-allv)
    s.strs(nm,R,[hh]); lvl('Aurora',(l,nm))
aurora_up('SID_神秘の加護（改）',2,4,8,20); aurora_up('SID_神秘の加護（極）',3,5,10,35)
lvl('Aurora',(1,'SID_[e]神秘の加護[冥魔]'))
# --- Mars: Warrior's Eyes Avo+30 / +40
s.num('SID_戦神の眼',D,1)
e1=up('SID_戦神の眼','SID_戦神の眼（改）',2,nums={62:30},args=['2','+30']); e2=up('SID_戦神の眼','SID_戦神の眼（極）',3,nums={62:40},args=['2','+40'])
lvl('Mars',(20,e1),(35,e2))
# --- Kiroc: damaged-foe helper from level 1
lvl('Kiroc',(1,'SID_[e]暴虐[負傷]'))
# --- Fortuna: Special Dance upgrades (base is forced, so these add: totals stats 15/20, heal 20/30)
s.num('SID_特別な踊り（個人）',D,1)
for nm,p,st,hl,l in (('SID_特別な踊り（個人改）',2,5,10,20),('SID_特別な踊り（個人極）',3,10,20,35)):
    up('SID_特別な踊り（個人）',nm,p,args=['+%d'%(10+st)])
    g='SID_[e]%s[付与]'%nm[4:]; e='SID_[e]%s[効果]'%nm[4:]; hh='SID_[e]%s[回復]'%nm[4:]
    s.clone('SID_[e]特別な踊り（個人）[付与]',g); s.clone('SID_[e]特別な踊り（個人）[効果]',e); s.clone('SID_[e]特別な踊り（個人）[回復]',hh)
    for j in range(75,84): s.num(e,j,st)
    s.strs(e,A,['+%d'%st]); s.val(hh,hl); s.nested(g,S,[[nm]]); s.strs(g,G,[e,hh]); s.strs(nm,R,[g]); lvl('Fortuna',(l,nm))
s.save('/home/claude/work72/Skill.bin'); json.dump(s.log,open('log2.json','w'),ensure_ascii=False); json.dump(NEW,open('newlevels.json','w'),ensure_ascii=False)
print('stage2 edits',len(s.log),'rows',len(s.rows)); print(json.dumps(NEW,ensure_ascii=False))
