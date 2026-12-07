#!/usr/bin/env python3
"""PreToolUse (Bash) guard: make the SILENT sqlite epoch-comparison traps LOUD.

Why this exists
---------------
Two sqlite idioms fail by returning an EMPTY RESULT instead of an error, which
is the most dangerous failure shape we have: the empty answer is the reassuring
one. Both are documented in the `dashboard-schedule-manage` skill, and both have
now bitten three times (2026-09-26, 2026-09-30, 2026-10-09) DESPITE the skill
text saying, literally, "do not write the where-clause from memory, copy it from
here". A rule that fails three times is enforced in the wrong place, so this
moves it from prose into the harness.

  (A) `where ts/1000 > strftime('%s','now','-24 hours')`
      -> ZERO rows. `strftime` returns TEXT, and sqlite orders every INTEGER
         before every TEXT, so the comparison is never true. Needs
         `CAST(strftime('%s',...) AS INTEGER)`.

  (B) `datetime(ts,'unixepoch')`  on a millisecond column (task_runs.ts)
      -> EMPTY STRING in that column, not an error. Needs `ts/1000`.

This guard WARNS, it never blocks. The root problem is silence, not the query
itself: a human-readable nudge at the moment of execution is the whole fix, and
a blocking gate here would only add wedge risk for a query that may well be
deliberate. Any exception exits 0 -- a guard must never wedge a session.
"""
import json
import re
import sys

# (A) strftime('%s'...) used in a comparison, with no CAST anywhere in the
# command. Both quote styles, because the command may be single- or
# double-quoted at the shell level.
_STRFTIME_EPOCH = re.compile(r"""strftime\(\s*['"]%s['"]""", re.IGNORECASE)
_COMPARISON = re.compile(r"[<>]=?\s*\(?\s*(?:CAST\s*\(\s*)?strftime", re.IGNORECASE)
_HAS_CAST = re.compile(r"CAST\s*\(\s*strftime", re.IGNORECASE)

# (B) datetime(ts,'unixepoch') without the /1000 divisor. Deliberately anchored
# on the literal `ts` column name: that is the one millisecond column we have
# measured (task_runs.ts). A broader pattern would fire on the many
# second-based columns (kanban_comments.created_at, memories.created_at) and
# train us to ignore it.
_MS_DATETIME = re.compile(r"datetime\(\s*ts\s*,\s*['\"]unixepoch['\"]", re.IGNORECASE)
_MS_DIVIDED = re.compile(r"\bts\s*/\s*1000\b")


def findings(command):
    """Return the list of warnings for one shell command."""
    out = []
    if "sqlite3" not in command and "task_runs" not in command:
        return out

    if _STRFTIME_EPOCH.search(command) and _COMPARISON.search(command) \
            and not _HAS_CAST.search(command):
        out.append(
            "strftime('%s',...) hasonlitasban CAST nelkul: a strftime SZOVEGET ad, "
            "es az sqlite minden integert kisebbnek vesz a textnel, tehat a "
            "lekerdezes NULLA sort ad hiba nelkul. Helyes alak: "
            "ts > (CAST(strftime('%s','now') AS INTEGER) - 86400)*1000"
        )

    if _MS_DATETIME.search(command) and not _MS_DIVIDED.search(command):
        out.append(
            "datetime(ts,'unixepoch') a task_runs tablan: a ts EZREDMASODPERC, "
            "ezert ez URES STRINGET ad, nem hibat. Helyes alak: "
            "datetime(ts/1000,'unixepoch','localtime')"
        )
    return out


def main():
    try:
        payload = json.load(sys.stdin)
        if payload.get("tool_name") != "Bash":
            sys.exit(0)
        command = (payload.get("tool_input") or {}).get("command") or ""
        hits = findings(command)
        if hits:
            print(json.dumps({"systemMessage":
                "sqlite-epoch-compare-guard: " + " | ".join(hits) +
                " -- A NULLA SOR ITT NEM BIZONYITEK. Javitsd a lekerdezest, vagy "
                "tedd melle a kontroll-szamlalot (select count(*) szuro nelkul), "
                "mielott barmit allitasz a talalat hianyarol."}))
    except SystemExit:
        raise
    except Exception:
        pass  # a guard that crashes is worse than a guard that misses
    sys.exit(0)


if __name__ == "__main__":
    main()
