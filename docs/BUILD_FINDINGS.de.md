# Build-Befunde
[English](BUILD_FINDINGS.md)

Statische, rein lesende Beobachtungen. **Das Spiel wurde nicht gestartet; nichts hier ist ein Kompatibilitätsergebnis.**

## Untersuchte Installation (31.12.2026)
GOG „The Nations Gold“, Installer-Version 2.1.0.61, Build 61, englisch installiert und danach durch einen inoffiziellen deutschen Fan-Patch („German Patch V3“) verändert. Das ist ein Mischstand: weder unveränderte GOG-Kopie noch offizielle deutsche Ausgabe. Der Fan-Patch gehört nicht zu diesem Projekt und wird nicht weitergegeben.

### Beobachtet
| Merkmal | Wert |
| --- | --- |
| SHA-256 von `bin/game.exe` | `472ee66354a8a17b9366484d5b7c30aee435eed5df3caebd09ab56af4f86d7e9` |
| Größe / Architektur / Linker | 10.524.672 Bytes / x86 / 6.0 |
| Versionsressource | Datei 2.0.0.28, Produkt 2.2.0.0, Ressourcensprache 0x0c07 (Deutsch, Österreich) |
| PE-Zeitstempel | 0 (zur Datierung unbrauchbar) |
| Beiliegende Bibliotheken | Miles Sound System 6.1a, Bink 1.0x, FSGS SDK 2.0.4.21, `archive.dll` |
| Mitgelieferter Grafik-Wrapper | keiner gefunden |

- `ddraw.dll` steht nicht in der Importtabelle, kommt aber als Zeichenkette vor; `LoadLibraryA`/`GetProcAddress` werden importiert. Ebenso importiert die EXE `QueryPerformanceCounter`, `QueryPerformanceFrequency` und `GetTickCount`.
- Einstellungen liegen in `HKEY_CURRENT_USER\Software\JoWooD\DV2Addon`, darunter **absolute Pfade** zu Daten, Karten, Benutzern, Missionen und Absturzprotokoll sowie die Videovorgabe 1024x768 mit 16 Bit.
- Der gespeicherte Wert `lang` ist `en`, obwohl deutsche Inhalte darüber installiert wurden.
- GOG installiert eine Kompatibilitätsdatenbank (`IgnoreAltTab`) und pfadgebundene Kompatibilitätsmodi für `game.exe`: `WIN98`, `DISABLETHEMES`, `DISABLECICERO`, `HIGHDPIAWARE`, `RUNASADMIN`, `DWM8And16BitMitigation`. Wer den letzten gesetzt hat, ist nicht geklärt.
- Dateizeiten trennen die GOG-Installation von späteren Änderungen: `dv2.ca`, `language.ca`, `data/ias.dat`, `data/mias.dat` und die Karten weichen von der Installationszeit ab, `game.exe` und alle DLLs in `bin/` und `tools/` nicht.

### Abgeleitet, noch nicht bestätigt
- Der Fan-Patch hat die ausführbaren Dateien nicht verändert. Dafür ist ein Hash-Vergleich mit einer unveränderten GOG-Kopie nötig.
- DirectDraw wird dynamisch geladen. Zur Laufzeit bestätigen.
- Ein kopierter Spielordner würde über die Registry-Pfade weiter Daten und Spielstände der Originalinstallation nutzen und die pfadgebundenen Kompatibilitätsmodi verlieren. Testkopien müssen zuerst isoliert werden.

### Folgen
- Die Sprache darf nicht allein aus Versionsressource oder `lang`-Wert abgeleitet werden.
- Kompatibilitätsmodi sind eine eigene Testvariable: erst mit und ohne sie vergleichen, bevor Spiel oder Wrapper als Ursache gelten.
