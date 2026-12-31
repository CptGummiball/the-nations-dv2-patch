# Testplan
Keine Windows-Spielläufe getestet. Nur freigegebene Testkopien; Edition, SHA-256 der EXE, Sprache, OS-Build, GPU/Treiber, Auflösung, DPI, Wrapper-Version und Schritte protokollieren. Original und Patch auf derselben Maschine vergleichen.
- Inventur: bekannte/unbekannte Fingerprints, Nicht-ASCII-Pfad, unveränderte Dateien, Zugriffsfehler.
- Isolation: Die Registry speichert absolute Spielpfade, Kompatibilitätsmodi hängen am EXE-Pfad. Beides vor dem Start einer Kopie sichern und umlenken; aktive Modi protokollieren.
- Basis: Start/Menü, Karte, repräsentative Mission, Scrollen, Maus, Audio/Videos.
- Versionen: Basis-Patches, Bonus 2.01/2.02, Gold CD/GOG, Editor, eigene Missionen; fehlende Kopien ungeprüft.
- Sprachen: Schrift, Eingabe, Pfade, Tastatur, Spracheinstellung, Spielstände; keine privaten Logs veröffentlichen.
- Grafik: 4:3/16:9 zuerst; experimentell 1440p/4K/21:9 nur wenn möglich, UI-Hitboxen, Maus, Artefakte, Frame-Times, unveränderte Spiellogik.
- Sicherheit: Backup, Hashprüfung, unbekannte Builds ablehnen, Fehler-Rollback, Wiederherstellung.
Pro Test PASS/FAIL/BLOCKED/NOT TESTED mit Nachweis. Synthetische Tests sind keine Spielläufe. Fehlende Hardware/Builds transparent melden.
