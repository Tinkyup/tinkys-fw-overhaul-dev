"""Code patch 'Keep Own Mount' (version confirmed by the owner in game, 2026-11-27).
The party mount-list sync (0x9480E0 / release 0x948FE0) empties a unit's mount slot when
 a) the unit joins the army side and its mount is not in the list and no free match exists (0x9482D4), or
 b) the unit leaves the army side while the list has an entry owned by it (0x949114).
The mod's Dagda start-up moves the lords Absent -> Away and they re-enter by placement, so their mounts were dropped
and they rode the class default. Both Unit::SetRide(unit, empty) calls are removed."""
import os,glob
from gapasm import *
def chk(a,t):
    i=next(md.disasm(bytes(mem[a:a+4]),a)); assert (i.mnemonic+' '+i.op_str)==t,(hex(a),i.mnemonic,i.op_str)
for f in glob.glob(R+'Keep Own Mount/exefs/*.ips'): os.remove(f)
chk(0x9482d4,'bl #0x6d4650'); chk(0x949114,'bl #0x6d4650')
chk(0x9490d4,'tbnz w19, #0x1f, #0x94912c'); chk(0x9490d0,'ldr w19, [x11, #0x14]')
# release: leave the list entry owned by the departing unit (no owner clear, no owner-map erase) -> the mount is not
# returned to stock, so it cannot be handed to someone else while the unit is away
code={0x9482d4:asm('nop'),0x949114:asm('nop'),0x9490d4:b(0x9490d4,0x94912c,False)}
U=used(); assert not any((a+k) in U for a in code for k in range(4))
write_ips('Keep Own Mount',code); print(len(code),'records')
