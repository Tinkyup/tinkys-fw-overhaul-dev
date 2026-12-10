"""ObeliskChamber hook-site check for the mod's code patches.

ObeliskChamber's Set up leaves out a mod's code patches whole when one record touches an instruction it hooks: any site of
its main.sites (inline, midhook or entryhook) or of a .sites file another mod adds (docs/MODDING.md, section 4). One hit
switched off the whole Mods IPS in 1.9.9 (CHANGES.md, 2026-12-09).

Sites used (union, all kinds):
  - p1rec/oc_sites/main.sites: upstream recomp/games/fefw/main.sites, pinned copy (see SOURCE below);
  - every installed ObeliskChamber-*/ObeliskChamber.sites under the owner's game folders, when present;
  - every exefs/*.sites file in the tree being checked.

Use:
  python3 oc_sites_check.py <tree> [<tree> ...]   checks every main IPS under each tree's */exefs/; exit 1 on a hit,
                                                    a record below offset 0x100 or an IPS that can't be read
  from oc_sites_check import site_addrs            game addresses (main-relative) for a script's own records
"""
import glob, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
PINNED = os.path.join(HERE, 'oc_sites', 'main.sites')
SOURCE = 'github.com/xinthefreefallxai/ObeliskChamber @ fefcfa0eab9c22f0d2108df4c5a479df30275fec (fetched 2026-12-10)'
INSTALLED = ["/mnt/c/Switch/Fire Emblem Fortune's Weave/ObeliskChamber-*/ObeliskChamber.sites",
             "/mnt/c/Fortune's Weave/ObeliskChamber-*/ObeliskChamber.sites"]
BUILD = 'DB93B0125F4850601D61C3EDDE012F8EB2ECFE77'
MAIN = 0x7100000000
LINE = re.compile(r'^\s*(inline|midhook|entryhook)\s+(0x[0-9a-fA-F]+)', re.M)


def parse_sites(path):
    """{main-relative address: kind} of one .sites file."""
    return {int(a, 16) - MAIN: k for k, a in LINE.findall(open(path, encoding='utf-8', errors='replace').read())}


def site_files(trees=()):
    fs = [PINNED]
    for g in INSTALLED:
        fs += sorted(glob.glob(g))
    for t in trees:
        fs += sorted(glob.glob(os.path.join(t, '**', 'exefs', '*.sites'), recursive=True))
    return fs


def load_sites(trees=(), verbose=False):
    assert os.path.exists(PINNED), ('pinned ObeliskChamber main.sites missing', PINNED)
    s = {}
    for f in site_files(trees):
        d = parse_sites(f)
        if verbose:
            print('sites: %d from %s' % (len(d), f))
        s.update(d)
    assert len(s) > 100, ('too few ObeliskChamber sites read', len(s))
    return s


def site_addrs(trees=()):
    return sorted(load_sites(trees))


def ips_records(path):
    """[(file offset, length)] of an IPS32 or IPS file."""
    d = open(path, 'rb').read()
    if d[:5] == b'IPS32':
        w, eof = 4, b'EEOF'
    elif d[:5] == b'PATCH':
        w, eof = 3, b'EOF'
    else:
        raise ValueError('not an IPS file: %r' % d[:5])
    i, out = 5, []
    while d[i:i + w] != eof:
        if i + w + 2 > len(d):
            raise ValueError('truncated at %#x' % i)
        o = int.from_bytes(d[i:i + w], 'big'); n = int.from_bytes(d[i + w:i + w + 2], 'big'); i += w + 2
        if n == 0:
            n = int.from_bytes(d[i:i + 2], 'big'); i += 3
        else:
            i += n
        out.append((o, n))
    return out


def main_ips(tree):
    """Main IPS files that a loader applies: in an exefs folder (subfolders too), named by main's build ID."""
    out = []
    for f in sorted(glob.glob(os.path.join(tree, '**', '*'), recursive=True)):
        rel = os.path.relpath(f, tree).replace(os.sep, '/')
        b = os.path.basename(f)
        if os.path.isfile(f) and '/exefs/' in '/' + rel and b.upper().startswith(BUILD) and \
                b.lower().endswith(('.ips', '.ips32')):
            out.append(f)
    return out


def check_tree(tree, sites):
    bad, n = [], 0
    for f in main_ips(tree):
        rel = os.path.relpath(f, tree)
        try:
            recs = ips_records(f)
        except Exception as e:
            bad.append('%s: %s' % (rel, e)); continue
        n += 1
        low = [hex(o) for o, _ in recs if o < 0x100]
        if low:
            bad.append('%s: records below offset 0x100: %s' % (rel, low[:5]))
        hit = sorted({(a, k) for o, ln in recs for a, k in sites.items()
                      if o - 0x100 < a + 4 and a < o - 0x100 + ln})   # any byte of the site's instruction
        if hit:
            bad.append('%s: records on ObeliskChamber sites: %s' % (rel, ['%s %#x' % (k, a + MAIN) for a, k in hit]))
    return n, bad


if __name__ == '__main__':
    trees = sys.argv[1:]
    if not trees:
        sys.exit(__doc__)
    sites = load_sites(trees, verbose=True)
    allbad = []
    for t in trees:
        n, bad = check_tree(t, sites)
        print('ObeliskChamber sites: %d IPS files in %s checked against %d sites, %d problems' % (n, t, len(sites), len(bad)))
        allbad += bad
    for b in allbad:
        print('PROBLEM', b)
    sys.exit(1 if allbad else 0)
