"""Stage the command battle fix (2026-12-24; charm_match.py, Lists) on a copy of the latest stage, like stage_shipslots.py.

Copies the latest stage (every folder but before-*, plus before-jobintro, which test_jobintro.py reads) to a new encmatch-*
stage and points latest.txt at it. No RomFS file changes. Run relocate.py afterwards: the Mods IPS changes one existing word
(0xf84054, adrp x1 to a branch) and the charm_match.py words. Then the tests, package.py, update.py, setup_live.py.
argv: expected latest stage name."""
from common import *
import shutil,tempfile
def stage(expect):
    latest=work/'latest.txt'
    prior=work/latest.read_text().strip()
    assert prior.resolve().parent==work.resolve() and prior.name==expect,(prior.name,expect)
    new=Path(tempfile.mkdtemp(prefix='encmatch-',dir=work))
    print('Stage',new,flush=True)
    for name in ('latest.txt','romfs.csv','manifest.csv','relocations.csv','extra-words.csv','coverage.csv'):shutil.copy2(work/name,new/('before-'+name))
    for d in sorted(prior.iterdir()):
        if d.is_dir() and (not d.name.startswith('before-') or d.name=='before-jobintro'):shutil.copytree(d,new/d.name)
    latest.write_text(new.name+'\n')
    print('Previous stage',prior.name,flush=True)
if __name__=='__main__':stage(sys.argv[1])
