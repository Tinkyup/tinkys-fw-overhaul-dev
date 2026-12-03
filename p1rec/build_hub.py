import sys,struct,json,math
sys.path.insert(0,'/home/claude'); sys.path.insert(0,'/home/claude/gd'); sys.path.insert(0,'/home/claude/lord195')
from isfile import IsFile
SRC='/home/claude/out143/04007EF01F8AE000/Mods/romfs/GameData/HubDispos/Hub_000.bin'
GROUP='キャラ_A1_1部'; RS=280
SLOTS=[(96,104),(120,128),(144,152),(168,176),(192,200),(216,224)]
UNITS=['フォトナ','マーズ','スミルノス','クレール','ジュラ','カーラ','アウロラ','イシュマール','タホウニア','トロイア',
       'ボナパルテ','トビヤス','カストール','アナトリア','セントリオン','ベルトラン','コウカ','マーナ','アンナ','クラプカ',
       'オルヘル','アスワン','ウーシュラ','ティアラ','ペペ','ファビオ','ディエゴ','サラン']
LORD={'ベルトラン':'BEL','オルヘル':'ORH','アナトリア':'ANH'}
DAYS=['月','火','水','木','金','土','日']
def spots(n):
    c=[p for p in json.load(open('/home/claude/lord195/cands.json')) if 39<=p[1]<=63]
    assert len(c)>=n,len(c); return c[:n]
def build(dst):
    F=IsFile(open(SRC,'rb').read())
    lo=F.find_label(GROUP); c=struct.unpack_from('<H',F.data,lo+0x12)[0]; b=F.target(lo+0x20)[1]
    tmpl=next(b+RS*k for k in range(c) if F.ptr.get(b+RS*k+32) and F.target(b+RS*k+32)[1]=='PID_ダンテ')
    tbytes=bytes(F.data[tmpl:tmpl+RS]); tptr={t-tmpl:F.ptr[t] for t in F.ptr if tmpl<=t<tmpl+RS}
    # every group's rows share one running id at +0x16
    gmax=0
    for lo2,_ in F.labels:
        try:
            cc=struct.unpack_from('<H',F.data,lo2+0x12)[0]; tg=F.target(lo2+0x20)
        except Exception: continue
        if tg and tg[0]=='d' and cc and cc<5000:
            for k in range(cc):
                o=tg[1]+RS*k
                if o+RS<=len(F.data): gmax=max(gmax,struct.unpack_from('<H',F.data,o+0x16)[0])
    end=b+RS*c; n=len(UNITS); F.insert(end,RS*n); lo=F.find_label(GROUP)
    pos=spots(n); out=[]
    for i,k in enumerate(UNITS):
        o=end+RS*i; F.data[o:o+RS]=tbytes
        for rel,v in tptr.items():
            if rel<96 or rel>=240: F.ptr[o+rel]=v
        struct.pack_into('<H',F.data,o+0x10,c+i); struct.pack_into('<H',F.data,o+0x16,gmax+1+i)
        F.set_ptr(o+32,('s','PID_'+k)); F.set_ptr(o+40,('s',k+'_FW'))
        x,y,z,a=pos[i]; struct.pack_into('<4f',F.data,o+80,x,y,z,a)
        sc=[('曜日指定',[DAYS[i%7]])]
        if k in LORD: sc.append(('!主人公',[LORD[k]]))
        sc+=[('!キャラ配置済',[k]),('自由行動',[]),('月会話',[])]
        for (so,ao),item in zip(SLOTS,sc+[None]*(6-len(sc))):
            for rr in (so,ao+8): F.ptr.pop(o+rr,None)
            struct.pack_into('<Q',F.data,o+so,0); struct.pack_into('<HH',F.data,o+ao,0,8)
            if item is None: continue
            name,args=item; F.set_ptr(o+so,('s',name))
            if args:
                arr=F.append(bytes(8*len(args)))
                for q,s in enumerate(args): F.set_ptr(arr+8*q,('s',s))
                struct.pack_into('<HH',F.data,o+ao,len(args),8); F.set_ptr(o+ao+8,('d',arr))
        out.append((k,DAYS[i%7],pos[i]))
    struct.pack_into('<H',F.data,lo+0x12,c+n)
    open(dst,'wb').write(F.encode()); return out
if __name__=='__main__':
    for r in build(sys.argv[1]): print(r)
