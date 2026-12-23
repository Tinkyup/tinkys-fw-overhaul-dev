import csv,hashlib
O="/mnt/c/Switch/Fire Emblem Fortune's Weave/ObeliskChamber-0.2.0/mods/"
rows=list(csv.DictReader(open('/home/claude/deliver195/native12/credna-plate-y756qw4p/before-manifest.csv',encoding='utf-8-sig')))
bad=[r['File'] for r in rows if hashlib.sha256(open(O+r['File'],'rb').read()).hexdigest()!=r['SHA256']]
print(len(rows),'live files vs demoground manifest; mismatches',bad)
