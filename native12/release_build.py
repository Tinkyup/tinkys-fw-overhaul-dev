"""Package the installed 1.2 stage as a release with player docs. Leave the live manifest alone.
argv: version, output folder below deliver195/native12, stage (it must be the latest), SHA-256 of its WIP zip, SHA-256 of manifest.csv.
GUIDE holds the lines of the pack README that were behind the installed data (balance pass, dragon forms, Free Dungeon Party)."""
import csv
import sys
from hashlib import sha256
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "deliver195/native12"
TITLE = "04007EF01F8AE000"
GUIDE = [
    ("Foes within 2 spaces get Atk -5 and Spd -25%", "Foes within 2 spaces get Atk -10 and Spd -25%"),
    ("Mag x2 for the unit's next magic attack.", "Mag x1.5 for the unit's next magic attack."),
    ("| Aegis / Pavise | 20% | Res / Def |", "| Aegis / Pavise | 20% | Res ÷ 2 / Def ÷ 2 |"),
    ("| Strength, Dexterity, Luck, Defense and Magic Fend | half the stat | the full stat |", "| Fierce Shield | 50% | Str ÷ 2 |"),
    ('the "faire" skills give Atk+5 instead of +3', 'the "faire" skills give Atk+8 instead of +3'),
    ("- **44 class mastery skills** are stronger. For example, the Divine skills give +15 instead of +10,",
     "- **More than 40 class mastery skills** are stronger. For example, the Divine skills give +30% instead of +10,"),
    ("*Abyssal Vigor* (Str+8).", "*Abyssal Vigor* (once per map, she becomes her dragon, The Watcher, for 3 turns, with Str and Mag swapped)."),
    ("he becomes his dragon for 3 turns with his own stats.\n",
     "he becomes his dragon for 3 turns with his own stats.\n"
     "- **Seteth's dragon form, The Guardian:** from turn 2, if an ally within 2 spaces has half HP or less at the start of player phase, he becomes his dragon for 3 turns, once per map.\n"
     "- **Dragon area attacks:** Mars, Lyrah, Eishet, Seteth and Nomved have one area attack each in dragon form, once per map. In that form they have 1.5 times their Shld.\n"),
    ("| `7 Blessings` |", "| `Free Dungeon Party` | You can leave your lord out of the dungeon party. |\n| `7 Blessings` |"),
]


def digest(data):
    return sha256(data).hexdigest()


def guide(data):
    text = data.split(b'## Original 131072 documentation for reference', 1)[1].decode().replace('\r\n', '\n')
    text = text[text.index('## New Boons of Salvation'):]
    for old, new in GUIDE:
        assert text.count(old) == 1, (text.count(old), old)
        text = text.replace(old, new)
    return text.encode()


def main(version, folder, name, expected, table):
    out_path = WORK / folder / f"Tinkys.FW.Overhaul.v{version}.Native.1.2.zip"
    assert '_' not in out_path.name and not out_path.exists()
    assert (WORK / "latest.txt").read_text().strip() == name
    source = WORK / name / "Tinkys FW Overhaul 1.2 WIP.zip"
    assert digest(source.read_bytes()) == expected
    assert digest((WORK / "manifest.csv").read_bytes()) == table
    notes = (ROOT / f"release/changelog_{version}-native-1.2.md").read_bytes()
    assert f'v{version} '.encode() in notes.split(b'\n')[0]
    with (WORK / "manifest.csv").open(encoding="utf-8-sig") as f:
        manifest = {r['File']: r['SHA256'] for r in csv.DictReader(f)}
    # A US text file needs its UK copy; Tutorial.msbt is only shipped for the UK, with the game's US text.
    assert all(manifest[n.replace('/USen/', '/EUen/')] == h for n, h in manifest.items() if '/USen/' in n)
    assert not [n for n in manifest if 'Followers' in n or n.lower().endswith(('.dll', '.sites', '.sav'))]
    out_path.parent.mkdir(exist_ok=True)
    tmp = out_path.with_suffix('.partial')
    with zipfile.ZipFile(source) as src, zipfile.ZipFile(tmp, 'w') as out:
        assert sorted(src.namelist()) == sorted(TITLE+'/'+n for n in manifest)
        for name in sorted(manifest):
            key = TITLE+'/'+name
            data = src.read(key)
            assert digest(data) == manifest[name]
            if name == 'CHANGES.md':
                data = notes
            if name == 'README.md':
                data = notes + b'\n\n---\n\n' + guide(data)
                assert b'DB93B012' not in data and b'WIP' not in data
            info = zipfile.ZipInfo(key, (2026, 12, 29, 0, 0, 0))
            info.external_attr = 0o100644 << 16
            out.writestr(info, data, zipfile.ZIP_DEFLATED, compresslevel=1)
    with zipfile.ZipFile(tmp) as archive:
        assert archive.testzip() is None
        assert len(archive.namelist()) == len(manifest)
        changed = {n for n, h in manifest.items() if digest(archive.read(TITLE+'/'+n)) != h}
        assert changed == {'README.md', 'CHANGES.md'}
    tmp.replace(out_path)
    print(digest(out_path.read_bytes()), out_path, out_path.stat().st_size, len(manifest), 'files')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions enabled')
    main(*sys.argv[1:])
