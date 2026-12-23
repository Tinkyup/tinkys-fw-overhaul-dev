"""Run package.py with the installed CHANGES.md (the live zip's, from enemyai-h7x5mije) plus the Mars and Credna
entries, instead of the shared checkout's file (that one also carries Kalla entries that are on hold)."""
import sys,zipfile
sys.path.insert(0,'/home/claude/native12')
import package
W='/home/claude/deliver195/native12/'
live=zipfile.ZipFile(W+'enemyai-h7x5mije/Tinkys FW Overhaul 1.2 WIP.zip').read('04007EF01F8AE000/CHANGES.md')
text=live.rstrip(b'\n')+b'\n'+open(W+'mars-sash/entry.md','rb').read()+open(W+'credna-chain/entry.md','rb').read()
_audit=package.audit
def audit():
    f=_audit(); assert f['CHANGES.md'].startswith(live.rstrip(b'\n')[:200]); f['CHANGES.md']=text; return f
package.audit=audit
package.main()
