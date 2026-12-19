"""Compare or install the last validated onepack ZIP on the owner's PC."""
from pathlib import Path
import argparse
import hashlib
import os
import tempfile
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
GAME = Path("/mnt/c/Switch/Fire Emblem Fortune's Weave")
TITLE = '04007EF01F8AE000'
def playable_mods(chamber):
    layout = chamber/'mods.layout'
    if not layout.exists():
        return chamber/'mods'
    if 'mods-131072 = update 131072' not in layout.read_text(encoding='utf-8-sig'):
        raise ValueError(f'Unrecognized ObeliskChamber layout: {layout}')
    return chamber/'mods-131072'


TARGETS = (playable_mods(GAME/'ObeliskChamber-0.2.0'), GAME/'user/load'/TITLE)


def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').digest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archive', type=Path)
    parser.add_argument('--install', action='store_true')
    args = parser.parse_args()
    for live in TARGETS:
        if live.resolve(strict=True) != live or not (live/'Mods/exefs').is_dir():
            raise ValueError(f'Check the install path: {live}')
    staged = ROOT/'onepack'/TITLE
    files = {p.relative_to(staged).as_posix(): p for p in staged.rglob('*') if p.is_file()}
    if not files or 'README.md' not in files:
        raise ValueError('Build the pack first')
    pending = []
    checked_dirs = set()
    with ZipFile(args.archive) as z:
        names = [info.filename for info in z.infolist() if not info.is_dir()]
        if sorted(names) != sorted(TITLE+'/'+name for name in files):
            raise ValueError('ZIP and onepack file lists differ')
        for name, source in files.items():
            with z.open(TITLE+'/'+name) as f:
                expected = hashlib.file_digest(f, 'sha256').digest()
            if digest(source) != expected:
                raise ValueError(f'ZIP and onepack differ at {name}')
            for live in TARGETS:
                dest = live/name
                if dest.parent not in checked_dirs:
                    if dest.parent.resolve() != dest.parent or not dest.is_relative_to(live):
                        raise ValueError(dest)
                    checked_dirs.add(dest.parent)
                if dest.is_symlink():
                    raise ValueError(dest)
                if not dest.is_file() or digest(dest) != expected:
                    pending.append((name, dest, expected))
                    print('Changed' if dest.exists() else 'Missing', dest, flush=True)
        print(len(files), 'checked per install,', len(pending), 'to update', flush=True)
        if not args.install:
            return
        for name, dest, expected in pending:
            data = z.read(TITLE+'/'+name)
            if hashlib.sha256(data).digest() != expected:
                raise ValueError(name)
            dest.parent.mkdir(parents=True, exist_ok=True)
            with tempfile.NamedTemporaryFile(dir=dest.parent, delete=False) as f:
                tmp = Path(f.name)
                try:
                    f.write(data)
                    f.flush()
                    os.fsync(f.fileno())
                except BaseException:
                    tmp.unlink(missing_ok=True)
                    raise
            try:
                tmp.replace(dest)
            finally:
                tmp.unlink(missing_ok=True)
            if digest(dest) != expected:
                raise OSError(f'Installed file failed verification: {name}')
        print(len(pending), 'installed and verified')


if __name__ == '__main__':
    main()
