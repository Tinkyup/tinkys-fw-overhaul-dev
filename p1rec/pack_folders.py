"""Check the reviewed top-level folder set before copying or publishing the pack."""
from pathlib import Path
import sys

MANIFEST = Path(__file__).with_name('pack_folders.txt')


def check(root):
    expected = set(MANIFEST.read_text(encoding='utf-8').splitlines())
    actual = {entry.name for entry in root.iterdir() if entry.is_dir()}
    if actual != expected:
        raise ValueError(
            f'{root}: unexpected folders {sorted(actual - expected)}, '
            f'missing folders {sorted(expected - actual)}. '
            'Review the folder changes against pack_folders.txt and HANDOFF.md section 12.'
        )
    print(f'Checked {len(actual)} package folders in {root}')


if __name__ == '__main__':
    check(Path(sys.argv[1]))
