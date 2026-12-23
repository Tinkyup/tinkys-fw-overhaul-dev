import csv,hashlib
O="/mnt/c/Switch/Fire Emblem Fortune's Weave/ObeliskChamber-0.2.0/mods/"
rows=list(csv.DictReader(open('/home/claude/deliver195/native12/credna-chainsym-5qkb5r_3/before-manifest.csv',encoding='utf-8-sig')))
bad=[r['File'] for r in rows if hashlib.sha256(open(O+r['File'],'rb').read()).hexdigest()!=r['SHA256']]
print('live before install:',len(rows),'files checked against aa2cec96 manifest; mismatches',bad)
