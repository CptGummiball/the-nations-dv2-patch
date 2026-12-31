# Optional inventory helper / Optionales Inventurwerkzeug
Generic standard-library Python 3.10+ diagnostic only. It reports relative names, sizes, SHA-256 and, for PE files, machine type, timestamp, linker version, sections, imports, resource languages and version strings. Damaged parts are listed under `invalid` instead of being guessed. A resource language is not the game language. It does not identify a game edition or language, execute or modify the game, read registry settings, or access the network. Reports contain no absolute installation path from the helper, but relative names may still be sensitive; review before sharing. Only run against an approved, non-running copy, not a changing or untrusted tree.
 
From repository/ (replace the example paths with your own):
```powershell
python tools/inventory.py "C:\Games\DV2-test-copy" --output "..\local-testing\inventory.json"
python -m unittest discover -s tests -v
```
Output is a new file outside the selected game folder; never overwritten. Exit 0: no reported errors; 1: partial scan with errors; 2: failed command. No runtime tests of the game have been performed.

Deutsch: Generische lesende Diagnose. Kein Spielstart, keine Registry-/Netzwerkzugriffe, keine Änderungen. Edition und Sprache bleiben unbekannt; nur relative Namen, Größen, Hashes und statische PE-Angaben (Architektur, Zeitstempel, Linker, Sektionen, Importe, Ressourcensprachen, Versionstexte). Beschädigte Teile stehen unter `invalid`. Ressourcensprache ist nicht Spielsprache. Ausgabe vor Weitergabe prüfen. Nur freigegebene ruhende Testkopie verwenden; Ausgabe außerhalb des Spielordners und ohne Überschreiben. Tests sind synthetisch, kein Nachweis für Spielkompatibilität.
