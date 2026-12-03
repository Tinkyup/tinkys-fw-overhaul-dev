import sys,json; sys.path.insert(0,'/home/claude/repo/fefw-editor')
import fefw_core as core
R='/home/claude/repo/fefw-editor/'
U=json.load(open(R+'unit_ids.json',encoding='utf8')); J=json.load(open(R+'job_ids.json',encoding='utf8')); I=json.load(open(R+'item_ids.json',encoding='utf8'))
def wtype(h):
    v=I.get('%08x'%h)
    if not v: return None
    jp=v.get('jp',''); en=(v.get('en') or '').lower()
    for t,ks,es in (('sword',('剣','刀','ブレード','サーベル','ソード'),('sword','blade','katana','saber','rapier')),('lance',('槍','ランス','スピア','トライデント','ジャベリン','矛','戟'),('spear','lance','javelin','trident','pike','halberd')),('axe',('斧','アクス','ハンマー','トマホーク','槌'),('axe','hammer','tomahawk','maul')),('bow',('弓','ボウ'),('bow',)),('gauntlet',('籠手','拳','ガントレット','爪','ナックル','銃','クロー'),('gauntlet','fist','claw','knuckle','gun','cestus'))):
        if any(k in jp for k in ks) or any(e in en for e in es): return t
    return None
def iname(h):
    v=I.get('%08x'%h); return (v.get('en') or v.get('jp')) if v else '%08x'%h
if __name__=='__main__':
    p=bytearray(core.unpack(open('in/Auto','rb').read())); f=core.SaveFile(p)
    for x in f.units():
        its=core.unit_items(f,x)
        nm=[(iname(i.id),wtype(i.id)) for i in its if not i.magic]
        mg=[iname(i.id)+('*' if i.extra else '') for i in its if i.magic]
        print('%-11s %-14s'%(U['%08x'%x.person]['name'],J['%08x'%x.klass]['en']),nm[:5],'| magic:',mg[:9] if not nm or J['%08x'%x.klass]['en'].startswith('The') else len(mg))
