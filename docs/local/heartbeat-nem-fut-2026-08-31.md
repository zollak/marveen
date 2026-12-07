# A beépített óránkénti heartbeat nem fut (diagnózis)

Készült: 2026-08-31 12:20, Marveen. Kiváltó ok: Zoltán 11:35-kor emailben adott utasítást
("vedd fel a naptáramba és jelezz vissza azonnal"), és senki nem vette észre. Ő kérdezett rá,
hogy nem éppen az óránkénti heartbeat dolga lenne-e ez. De.

## Tünet

- A `HEARTBEAT.md` utolsó módosítása 2026-04-16 23:28.
- Az `agents/heartbeat-worker/` könyvtár üres.
- Az `agent-heartbeat` tmux session 2026-08-28 17:52 óta él, és a pane CSAK az indulási bannert
  és egy `/rename` sort mutat: nulla lefutott kör.
- A `store/dashboard.log`-ban minden "heartbeat" találat a `memoria-heartbeat` scheduled taskra
  vonatkozik (az marveen sajátja), egyetlen beépített heartbeat-kör sincs.

## Amit KIZÁRTUNK: nem az MCP-láthatóság a hiba

A gyanú az volt, hogy a heartbeat sub-agent nem látja a globális gmail/calendar MCP-t.
A `src/heartbeat.ts` viszont épp erre épít hidat (a 2026-06-02-i incidens után): a `~/.claude.json`
`projects[PROJECT_ROOT]` bejegyzését átmásolja `projects[HEARTBEAT_AGENT_CWD]` alá az izolált
config-dirbe, és a Keychainből kiolvasott teljes credentials JSON-t is kiírja `.credentials.json`-ként.

A 2026-08-28 17:52:42-es indulásnál ráadásul ez a WARN szerepel:

    isolated-config: no fleet OAuth token (store/.claude-oauth-token); keeping shared ~/.claude

Vagyis az ágens a MEGOSZTOTT `~/.claude`-ot tartja meg, tehát a gmail és calendar MCP-t látná.
**Az MCP nem a szűk keresztmetszet.**

## GYÖKÉROK: nincs, ami elindítsa a kört

1. A dashboard boot-kor elindítja a heartbeat ÁGENST (`store/dashboard.log`,
   2026-08-28 17:52:42, "Heartbeat agent started"). A session azóta is él.
2. A natív óránkénti időzítő, a `startHeartbeat()`, **sehol nincs meghívva** az `src/index.ts`-ben
   (csak a `stopHeartbeat()` párja, a shutdown ágon). A kód kommentje szándékosnak mondja:
   "legacy native heartbeat is NOT a fallback any more" -- a köröket az ágens-alapú útnak kellene vinnie.
3. **A `heartbeat` ágensre NULLA ütemezett feladat van** (`GET /api/schedules`, 44 tétel,
   agent mezők: admin, albi, marveen, moni).

Tehát a session ott ül üresen, és soha nem kap promptot.

## Másodlagos hiány: a naptár-konfiguráció üres

A `.env`-ben **nincs** `HEARTBEAT_CALENDAR_ID` és `HEARTBEAT_CALENDAR_ACCOUNT`.
A `src/config.ts` ezeket üres sztringre ejti vissza, tehát még működő ravasz mellett is
üres naptárral dolgozna a kör.

`HEARTBEAT_AGENT_ENABLED=1` viszont be van állítva, és a boot-gate át is engedi.

## A két naptár-kulcs pontosan (2026-08-31 12:35, Zoltán kérdésére utánanézve)

Forrás: `src/config-registry.ts`, a kulcsok saját leírása.

- `HEARTBEAT_CALENDAR_ID` -- "Google Calendar naptár-azonosítója a heartbeat összefoglalóhoz
  (pl. primary). Üresen hagyva a heartbeat nem kérdez le naptáreseményeket."
  A `src/heartbeat.ts:327` adja át a `getCalendarEvents()`-nek, ami beteszi a
  `/calendars/<id>/events` végpontba.
- `HEARTBEAT_CALENDAR_ACCOUNT` -- "Google Calendar fiók neve/e-mailje".
  **A natív lekérdezésben NEM vesz részt**; a kód csak a `heartbeat-agent-scaffold.ts:119`-en adja
  át az ágensnek (`calendarAccount`).

**A LÉNYEG, ami nem nyilvánvaló:** a `getCalendarEvents()` a `getValidAccessToken()`-t használja,
vagyis a dashboard SAJÁT Google OAuth tokenjét (a `zoltan.lakatos.ai` fiókot). Ezért:

- a registry által példaként hozott `primary` ide **rossz** volna: az az AI-fiók saját, üres naptára;
- a `zollak.hu@gmail.com` **jó**, mert Zoltán naptára meg van osztva az AI-fiókkal `writer` joggal
  (2026-08-31-én a `list_calendars` ezt adta vissza).

Mindkét kulcs `module: 'heartbeat'`, `requiresRestart: true`, és **benne van a config-registryben**,
tehát a **dashboard beállítás-felületén** megadható. Kézi `.env`-szerkesztés nem szükséges.

## Javasolt sorrend (FONTOS, hogy ebben a sorrendben)

1. **Zoltán** a dashboard beállításainál megadja:
   `HEARTBEAT_CALENDAR_ID=zollak.hu@gmail.com`
   `HEARTBEAT_CALENDAR_ACCOUNT=zoltan.lakatos.ai@gmail.com`
   majd újraindítás (`launchctl kickstart -k gui/$(id -u)/com.marveen.dashboard`).
2. **Marveen** ezután hoz létre egy óránkénti ütemezett feladatot a `heartbeat` ágensre.

MIÉRT EBBEN A SORRENDBEN: ha a ravasz előbb készül el, mint a naptár-azonosító, akkor kapunk egy
óránként futó heartbeatet, ami magabiztosan jelenti, hogy nincs esemény. Az rosszabb a némánál,
mert hinni fogunk neki.

## Opcionális, nem blokkoló

`claude setup-token` és az eredmény `store/.claude-oauth-token`-be mentése bekapcsolná a
per-ágens izolációt. A működéshez NEM kell; jelenleg a megosztott konfig az, ami miatt az MCP-k
egyáltalán látszanának.

## Kapcsolódó

- Kanban: `b5df3bdf` (high).
- A hiányzó email-figyelés miatt született a kérdés, hogy az email parancscsatorna legyen-e.
  Zoltán döntése: az emailből jövő utasítás JAVASLAT, a kifelé ható lépés előtt Telegramos
  visszakérdezés. A From mező önmagában nem hitelesít: a levélolvasó eszköz DKIM/SPF/DMARC
  eredményt nem ad vissza (2026-08-31-én ellenőrizve).


## A két heartbeat-könyvtár (2026-08-31 12:45, Zoltán kérdésére körüljárva)

| Könyvtár | Mi ez | Él? | Törölhető? |
|---|---|---|---|
| `agents/heartbeat/` | A valódi, csatorna nélküli sub-ágens. `ensureHeartbeatAgent()` (heartbeat-agent-scaffold.ts:413) minden bootkor újragenerálja; a tmux session ebből fut. | IGEN | **NEM** -- bootkor visszajön |
| `agents/heartbeat-worker/` | A LEGACY natív heartbeat izolált munkakönyvtára (`HEARTBEAT_AGENT_CWD`, heartbeat.ts:36). Nem ágens, hanem cwd. | NEM | igen, de kis haszon |

**A bizonyíték, hogy a worker halott:** az `src/index.ts` kommentje a 2026-06-02-i architektúra-váltásról:
"the legacy native scheduler (initHeartbeat) was the source of the Marveen self-poll loop that caused
channel-disconnect every fire... We keep the native module imported so other code paths that reference
its exports still compile, but we do NOT start its scheduler."

Az `initHeartbeat()` létezik (heartbeat.ts:609), de az `index.ts` **nem hívja meg**. Így az
`executeHeartbeat()` sem fut, tehát az `ensureHeartbeatWorkerCwd()` sem.

**Nincs benne ottfelejtett titok:** a `.claude-config` (ahová a Keychainből a credentials JSON menne)
LÉTRE SEM JÖTT. Ez egyben független megerősítése annak, hogy a natív kör soha nem futott le ezen a
telepítésen. Tartalom: üres `.mcp.json`, `.hidden-from-dashboard` sentinel, és egy `settings.json`,
amit egy generikus, az `agents/` alatt végigmenő migrációs lépés írt át 2026-08-28 17:52-kor.

Törlés: technikailag rendben (16 KB), és ha valaha visszakapcsolják a natív utat, a kód újra létrehozza.
2026-08-31-én NEM töröltem: Zoltán döntése, és nem érdemes két dolgot egyszerre változtatni, amíg a
heartbeat nem működik.

## A heartbeat modul beállításai (mért értékek, 2026-08-31 12:45, GET /api/settings)

| Kulcs | Érték | Default | Restart |
|---|---|---|---|
| `HEARTBEAT_AGENT_ENABLED` | `1` | `0` | igen |
| `HEARTBEAT_CALENDAR_ID` | ÜRES | ÜRES | igen |
| `HEARTBEAT_CALENDAR_ACCOUNT` | ÜRES | ÜRES | igen |
| `HEARTBEAT_START_HOUR` | 9 | 9 | nem |
| `HEARTBEAT_END_HOUR` | 23 | 23 | nem |

A `9-23` ablak nem magyarázza a hibát: a 11:35-ös levél az ablakon belül érkezett.

## Egy dokumentációs következmény, amit érdemes átvezetni

A projekt `CLAUDE.md`-je az architektúra-felsorolásban ezt állítja:

> **Heartbeat monitor**: csendes háttérellenőrzés (naptár, email, kanban)

Ez a mondat jelenleg **nem igaz ezen a telepítésen**: a funkció létezik a kódban, de nincs, ami
elindítsa. Amíg a hiányzó ütemezett feladat nem kerül be, a CLAUDE.md egy nem működő képességet ír le
ténymegállapításként, és minden friss session ebből indul ki. Zoltán döntése, hogy a mondatot
pontosítja-e, vagy inkább a funkciót hozzuk működésbe (utóbbi a javasolt).
