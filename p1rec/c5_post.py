# runs at the end of c5_save.py: every pair in every 84-unit support table set to maximum
_m = 0
for at in _copies(p, NN, NEWH):
    for k in range(NN):
        o = at + 2 + 4 + 12 * k
        if struct.unpack_from('<I', p, o)[0] != 3200: struct.pack_into('<I', p, o, 3200); _m += 1
core.SaveTree.read(p); core.SaveFile(p).units()
log.append(('pairs raised to max', _m, 'level', LEVEL))
