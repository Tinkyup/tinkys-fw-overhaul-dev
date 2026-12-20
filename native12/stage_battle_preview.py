"""Stage the reviewed battle outfits for a native 1.2 playtest. Run before package.py."""
import csv
import json
import re
import shutil
import sys
import tempfile
from pathlib import Path

from check_credna_sleeve import check as check_credna_sleeve
from common import build, decode, game, sha, work

# Pin the three reviewed files so a later experiment needs its own motion review.
REVIEW = {
    "x04": "1022de5bb7a3b59bee63d0cd321b520476ad19da6bd6de40dbed76d13fe75e05",
    "x06": "81b3c0c7c709e19e17562487a4f219924ef0e5fd3950678c472289480473d4ca",
    "x07": "c5f000526af0886ea8e2da0b306bd8d065afea6953ad2fe3bc5ba9ea0e737d08",
}


def stage(study):
    if not __debug__:
        raise RuntimeError("Enable assertions for the playtest checks")
    oc = game / "ObeliskChamber-0.2.0"
    assert json.loads((oc / "build/done.json").read_text())["main_build_id"].upper() == build
    latest = work / "latest.txt"
    old = work / latest.read_text().strip()
    assert old.resolve().parent == work.resolve()
    check_credna_sleeve(study / "CD_x06.bfres.zst")
    paths = {}
    for key, digest in REVIEW.items():
        name = f"CD_{key}.bfres.zst"
        data = (study / name).read_bytes()
        assert sha(data) == digest, name
        paths[f"Mods/romfs/Character/CD/{key}/{name}"] = data
    with (work / "romfs.csv").open(encoding="utf-8-sig") as f:
        rows = list(csv.reader(f))
    seen = set()
    for row in rows[1:]:
        path = "/".join(row[:2])
        if path not in paths:
            continue
        assert path not in seen and row[2] == "divine battle outfit"
        seen.add(path)
        previous = (old / path).read_bytes()
        assert sha(decode(previous)) == row[-1]
        assert (oc / "mods" / path).read_bytes() == previous
        row[-1] = sha(decode(paths[path]))
    assert seen == paths.keys()
    if all((old / path).read_bytes() == data for path, data in paths.items()):
        print("Already staged", old)
        return
    # Require clean rest and idle results. Keep attack reports intact for review.
    for check, count in [("idle", 49), ("extended", 224)]:
        log = (study / (check + ".check")).read_text()
        assert "Error:" not in log and re.search(rf"^all {count} \[(?:\s*0)+\]", log, re.M)
        assert "'quiver/fan'" in log and "'quiver/peplum'" in log
    log = (study / "mantles.check").read_text()
    for key in ("x04", "x06"):
        for clip in ("bind", "IdleLoop", "IdleStart", "IdleDLoop", "IdleDStart"):
            pattern = "" if clip == "bind" else r" \d+ contact frames"
            assert re.search(rf"^CD_{key} {clip}{pattern} \[0(?:,?\s+0)+\]", log, re.M), clip
    # Attack contacts are allowed in this preview. Require the original
    # rear-coat defect and both tailored openings to stay clear.
    assert "CD_x04 AttackC 35 contact frames" in log
    assert not re.search(r"^CD_x04 AttackC [0-9]+ (?:guard/skin|cape/guard) ", log, re.M)
    assert "CD_x06 AttackC 35 contact frames" in log
    assert "CD_x06 waist straps 30 stitched faces" in log
    assert "CD_x06 154 bind pairs and motion frames" in log
    assert "CD_x06 minimum idle area ratios" in log
    for pair in ("ribbon/cloth", "chain/ribbon", "straps/torso", "straps/robe", "lining/back", "plates/torso", "sleeve/hand"):
        assert repr(pair) in log and not re.search(rf"^CD_x06 AttackC [0-9]+ {pair} ", log, re.M), pair
    attacks = (study / "stress.check").read_text()
    assert "all 108 " in attacks and "'quiver/fan'" in attacks
    assert not re.search(r"'quiver/(?:fan|peplum|train)':", attacks)
    new = Path(tempfile.mkdtemp(prefix="battle-preview-", dir=work))
    print("Stage", new, flush=True)
    for name in ("latest.txt", "romfs.csv", "manifest.csv"):
        shutil.copy2(work / name, new / ("before-" + name))
    shutil.copytree(oc / "save", new / "before-save")
    for name in ("Candidates", "Mods", "Divine Glow Follows Colors", "Outfit Unlock"):
        shutil.copytree(old / name, new / name)
    for path, data in paths.items():
        (new / path).write_bytes(data)
        assert (new / path).read_bytes() == data
    with (new / "preview-romfs.csv").open("w", encoding="utf-8-sig", newline="") as f:
        csv.writer(f).writerows(rows)
    shutil.copy2(new / "preview-romfs.csv", work / "romfs.csv")
    latest.write_text(new.name + "\n")
    print("Saved previous stage", old.name, flush=True)


if __name__ == "__main__":
    stage(Path(sys.argv[1]))
