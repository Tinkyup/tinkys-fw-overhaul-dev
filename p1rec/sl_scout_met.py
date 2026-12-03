"""Owner 2026-12-02 (no recruit option on Solel / Lyrah). Scout check 0x911A00, end (0x912108): unless the scout row's
属性 (+0x24) has bit 0, the person's 'met' variable (person +0x3E0, 面識_<name>) must be on, otherwise mask 0x100; the
hub's recruit option (0xEB3740 -> 0x911270) is offered only when the mask has none of 0x11E (0x100 met, 0x10 recruit
switch / スカウト終了フラグ, 0x08 no row for the route, 0x02 / 0x04 state). Renown (0x40), support (0x20) and 必要フラグ
(0x80) do not hide it. Change (done once, by hand in the session; backup p1rec/Reliance.before_slmet.bin): 属性 |= 1 on
the 18 scout rows of PID_ソレル and PID_FW_ライラー (no game row uses bit 0)."""
