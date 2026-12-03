"""Part 1 recruitment: Reliance.bin スカウト sheet rebuilt with extra rows."""
import sys,struct,json
sys.path.insert(0,'/home/claude'); sys.path.insert(0,'/home/claude/gd'); sys.path.insert(0,'/home/claude/work72')
from isfile import IsFile
from isschema import Schema
from dump import cell,key
SRC='/home/claude/gd/x/GameData/Reliance.bin'
DATE='同期_日付_スカウト可能_メインPC'
ROUTES=list(range(1,10))
# new recruits: key -> (renown, support)
NEW={'フォトナ':(12,1),'マーズ':(12,1),'スミルノス':(12,1),'クレール':(12,1),'ジュラ':(12,1),'カーラ':(12,1),
     'アウロラ':(12,1),'イシュマール':(12,5),'ディートリヒ':(11,1),'キリーク':(10,1),'タリムーン':(11,1),
     'ネイサン':(10,1),'タホウニア':(10,1),'トロイア':(10,1),'カストール':(11,1),'アナトリア':(11,1),
     'セントリオン':(11,1),'ベルトラン':(12,1),'セオドラ':(12,1),'コウカ':(10,1),'カイ':(11,1),
     'マーナ':(12,1),'アンナ':(10,1),'レダ':(11,1),'クラプカ':(10,1),'オルヘル':(11,1),'アスワン':(10,1)}
# existing units whose missing routes get filled in
FILL={'ティアラ','ウーシュラ','ゲイツ','ペペ','ファビオ','サラン','バッカニア','ディエゴ','ボナパルテ','トビヤス'}
RENOWN_OVERRIDE={'ボナパルテ':10,'トビヤス':10}
def read_rows(F,ins,t):
    names=[f[0] for f in t['fields']]; rows=[]; cur=None
    for r in range(ins['count']):
        o=ins['rows']+t['rs']*r; k=key(F,o)
        if k: cur=k
        vals=dict(zip(names,[cell(F,o,f) for f in t['fields']]))
        rows.append({'pid':cur,'first':bool(k),'v':vals,'id':struct.unpack_from('<H',F.data,o+0x16)[0]})
    return rows
def plan(rows):
    groups={}; order=[]
    for r in rows:
        if r['pid'] not in groups: groups[r['pid']]=[]; order.append(r['pid'])
        groups[r['pid']].append(dict(r['v']))
    for pid in order:
        k=pid[4:]
        if k not in FILL: continue
        g=groups[pid]
        for row in g:
            row['必要フラグ']=[x for x in row['必要フラグ'] if not x.startswith('!加入_')]
            if k in RENOWN_OVERRIDE: row['名声レベル']=RENOWN_OVERRIDE[k]
        have={row['ルート'] for row in g}
        base=next((row for row in g if row['ルート']==9),g[-1])
        for rt in ROUTES:
            if rt not in have:
                n=dict(base); n['ルート']=rt; g.append(n)
        g.sort(key=lambda row:row['ルート'])
    for k,(ren,sup) in NEW.items():
        pid='PID_'+k; assert pid not in groups,pid
        groups[pid]=[{'ルート':rt,'支援レベル':sup,'名声レベル':ren,'属性':0,'必要フラグ':[DATE],'スカウト終了フラグ':[],
                      '種類':0,'交渉難易度':1,'必要アイテム':None,'必要数':0,'引数':[],'匂わせタイプ':0,
                      '匂わせフラグ段階':[],'匂わせラベル共通引数':[]} for rt in ROUTES]
        order.append(pid)
    for row in groups['PID_フォトナ']: row['種類']=2; row['必要数']=65535   # gold recruit (field max)
    for k in ('ベルトラン','カストール','アウロラ'):      # pardoned / released with Solel's Permission
        for row in groups['PID_'+k]:
            row['種類']=1; row['必要アイテム']='IID_FW_ソレルの許可'; row['必要数']=1; row['名声レベル']=1
    return [(pid,groups[pid]) for pid in order]
def build(dst):
    F=IsFile(open(SRC,'rb').read()); S=Schema(F); ins=S.inst[3]; t=S.types[ins['type']]; rs=t['rs']
    rows=read_rows(F,ins,t); groups=plan(rows)
    total=sum(len(g) for _,g in groups); old=ins['count']; start=ins['rows']; end=start+rs*old
    idmax=max(r['id'] for r in rows)
    F.insert(end,rs*(total-old))
    # clear the whole block: pointers and labels inside it
    blk_end=start+rs*total
    for sl in [s for s in F.ptr if start<=s<blk_end]: F.ptr.pop(sl)
    F.slot_order=[s for s in F.slot_order if not (start<=s<blk_end)]
    F.labels=[l for l in F.labels if not (start<=l[0]<blk_end)]
    F.data[start:blk_end]=bytes(rs*total)
    off={f[0]:f[3] for f in t['fields']}
    def strlist(a,items):
        if not items: struct.pack_into('<HH',F.data,a,0,8); return
        arr=F.append(bytes(8*len(items)))
        for j,s in enumerate(items): F.set_ptr(arr+8*j,('s',s))
        struct.pack_into('<HH',F.data,a,len(items),8); F.set_ptr(a+8,('d',arr))
    old_ids=iter(r['id'] for r in rows); n=0; nid=idmax
    orig_count={pid:sum(1 for r in rows if r['pid']==pid) for pid,_ in groups}
    for pid,g in groups:
        for j,v in enumerate(g):
            o=start+rs*n
            if j==0: F.set_ptr(o+8,('s',pid)); F.labels.append([o,pid])
            struct.pack_into('<HHH',F.data,o+0x10,n,1,0)
            nid+=1; struct.pack_into('<H',F.data,o+0x16,nid)
            struct.pack_into('<BBH',F.data,o+off['ルート'],v['ルート'],v['支援レベル'],v['名声レベル'])
            F.data[o+off['属性']]=v['属性']
            F.data[o+off['種類']]=v['種類']; F.data[o+off['交渉難易度']]=v['交渉難易度']
            if v['必要アイテム']: F.set_ptr(o+off['必要アイテム'],('s',v['必要アイテム']))
            struct.pack_into('<H',F.data,o+off['必要数'],v['必要数'])
            F.data[o+off['匂わせタイプ']]=v['匂わせタイプ']
            for fn in ('必要フラグ','スカウト終了フラグ','引数','匂わせフラグ段階','匂わせラベル共通引数'): strlist(o+off[fn],v[fn])
            n+=1
    F.labels.sort(key=lambda l:l[0])
    at=ins['at']+(rs*(total-old) if ins['at']>=end else 0)
    struct.pack_into('<H',F.data,at+0x12,total)
    open(dst,'wb').write(F.encode())
    return groups
if __name__=='__main__':
    g=build(sys.argv[1])
    json.dump([(p,x) for p,x in g],open('/home/claude/p1rec/scout_plan.json','w'),ensure_ascii=False)
    print('groups',len(g),'rows',sum(len(x) for _,x in g))
