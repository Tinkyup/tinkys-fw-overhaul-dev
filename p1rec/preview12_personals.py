"""P2 personal adjustments. Keep the original auras' filter and proc dependencies."""
import struct
jurah='SID_女神の結界'
aura='SID_[e]女神の結界[効果]'
smyrnos='SID_魔術の神智'
def adjust(s):
 assert s.get(jurah,120)==[aura] and s.get(aura,64)==20
 assert [s.get(aura,j) for j in (59,60)]==[5,5]
 s.num(jurah,47,2)
 for k in [jurah,aura]:s.strs(k,3,[])
 for j in (59,60):s.num(aura,j,0)
 for j in (92,93):
  assert s.F[j][1]=='float'
  struct.pack_into('<f',s.K.data,s.o(aura)+s.F[j][3],1.25)
 s.sptr(aura,2,'MSID_H_FW_BarrierEffect')
 for j,v in zip((23,24,25),(1017,5,1002)):
  assert s.get('SID_FW_ucls_スミルノス',j)==v
  s.num(smyrnos,j,v)
 s.strs(smyrnos,3,[])
# Aura caption, radius, menu discount and magic threshold
translations={
'en':('Def and Res ×1.25, Ddg +20.','Allies within 2 spaces gain',"Halves the sand cost of Jurah's blessing.",'Mag ÷ 2'),
'CNzh':('防守、魔防×1.25，必避+20。','周围2格以内的我方','茱拉的加护消耗减半。','（魔力÷2）'),
'TWzh':('防守、魔防×1.25，必避+20。','周圍2格以內的我方','茱拉的加護消耗減半。','（魔力÷2）'),
'ja':('守備・魔防×1.25、必避+20','周囲2マス以内の味方の','ジュラの加護の消費が半減する','（魔力÷2）'),
'ko':('수비·마방 ×1.25, 필살 회피 +20.','주위 2칸 이내 아군의','주라의 가호 소비가 반감된다','(마력÷2)'),
'de':('Verteidigung und Resistenz ×1,25, KA +20.', 'Für Verbündete im Umkreis von 2 Feldern','Halbiert die Kosten für Jurahs Segen.','Mag ÷ 2'),
'fr':('Déf et Rés ×1,25, Évit +20.','Pour les alliés dans un rayon de 2 cases','Réduit de moitié le coût de la Bénédiction de Jurah.','Mag ÷ 2'),
'es':('Def y Res ×1,25, Evit +20.', 'Para aliados en un radio de 2 casillas','Reduce a la mitad el coste de la Bendición de Jurah.','Mag ÷ 2'),
'it':('Dif e Res ×1,25, Elud +20.', 'Per gli alleati entro 2 caselle','Dimezza il consumo della Benedizione di Jurah.','Mag ÷ 2')}
def messages(m,lang):
 effect,radius,cost,mag=translations[lang if lang.endswith('zh') else lang[2:]]
 if lang=='USes':cost=cost.replace('coste','costo')
 h='MSID_H_GoddessBarrier_Join'
 m.texts[m.labels[h]]=('\n'.join([radius,effect,cost])+'\0').encode()
 m.add('MSID_H_FW_BarrierEffect',(effect+'\0').encode(),h)
 i=m.labels['MSID_H_GodWisdom_Join']
 token=b'\x0e\x01'+bytes(5)
 assert token in m.texts[i]
 m.texts[i]=m.texts[i].replace(token,mag.encode())
 for key in [h,'MSID_H_GodWisdom_Join']:
  lines=m.texts[m.labels[key]].decode().rstrip('\0').splitlines()
  assert len(lines)<=3 and max(map(len,lines))<=(24 if lang.endswith('zh') else 55),(lang,lines)
 locale=lang if lang.endswith('zh') else lang[2:]
 values=localized[locale].split('|')
 for tag,name,detail in zip(tags,values[::2],values[1::2],strict=True):
  detail+='\n'+discount[locale]
  assert len(detail.splitlines())<=3 and max(map(len,detail.splitlines()))<=(24 if lang.endswith('zh') else 55)
  for prefix,value in [('MSID_',name),('MSID_H_',detail)]:
   m.add(prefix+'FW_'+tag,(value+'\0').encode(),prefix+'MysticalProtection')

tags=['Warpath','ForgeBook','GaleEye']
def add(s,t):
 for who,tag,display in zip(['マーズ','クレール','カーラ'],tags,['Mars','Credna',None]):
  k=s.clone('SID_FW_全有効' if tag=='Warpath' else 'SID_特効','SID_FW_'+tag)
  s.sptr(k,0,'MSID_FW_'+tag)
  s.sptr(k,2,'MSID_H_FW_'+tag)
  s.sptr(k,154,'IconRD_'+tag)
  s.nested(k,31,[['SID_個人スキル無効']])
  s.num(k,130,237)
  if tag=='Warpath':
   for j,v in enumerate([1017,5,1001],23):s.num(k,j,v)
  elif tag=='ForgeBook':
   # Keep Dark Moon's attack action and foe target, omit the random roll.
   for j in (19,21,37,40,140):s.num(k,j,s.get('SID_暗月',j))
   for j in (68,69):
    assert s.F[j][1]=='float' and s.get('SID_暗月',j)==0x3f000000
    struct.pack_into('<f',s.K.data,s.o(k)+s.F[j][3],.75)
  else:
   for j in (19,23,24,25,27,28,29,37,140):s.num(k,j,s.get('SID_FW_P_狙撃大回避',j))
   s.num(k,61,30);s.num(k,63,15)
  pid='PID_'+who
  forced=t.get(pid,13)
  idx=forced.index('SID_[e]FW_disp_'+display if display else 'SID_FW_Blessing')
  assert not any(s.get(x,130)==237 for x in forced[:idx])
  t.strs(pid,13,forced[:idx]+[k]+forced[idx:])
localized={
'en':"Warpath|Grants effectiveness when attacking.\nTrigger % = Str ÷ 2.|Smith’s Insight|When attacking, ignores 25% of the foe’s Def and Res.|Gale’s Eye|Grants Hit +30 and Crit +15 against foes\n2 or more spaces away.",
'CNzh':"征战之路|攻击时，以（力量÷2）%的概率\n使攻击具有特效。|锻匠慧眼|攻击时无视敌人25%的防守和魔防。|疾风之眼|与相距2格以上的敌人战斗时，\n命中+30，必杀+15。",
'TWzh':"征戰之路|攻擊時，以（力量÷2）%的機率\n使攻擊具有特效。|鍛匠慧眼|攻擊時無視敵人25%的防守和魔防。|疾風之眼|與相距2格以上的敵人戰鬥時，\n命中+30，必殺+15。",
'ja':"戦路|攻撃時、力÷2％の確率で特効になる|鍛冶師の洞察|攻撃時、敵の守備と魔防を25％無視する|疾風の眼|距離2以上の敵との戦闘時、命中+30、必殺+15",
'ko':"진군|공격 시 힘÷2%의 확률로 특효 발생.|대장장이의 통찰|공격 시 적의 수비와 마방을 25% 무시.|질풍의 눈|2칸 이상 떨어진 적과 전투 시 명중 +30, 필살 +15.",
'fr':"Sentier de guerre|Attaque efficace. Chances (%) = Force ÷ 2.|Œil du forgeron|En attaque, ignore 25 % de la Déf et Rés adverses.|Œil du vent|Précision +30 et Crit +15 contre les ennemis\nà 2 cases ou plus.",
'de':"Kriegspfad|Effektiver Angriff mit (Stärke ÷ 2) % Chance.|Schmiedeblick|Ignoriert beim Angriff 25 % der gegnerischen\nVerteidigung und Resistenz.|Auge des Sturms|Treffer +30 und Krit +15 gegen mindestens\n2 Felder entfernte Gegner.",
'es':"Senda de guerra|Ataque eficaz. Probabilidad (%) = Fue ÷ 2.|Ojo de herrero|Al atacar, ignora el 25 % de Def y Res del rival.|Ojo del vendaval|Golpe +30 y Crít +15 contra enemigos\na 2 o más casillas.",
'it':"Sentiero di guerra|Attacco efficace. Probabilità (%) = For ÷ 2.|Occhio del fabbro|In attacco, ignora il 25% di Dif e Res del nemico.|Occhio del vento|Colpo +30 e Crit +15 contro nemici\na 2 o più caselle."}
discount=dict(zip(localized,["Halves the sand cost of this god's blessing.","自身的加护消耗减半。","自身的加護消耗減半。","自身の加護の消費が半減する","자신의 가호 소모량 반감.","Réduit de moitié le coût de sa bénédiction.","Halbiert die Kosten des eigenen Segens.","Reduce a la mitad el consumo de su bendición.","Dimezza il consumo della propria benedizione."],strict=True))
