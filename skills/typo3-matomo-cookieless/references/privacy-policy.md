# Privacy policy section

Not legal advice. Recommend that the data protection officer confirms the
text, especially for public bodies.

## Legal basis by operator type

| Operator | Legal basis |
|---|---|
| Company, association, freelancer | Art. 6(1)(f) GDPR (legitimate interest) |
| Public body (school, municipality, authority) | Art. 6(1)(e) GDPR with the state data protection act (e.g. § 4 LDSG Baden-Württemberg). Art. 6(1) sentence 2 GDPR excludes (f) for public authorities performing their tasks. |

Whether cookieless Matomo also works without consent under § 25 TDDDG is
widely assumed but not finally settled; say so to the user.

## Text (German, copy-paste)

Placeholders in square brackets: hosting provider, legal basis, retention
period (must match "Regularly delete old raw data"), opt-out code. If the
IP mask is set to 3 bytes, change the example accordingly.

```markdown
### Reichweitenmessung mit Matomo

Wir möchten wissen, wie unsere Website genutzt wird, damit wir sie verbessern können. Dafür setzen wir die Open-Source-Software Matomo ein. Matomo läuft auf unserem eigenen Webserver bei unserem Hosting-Anbieter [Name, Anschrift]. Mit ihm haben wir einen Vertrag zur Auftragsverarbeitung geschlossen. Die erhobenen Daten werden nicht an Dritte weitergegeben und nicht mit anderen Daten zusammengeführt.

**Keine Cookies, gekürzte IP-Adresse**
Matomo ist bei uns so eingestellt, dass keine Cookies gesetzt und keine Informationen auf Ihrem Gerät gespeichert werden. Ihre IP-Adresse wird sofort gekürzt (die letzten beiden Stellen werden entfernt, z. B. 192.168.0.0), sodass sie keiner Person mehr zugeordnet werden kann. Damit mehrere Seitenaufrufe als ein Besuch gezählt werden, bildet Matomo aus der gekürzten IP-Adresse und Angaben zum Browser einen Prüfwert. Dieser wird täglich neu gebildet. Ein Wiedererkennen über mehrere Tage oder über andere Websites hinweg ist nicht möglich.

**Verarbeitete Daten**
- gekürzte IP-Adresse
- Datum und Uhrzeit des Aufrufs
- aufgerufene Seiten und heruntergeladene Dateien
- Website, von der Sie zu uns gekommen sind (gekürzt)
- Browser, Betriebssystem, Gerätetyp und Sprache
- ungefähre Herkunft (Land)
- Verweildauer

**Zweck und Rechtsgrundlage**
Wir nutzen die Daten ausschließlich in zusammengefasster Form für Statistiken, etwa welche Seiten häufig gelesen werden oder welche Informationen schwer zu finden sind. Rechtsgrundlage ist [Art. 6 Abs. 1 lit. f DSGVO; unser berechtigtes Interesse ist die bedarfsgerechte Gestaltung unserer Website] / [Art. 6 Abs. 1 lit. e DSGVO in Verbindung mit § … Landesdatenschutzgesetz; die Verarbeitung dient der Erfüllung unserer Aufgabe, über unsere Einrichtung zu informieren und dieses Angebot bedarfsgerecht zu gestalten].

**Speicherdauer**
Die Einzeldaten der Besuche werden nach [180] Tagen automatisch gelöscht. Danach bleiben nur zusammengefasste Statistiken ohne Bezug zu einzelnen Besuchen erhalten.

**Widerspruch**
Sie können der Reichweitenmessung jederzeit nach Art. 21 DSGVO widersprechen. Entfernen Sie dazu das Häkchen im folgenden Feld. Ihre Entscheidung wird in Ihrem Browser gespeichert. Wenn Sie die Browserdaten löschen, ist der Widerspruch erneut nötig.

[Opt-out-Code aus Matomo: Administration → Privatsphäre → Opt-out für Benutzer]
```

The opt-out stores the decision in the browser (`mtm_consent_removed`).
This is intended and stated openly in the text.

The opt-out code is HTML/JS; in TYPO3 it goes into an HTML content element
(`html` CType) on the privacy page, not into a rich text field.
