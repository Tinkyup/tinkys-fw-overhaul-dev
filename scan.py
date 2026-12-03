import sys,struct,re,json
sys.path.insert(0,'/home/claude/repo/fefw-editor')
import fefw_core as core
u=json.load(open('/home/claude/repo/fefw-editor/unit_ids.json',encoding='utf8'))
p=bytearray(open(sys.argv[1],'rb').read())
recs=[]
for m in re.finditer(rb'\x24\x00\x00\x00\x00\x00',p):
  i=m.start(); ptr=struct.unpack_from('<I',p,i-4)[0]
  # pointer is relative within block? accept if forward and plausible
  recs.append(i-4)
# group into runs: consecutive records
runs=[];cur=[]
for s in recs:
  if cur and s-cur[-1]>0x800: runs.append(cur);cur=[]
  cur.append(s)
if cur: runs.append(cur)
for r in runs:
  if len(r)<3: continue
  print('== run at',hex(r[0]),'n',len(r))
  seen={}
  for k,s in enumerate(r):
    e=r[k+1] if k+1<len(r) else s+0x600
    t=core.tail_at(p,s,e)
    h='%08x'%struct.unpack_from('<I',p,s+10)[0]
    num=p[t-9] if t>=0 else None
    seen.setdefault(num,[]).append(u.get(h,{}).get('name',h))
    print('  ',hex(s),u.get(h,{}).get('name',h),'num',hex(num) if num is not None else None, 'at',hex(t-9) if t>=0 else '')
  d={hex(k):v for k,v in seen.items() if k and len(v)>1}
  print('  DUPLICATES:',d)
