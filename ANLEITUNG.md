# TYPO3-Skills aus dem Webinar: Anleitung

Diese Sammlung enthält die TYPO3-Skills, die ich im Webinar „KI-gestützte TYPO3-Integration in der Praxis“ verwende. Viele davon stammen ursprünglich von Sven Kalbhenn (skom). Ich habe sie im Projektalltag angepasst und erweitert und eigene Skills ergänzt. Welche Skills von wem stammen, steht in der [README](README.md).

Die Skills sind auf Englisch geschrieben, wie die Originale. Du kannst Claude trotzdem auf Deutsch ansprechen, das funktioniert genauso.

## 1. Voraussetzungen

- [Claude Code](https://code.claude.com/docs) mit einem bezahlten Claude-Abo oder einem Konto in der Anthropic Console
- Git
- Für die meisten Skills: ein Composer-basiertes TYPO3-Projekt in DDEV
- Python 3 für die Prüfskripte einiger Skills

Arbeite immer in einer lokalen Testinstanz, nie direkt auf einem Produktivsystem.

## 2. Installieren

Das Repository ist privat. Nach dem Webinar bekommst du eine Einladung zu deinem GitHub-Account. Nimm sie an und lade die Sammlung herunter:

```bash
git clone https://github.com/wwagner-net/typo3-skills-webinar.git
cd typo3-skills-webinar
```

Danach hast du zwei Möglichkeiten.

**Für dich persönlich (alle Projekte):** Die Skills landen in `~/.claude/skills/`.

```bash
mkdir -p ~/.claude/skills
cp -R skills/typo3-* ~/.claude/skills/
```

**Für ein Team (nur ein Projekt):** Die Skills landen im Projekt unter `.claude/skills/` und werden mit dem Projekt committet.

```bash
cd mein-typo3-projekt
mkdir -p .claude/skills
cp -R /pfad/zu/typo3-skills-webinar/skills/typo3-* .claude/skills/
```

Du musst nicht alle Skills übernehmen. Kopiere nur die Ordner, die du brauchst. Für den Ablauf aus dem Webinar reichen `typo3-content-blocks`, `typo3-ext-news`, `typo3-sitepackage`, `typo3-site-sets` und `typo3-fluid-patterns`.

Achtung: `cp` überschreibt gleichnamige Ordner. Hast du schon Skills von Sven installiert, sichere sie vorher (siehe Abschnitt 3) oder gleiche sie mit Abschnitt 5 ab.

Starte danach Claude Code neu. Mit `/skills` siehst du, welche Skills geladen sind.

## 3. Skills mit Git versionieren

Du wirst Skills an deine Arbeitsweise anpassen. Mit Git siehst du jederzeit, was du geändert hast, und kommst zurück, wenn eine Anpassung schlechter funktioniert.

```bash
cd ~/.claude/skills
git init
git add .
git commit -m "TYPO3-Skills aus dem Webinar übernommen"
```

## 4. Eigene Skills anlegen

Dafür ist der Skill `typo3-skill-author` da. Er führt dich Schritt für Schritt zu einem eigenen Skill, der genauso aufgebaut ist wie die übrigen. Sag Claude zum Beispiel:

- „Erstell mir einen Skill für EXT:powermail.“
- „Mach aus meinen Erfahrungen mit Solr in TYPO3 einen Skill.“
- „Ich will meine Sitepackage-Konventionen als Skill festhalten.“

Claude klärt dann mit dir:

1. Thema, TYPO3-Version und was der Skill können soll und was nicht
2. Ob es schon einen passenden Skill gibt, den man besser erweitert
3. Belege aus Code und offizieller Doku, nichts aus dem Bauch heraus
4. Deine eigenen Erfahrungen und Stolperfallen, oft der wertvollste Teil
5. Den Skill selbst, mit Prüfschritten und Testfällen
6. Einen Praxistest in deinem DDEV-Projekt, wenn du eins angibst
7. Eine automatische Prüfung mit zwei Validatoren

Für Skills außerhalb von TYPO3 nimmst du den Skill `skill-creator` von Anthropic.

## 5. Aktuell bleiben

Sven entwickelt seine Skills weiter. Mit `typo3-skills-upstream-sync` vergleichst du deine Kopien mit seinen aktuellen Versionen. Sag Claude:

- „Vergleich meine TYPO3-Skills mit den Upstream-Repos von Sven.“

Der Skill zeigt dir pro Skill, was dazukommt und was wegfallen würde, und fragt dich, was du übernehmen willst. Er überschreibt nichts ohne deine Zustimmung. In `references/sync-state.json` ist festgehalten, an welchen Skills ich lokale Ergänzungen vorgenommen habe, damit diese bei einem Update nicht verloren gehen.

## 6. Sicherheit

- Lies einen Skill, bevor du ihn installierst. Manche enthalten Skripte, die auf deinem Rechner laufen.
- Skills sind ein guter Startpunkt, kein Gesetz. Passe sie an deine Konventionen an.
- Prüfe jedes Ergebnis selbst. Die Verantwortung für Architektur, Sicherheit und Ergebnis bleibt bei dir.

## 7. Lizenz

CC BY 4.0, siehe [LICENSE](LICENSE). Du darfst die Skills nutzen, verändern und weitergeben, solange du die Urheber nennst und kenntlich machst, was du geändert hast.

Fragen zu den Skills oder zum Webinar: [t3forum.net](https://t3forum.net)
