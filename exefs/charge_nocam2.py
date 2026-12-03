import struct,os
exec(open('charge_nocam.py').read().split("HOOK=0x7b3ce0")[0])   # helpers: asm, b, bcond, cbz, adrp, mem, md, bid
START=0x7baa40; MARK_OFF=0x27a; MARK=0xEE
# --- patch 1 (existing): hook 0x7b3ce0 ---
exec(open('charge_nocam.py').read().split("recs=[]")[0].split("MARK_OFF=0x27a; MARK=0xEE        # Skill.bin 配置確率 (u8) = 0xEE marks \"play this skill on the map\"")[1].replace("code={}","code={}",1), globals())
