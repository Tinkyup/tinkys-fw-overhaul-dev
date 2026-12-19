FixedGrowthIPS - every level-up uses the game's fixed growth instead of random growth (one 4-byte patch in main).

Obelisk Chamber: copy this FixedGrowthIPS folder into mods\ and press Set up.
Emulators: the exefs folder is the usual exefs patch; FixedGrowth.pchtxt (in the zip next to this folder) is the same patch for emulators that read .pchtxt.
Patch: main 0x6e26d0 cbz x8 -> b 0x6e26ec (IPS32 offset 0x6e27d0).
Use this or the FixedGrowth DLL, not both.
