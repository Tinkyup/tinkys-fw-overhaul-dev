import sys; sys.path.insert(0, '/home/claude/p1rec/hubfill'); sys.path.insert(0, '/home/claude')
import engine, d_gods, msbtx
engine.SPK.update({'Jun': 'ジュラ', 'Cla': 'クレール', 'Car': 'カーラ', 'Mar': 'マーズ', 'Smi': 'スミルノス', 'Aur': 'アウロラ', 'Ann': 'アンナ', 'Kra': 'クラプカ', 'Tah': 'タホウニア', 'Gra': 'グラディウス', 'Asw': 'アスワン'})
D = d_gods.D
pos = []
for lang in ('USen', 'CNzh'):
    M, _ = msbtx.load(engine.G + lang + '/Roster.msbt.zst'); pos.append(M.texts[M.labels['MID_Roster_Position_Ann_001']].split(b'\0')[0].decode('utf8'))
D['Roster']['MID_Roster_Position_Ann_003'] = tuple(pos)
engine.run(D, donors=('Gil', 'Tro', 'Lon', 'Cas', 'Tah'))
