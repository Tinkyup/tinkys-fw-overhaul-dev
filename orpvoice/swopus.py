"""Switch 'Nintendo OPUS' files (header 0x80000001) <-> PCM, through libopus (ctypes).
Layout read from the game's files: u32 0x80000001, u32 0x18, u8 version 0, u8 channels, u16 0, u32 sample rate,
u32 data offset (0x20), u32 0, u32 0, u32 pre-skip; at the data offset: u32 0x80000004, u32 data size, then packets
[u32 BE length][u32 BE encoder final range][Opus packet]."""
import ctypes, struct, numpy as np
L = ctypes.CDLL('libopus.so.0')
L.opus_decoder_create.restype = ctypes.c_void_p; L.opus_encoder_create.restype = ctypes.c_void_p
L.opus_decode.argtypes = [ctypes.c_void_p, ctypes.c_char_p, ctypes.c_int32, ctypes.POINTER(ctypes.c_int16), ctypes.c_int, ctypes.c_int]
L.opus_encode.argtypes = [ctypes.c_void_p, ctypes.POINTER(ctypes.c_int16), ctypes.c_int, ctypes.c_char_p, ctypes.c_int32]
L.opus_encoder_ctl.argtypes = [ctypes.c_void_p, ctypes.c_int]
L.opus_packet_get_nb_samples.argtypes = [ctypes.c_char_p, ctypes.c_int32, ctypes.c_int32]
def parse(b):
    assert struct.unpack_from('<I', b, 0)[0] == 0x80000001
    hs, = struct.unpack_from('<I', b, 4); ver, ch = b[8], b[9]; sr, doff = struct.unpack_from('<II', b, 0xC); pre, = struct.unpack_from('<I', b, 0x1C)
    assert struct.unpack_from('<I', b, doff)[0] == 0x80000004
    size, = struct.unpack_from('<I', b, doff + 4); p = doff + 8; pk = []
    while p < doff + 8 + size:
        n, rng = struct.unpack_from('>II', b, p); pk.append((b[p + 8:p + 8 + n], rng)); p += 8 + n
    return dict(hs=hs, ver=ver, ch=ch, sr=sr, doff=doff, pre=pre, head=b[:doff], packets=pk, tail=b[doff + 8 + size:])
def decode(b):
    h = parse(b); err = ctypes.c_int(); d = L.opus_decoder_create(h['sr'], h['ch'], ctypes.byref(err)); assert not err.value
    out = []; buf = (ctypes.c_int16 * (5760 * h['ch']))()
    for pkt, rng in h['packets']:
        n = L.opus_decode(d, pkt, len(pkt), buf, 5760, 0); assert n > 0, n
        out.append(np.frombuffer(bytes(buf), np.int16)[:n * h['ch']].copy())
    L.opus_decoder_destroy(ctypes.c_void_p(d))
    pcm = np.concatenate(out).reshape(-1, h['ch'])
    return pcm[h['pre']:], h
OPUS_SET_BITRATE, OPUS_GET_FINAL_RANGE, OPUS_SET_COMPLEXITY = 4002, 4031, 4010
def encode(pcm, template, bitrate=None, frame=960):
    """pcm: int16 [n, ch] at template's rate; header copied from template (pre-skip kept)."""
    h = parse(template); ch = h['ch']; sr = h['sr']; err = ctypes.c_int()
    e = L.opus_encoder_create(sr, ch, 2049, ctypes.byref(err)); assert not err.value      # OPUS_APPLICATION_AUDIO
    if bitrate is None:
        dur = sum(L.opus_packet_get_nb_samples(p, len(p), sr) for p, _ in h['packets']) / sr
        bitrate = int(sum(len(p) for p, _ in h['packets']) * 8 / dur)
    f = ctypes.CFUNCTYPE(ctypes.c_int, ctypes.c_void_p, ctypes.c_int, ctypes.c_int32)(('opus_encoder_ctl', L))
    assert f(e, OPUS_SET_BITRATE, bitrate) == 0; assert f(e, OPUS_SET_COMPLEXITY, 10) == 0
    g = ctypes.CFUNCTYPE(ctypes.c_int, ctypes.c_void_p, ctypes.c_int, ctypes.POINTER(ctypes.c_uint32))(('opus_encoder_ctl', L))
    x = np.concatenate([np.zeros((h['pre'], ch), np.int16), pcm.astype(np.int16)])
    pad = (-len(x)) % frame; x = np.concatenate([x, np.zeros((pad + frame, ch), np.int16)])
    body = bytearray(); out = (ctypes.c_char * 4000)()
    for i in range(0, len(x), frame):
        fr = np.ascontiguousarray(x[i:i + frame]); n = L.opus_encode(e, fr.ctypes.data_as(ctypes.POINTER(ctypes.c_int16)), frame, out, 4000); assert n > 0, n
        rng = ctypes.c_uint32(); assert g(e, OPUS_GET_FINAL_RANGE, ctypes.byref(rng)) == 0
        body += struct.pack('>II', n, rng.value) + bytes(out[:n])
    L.opus_encoder_destroy(ctypes.c_void_p(e))
    return bytes(h['head']) + struct.pack('<II', 0x80000004, len(body)) + bytes(body)
def wav(path, pcm, sr):
    import wave
    w = wave.open(path, 'wb'); w.setnchannels(pcm.shape[1]); w.setsampwidth(2); w.setframerate(sr); w.writeframes(pcm.astype(np.int16).tobytes()); w.close()
