#!/usr/bin/env python3
"""Findet die echte Ursache hinter Renovate-Repository-Problems.

Aufruf:  python3 renovate-diagnose.py <renovate-log-datei>

Deckt zwei Fehlerbilder ab:
  * "Detected empty commit - aborting git push"  -> composer-update-Fehler im Klartext
  * "Package lookup failures" / no-result        -> Netzwerkfehler vs. Paket existiert nicht
"""
import json
import sys
from collections import Counter

if len(sys.argv) < 2:
    sys.exit(__doc__)

MARKER = (
    "no authentication",
    "Failed to generate",
    "No updated lock files",
    "file(s) to commit",
    "Detected empty commit",
    "lock file errors",
    "Branch timestamp",
    "Using php constraint",
    "Resolved stable matching version",
    "Using queue:",
)

lock_failed = False
empty_commit = False
conn_err = {}          # paket -> errCode
lookup_failed = set()
pkg_files = set()
version = None

for n, line in enumerate(open(sys.argv[1]), 1):
    try:
        d = json.loads(line)
    except ValueError:
        continue

    msg = d.get("msg", "")
    version = d.get("renovateVersion") or version

    if any(m in msg for m in MARKER):
        extra = ""
        if d.get("toolName"):
            extra = f"  [{d['toolName']} {d.get('constraint','')} -> {d.get('resolvedVersion','')}]"
        if "commitRes" in d:
            extra = f"  {d['commitRes'].get('summary')}"
        print(f"{n:>5}  {msg}{extra}")

    if "Failed to generate" in msg:
        lock_failed = True
    if "Detected empty commit" in msg:
        empty_commit = True

    # --- Fehlerbild 1: composer update gescheitert ---
    err = d.get("err") or {}
    if err.get("stderr"):
        print(f"\n{'=' * 70}\n  Composer-Fehler (Zeile {n}, exit {err.get('exitCode')}):\n{'=' * 70}")
        print("  " + err["stderr"].strip().replace("\n", "\n  ")[:1800])
        print("=" * 70 + "\n")

    # --- Fehlerbild 2: Package-Lookup gescheitert ---
    if msg == "Datasource connection error":
        conn_err[d.get("packageName", "?")] = d.get("errCode", "?")
    if msg.startswith("Failed to look up"):
        lookup_failed.add(d.get("dependency", "?"))
        if d.get("packageFile"):
            pkg_files.add(d["packageFile"])

print()
if version:
    print(f"Renovate {version}")

if lookup_failed:
    netz = {p: c for p, c in conn_err.items() if p in lookup_failed}
    echt = sorted(lookup_failed - set(netz))
    print(f"\nLOOKUP-FEHLER ({len(lookup_failed)}):")
    for p in sorted(netz):
        print(f"  NETZWERK  {p:<45} {netz[p]}")
    for p in echt:
        print(f"  ECHT?     {p:<45} kein Verbindungsfehler -> Paket pruefen")
    if pkg_files:
        print(f"  betroffene Dateien: {', '.join(sorted(pkg_files))}")
    if netz:
        codes = ", ".join(f"{c} x{n}" for c, n in Counter(netz.values()).items())
        print(f"\n  -> {len(netz)} von {len(lookup_failed)} sind Verbindungsabbrueche ({codes}),")
        print("     kein Config- und kein Paketproblem. Gegenmittel: hostRules mit")
        print("     concurrentRequestLimit fuer den betroffenen Host.")
    if echt:
        print("\n  -> Fuer die mit ECHT? markierten gab es KEINEN Verbindungsfehler:")
        print("     Paketname, Umbenennung oder fehlendes privates Repository pruefen.")

if lock_failed:
    print("\nERGEBNIS: echter Fehler - composer update ist abgebrochen.")
    print("          Siehe Composer-Fehler oben. Der leere Commit ist nur die Folge.")
elif empty_commit:
    print("\nERGEBNIS: harmlos - kein Lockfile-Fehler. Das Update steckt vermutlich")
    print("          schon in main (manueller Push oder bereits automerged).")
elif not lookup_failed:
    print("\nERGEBNIS: weder leerer Commit noch Lookup-Fehler in diesem Log.")
