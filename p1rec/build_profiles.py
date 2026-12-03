import sys,shutil,zstandard;sys.path.insert(0,'/home/claude');sys.path.insert(0,'/home/claude/work72');sys.path.insert(0,'/home/claude/gd');sys.path.insert(0,'/home/claude/work33')
import msbtx
from sk import SK
G='/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/'
POS=b'\x0e\x01\x00\x00\x00\x00\x00'
ROSTER={ # label: (en, cn, kind)
 'MID_Roster_Position_Jun_001':("Goddess of Abundance","丰饶女神",'pos'),
 'MID_Roster_Hobby_Jun_001':("Chess, tending flowers.","下棋、照料花草。",''),
 'MID_Roster_Like_Jun_001':("Quiet conversation, fine art.","安静的交谈、精美的艺术。",''),
 'MID_Roster_Dislike_Jun_001':("Heavy responsibility, fussing\nattendants.","沉重的责任、大惊小怪的侍从。",''),
 'MID_Roster_Position_Smi_001':("Spell-Scholar","术法学者",'pos'),
 'MID_Roster_Hobby_Smi_001':("Magic research, collecting cat\nstatues.","魔法研究、收集猫咪雕像。",''),
 'MID_Roster_Like_Smi_001':("Cats, new magical theories.","猫、新的魔法理论。",''),
 'MID_Roster_Dislike_Smi_001':("Tedious audiences, hidden\nmotives.","冗长的谒见、别有用心的人。",''),
 'MID_Roster_Position_Cla_001':("Masked Smith","假面锻冶神",'pos'),
 'MID_Roster_Hobby_Cla_001':("Forging, tinkering with designs.","锻造、钻研设计。",''),
 'MID_Roster_Like_Cla_001':("Sweets, a well-tempered blade.","甜点、淬炼精良的刀刃。",''),
 'MID_Roster_Dislike_Cla_001':("Strong drink, shoddy work.","烈酒、粗制滥造的东西。",''),
 'MID_Roster_Position_Car_001':("Goddess of the Hunt","狩猎女神",'pos'),
 'MID_Roster_Hobby_Car_001':("Painting, board games.","绘画、棋盘游戏。",''),
 'MID_Roster_Like_Car_001':("Art, music, her devotees.","艺术、音乐、她的信徒。",''),
 'MID_Roster_Dislike_Car_001':("Ugliness, crude manners.","丑陋之物、粗鲁的举止。",''),
 'MID_Roster_Position_Fot_001':("Goddess of Fortune","命运女神",'pos'),
 'MID_Roster_Career_Fot_001':("Daughter of Dagda the Great. Goddess of\nfortune who watches over the turning of fate.","鞑古大帝之女。守望命运流转的命运女神。",''),
 'MID_Roster_Hobby_Fot_001':("Teatime, admiring jewels.","品茶、欣赏珠宝。",''),
 'MID_Roster_Like_Fot_001':("Sweets, beautiful things.","甜点、美丽的事物。",''),
 'MID_Roster_Dislike_Fot_001':("Bitter flavors, old relics.","苦味、古老的遗物。",''),
}
SCOUT={
 'MID_ScoutInfo_Characteristic_Mna':("A sharp-eyed archer and dancer. Her arrows strike\nfrom afar, and her dances spur allies onward.","目光锐利的弓手兼舞者。她的箭矢能远距离命中，\n舞蹈则能激励同伴。"),
 'MID_ScoutInfo_Characteristic_Cas':("A seasoned veteran who wields the halberd and\nweathers any storm. Steady and reliable.","久经沙场的老兵，挥舞长戟，任何风暴都能挺过。\n沉稳而值得信赖。"),
 'MID_ScoutInfo_Characteristic_Fot':("The goddess of fortune. Her dances and dazzling\nmagic tilt the battle in her allies' favor.","命运女神。她的舞蹈与炫目魔法\n能让战局倾向同伴一方。"),
}
FT={'MID_FT_CharacterHelp_Fot':("The goddess of fortune.","命运女神。")}
def body(t,li,kind):
    s=t[li].encode()
    if kind=='pos': return (POS+s+b'\x00') if li==0 else (s+POS+b'\x00')
    return s+b'\x00'
def put(M,lab,data,tmpl):
    if lab in M.labels: M.texts[M.labels[lab]]=data
    else: M.add(lab,data,tmpl)
C=zstandard.ZstdCompressor(level=19)
for lang,li in (('USen',0),('CNzh',1)):
    src=f'/home/claude/msg_in/usen/{lang}/'; dst=f'/home/claude/out143/04007EF01F8AE000/Mods/romfs/Msg/{lang}/'
    import os
    def load(fn): return msbtx.load((dst if os.path.exists(dst+fn) else src)+fn)[0]
    R=load('Roster.msbt.zst')
    for lab,t in ROSTER.items():
        kind=t[2]; tm='MID_Roster_Position_Mar_001' if kind=='pos' else 'MID_Roster_Career_Mar_001'
        put(R,lab,body(t,li,kind),tm)
    open(dst+'Roster.msbt.zst','wb').write(C.compress(R.encode()))
    S=load('ScoutInfo.msbt.zst')
    for lab,t in SCOUT.items(): put(S,lab,(t[li]+'\x00').encode(),'MID_ScoutInfo_Characteristic_Mar')
    open(dst+'ScoutInfo.msbt.zst','wb').write(C.compress(S.encode()))
    F=load('System_Facility.msbt.zst')
    for lab,t in FT.items(): put(F,lab,(t[li]+'\x00').encode(),'MID_FT_CharacterHelp_Cas')
    open(dst+'System_Facility.msbt.zst','wb').write(C.compress(F.encode()))
    R2,_=msbtx.load(dst+'Roster.msbt.zst'); S2,_=msbtx.load(dst+'ScoutInfo.msbt.zst')
    print(lang,bytes(R2.texts[R2.labels['MID_Roster_Like_Smi_001']]).decode(),'|',bytes(R2.texts[R2.labels['MID_Roster_Position_Fot_001']]),'|',bytes(S2.texts[S2.labels['MID_ScoutInfo_Characteristic_Cas']]).decode()[:30])
# Profile.bin
shutil.copy(G+'Profile.bin','/home/claude/p1rec/Profile.before_profiles.bin')
PF=SK(G+'Profile.bin'); n={f[0].split('\n')[0]:j for j,f in reversed(list(enumerate(PF.F)))}
PF.sptr('PRF_マーナ',n['スカウト紹介文'],'MID_ScoutInfo_Characteristic_Mna')
PF.sptr('PRF_カストール',n['スカウト紹介文'],'MID_ScoutInfo_Characteristic_Cas')
k='PRF_フォトナ'
PF.sptr(k,n['肩書'],'MID_Roster_Position_Fot_001'); PF.sptr(k,n['スカウト紹介文'],'MID_ScoutInfo_Characteristic_Fot')
PF.sptr(k,n['ファストトラベル紹介文'],'MID_FT_CharacterHelp_Fot'); PF.strs(k,n['経歴'],['MID_Roster_Career_Fot_001'])
PF.sptr(k,n['趣味'],'MID_Roster_Hobby_Fot_001'); PF.sptr(k,n['好きなもの'],'MID_Roster_Like_Fot_001'); PF.sptr(k,n['嫌いなもの'],'MID_Roster_Dislike_Fot_001')
PF.save(G+'Profile.bin')
# 年 (u16 list per career entry): copy the gods' single 'ffff' entry
P2=SK(G+'Profile.bin'); j=n['年']; f=P2.F[j]
print('year field',f, P2.get('PRF_マーズ',j), P2.get(k,j))
