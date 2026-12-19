from pathlib import Path
import os,sys,struct,csv,hashlib,collections,zipfile,zstandard
root=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(root/p) for p in ('','gd','exefs','work72','p1rec')]
game=Path(os.getenv('FW_GAME',"/mnt/c/Switch/Fire Emblem Fortune's Weave"))
old=game/'updates/131072'
base=game/'base'
default12=old/'1.2'
if not (default12/'exefs/main').is_file():
    default12=game/'updates/1.2'
if not (default12/'exefs/main').is_file():
    default12=game/'patch 1.2'
native=Path(os.getenv('FW12',default12))
oldid='DB93B0125F4850601D61C3EDDE012F8EB2ECFE77'
build='BDE67CF40E0FE77113188F3AA9D01DD545C6B536'
title='04007EF01F8AE000'
work=root/'deliver195/native12'
work.mkdir(exist_ok=True)
source=Path(os.getenv('FW_WIP',root/'deliver195/Tinkys FW Overhaul v2.0.5 wip.zip'))
def ancestor(rel):
    p=old/rel
    return p if p.is_file() else base/rel
def decode(b):
    return zstandard.ZstdDecompressor().stream_reader(b).read() if b.startswith(bytes.fromhex('28b52ffd')) else b
def sha(b):
    return hashlib.sha256(b).hexdigest()
def report(name,fields,rows):
    with (work/name).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f)
        w.writerow(fields.split())
        w.writerows(rows)
for gamepath,expected in [(old,oldid),(native,build)]:
    with (gamepath/'exefs/main').open('rb') as f:
        assert f.read(84)[64:].hex().upper()==expected
