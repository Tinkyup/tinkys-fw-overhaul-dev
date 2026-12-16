"""Stage combat IPS edits in memory. Publish the IPS last, after assembly and checks."""
from pathlib import Path
import json
import os
import struct
import tempfile
from contextlib import ExitStack


def encode(records):
    out = bytearray(b'IPS32')
    end = 0
    for address, payload in sorted(records.items()):
        if address < end or not payload:
            raise ValueError(f'Invalid or overlapping record at {address:#x}')
        out += struct.pack('>IH', address, len(payload)) + payload
        end = address + len(payload)
    return bytes(out + b'EEOF')


def reserve(gapasm, path, records):
    # The gap finder must see the candidate IPS plus all optional packs.
    from functools import partial
    from build_varpatches import used
    gapasm.used = partial(used, replacement=(path, encode(records)))


def publish(path, original, records, manifest, addresses, **metadata):
    path = Path(path)
    manifest = Path(manifest)
    changes = {manifest: json.dumps(sorted(addresses)).encode()}
    for name, value in metadata.items():
        changes[manifest.with_name(name + '.json')] = json.dumps(value).encode()
    changes[path] = encode(records)
    previous = {p: p.read_bytes() if p.exists() else None for p in changes}
    if previous[path] != original:
        raise RuntimeError('IPS changed during assembly. Rebuild from current files.')
    with ExitStack() as cleanup:
        def stage(p, data):
            with tempfile.NamedTemporaryFile(dir=p.parent, delete=False) as tmp:
                item = Path(tmp.name)
                cleanup.callback(item.unlink, missing_ok=True)
                tmp.write(data)
            if p.exists():
                item.chmod(p.stat().st_mode & 0o777)
            return item

        staged = {p: stage(p, data) for p, data in changes.items() if previous[p] != data}
        written = []
        try:
            for p, tmp in staged.items():
                os.replace(tmp, p)
                written.append(p)
        except BaseException:
            for p in reversed(written):
                if previous[p] is None:
                    p.unlink(missing_ok=True)
                else:
                    os.replace(stage(p, previous[p]), p)
            raise
