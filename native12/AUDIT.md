# ObeliskChamber 1.2.0 installation audit

Checked the [modding guide](https://github.com/xinthefreefallxai/ObeliskChamber/blob/master/docs/MODDING.md) at blob `1e561886e82ffcba67952242a9994c9b574dafe2` and the [runtime overlay code](https://github.com/xinthefreefallxai/ObeliskChamber/blob/master/runtime/src/services/fs.cpp) against the local installation. This report covers the WIP on codex/native-1.2, built from the 131072 pack through d4578c8e.

| Guide section | Local evidence |
| --- | --- |
| 1–2, versions and layout | The active main is BDE67CF40E0FE77113188F3AA9D01DD545C6B536. The new build uses mods. Both mods-131072 and user/load matched the original 1,797 files with zero updates. The game uses a distinct 1.2 save path. |
| 2–3, data priority | Three enabled data folders supply 1,640 unique paths. No two mod files compete under ASCII case folding. All 1,758 legacy inputs and two additional P2 tables have decisions in romfs.csv. The 120 omitted files come from native data. |
| 3, overlays | The configured 1.2 patch sits over the 131072 dump. Exactly 252 deployed paths also exist in the patch. The startup log reports that same count and names 30 winners, all mod files. The remaining winners are inferred from the file lists and priority rules. No external DLC support is assumed. |
| 4, patch format | All 35 modules use the padded build ID and IPS32 with the 0x100 offset. No byte overlaps or collisions with 186 reserved sites. No custom patch reader, DLL, external sites, layered executable, cheat file or BSS initializer required. |
| 4, generated code | 31,547 records, 126,185 bytes checked against the installed NSO segments. The two indirect growth menu targets occur in the generated main function table. Both extra SDK translation notices point back to Elite data offsets in the relocation ledger. |
| 5–7, DLLs and hooks | The pack ships no DLLs or .sites definitions. The isolated startup folder omitted the optional ObeliskChamber.sites companion, so the runtime logged a DLL hook-check notice. The build used its 1.2 sites file. |
| 8–10, runtime | The compiler listed all 35 modules as applied, and its check returned current. The isolated run logged 30 module names and all three RomFS roots. It rendered for 50 seconds before the test process was stopped. No live saves were used. No combat, menu interaction, progression, save conversion or long-session testing was performed. |

## Recheck

Keep the compiler's build/mod_patched.txt and build/lift/main/module_main.cpp under deliver195/native12/proof before the linker removes temporary files. Run `python3 -B native12/audit_live.py` from the workspace in WSL after the build. The check expects this exact installed pack and the corresponding manifest and compiler evidence. The 1.2 stage contains the pre-install executable and ExeFS backup.

The isolated boot log is under deliver195/native12/boot-fe57dc. The build log, manifest, audit.log, coverage.csv, relocations.csv, extra-words.csv, romfs.csv, overlay.csv and members.csv are under deliver195/native12. A successful startup does not validate every relocated instruction, changed object field, or gameplay result.
