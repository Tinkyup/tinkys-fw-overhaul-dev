import sys,json; sys.path.insert(0,'/home/claude/work72'); from sk import SK
s=SK('/home/claude/today/FEFW_Mod_Update/romfs/GameData/Skill.bin')
A,H,C,D,S,R=3,1,8,12,30,119
ATK=lambda k,v:(s.num(k,57,v),s.num(k,58,v))
# ---------- 0. rewrite the 15 rows that had 8-byte list entries (same content, correct 16-byte format)
for k in ['SID_龍波０','SID_煌龍波0','SID_龍波１','SID_龍波２','SID_龍波３','SID_煌龍波','SID_龍波１（七星回旋）','SID_龍波２（七星回旋）','SID_龍波３（七星回旋）','SID_煌龍波（七星回旋）','SID_波動廻龍勁（七星回旋）','SID_白鴉烈光槍０']:
    s.nested(k,31,s.get(k,31))
s.strs('SID_踊る',119,s.get('SID_踊る',119))
s.nested('SID_[e]特別な踊り（個人）[付与]',30,s.get('SID_[e]特別な踊り（個人）[付与]',30))
s.strs('SID_[e]特別な踊り（個人）[付与]',120,s.get('SID_[e]特別な踊り（個人）[付与]',120))
# ---------- 1. tweaks to existing skills
s.num('SID_不退の覚悟',25,1006); s.strs('SID_不退の覚悟',A,['Def'])                              # Theodora: trigger 30% -> Def%
for k in ('SID_正義の執行','SID_正義の執行＋'): s.nested(k,S,[['SID_天秤の天冠[効果]'],['SID_先制反撃効果']])   # Seteth
ATK('SID_怒涛の反撃',5); s.strs('SID_怒涛の反撃',A,['+5'])                                          # Jasmine
ATK('SID_怒涛の反撃＋',6); s.num('SID_怒涛の反撃＋',63,15); s.strs('SID_怒涛の反撃＋',A,['+6','+15'])
s.num('SID_重量級の戦士',81,2)                                                                     # Goliath Def+2
ATK('SID_鉄血＋',6); s.strs('SID_鉄血＋',120,[]); s.strs('SID_鉄血＋',A,['+6','Str','+0'])           # Mikaela flat Atk+6
s.num('SID_本気の一発',23,1016); s.strs('SID_本気の一発',A,['Str','1.3'])                          # Tobias
s.num('SID_[e]無事の祈り[効果]',62,10); s.num('SID_[e]無事の祈り＋[効果]',62,15)                     # Ultand +Avo
s.num('SID_[e]瞬転[効果]',81,5); s.num('SID_[e]瞬転[効果]',62,10); s.strs('SID_[e]瞬転[効果]',A,['+5']); s.strs('SID_瞬転',A,['+5'])   # Maxim
ATK('SID_[e]瞬刃[効果]',4); s.strs('SID_瞬刃',A,['+4']); ATK('SID_[e]瞬刃＋[効果]',7); s.strs('SID_瞬刃＋',A,['+7'])
for k,v in (('SID_[e]俺は止まらねぇ[効果]',50),('SID_[e]俺は止まらねぇ＋[効果]',75)):              # Nezha
    s.num(k,25,v); s.strs(k,A,[str(v),'+5'])
s.strs('SID_俺は止まらねぇ',A,['50','+5']); s.strs('SID_俺は止まらねぇ＋',A,['75','+5'])
s.num('SID_殺意',63,15); s.strs('SID_殺意',A,['+15'])                                              # Dietrich
s.num('SID_好機＋',23,1016)                                                                        # Ursula
for k in ('SID_飛翔','SID_飛翔＋'): s.nested(k,S,[['SID_飛行']])                                   # Alexandra
s.num('SID_全力＋',23,1016)                                                                        # Dadao
for k in [k for k in s.rows if k and k.startswith('SID_[e]戦場の作劇') and k.endswith('[効果]')]: s.num(k,62,10)   # Dante +Avo
s.num('SID_[e]集中[効果]',62,10); s.strs('SID_[e]集中[効果]',A,['+10']); s.strs('SID_集中',A,['+10'])  # Noctula
s.num('SID_[e]闇呼び[効果]',62,-10)                                                                # Fabio Avo-10
s.val('SID_守護騎士の務め',80); s.strs('SID_守護騎士の務め',A,['80'])                                # Buccar
s.val('SID_返礼の一撃＋',150); s.strs('SID_返礼の一撃＋',A,['Dex','1.5'])
for k,a in (('SID_なんかいい感じ',['90','+3']),('SID_なんかいい感じ＋',['90','+5'])): s.num(k,25,90); s.strs(k,A,a)  # Lilian
for k in ('SID_情動のリザイア','SID_情動のリザイア＋'): s.nested(k,S,[['SID_魔法[全]']])               # Olympia
s.num('SID_誤差修正',25,80); s.strs('SID_誤差修正',A,['80','+10'])                                  # Peter
s.num('SID_闇討ち',23,1016); s.strs('SID_闇討ち',A,['Spd'])                                          # Leda
s.nested('SID_槍投げの達人＋',S,[['SID_槍']]); s.num('SID_槍投げの達人＋',23,0); s.num('SID_槍投げの達人＋',24,0); s.num('SID_槍投げの達人＋',25,0)  # Esmeralda
for k in ('SID_モディファイ','SID_モディファイ＋'): s.nested(k,S,[['SID_格闘']])                     # Troy any gauntlet
# Nuzzuo: always Hit, + extra when effective (helper learned together)
for b,h,v in (('SID_秘奥','SID_[e]秘奥[特効]',10),('SID_秘奥＋','SID_[e]秘奥＋[特効]',20)):
    s.clone(b,h); s.num(h,C,0); s.num(h,140,4); s.num(h,D,0); s.sptr(h,H,'') if False else None
    s.nested(h,S,[[b,'SID_有効'],[b,'SID_特効']]); s.num(h,61,v)
    s.nested(b,S,[]); s.strs(b,R,[h])
# Aurora: Shld+3 vs all foes, +3 more vs undead (helper)
def aurora(main,helper,allv,undead):
    s.nested(main,33,[]); s.num(main,59,allv); s.num(main,60,allv); s.strs(main,A,['+%d'%allv])
    s.clone('SID_神秘の加護',helper) if helper not in s.rows else None
    s.num(helper,C,0); s.num(helper,140,4); s.num(helper,D,0); s.nested(helper,33,[['SID_冥魔']]); s.nested(helper,S,[[main]])
    s.num(helper,59,undead); s.num(helper,60,undead); s.strs(main,R,[helper])
s.clone('SID_神秘の加護','SID_[e]神秘の加護[冥魔]')
aurora('SID_神秘の加護','SID_[e]神秘の加護[冥魔]',3,3); s.num('SID_神秘の加護',D,1)
# Kiroc: Tyranny also when foe is damaged (helper, skipped if foe already has a status effect)
s.clone('SID_暴虐','SID_[e]暴虐[負傷]'); h='SID_[e]暴虐[負傷]'
s.num(h,C,0); s.num(h,140,4); s.nested(h,33,[]); s.nested(h,34,[['SID_状態異常']]); s.nested(h,S,[['SID_暴虐']])
for j,v in ((22,0),(23,1013),(24,6),(25,1012),(26,3),(27,1026),(28,4),(29,1)): s.num(h,j,v)
s.save('/home/claude/work72/Skill_stage1.bin'); json.dump(s.log,open('log1.json','w'),ensure_ascii=False)
print('stage1 edits',len(s.log),'rows',len(s.rows))
