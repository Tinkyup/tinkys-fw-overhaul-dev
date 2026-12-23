"""Run ObeliskChamber Set up for the installed 1.2 pack, then the live checks.

Uses the launcher's own command with the dumps named in ObeliskChamber.ini.
Run it after update.py --install changes any IPS file, with the game and the
launcher closed. The build deletes its generated source at the end, so the
evidence audit_live.py needs is copied into deliver195/native12/proof first.

--allow-launcher: the owner allowed installs and Set up with the ObeliskChamber
launcher open ("YOU DONT NEED TO CLOSE THE LAUNCHER TO INSTALL", 2026-12-23).
With it, only ObeliskChamber-launcher.exe is ignored; any other ObeliskChamber
or fefw process (the game itself) still stops Set up. Default: both must be closed.
"""
from common import *
import configparser,json,re,shutil,subprocess,time
oc=game/'ObeliskChamber-0.2.0'
proof=work/'proof'
python=oc/'tools/python/python.exe'
script=oc/'tools/build/fefw_build.py'
dest=work/(work/'latest.txt').read_text().strip()

def win(p):
    return subprocess.run(['wslpath','-w',str(p)],capture_output=True,text=True,check=True).stdout.strip()
LAUNCHER='obeliskchamber-launcher.exe'
allow_launcher='--allow-launcher' in sys.argv[1:]
def running():
    r=subprocess.run(['tasklist.exe','/fo','csv','/nh'],capture_output=True,check=True).stdout.decode(errors='replace').lower()
    found=[n for n in re.findall(r'(?m)^"([^"]+)"',r) if 'obelisk' in n or 'fefw' in n]
    return [n for n in found if not (allow_launcher and n==LAUNCHER)]
def current():
    r=subprocess.run([str(python),'-I',win(script),'--check','--game',win(oc)],capture_output=True,text=True)
    print('Compiler check',r.returncode,r.stdout.strip(),flush=True)
    return json.loads(r.stdout)['current']

def setup():
    assert not running(),('close the game' if allow_launcher else 'close the game and launcher',running())
    cfg=configparser.ConfigParser()
    cfg.read(oc/'ObeliskChamber.ini',encoding='utf-8-sig')
    assert cfg['fs']['romfs_patch'].replace('C:/','/mnt/c/')==str(native/'romfs')
    assert not (oc/'build/cancel').exists()
    before=sha((oc/'ObeliskChamber.exe').read_bytes())
    assert any(sha(p.read_bytes())==before for p in dest.glob('before-update-*/ObeliskChamber.exe')),'back up the executable first'
    saved=dest/('proof-before-'+before[:8])
    if not saved.exists():shutil.copytree(proof,saved)
    log=dest/'setup-live.log'
    args=[str(python),'-I',win(script),'--exefs',win(native/'exefs'),'--game',win(oc),
          '--base-exefs',win(old/'exefs'),'--jobs',str(max(1,os.cpu_count()*3//4)),'--cpu','fma']
    source=oc/'build/lift/main/module_main.cpp'
    kept=False
    start=time.time()
    with log.open('w',encoding='utf-8') as f:
        f.write(' '.join(args)+'\n')
        p=subprocess.Popen(args,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,errors='replace')
        for line in p.stdout:
            f.write(line)
            f.flush()
            if not kept and line.startswith('@progress compile'):
                # Every module is translated once compiling starts.
                for q in [source,oc/'build/file_layout.txt',*(oc/'build').glob('mod_*.txt')]:
                    shutil.copy2(q,proof/q.name)
                kept=True
            if '@error' in line or 'left out' in line:print(line.strip()[:400],flush=True)
        code=p.wait()
    text=log.read_text(encoding='utf-8')
    print('Set up exit',code,f'{time.time()-start:.0f} s',log,flush=True)
    assert code==0 and '@error' not in text
    assert 'Mods left out' not in text,'a code patch was skipped'
    assert kept,'no compiler evidence'
    done=json.loads((oc/'build/done.json').read_text())
    assert done['main_build_id'].upper()==build
    assert done['exe_sha256']==sha((oc/'ObeliskChamber.exe').read_bytes())
    print('Executable',before[:12],'to',done['exe_sha256'][:12],flush=True)

if __name__=='__main__':
    if current():print('Set up is already current')
    else:
        setup()
        assert current()
    for name in ('check_recruits','audit_live'):
        subprocess.run([sys.executable,'-B',str(root/'native12'/(name+'.py'))],check=True)
