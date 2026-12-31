# The Nations / Die Völker 2 Community Patch
[Deutsch](README.de.md)

A planned community compatibility patch for the original 2001 PC game The Nations. The release policy is pending owner approval.

**Status: planning. No playable patch or download is available.** The only implemented component is an optional read-only inventory helper. No original game assets or binaries are included. A legally obtained original installation is required.

## Goals
- Windows 10/11 compatibility, stability, input and graphics corrections, with reversible installation.
- Original base game, official updates, Bonus Pack 2.01/2.02, Gold CD and GOG, official editor; custom missions as a compatibility target.
- Optional graphics improvements: rendering filters, widescreen, resolution and UI scaling where demonstrably feasible; classic rendering remains available.
- Every discovered official language is a target. Game language must be preserved; exact supported build/locale combinations are recorded after testing.
- English code and technical development; English/German project documentation and wiki.

## Getting started
Review the [roadmap](docs/ROADMAP.md), [architecture](docs/ARCHITECTURE.md), [test strategy](docs/TEST_PLAN.md), [localization plan](docs/LOCALIZATION.md), [build findings](docs/BUILD_FINDINGS.md), and [compatibility register](compatibility/matrix.csv). See [support](SUPPORT.md) and [contribution guidance](CONTRIBUTING.md).

For developers: Python 3.10+ for the optional inventory helper; from this directory run `python -m unittest discover -s tests -v`. Game patch build instructions will be added only after the build has been implemented and verified.

## License and affiliation
The project's own source code, documentation and translations are available under the [MIT License](LICENSE); see [license scope](LICENSE_DECISION.md). The original game and its content are not covered. Third-party rights remain with their respective owners. This is an unofficial fan-maintained compatibility project, not affiliated with the original publisher or rights holders.
