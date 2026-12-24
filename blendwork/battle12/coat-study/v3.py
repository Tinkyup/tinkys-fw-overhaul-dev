from met import *
def frames(key,clip,frs,ovr={},yaws=(180,120,-120),b=None,sz=460,sc=240,pit=0):
    s=scene(key);A=s.clips[clip];cl=Cloth(s.b,ovr);cl.run(s.b.pose(A,0),300);out={}
    for k in range(len(A.fr)):
        W=cl.run(s.b.pose(A,k))
        if A.fr[k] in frs:
            T,C,I=s.tris(W);h=W[s.b.ix['Jnt_C_Hip']];fwd=np.degrees(np.arctan2(h[0,2],h[2,2]))
            im=Image.fromarray(np.hstack([view(T,C,I,fwd+y,pit,c=(h[0,3],h[1,3]-.1,h[2,3]),scale=sc,H=sz,Wd=sz)[0] for y in yaws]))
            ImageDraw.Draw(im).text((5,5),f'{key} {clip} {A.fr[k]} poke {poke(s,W):.0f}',fill=(0,0,0));out[A.fr[k]]=np.asarray(im)
    return [out[f] for f in frs]
if __name__=='__main__':
    fr=(125.,138.,144.,150.,160.)
    Image.fromarray(np.vstack([np.hstack(x) for x in zip(frames('x04','AttackC',fr),frames('v004','AttackC',fr))])).save('v3.jpg',quality=85)
    s=scene('x04');A=s.clips['AttackC']
    for f in(120,132,144,156):
        W=s.b.pose(A,f*2);H=np.linalg.inv(W[s.b.ix['Jnt_C_Hip']]);R0=np.linalg.inv(s.b.W0[s.b.ix['Jnt_C_Hip']])
        print(f,{n[6:]:[round(float(np.degrees(np.arccos(np.clip((( (R0@s.b.W0[s.b.ix[n]])[:3,0]*(H@W[s.b.ix[n]])[:3,0]).sum()),-1,1)))))] for n in ['Jnt_C_Skirt%s0'%c for c in 'ABCDEFGH']+['Jnt_L_Leg1','Jnt_R_Leg1','Jnt_C_Spine1','Jnt_C_Mant0']})
    print({c:s.b.W0[s.b.ix['Jnt_C_Skirt%s0'%c]][:3,3].round(2).tolist() for c in 'ABCDEFGH'})
