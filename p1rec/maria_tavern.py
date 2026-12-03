import sys,struct
sys.path.insert(0,'/home/claude'); sys.path.insert(0,'/home/claude/gd')
exec(open('/home/claude/p1rec/build_hub2.py').read().split('log=[]')[0])
RS,SL=CH
def row_of(group,k): lo,c,b=grp(group); return b+RS*k
def setpos(o,x,y,z,a):
    for off,v in zip((80,84,88,92),(x,y,z,a)): struct.pack_into('<f',F.data,o+off,v)
def setstr(o,off,v): F.ptr.pop(o+off,None); F.set_ptr(o+off,('s',v))
# Part 1: Thursday row = recruit spot only while she hasn't joined; new daily row once she has
P1='キャラ_A1_1部'
o=row_of(P1,125); assert s(o+32)=='PID_マーナ' and s(o+40)=='マーナ_FW'
sc=get_scripts(o,SL); assert sc==[('曜日指定',['木']),('!キャラ配置済',['マーナ']),('自由行動',[]),('月会話',[])],sc
set_scripts(o,SL,[('曜日指定',['木']),('!加入中',['マーナ']),('!キャラ配置済',['マーナ']),('自由行動',[]),('月会話',[])])
n=append_row(P1,RS,row_of(P1,125)); setstr(n,40,'マーナ_FW自由')
set_scripts(n,SL,[('加入中',['マーナ']),('!キャラ配置済',['マーナ']),('自由行動',[]),('月会話',[])])
# Part 3: street row out, tavern stage row in
P3='キャラ_A1_3部'
o=row_of(P3,21); assert s(o+32)=='PID_マーナ',s(o+32)
tmpl=bytes(F.data[o:o+RS])
T='キャラ_A70_3部'
n=append_row(T,RS,o)            # copy of her Part 3 row into the tavern group
setstr(n,40,'マーナ_FW3部酒場'); setpos(n,0.0,1.0,-12.0,0.0)
set_scripts(n,SL,[('加入中',['マーナ']),('!指定チャプター',['3','4']),('!キャラ配置済',['マーナ']),('自由行動',[]),('月会話',[])])
o=row_of(P3,21); assert s(o+32)=='PID_マーナ'
delete_rows(P3,RS,[o])
open(P,'wb').write(F.encode())
