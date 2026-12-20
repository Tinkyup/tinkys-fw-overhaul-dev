"""Build a disposable game profile for the three battle outfits. Never install it."""
from pathlib import Path
import shutil
import struct
import subprocess
import tempfile

from common import game, sha, work
from dump import cell, IsFile, Schema
from stage_battle_preview import REVIEW

# The normal rotation calls ProcJobIntroCombat with each group's cast.
# Use the real players, weapons and outfit flag in this local copy only.
CAST = [
    ("マーズ", "ザ・ブレイド", "マーズの熱剣"),
    ("カーラ", "ジ・アプサラス", "カーラの聖弓"),
    ("クレール", "ジ・エターナル", "クレールの大槌"),
]


def encounters(raw, folder):
    f = IsFile(raw)
    s = Schema(f)
    group, = s.inst
    typ = s.types[group["type"]]
    fields = typ["fields"]
    assert [(name, kind) for name, kind, _, _ in fields[:3]] == [
        ("キャラ", "data"), ("兵種", "data"), ("武器", "data")]
    assert fields[6][:2] == ("アセットフラグ", "string[]")
    labels = [IsFile((folder / (db + ".bin")).read_bytes()).label_at().values()
              for db in ("Person", "Job", "Item")]
    cast = []
    for members in CAST:
        row = [prefix + actor for prefix, actor in zip(("PID_", "JID_", "IID_"), members)]
        assert all(k in pool for k, pool in zip(row, labels))
        cast.append(row)
    checks = {}
    for n in range(group["count"]):
        # Each group has an IS list header and its own list of schema-sized rows.
        header = group["rows"] + 48*n
        count, = struct.unpack_from("<H", f.data, header + 18)
        start = f.target(header + 32)[1]
        for j in range(count):
            addr = start + typ["rs"]*j
            row = [cell(f, addr, field) for field in fields]
            checks[addr] = row
            if j == 0 or row[6]:
                continue  # leave map settings and named mounts alone
            assert all(row[:3])
            row[:3] = cast[(j - 1) % len(cast)]
            for ix, text in enumerate(row[:3]):
                f.set_ptr(addr + fields[ix][3], ("s", text))
            a = addr + fields[6][3]
            assert struct.unpack_from("<HH", f.data, a) == (0, 8)
            flag = f.append(bytes(8))
            f.set_ptr(flag, ("s", "FWALT"))
            f.set_ptr(a + 8, ("d", flag))
            struct.pack_into("<H", f.data, a, 1)
            row[6] = ["FWALT"]
    result = f.encode()
    copy = IsFile(result)
    for addr, row in checks.items():
        assert row == [cell(copy, addr, field) for field in fields]
    print("Combat casts", sum(row[6] == ["FWALT"] for row in checks.values()))
    return result


def shaders(src, dest):
    # The runtime reads its lookup table before opening the preloaded pack.
    for name in ("shader_cache/spirv/results.tsv", "shader_cache/spirv.preload.pack"):
        target = dest / name
        target.parent.mkdir(parents=True, exist_ok=True)
        if not target.exists():
            shutil.copy2(src / name, target)
        assert sha(target.read_bytes()) == sha((src / name).read_bytes())


def prepare():
    if not __debug__:
        raise RuntimeError("Enable assertions")
    src = game / "ObeliskChamber-0.2.0"
    stage = work / (work / "latest.txt").read_text().strip()
    assert stage.resolve().parent == work.resolve()
    dest = Path(tempfile.mkdtemp(prefix="combat-check-", dir=work))
    print(dest, flush=True)
    win = subprocess.check_output(["wslpath", "-w", str(dest)], text=True).strip().replace("\\", "/")
    shaders(src, dest)
    for name in ("ObeliskChamber.exe", "ObeliskChamber.sites", "fefw_rt.dll",
                 "renhdrum.dll", "pipeline_keys.bin", "shader_order.txt",
                 "README.txt", "LICENSE.txt", "LEGAL.txt"):
        shutil.copy2(src / name, dest / name)
    for name in ("exefs", "fonts", "locales", "licenses", "mods"):
        shutil.copytree(src / name, dest / name)
    shutil.copytree(stage / "before-save", dest / "save")
    for key, digest in REVIEW.items():
        rel = Path("Mods/romfs/Character/CD") / key / ("CD_" + key + ".bfres.zst")
        assert sha((dest / "mods" / rel).read_bytes()) == digest
    config = (src / "ObeliskChamber.ini").read_text()
    live = "C:" + str(src)[6:]
    assert live in config
    config = config.replace(live, win)
    assert "save_dir = " + win + "/save" in config and "mods = " + win + "/mods" in config
    (dest / "ObeliskChamber.ini").write_text(config)
    controls = (src / "controls.ini").read_text()
    controls = controls.replace("mode = native", "mode = off").replace("show = 1", "show = 0")
    controls = controls.replace("volume = 1\n", "volume = 0\n")
    (dest / "controls.ini").write_text(controls)
    folder = dest / "mods/Mods/romfs/GameData"
    job = folder / "JobIntro.bin"
    raw = job.read_bytes()
    (dest / "JobIntro.before_combat.bin").write_bytes(raw)
    job.write_bytes(encounters(raw, folder))
    assert job.read_bytes() == encounters(raw, folder)
    assert (src / "mods/Mods/romfs/GameData/JobIntro.bin").read_bytes() == raw
    print("Ready", win)


if __name__ == "__main__":
    prepare()
