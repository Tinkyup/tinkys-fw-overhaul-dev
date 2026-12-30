import zipfile,hashlib,os
O="/mnt/c/Switch/Fire Emblem Fortune's Weave/ObeliskChamber-0.2.0/mods/"
z=zipfile.ZipFile('/home/claude/deliver195/native12/release210-december29/Tinkys.FW.Overhaul.v2.1.0.Native.1.2.zip')
diff=[];n=0
for i in z.infolist():
    r=i.filename.split('/',1)[1]; n+=1
    if hashlib.sha256(z.read(i)).digest()!=hashlib.sha256(open(O+r,'rb').read()).digest(): diff.append(r)
live=sum(len(f) for d,_,f in os.walk(O+'Mods'))
print(n,'entries; differ from the live mods folder:',diff,'; live Mods files',live)
us=[i.filename for i in z.infolist() if '/USen/' in i.filename]
print('USen',len(us),'EUen equal',all(z.read(u)==z.read(u.replace('/USen/','/EUen/')) for u in us))
print('underscore in name', '_' in 'Tinkys.FW.Overhaul.v2.1.0.Native.1.2.zip')
