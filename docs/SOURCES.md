# Research sources / Recherchequellen
These are leads from historical and public documentation, not evidence that the planned patch works.
- [Archived original game downloads](https://die-voelker-ii.lw1.at/archiv/www.dievoelker.com/Sites/download.htm) — official patches including 1.03 and editor for 2.02.
- [Archived official Gold readme](https://die-voelker-ii.lw1.at/archiv/www.dievoelker.com/bonus_pack/html/readme.htm) — Bonus Pack/editor and CD distribution.
- [The Nations Gold Edition on GOG](https://www.gog.com/en/game/the_nations_gold_edition) — digital edition and stated requirements; verify before relying on them.
- [MobyGames Gold Edition](https://www.mobygames.com/game/6862/the-nations-gold-edition/) — bonus content history.
- [PCGamingWiki: The Nations](https://www.pcgamingwiki.com/wiki/The_Nations) — reported API, display settings, workarounds; community-sourced, verify on actual copy.
- [DDrawCompat upstream](https://github.com/narzoul/DDrawCompat) — wrapper candidate; review release, license and compatibility.
- [GitHub wiki documentation](https://docs.github.com/en/communities/documenting-your-project-with-wikis) — separate wiki publication.
- [Claude Code workflows](https://code.claude.com/docs/en/common-workflows) — plan mode.

## Reviewed 2026-12-31 (leads only, not reproduced)
- GOG's product page states the game is not compatible with Windows 10 and newer and lists only English.
- The archived Bonus Pack readme (2.02, 2002-01-23) reports that anti-aliasing can hide the cursor and that AGP texture memory can crash the main menu on some NVIDIA cards.
- [GOG forum: guide for Windows 10](https://gog.com/forum/alien_nations/the_nations_an2_guide_for_windows_10) — users report cursor artifacts and lag; DDrawCompat in `bin` helped one user on Windows 10, while another reports that versions up to 0.4.0 failed on Windows 11.
- [GOG forum: camera movement lag](https://www.gog.com/forum/alien_nations/seeking_help_with_camera_movement_lag) — one user attributes the lag to a performance-counter overflow after long uptime and advises removing Windows 98 mode; nobody confirms the suggested fix there.
- DDrawCompat: source and binaries since 0.3.0 under 0BSD; newest listed release 0.7.2; all listed releases are pre-releases.
- [Wikipedia: The Nations](https://en.wikipedia.org/wiki/The_Nations) — a search excerpt mentions a Russian localization by Snowball Interactive (October 2001); page not reviewed in full.
- PCGamingWiki and MobyGames refused automated access; their claims remain unreviewed.

Deutsch: Quellen dienen als technische und historische Anhaltspunkte, nicht als Laufzeitnachweis. Vor Implementierung anhand realer Versionen prüfen. Keine Dateien aus Downloadarchiven automatisch beziehen. Am 31.12.2026 gesichtet, nicht nachgestellt: GOG nennt Windows 10 und neuer nicht kompatibel und listet nur Englisch; Nutzer melden Zeigerfehler und Ruckeln, eine Vermutung ist ein Zählerüberlauf nach langer Laufzeit; DDrawCompat steht unter 0BSD. Eine russische Lokalisierung wird erwähnt. PCGamingWiki und MobyGames waren automatisch nicht abrufbar.
