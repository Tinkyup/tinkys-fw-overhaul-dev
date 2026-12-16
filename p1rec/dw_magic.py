def attack_magic(row, tmp, skip):
    # Adjacent Item bytes 0x48 (種類) and 0x49 (用途), little endian.
    # Attack purpose 1, black or white magic. Unsigned underflow rejects lower values.
    return [f'ldrh {tmp},[{row},#0x48]', f'sub {tmp},{tmp},#0x105',
            f'cmp {tmp},#1', 'b.hi {' + skip + '}']
