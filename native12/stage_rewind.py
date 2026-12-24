"""Stage the stat match after a rewind to turn 1 (2026-12-24; rewind_match.py) on a copy of the latest stage, the way
stage_encelite.py does it (new folder rewind-*). No RomFS file changes. Run relocate.py afterwards: the Mods IPS gets the
rewind_match.py words. Then the tests, package.py, update.py, setup_live.py. argv: expected latest stage name."""
import sys
from stage_encelite import stage
if __name__=='__main__':stage(sys.argv[1],'rewind-')
