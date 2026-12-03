import sys,os;sys.path.insert(0,'/home/claude')
import msbtx
MOD='/home/claude/out143/04007EF01F8AE000/Mods/romfs/Msg/'; VAN='/home/claude/msg_in/usen/'
def txt(M,l): return bytes(M.texts[M.labels[l]]).decode('utf-16-le','replace') if False else M.texts[M.labels[l]]
for lang in ['USen']:
    for fn in sorted(os.listdir(MOD+lang)):
        M,_=msbtx.load(MOD+lang+'/'+fn)
        vp=VAN+lang+'/'+fn
        if not os.path.exists(vp): print('NO VANILLA',fn); continue
        V,_=msbtx.load(vp)
        add=[l for l in M.labels if l not in V.labels]
        chg=[l for l in M.labels if l in V.labels and M.texts[M.labels[l]]!=V.texts[V.labels[l]]]
        print(f'== {fn}: +{len(add)} ~{len(chg)}')
        def dec(b): 
            try: return b.decode('utf-8','replace')[:110].replace('\n',' / ')
            except: return b[:60]
        for l in add+chg:
            print('   ','+' if l in add else '~',l, '|', dec(M.texts[M.labels[l]]))
