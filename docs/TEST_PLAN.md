# Test plan
No Windows gameplay runtime has been tested. Use owner-approved disposable copies and record edition, executable SHA-256, locale, OS build, GPU vendor/driver, resolution, monitor scale, wrapper version and exact reproduction steps. Test stock and patched behavior on the same machine before declaring success.
- Inventory: valid/unknown fingerprint, non-ASCII path, no modification, inaccessible files.
- Isolation: the registry stores absolute game paths and compatibility layers are bound to the executable path. Redirect and back up both before starting a copied folder, and record the active layers.
- Baseline: start/menu, loading map, representative mission, scrolling, mouse and audio/cinematics.
- Versions: base patches, bonus 2.01/2.02, Gold CD/GOG, editor and custom missions; list unavailable copies as untested.
- Locales: font/glyphs, text/input, paths, keyboard, locale persistence, save/load; do not print confidential logs.
- Graphics: common 4:3 and 16:9 baseline; experimental 1440p/4K/21:9 only if feasible. Check UI hit boxes, mouse mapping, menus, visual artifacts, frame-time stability. Compare unchanged game logic.
- Safety: backup, checksum validation, unknown build refusal, failed install recovery, rollback identical to starting files.
Report PASS/FAIL/BLOCKED/NOT TESTED per case with reproducible evidence. Synthetic unit tests do not count as gameplay. Avoid overstating coverage where hardware or builds unavailable.
