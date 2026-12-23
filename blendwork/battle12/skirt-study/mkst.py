p='/home/claude/native12/stage_credna_snug.py'; t=open(p).read()
t=t.replace('''"""Stage Credna's snug chain shells (owner card 2026-12-23 11:43Z "Install the snug shells"; blendwork/battle12/hoodD/chain/
apply_snug.py on Credna.blend, then export_game.py --credna and battle_fit12 atlas/pack/check for x06) on top
of the live stage. Only Mods/romfs/Character/CD/x06/CD_x06.bfres.zst changes (its material must stay the same);
every other file of the stage is copied byte for byte. Stops unless latest.txt names the expected stage, the
staged CD_x06 is the fitted form of the backed-up pack (deliver195/native12/credna-snug/before), and the new
model keeps every vertex off the chain exactly. Idempotent. argv: expected stage name."""''',
'''"""Stage Credna's back plate and skirt panel fixes (owner 2026-12-23 15:19Z "there is slight clipping of the back plate
into the hood"; skirt request relayed 15:20Z "can you make this pattern not look stretched and messy") on top of the live
stage. The plate: deliver195/native12/credna-plate/port.py, norm.py, anchor.py on Credna.blend, then export_game.py
--credna and battle_fit12 atlas/pack/check for x06. The skirt: clearance.py keeps the rear centre panel of the x06 train
off the shins. Only Mods/romfs/Character/CD/x06/CD_x06.bfres.zst changes (its material must stay the same); every
other file of the stage is copied byte for byte. Stops unless latest.txt names the expected stage, the staged CD_x06
is the backed-up pack fitted by the backed-up clearance.py (deliver195/native12/credna-plate/before), only the Dress
and Keep shapes change, and the Keep shape is exactly the old pack with the new clearance.py. Idempotent.
argv: expected stage name."""''')
t=t.replace("bak=work/'credna-snug/before'","bak=work/'credna-plate/before'")
t=t.replace("""def others(d):
    return {x[0]:x[1].tobytes() for x in A.bfres_shapes(d) if x[0].startswith(('CD_x06_Add','CD_x06_Body','CD_x06_Keep','CD_x06_PartsA'))}
""","""def others(d,keep=('CD_x06_Add','CD_x06_Body','CD_x06_PartsA')):
    return {x[0]:(x[1].tobytes(),x[2].tobytes(),x[3].tobytes()) for x in A.bfres_shapes(d) if x[0].startswith(keep)}

def old_expected(out,raw):
    import importlib.util
    s=importlib.util.spec_from_file_location('clearance_before',bak/'clearance.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
    return m.expected(out,'x06',raw)
""")
t=t.replace("""    assert expected(old/'Mods','x06',decode((bak/'CD_x06.bfres.zst').read_bytes()))==prev,'staged CD_x06 is not the backed-up build'
    a,b=robe(prev),robe(new);assert a.shape==b.shape
    assert others(prev)==others(new),'a shape other than the dress changed'
""","""    old_raw=decode((bak/'CD_x06.bfres.zst').read_bytes())
    assert old_expected(old/'Mods',old_raw)==prev,'staged CD_x06 is not the backed-up build'
    a,b=robe(prev),robe(new);assert a.shape==b.shape
    assert others(prev)==others(new),'a shape other than the dress and train changed'
    k=('CD_x06_Keep',)
    assert others(expected(old/'Mods','x06',old_raw),k)==others(new,k),'the train is not the old pack with the new clearance'
    assert others(prev,k)!=others(new,k),'train unchanged'
""")
t=t.replace("prefix='credna-snug-'","prefix='credna-plate-'")
assert t.count('credna-plate')>=3
open('/home/claude/native12/stage_credna_plate.py','w').write(t); print('ok')
