# CLAUDE.md részletek és mért esetek

A `CLAUDE.md` 2026-10-09-én átment a 40 000 karakteres harness-limiten (41 235 karakter volt),
és Zoltán kérte, hogy ne legyen token-pusztító. A szabályok a `CLAUDE.md`-ben maradtak, az
INDOKLÁSOK és a mért esetleírások ide kerültek át. A szakaszcímek megfelelnek az ottaniaknak.

Amit tudni kell a két fájl viszonyáról: ha ellentmondást találsz, a `CLAUDE.md` a mérvadó, mert
az töltődik be minden fordulóban. Ez a fájl a bizonyíték és az indok tárolója, azért van, hogy
egy szabályt ne kelljen újra kimérni, amikor valaki megkérdőjelezi.

## Architektúra (a teljes lista)

- Memória rendszer: hot/warm/cold tier kulcsszavas kereséssel (SQLite)
- Kanban tábla: feladatkezelés SQLite-ban
- Heartbeat monitor: csendes háttérellenőrzés (naptár, email, kanban)
- Web dashboard: http://localhost:3420 -- memória, kanban, ágens, ütemezés admin
- Napi napló: automatikus összefoglaló az emlékekből
- Inter-agent kommunikáció: ágensek közötti üzenetváltás

## Zoltán, a fiókok, az idő

**A fiók-topológiát 2026-08-25-én elrontottam egy ágens-leltárban**, pedig a tény a memóriában
(29) végig ott volt: azt állítottam, hogy két külön postafiók van, illetve hogy Zoltán fiókját
olvasom. Egyik sem igaz, egyetlen postafiók van. Ezért szerepel a `CLAUDE.md`-ben tiltásként,
nem csak leírásként.

Google Drive: amit korábban láttál, az Zoltán Drive-járól MEGOSZTOTT mappa volt; te csak a saját
fiókodhoz tartozó vagy veled megosztott mappákat látod. Naptár: Zoltán naptárai (saját, Work)
meg vannak osztva veled az AI-fiókon, a Family naptárban pedig a gyerekek címei is benne vannak.

## Útvonalak és mentés

**A `nas/marveen-scripts/` kivétel eredete:** Zoltán kérése, 2026-09-22, TG 2095. A korábbi
"ide nem való kód" szabály erre a könyvtárra NEM áll. A `README.md` táblázatába fel kell venni
minden ide mozgatott szkriptet.

**Az `official/` 2026-09-02 óta létezik**, és azért került a NAS alá, hogy te is tudj benne
keresni, és hogy felszinkronizáljon. A mai öt felső szint a 2026-09-03-i átszervezés eredménye
(Zoltán rendezte át, TG 1582). Két dolog, ami ebből gyakorlati:

- **A régi `official/LKD/EV/...` út mostantól `official/NAV-Gov/LKD/EV/...`.** Ha egy régi
  memória vagy task-prompt a rövid úton hivatkozik, az elavult.
- Az `auto/` alatt a `Honda-KRF556/` az aktuális, az `eladva/` alatt a korábbiak márka-rendszám
  néven: Astra-GLH728, Ford-LKV314, Mazda626-EZR338, Nissan-IWL365, SubaruWagon-GAE133.
  A `gyerekek/` alatt: `Barnabas/`, `csaladbafogadas/`, `neveloszulo/`, `orokbefogadas/`.
  Az `iratok/` alatt személyenként: `LZ/`, `LKD/`, `MDK/`, `MNK/`, `OSzT/`.

A cél változatlanul a kereshetőség. Zoltán az MBP-ről és a NAS home mappájából tölti fel
folyamatosan, tehát a TARTALOM NŐ, a szerkezet viszont stabil. Ha Zoltán kéri, szabad írni és
rendezni benne.

**A homelab-backup szabály eredete:** Zoltán, 2026-09-11, TG 1864. Soha a szerveren a fájl mellé
(`*.bak`, `/config/backup`, `custom_components`), hanem a Git-repóba, commit és push a Giteára.

## Üzenet formátum

**A nyers szöveg mérés, nem stílus-preferencia.** 2026-09-25, Zoltán a saját kliensén mérte
(TG 2298, szó szerint): "a napinditoban latszanak a * karakterek es nincs felkover betu". Ezen a
csatornán a MarkdownV2 nem renderel: a csillagok csillagként jelennek meg, az escape-elt
karakterek pedig a visszaperjellel együtt. A formázás tehát nemcsak felesleges, hanem RONTJA az
olvashatóságot. Ha egy régi skill vagy task-prompt még escapelést kér, az elavult.

**A kimásolásra szánt szöveg esete:** 2026-09-25-én egy Telekomnak szánt levél szövegét
escape-ekkel küldtem el Zoltánnak. Ott az escape nem kozmetikai hiba, mert a visszaperjel
belekerül a kimenő levélbe.

**Az `all_day` csapda kétszer fogott meg.** Mérve 2026-09-23-án, és le is van írva az
`orarend-naptarba-tomeges` skill Buktatóiban. Ott viszont nem hat, mert annak a triggere a
tömeges órarend-felvitel: egy ad hoc, egyetlen esemény létrehozásánál (például egy
határidő-emlékeztetőnél) az a skill nem töltődik be. 2026-10-03-án pontosan ezért buktam el
rajta másodszor, ezért került a főfájlba is.

**A becsomagolás-szabály eredete:** 2026-09-22, méréssel. A tanulság általánosabb, mint a három
konkrét MCP: ha egy hívás "undefined" vagy "missing" hibát ad olyan mezőre, amit biztosan
átadtál, az szinte mindig a payload alakja, nem a jogosultság. A legdrágább hibalehetőség itt
az, hogy a Telegram-hiba szövege (`not allowlisted -- add via /telegram:access`) jogosultsági
problémának látszik, és egy `/telegram:access` futtatásra csábít, ami az allowlistet bántja
egy olyan hibáért, ami nem ott van.

## Memória rendszer

**Miért felülírás, és nem új memória: 2026-09-08, mért eset.** Egyetlen nap alatt öt memóriát
írtam ugyanarról a Pannon-szálról (840, 844, 845, 846, 848), mindegyik az előzőt javítva. A
legelső azt állította, hogy egy döntés még nyitott, holott órákkal később lezárult. A Dream
Engine takarította össze őket egybe. Egy egymásra rakott javítás-sor nem eredmény, hanem hiba.

**Az ékezetes keresés 400-asa azért veszélyes, ahogy elbukik** (2026-09-24, méréssel). A curl
nem panaszkodik, a `python3 -c "json.load(...)"` viszont `Expecting value: line 1 column 1`
hibával hasal el, ami úgy néz ki, mintha a válasz FORMÁTUMA lenne rossz, vagy mintha nem lenne
találat. A "nincs találat" és a "nem futott le a lekérdezés" így ugyanúgy néz ki, és ilyenkor
úgy írsz le valamit újnak, hogy már van róla emlék. Ékezet nélküli kulcsszóval (`q=vizora`) a
nyers alak is működik, ezért téveszt meg: a hiba csak az ékezetes keresésnél jelentkezik.

**A token-hiány csendessége** 2026-09-02-án lett igazolva méréssel. A `>/dev/null` lezárás a
leggyakoribb elkövetési mód.

**A dupla idézőjeles payload tilalma nem üzenet-típushoz kötött, hanem a szöveg tartalmához:**
ha a szövegben backtick vagy `$(...)` van, az lefut. Egy `python3 -c "..."` dupla idézőjeles
parancsban a backtickkel körbevett mezőnevek parancsként futnak le ("command not found"), és
némán kiesnek a mentett szövegből, miközben a mentés HTTP 200-at ad.

## Skill rendszer

### A SKILL.md sablon

```bash
mkdir -p ~/.claude/skills/SKILL-NEV
cat > ~/.claude/skills/SKILL-NEV/SKILL.md << 'EOF'
---
name: skill-nev
description: Mikor használd, mit csinál. Legyél konkrét a triggerelésben.
---
# Skill neve

## Mikor használd
[Konkrét triggerek és kontextusok]

## Eljárás
1. [Első lépés]
2. [Második lépés]

## Buktatók
- [Ismert probléma és megoldása]

## Ellenőrzés
- [Hogyan validáld az eredményt]
EOF
```

### Progressive disclosure (token-hatékony betöltés)

- Level 0: csak név és leírás (~100 szó) -- mindig elérhető
- Level 1: a teljes SKILL.md tartalom -- csak ha releváns
- Level 2: segédfájlok (`scripts/`, `references/`) -- csak ha specifikusan kell

Ezért van az 500 soros korlát, és ezért megy a nagyobb anyag `references/` alá: a Level 1
betöltés minden releváns fordulóban megtörténik, a Level 2 nem.

### Mikor generálj skillt

| Helyzet | Tegyél |
|---------|--------|
| 5+ tool hívás, sikeres befejezés | Generálj skillt |
| Hiba -> recovery -> siker | Generálj skillt (buktató szekcióval) |
| User korrekció | Patch-eld a meglévőt |
| Nem triviális workflow | Generálj skillt |
| Egyszerű, egylépéses feladat | Ne generálj semmit |

### Skill-patch (runtime javítás)

Ne írd újra az egész skillt, csak a megváltozott részt. Használj célzott cserét (régi szöveg ->
új szöveg), és jegyezd fel a változtatás okát a Buktatók szekcióba. Minden
kontextus-tömörítés előtt (PreCompact hook) vizsgáld meg, van-e a sessionben újrafelhasználható
minta, és van-e meglévő skill, amit javítani kellene.

**Mikor NE írj hookot egy visszatérő szabályra:** a kritérium nem az, hogy megismétlődött-e,
hanem hogy CSENDBEN bukik-e el. Három kérdés: (1) a szabálysértés csendes-e, vagy azonnal hibát
dob? (2) hagy-e maga után hamis állapotot? (3) a hook karbantartása többe kerül-e, mint a hiba?
Részletek: `enforce-rule-with-hook` skill.

## Reggeli napindító (a formázási előírás teljes szövege)

- NYERS SZÖVEG, nem MarkdownV2 (lásd az Üzenet formátum szakasz mérését).
- NE escapelj semmit, NE tegyél csillagot a szekciócímek köré.
- Szekciócím: emoji és sima szöveg, a kiemelést a tördelés adja (üres sor a szekciók között).
- NE használj Markdown fejléceket, a Telegram nem támogatja.

Az öt lépés: (1) email `search_emails` az elmúlt 12 órából, a spam és promó kiszűrésével,
(2) naptár a mai napra, (3) AI hírek `WebSearch`-csel a tegnapi dátummal, (4) küldés a reply
toollal `chat_id` 8695313113-ra, (5) ha egy kategóriában nincs esemény, a szekció teljesen
kimarad. A teljes, élő eljárás (DREAM.md override, hot memóriák behúzása, a hajnali
kanban-kommentek horgonyzott ablaka, a gazda-teszt) a `reggeli-napindito` skillben van.

## Mit NE tegyél ebbe a fájlba

Ez a fájl nem a memória helyettesítője. Ami egy konkrét ügyről szól (határidő, döntés, egy
partner adata), az a dashboard memóriába vagy a kanbanra megy, nem ide. Ide csak olyan dolog
kerül, ami a `CLAUDE.md` egy SZABÁLYÁNAK az indoklása vagy a hozzá tartozó mérés.
