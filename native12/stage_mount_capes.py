"""Stage the capes on horses (2026-12-24; mount_capes.py) on a copy of the latest stage, the way stage_encelite.py does it (new
folder capes-*). No RomFS file changes. Run relocate.py afterwards: the Mods IPS gets the mount_capes.py words. Then the tests
(test_mount_capes.py), package.py, update.py, setup_live.py. argv: expected latest stage name."""
import sys
from stage_encelite import stage
if __name__=='__main__':stage(sys.argv[1],'capes-')
