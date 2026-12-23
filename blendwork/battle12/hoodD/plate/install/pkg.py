"""Run package.py with the installed CHANGES.md (the live mods folder's, = the checkout's at 52c919e6) plus the
Credna back plate and skirt panel entry, instead of the shared checkout's file."""
import sys
sys.path.insert(0,'/home/claude/native12')
import package
live=open("/mnt/c/Switch/Fire Emblem Fortune's Weave/ObeliskChamber-0.2.0/mods/CHANGES.md",'rb').read(); chk=open('/home/claude/out143/04007EF01F8AE000/CHANGES.md','rb').read()
text=live.rstrip(b'\n')+b'\n'+open('/home/claude/deliver195/native12/credna-plate/entry.md','rb').read()
_audit=package.audit
def audit():
    f=_audit(); assert f['CHANGES.md']==chk,'package.audit did not read the checkout CHANGES.md'; f['CHANGES.md']=text; return f
package.audit=audit
package.main()
