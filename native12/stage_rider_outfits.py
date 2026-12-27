"""Stage the rider outfits (rider_outfits.py) on a copy of the latest stage, the way stage_encelite.py does it (new folder
riders-*): AssetTable.bin gets their rows, Character/CD their models; every other RomFS file stays as it is. Run relocate.py
afterwards (mount_capes_table.py also names the copies, so the Mods IPS changes), then the tests (test_rider_outfits.py),
package.py, update.py, setup_live.py. argv: expected latest stage name [stage before the first rider outfit, capes-v9o2jgjs].
With the second one the table is built from that stage's AssetTable: changing a row that is already there leaves its old data in the file,
and test_battle.py compares the bytes. It must hold the same values as the latest stage's table with the same rows."""
import shutil
from stage_encelite import stage
from rider_outfits import *
def same(a,b):
    """the same rows; only whole rider outfits may stand in another order, since those installed earlier come first in one table and in the order of RIDERS in the other
    (rows of two outfits never match at once; test_rider_outfits.py checks every unit, look and class on the staged table)"""
    A,B=IsFile(a),IsFile(b)
    if any(values(A,j)!=values(B,j) for j in range(1,5)):return False
    def parts(f,raw):
        game,mine=[],{}
        for v,(_,m) in zip(values(f,0),rules(raw),strict=True):
            if plain(m) in OLD_COPIES-{*RIDERS,*NEAR,*WHOLE}:continue
            if plain(m) in {**RIDERS,**NEAR,**WHOLE}:mine.setdefault(plain(m),[]).append(v)
            else:game.append(v)
        return game,mine
    return parts(A,a)==parts(B,b)
def main(expect,clean=None):
    prior=work/expect
    with (work/'romfs.csv').open(encoding='utf-8-sig') as f:rows=list(csv.reader(f))
    hit,=[r for r in rows[1:] if r[:2]==['Mods',TABLE]]
    old=(prior/'Mods'/TABLE).read_bytes();assert hit[-1]==sha(decode(old))
    table=route(old)
    if clean:
        fresh=route((work/clean/'Mods'/TABLE).read_bytes());assert same(fresh,table),'the table changed since '+clean;table=fresh
    stage(expect,'riders-')
    new=work/(work/'latest.txt').read_text().strip()
    put={TABLE:table,**files()}
    have={(r[0],r[1]):r for r in rows[1:]}
    for rel,b in put.items():
        p=new/'Mods'/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
        if rel==TABLE:
            if 'rider outfits' not in hit[2]:hit[2]+=' + rider outfits'
            hit[-1]=sha(decode(b))
        elif ('Mods',rel) in have:have['Mods',rel][-1]=sha(decode(b))
        else:
            assert not ancestor(rel).exists() and not (native/rel).exists()
            rows.append(['Mods',rel,'rider outfit','-','-','-',sha(decode(b))])
    # models of copies that no row uses any more
    drop={f'romfs/Character/CD/{n[3:]}/{n}.{e}.zst' for n in OLD_COPIES-{*RIDERS,*NEAR,*WHOLE} for e in ('bfres','matb')}
    for rel in drop:
        p=new/'Mods'/rel;p.unlink(missing_ok=True)
        if p.parent.is_dir() and not any(p.parent.iterdir()):p.parent.rmdir()
    rows=[r for r in rows if not(r[0]=='Mods' and r[1] in drop)]
    a,b=[{q.relative_to(s/'Mods').as_posix():q for q in (s/'Mods').rglob('*') if q.is_file()} for s in (prior,new)]
    differ={q for q in b if q not in a or a[q].read_bytes()!=b[q].read_bytes()}
    assert a.keys()-b.keys()<=drop and not b.keys()&drop and differ<=put.keys(),differ
    with (new/'preview-romfs.csv').open('w',encoding='utf-8-sig',newline='') as f:csv.writer(f).writerows(rows)
    shutil.copy2(new/'preview-romfs.csv',work/'romfs.csv')
    print('Changed',sorted(differ),flush=True)
if __name__=='__main__':main(*sys.argv[1:])
