cd /home/claude/deliver195/native12/credna-snug
for b in p16j p24; do CLIP=999MA_W3_Charge EVERY=25 timeout 600 blender -b --factory-startup --disable-autoexec $b.blend --python vsweep.py 2>&1 | grep -E '^VS|Error' > vt_$b.log; done
exit 0
python3 - <<'P'
def rd(f):
    D={}
    for l in open(f):
        t=l.split();
        if t[0]!='VS': print(l); continue
        D[(t[2],t[3])]=set(t[4:])
    return D
a,b=rd('vt_p16j.log'),rd('vt_p24.log')
for k in sorted(a,key=lambda k:(int(k[0]),k[1])): print(k,len(a[k]),len(b[k]),'',sorted(a[k]),sorted(b[k]))
P
