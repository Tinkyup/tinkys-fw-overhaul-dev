"""Package the installed 1.2 stage (v2.1.0) with player docs. Leave the live manifest alone.
argv: the stage (it must be the latest) and the SHA-256 of its WIP zip. release210/ holds the zip that was published and taken back on 2026-12-25."""
import csv
import sys
from hashlib import sha256
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "deliver195/native12"
TITLE = "04007EF01F8AE000"
OUT = WORK / "release210-rebuilt" / "Tinkys.FW.Overhaul.v2.1.0.Native.1.2.zip"


def digest(data):
    return sha256(data).hexdigest()


def main(name, expected):
    stage = WORK / name
    assert (WORK / "latest.txt").read_text().strip() == name
    source = stage / "Tinkys FW Overhaul 1.2 WIP.zip"
    assert digest(source.read_bytes()) == expected
    notes = (ROOT / "release/changelog_2.1.0-native-1.2.md").read_bytes()
    # The manifest of the installed stage (101 rider outfits of 73 units).
    with (WORK / "manifest.csv").open(encoding="utf-8-sig") as f:
        manifest = {r['File']: r['SHA256'] for r in csv.DictReader(f)}
    assert len(manifest) == 1973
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
            info = zipfile.ZipInfo(key, (2026, 12, 26, 0, 0, 0))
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
    main(*sys.argv[1:])
