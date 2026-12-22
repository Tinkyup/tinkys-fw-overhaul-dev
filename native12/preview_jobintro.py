"""Build a disposable game profile with the staged random title demo (code and table). Never install it.

preview_jobintro.py [fresh]: copies the live ObeliskChamber profile, puts the latest stage's
Mods IPS and JobIntro.bin in it, and runs ObeliskChamber's Set up against the copy only, so
its ObeliskChamber.exe has the new code. With `fresh` the copy starts with an empty save
folder (a new player's title screen)."""
from common import *
import shutil,subprocess,tempfile,time
import preview_combat as P
def prepare(fresh=False):
    src=game/'ObeliskChamber-0.2.0'
    stage=work/(work/'latest.txt').read_text().strip()
    dest=Path(tempfile.mkdtemp(prefix='title-check-',dir=work))
    print(dest,flush=True)
    win=lambda p:subprocess.check_output(['wslpath','-w',str(p)],text=True).strip()
    P.shaders(src,dest)
    for name in ('ObeliskChamber.exe','ObeliskChamber.sites','fefw_rt.dll','renhdrum.dll','pipeline_keys.bin',
                 'shader_order.txt','README.txt','LICENSE.txt','LEGAL.txt','build_options.json'):
        if (src/name).exists():shutil.copy2(src/name,dest/name)
    for name in ('exefs','fonts','locales','licenses','mods'):shutil.copytree(src/name,dest/name)
    (dest/'build').mkdir()
    for name in ('objcache-1.2.0','state.json','done.json'):
        q=src/'build'/name
        (shutil.copytree if q.is_dir() else shutil.copy2)(q,dest/'build'/name)
    if fresh:(dest/'save').mkdir()
    else:shutil.copytree(stage/'before-save',dest/'save')
    w=win(dest).replace('\\','/')
    config=(src/'ObeliskChamber.ini').read_text()
    live='C:'+str(src)[6:]
    assert live in config
    config=config.replace(live,w)
    assert 'save_dir = '+w+'/save' in config and 'mods = '+w+'/mods' in config
    (dest/'ObeliskChamber.ini').write_text(config)
    controls=(src/'controls.ini').read_text()
    controls=controls.replace('mode = native','mode = off').replace('show = 1','show = 0').replace('volume = 1\n','volume = 0\n')
    (dest/'controls.ini').write_text(controls)
    for rel,q in [('exefs/'+build+'0'*24+'.ips',stage/'Candidates/Mods.ips.disabled'),
                  ('romfs/GameData/JobIntro.bin',stage/'Mods/romfs/GameData/JobIntro.bin')]:
        new=q.read_bytes()
        assert (dest/'mods/Mods'/rel).read_bytes()!=new,rel
        (dest/'mods/Mods'/rel).write_bytes(new)
    oc=src;python=oc/'tools/python/python.exe';script=oc/'tools/build/fefw_build.py'
    args=[str(python),'-I',win(script),'--exefs',win(native/'exefs'),'--game',win(dest),
          '--base-exefs',win(old/'exefs'),'--jobs',str(max(1,os.cpu_count()*3//4)),'--cpu','fma']
    log=dest/'setup.log';start=time.time()
    with log.open('w',encoding='utf-8') as f:
        r=subprocess.run(args,stdout=f,stderr=subprocess.STDOUT,text=True)
    text=log.read_text(encoding='utf-8',errors='replace')
    print('Set up exit',r.returncode,f'{time.time()-start:.0f} s',flush=True)
    assert r.returncode==0 and '@error' not in text and 'Mods left out' not in text,text[-2000:]
    assert sha((dest/'ObeliskChamber.exe').read_bytes())!=sha((src/'ObeliskChamber.exe').read_bytes())
    assert sha((src/'mods/Mods/romfs/GameData/JobIntro.bin').read_bytes())!=sha((dest/'mods/Mods/romfs/GameData/JobIntro.bin').read_bytes())
    print('Ready',w,flush=True)
if __name__=='__main__':prepare('fresh' in sys.argv[1:])
