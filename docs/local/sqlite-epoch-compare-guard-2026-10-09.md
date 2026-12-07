# sqlite epoch-comparison guard (2026-10-09)

## Tünet

Két sqlite-idióma **üres eredménnyel** bukik el, nem hibával. Az üres válasz
pont a megnyugtató, ezért a hiba önmagát rejti el:

- **(A)** `where ts/1000 > strftime('%s','now','-24 hours')` -> **nulla sor**.
  A `strftime` TEXT-et ad vissza, és az sqlite minden INTEGER-t kisebbnek vesz
  minden TEXT-nél, tehát a feltétel sosem igaz.
- **(B)** `datetime(ts,'unixepoch')` a `task_runs` táblán -> **üres string** abban
  az oszlopban, nem hiba. A `ts` ezredmásodperc.

## Gyökér-ok

Nem a tudás hiányzott. Mindkettő **le van írva** a `dashboard-schedule-manage`
skill Buktatók szekciójában, a működő alakkal együtt, és a 2026-09-30-i bejegyzés
szó szerint kimondja: „A where-feltételt NE ÍRD FEJBŐL, másold innen."

Mégis elbukott háromszor:

| dátum | mi történt |
|---|---|
| 2026-09-26 | első mérés, a szabály ekkor került a skillbe |
| 2026-09-30 | 06:45-kor fejből újraírva, `CAST` nélkül; egy pillanatra úgy olvastam, hogy három óra alatt egyetlen ütemezett feladat sem futott |
| 2026-10-09 | admin delivery-riportjának ellenőrzésekor, `ts/1000 > strftime(...)` alakban; nulla sor, a hiba egy lépésen belül kiderült a kontroll-lekérdezésből |

Vagyis a szabály **jó helyen van elmondva, de rossz helyen van kikényszerítve**:
passzív skill-szövegben, ami a modell minden-fordulós együttműködésére támaszkodik.
Egy negyedik azonos bekezdés a skillbe nem dokumentáció lett volna, hanem zaj
(a CLAUDE.md kifejezetten tiltja a memória-halmozást).

## Fix

`scripts/local/hooks/sqlite-epoch-compare-guard.py (live copy: local-hooks/, wired via store/extra-hooks.json)`, PreToolUse hook `Bash` matcherrel,
bekötve a **projekt** `.claude/settings.json`-be (git-követett, tehát PR-elhető).

**Figyelmeztet, nem blokkol.** Ez tudatos: a probléma a CSEND, nem maga a
lekérdezés. Egy blokkoló kapu itt csak wedge-kockázatot adna egy olyan
lekérdezésre, ami lehet szándékos is. A hook `systemMessage`-ben kiírja a
működő alakot, és emlékeztet, hogy a nulla sor nem bizonyíték.

Szűkítések a fals riasztás ellen:

- csak akkor fut, ha a parancsban szerepel `sqlite3` vagy `task_runs`;
- (A) csak **hasonlításban** álló `strftime('%s'...)`-ra, `CAST` nélkül; a puszta
  `select strftime('%s','now')` nem riaszt;
- (B) a literál `ts` oszlopnévre van horgonyozva, mert az az egyetlen MÉRT
  ezredmásodperces oszlopunk. Tágabb minta a sok másodperc-alapú oszlopra
  (`kanban_comments.created_at`, `memories.created_at`) is tüzelne, és arra
  tanítana, hogy hagyjuk figyelmen kívül.

Minden kivétel `exit 0`: egy őr sosem wedge-elheti a sessiont.

## Verifikáció

`python3` teszt tíz esettel, mind zöld:

- (A) a mai és a 09-30-i hibás alak -> figyelmeztet
- (A) a `CAST`-os helyes alak -> csendes
- (B) `datetime(ts,'unixepoch')` -> figyelmeztet
- (B) `datetime(ts/1000,...)` -> csendes
- fals-riasztás-próbák: másodperces tábla, `strftime` kiíratásra, nem-sqlite
  parancs -> mind csendes
- nem-Bash tool -> átengedve
- romlott JSON payload -> `rc=0`, nem wedge-el

Settings: `json.load` valid, az entry visszaolvasva megvan.

## Amit tudni kell róla

- **A hook csak session-újraindítás után aktiválódik**, az épp futó sessionben
  még nem véd.
- Mentés a módosítás előtt: `nas/backup/2026-10-09/claude-settings_20261009.json`.
- Upstream ellenőrizve (`upstream/develop`), nincs kész megoldás, amit át lehetne
  venni, tehát ez saját hook és nem fork-drift.

## Re-sync

A `dashboard-schedule-manage` skill Buktatók szövege VÁLTOZATLAN marad: továbbra
is az írja le a működő alakot, a hook csak a betartását méri. Ha a skill-szöveg
egyszer változik, a hook üzenetében szereplő mintaalakot is igazítani kell hozzá.
