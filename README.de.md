# The Nations / Die Völker 2 Community Patch
[English](README.md)

Geplanter Community-Kompatibilitätspatch für das Originalspiel Die Völker 2 aus dem Jahr 2001. Die Release-Regeln warten auf die Entscheidung des Projektinhabers.

**Status: Planung. Noch kein spielbarer Patch oder Download.** Nur ein optionales lesendes Inventurwerkzeug ist implementiert. Keine Originalspieldateien oder Binärdateien enthalten. Eine legal erworbene Spielinstallation ist erforderlich.

## Ziele
- Windows 10/11, Stabilität, Eingabe- und Grafikfehler mit reversibler Installation.
- Originalspiel, offizielle Updates, Bonus Pack 2.01/2.02, Gold-CD und GOG, offizieller Editor; eigene Missionen als Kompatibilitätsziel.
- Optionale Grafikverbesserungen: Filter, Breitbild, Auflösung und UI-Skalierung, soweit technisch nachgewiesen; klassische Darstellung bleibt möglich.
- Jede ermittelte offizielle Spielsprache ist Ziel. Spielsprache bleibt erhalten; getestete Build-/Sprachkombinationen werden nachgewiesen.
- Englisch für Code und Entwicklung; englische und deutsche Projektdokumentation und Wiki.

## Einstieg
Siehe [Roadmap](docs/ROADMAP.de.md), [Architektur](docs/ARCHITECTURE.de.md), [Teststrategie](docs/TEST_PLAN.de.md), [Lokalisierung](docs/LOCALIZATION.de.md), [Build-Befunde](docs/BUILD_FINDINGS.de.md) und [Kompatibilitätsregister](compatibility/matrix.csv). Weitere Hinweise: [Support](SUPPORT.md) und [Mitarbeit](CONTRIBUTING.md).

Für Entwickler: Python 3.10+ für das optionale Inventurwerkzeug. In diesem Ordner `python -m unittest discover -s tests -v` ausführen. Build-Anleitungen für den Spielepatch folgen nach Implementierung und Verifikation.

## Lizenz und Unabhängigkeit
Eigener Quellcode, Dokumentation und Übersetzungen des Projekts stehen unter der [MIT-Lizenz](LICENSE), siehe [Geltungsbereich](LICENSE_DECISION.md). Originalspiel und Spielinhalte sind nicht erfasst. Fremde Rechte verbleiben bei den jeweiligen Inhabern. Inoffizielles Fanprojekt ohne Verbindung zum ursprünglichen Publisher oder Rechteinhabern.
