# Building skill_limit from source

## exefs patch (`exefs/DB93B0125F4850601D61C3EDDE012F8EB2ECFE77.ips`)
The patch is the merge of the single-instruction swaps in `patch/patch_parts/*.json`. Each entry:

    {"addr": "0x7100849d14", "old": "0x2a093108", "new": "0x2a094108",
     "old_asm": "orr w8, w8, w9, lsl #12", "new_asm": "orr w8, w8, w9, lsl #16",
     "rule": "compare-sortkey", "confidence": "medium", "note": "why this word is a skill-handle operation"}

`addr` is the address in main (base 0x7100000000). Only the immediate changes: 12-bit index masks become 15-bit
(`#0xfff` -> `#0x7fff`), the modifier/stack/counter field shifts move up by 3, the has-skill bitset word index widens
(`ubfx #5,#7` -> `#5,#10`), and a few sort keys make room for the wider index. The files group the words by kind:

- `handle_masks.json`, `handle_api_sites.json`: index masks / null tests where a skill handle is decoded or built.
- `handle_fields.json`: modifier, stack and counter field reads/writes (new positions 15-21, 22-26, 27-31).
- `bitset.json`: has-skill bitset word index and its index masks.
- `index_table_loads.json`, `table_index_masks.json`: values read from the game's static skill index table.
- `extra_masks.json`: remaining index/field operations.
- `sort_keys_and_pool.json`: battle-skill activation order key, class-change compare list key, pooled-skill index.
- `save_io.json`: the save writer (main+0x84ab90) and reader (main+0x84ad80), see below.

To add or change a word, add an entry with the current `old` word; the merge script refuses entries whose `old` does
not match the binary, and two different `new` words for one address.

To rebuild it you need the game's `exefs/main` for build id
DB93B0125F4850601D61C3EDDE012F8EB2ECFE77, uncompressed (as dumped by the recomp runtimes):

    python patch/merge_parts.py --nso <path to exefs/main>

This checks every old word against your `main`, rejects conflicts, and writes `patch/out/<BID>.ips32` (copy it to
`exefs/<BID>.ips`) plus a `.pchtxt` and `merged.json`. The output is byte-identical to the shipped `.ips`.

## Save format (`save_io.json`)
The save writer stores a skill as a tag byte plus the 32-bit name hash of its row ('C'), or the hash plus the raw
handle word ('c') when the modifier/stack/counter fields are set. With the repacked handle, the 11 words in this file
keep that word in the vanilla layout, inside the two functions' own code:

- Writer: the 'c' path branches to a 5-instruction block that builds `(h & 0xfff) | ((h >> 3) & 0x1ffff000)`
  (the fields back at bits 12/19/24) and writes it with the existing 4-byte tail. The 'C' null-row case reuses the
  same tail with 0, which frees the space for that block.
- Reader: every path already ends in the (patched) `bfxil w8, w9, #0, #15` that inserts the index found by the hash
  lookup, so the raw word only needs shifting left by 3: `lsl w8, w8, #3` on the 'c' path, and the legacy tag-2 byte
  assembly shifted by 3 bits.

For index < 4096 the written bytes are identical to the vanilla game's; for higher indexes the raw word carries the
low 12 bits of the index, which the reader ignores (the index always comes from the hash lookup, as in vanilla).
