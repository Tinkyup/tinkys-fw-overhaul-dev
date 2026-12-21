"""Package the audited 1.2 stage with player docs. Leave the live manifest alone."""
import csv
from hashlib import sha256
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "deliver195/native12"
TITLE = "04007EF01F8AE000"
DIGEST = "fa1cbcf85b06de70105e49afd00ea6b01b758fd2ad207e9424ea333c12145103"
OUT = WORK / "release206" / "Tinkys.FW.Overhaul.v2.0.6.Native.1.2.zip"


def digest(data):
    return sha256(data).hexdigest()


def main():
    stage = WORK / "kalla-braid-pbqb_tw5"
    source = stage / "Tinkys FW Overhaul 1.2 WIP.zip"
    assert digest(source.read_bytes()) == DIGEST
    notes = (ROOT / "release/changelog_2.0.6-native-1.2.md").read_bytes()
    # The first post-release garment stage saved the matching manifest
    # before the working package gained CD_004.
    frozen = WORK / "clearance-2lfnt49z" / "before-manifest.csv"
    with (frozen if frozen.is_file() else WORK / "manifest.csv").open(encoding="utf-8-sig") as f:
        manifest = {r['File']: r['SHA256'] for r in csv.DictReader(f)}
    assert len(manifest) == 1768
    assert sum('/USen/' in n for n in manifest) == 49
    assert all(manifest[n.replace('/USen/', '/EUen/')] == h
               for n,h in manifest.items() if '/USen/' in n)
    OUT.parent.mkdir(exist_ok=True)
    tmp = OUT.with_suffix('.partial')
    with zipfile.ZipFile(source) as src, zipfile.ZipFile(tmp, 'w') as out:
        assert sorted(src.namelist()) == sorted(TITLE+'/'+n for n in manifest)
        for name in sorted(manifest):
            key = TITLE+'/'+name
            data = src.read(key)
            assert digest(data) == manifest[name]
            if name == 'CHANGES.md':
                data = notes
            if name == 'README.md':
                guide = data.split(b'## Original 131072 documentation for reference', 1)[1]
                guide = guide[guide.index(b'## New Boons of Salvation'):]
                data = notes + b'\n\n---\n\n' + guide
                assert b'DB93B012' not in data and b'WIP' not in data
            info = zipfile.ZipInfo(key, (2026, 12, 21, 0, 0, 0))
            info.external_attr = 0o100644 << 16
            out.writestr(info, data, zipfile.ZIP_DEFLATED, compresslevel=1)
    with zipfile.ZipFile(tmp) as archive:
        assert archive.testzip() is None
        assert len(archive.namelist()) == len(manifest)
        changed = {n for n,h in manifest.items() if digest(archive.read(TITLE+'/'+n)) != h}
        assert changed == {'README.md', 'CHANGES.md'}
    if OUT.exists():
        assert digest(OUT.read_bytes()) == digest(tmp.read_bytes())
    tmp.replace(OUT)
    print(digest(OUT.read_bytes()), OUT, OUT.stat().st_size)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions enabled')
    main()
