# Build findings
[Deutsch](BUILD_FINDINGS.de.md)

Static, read-only observations. **The game was not started; nothing here is a compatibility result.**

## Inspected installation (2026-12-31)
GOG "The Nations Gold", installer version 2.1.0.61, build 61, installed as English, then modified by an unofficial German fan patch ("German Patch V3"). This is a mixed state: neither a clean GOG copy nor an official German release. The fan patch is not part of this project and is not redistributed.

### Observed
| Item | Value |
| --- | --- |
| `bin/game.exe` SHA-256 | `472ee66354a8a17b9366484d5b7c30aee435eed5df3caebd09ab56af4f86d7e9` |
| Size / machine / linker | 10,524,672 bytes / x86 / 6.0 |
| Version resource | file 2.0.0.28, product 2.2.0.0, resource language 0x0c07 (German, Austria) |
| PE timestamp | 0 (unusable for dating) |
| Libraries next to it | Miles Sound System 6.1a, Bink 1.0x, FSGS SDK 2.0.4.21, `archive.dll` |
| Bundled graphics wrapper | none found |

- `ddraw.dll` is not in the import table but occurs as a string, and `LoadLibraryA`/`GetProcAddress` are imported. The executable also imports `QueryPerformanceCounter`, `QueryPerformanceFrequency` and `GetTickCount`.
- Settings are in `HKEY_CURRENT_USER\Software\JoWooD\DV2Addon`, including **absolute paths** to data, maps, users, missions and the crash log, and video defaults of 1024x768, 16 bit.
- The stored `lang` value is `en` although German content was installed over it.
- GOG installs a compatibility database (`IgnoreAltTab`) and path-specific compatibility layers for `game.exe`: `WIN98`, `DISABLETHEMES`, `DISABLECICERO`, `HIGHDPIAWARE`, `RUNASADMIN`, `DWM8And16BitMitigation`. It is not established who added the last one.
- File times separate the GOG installation from later changes: `dv2.ca`, `language.ca`, `data/ias.dat`, `data/mias.dat` and the map files differ from the installer's time; `game.exe` and all DLLs in `bin/` and `tools/` do not.

### Inferred, not yet confirmed
- The fan patch left the executables unchanged. A hash comparison with a clean GOG copy is required.
- DirectDraw is loaded dynamically. Confirm at runtime.
- A copied game folder would still use the original installation's data and saves through the registry paths, and would lose the path-specific compatibility layers. Test copies must be isolated first.

### Consequences
- Locale must not be detected from the version resource or from the `lang` value alone.
- Compatibility layers are a separate test variable: compare with and without them before blaming the game or a wrapper.
