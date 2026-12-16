"""Temporary Eden-only menu trace for 7cba375. Never included in the pack."""
import ast, os, sys, struct, tempfile
from pathlib import Path
from install_live import ROOT, TARGETS
from patch_publish import encode
import fwsw
sys.path.insert(0,str(ROOT/'exefs'))
os.chdir(ROOT/'exefs')
import gapasm as ga

source, = (ROOT/'out143/04007EF01F8AE000/Mods/exefs').glob('DB93*.ips')
base = source.read_bytes()
dest = TARGETS[1]/'Mods/exefs'/source.name
out = ROOT/'deliver195/duel-probe'
out.mkdir(exist_ok=True)
records = {}
i = 5
while base[i:i+4] != b'EEOF':
    a,n = struct.unpack_from('>IH',base,i)
    assert n and a not in records
    records[a] = base[i+6:i+6+n]
    i += 6+n
assert encode(records) == base
tree = ast.parse((ROOT/'p1rec/duel_code.py').read_text())
log, = [ast.literal_eval(t.value) for t in ast.walk(tree) if isinstance(t,ast.Assign)
        and isinstance(t.targets[0],ast.Name) and t.targets[0].id=='C0' and isinstance(t.value,ast.List)]
items = list(log)
hooks = {}
def trace(a,original,tag,args):
    old = records.get(a+256,ga.mem[a:a+4])
    t = next(ga.md.disasm(bytes(old),a))
    assert t.mnemonic+' '+t.op_str == original,(hex(a),t.mnemonic,t.op_str)
    name = 'probe'+tag
    hooks[a] = name
    # Run original first. Preserve all state across the diagnostic.
    op = original.replace('bl #','bl @')
    items.extend([('L',name),op,'stp x9,x10,[sp,#-0x30]!','stp x11,x12,[sp,#0x10]',
                  'stp x13,x30,[sp,#0x20]','mov w9,#%d'%ord(tag)] + args + [
                  'bl {LOG}','ldp x13,x30,[sp,#0x20]','ldp x11,x12,[sp,#0x10]',
                  'ldp x9,x10,[sp],#0x30'])
    if op.startswith('bl '):
        items.extend(['adrp x30,%#x'%((a+4)&~4095),'add x30,x30,#%#x'%((a+4)&4095)])
    items.append('b @%#x'%(a+4))

# FWI/G: direct skill and resolved Duel handles, or native gimmick lock.
trace(0x18d52b8,'cmp w8, w20','I',['mov w10,w20','mov w11,w8','ldrb w12,[x19,#0x828]','ldrh w13,[x19,#0x248]'])
trace(0x1a33ad4,'mov w0, wzr','G',['ldr w10,[x19,#0x54]','mov w11,w8','mov w12,wzr','mov w13,wzr'])
trace(0x18d5e38,'cmp w0, #0x10','M',['mov w10,w0','mov w11,w20','ldrb w12,[x19,#0x828]','ldrh w13,[x19,#0x248]'])
trace(0x1db1f4,'cmp w1, w22','D',['mov w10,w22','mov w11,w1','ldr w12,[x19,#0xc]','ldr w13,[x19,#0x10]'])
trace(0x1de0cc,'bl #0x756a10','B',['mov w10,w23','mov w11,w0','ldp w12,w13,[sp,#0x80]'])
trace(0x1df010,'ldrb w8, [sp, #0x45]','T',['mov w10,w23','mov w11,w8','ldrb w12,[sp,#0x73]','ldrb w13,[x20,#0x828]'])
trace(0x1df158,'bl #0x756b40','V',['mov w10,w23','mov w11,w0','ldrb w12,[x24,#0x828]','ldrh w13,[x24,#0x248]'])
trace(0x1e9cec,'bl #0x6cb7b0','S',['mov w10,w23','mov w11,w0','ldrb w12,[x24,#0x828]','ldrb w13,[x20,#0x828]'])
trace(0x1ee6d0,'mov w21, w22','R',['mov w10,w22','mov w11,w23','ldrb w12,[x19,#8]','ldrb w13,[x19,#0x18]'])
trace(0x1a33b88,'bl #0x18d36b4','E',['ldr w10,[x19,#0x54]','mov w11,w0','ldr w12,[sp,#0x4c]','ldrb w13,[sp,#0x50]'])
g = fwsw.make_gaps2(ga)(0,0)
g.G = list(range(0x1a45300,0x1a45f00,32))
g.cap = {a:8 for a in g.G}
names,code = g.assemble(items)
for a,label in hooks.items():
    code[a] = ga.b(a,names[label],False)
for a,w in code.items():
    assert a in hooks or (a+256 not in records and not any(ga.mem[a:a+4]))
    records[a+256] = struct.pack('<I',w)
probe = encode(records)
for name,data in [('regular',base),('trace',probe)]:
    p = out/(name+'.ips')
    if not p.exists(): p.write_bytes(data)
    assert p.read_bytes()==data
print(len(code),'diagnostic words',len(hooks),'checks')
if sys.argv[1:] in (['--install'],['--restore']):
    assert dest.resolve()==dest and dest.read_bytes() in (base,probe)
    data = probe if sys.argv[1]=='--install' else base
    with tempfile.NamedTemporaryFile(dir=dest.parent,delete=False) as f: f.write(data)
    tmp = Path(f.name)
    try: tmp.replace(dest)
    finally: tmp.unlink(missing_ok=True)
    assert dest.read_bytes()==data
    print(sys.argv[1],dest)
