"""Only Aurora's P2 join personal. Keep the original Blinking Star family."""
sid='SID_神秘の加護（加入）'
name='MSID_FW_DawnsJudgment'
helpkey='MSID_H_FW_DawnsJudgment'
texts={
'en':("Dawn's Judgment","Grants Atk+5 and Hit+20 during combat against\nundead foes. Halves the sand cost of\nAurora's blessing."),
'CNzh':('黎明裁决','与冥魔战斗时，攻击力+5、命中+20。\n欧若拉的加护消耗减半。'),
'TWzh':('黎明裁決','與冥魔戰鬥時，攻擊力+5、命中+20。\n歐若拉的加護消耗減半。'),
'ja':('暁の裁き','戦闘時、敵が冥魔なら、\n攻撃力+5、命中+20\nアウロラの加護の消費が半減する'),
'ko':('여명의 심판','전투 시 적이 명귀 속성이면\n공격력 +5, 명중 +20.\n아우로라의 가호 소비가 반감된다'),
'de':('Urteil der Morgenröte','Gewährt im Kampf gegen wandelnde Tote\nAngriff +5 und Treffer +20. Halbiert die\nKosten für Auroras Segen.'),
'es':('Juicio del alba','Contra muertos vivientes, otorga Ata +5 y\nGol +20 en combate. Reduce a la mitad el\ncoste de la Bendición de Aurora.'),
'fr':("Jugement de l’aurore","Confère Atq +5 et Préc +20 en combat contre\nles morts-vivants. Réduit de moitié le coût\nde la Bénédiction d’Aurora."),
'it':("Giudizio dell'alba","Contro i cadaveri, conferisce Att +5 e Col +20\ndurante lo scontro. Dimezza il consumo\ndella Benedizione di Aurora.")}
def apply(s):
 assert s.get(sid,33)==[['SID_冥魔']]
 assert [s.get(sid,i) for i in range(57,62)]==[0,0,5,5,0]
 s.sptr(sid,0,name);s.sptr(sid,2,helpkey)
 s.strs(sid,3,[])
 for j,v in enumerate([5,5,0,0,20],57):s.num(sid,j,v)
def messages(m,lang):
 n,h=texts[lang if lang.endswith('zh') else lang[2:]]
 if lang=='USes':h=h.replace('coste','costo')
 assert len(h.splitlines())<=3 and max(map(len,h.splitlines()))<=(24 if lang.endswith('zh') else 55)
 for key,text,template in [(name,n,'MSID_MysticalProtection'),(helpkey,h,'MSID_H_MysticalProtection')]:
  m.add(key,text.encode()+b'\0',template)
