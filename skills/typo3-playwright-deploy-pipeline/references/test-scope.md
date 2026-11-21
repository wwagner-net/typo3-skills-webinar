# Test scope: which pages and what on them

The generic checks of the templates (backend login form, start page, 404, `robots.txt`, `sitemap.xml`, `/impressum`, `/datenschutz`) stay in every project. Everything beyond that comes from the user's list in step 4 of `SKILL.md`.

## Asking for the list

Ask in the dialog, as plain text (not a multiple-choice question), before writing the tests:

> Welche Seiten sollen zusätzlich zu Startseite, Impressum und Datenschutz getestet werden? Gib mir eine oder beliebig viele URLs, eine pro Zeile. Optional hinter einem Doppelpunkt, was auf der Seite genau geprüft werden soll, z. B.:
>
> ```
> https://www.example.org/kontakt: Kontaktformular
> /shop/bestellung: Bestellformular
> /aktuelles: News-Liste mit mindestens einem Eintrag
> /ueber-uns
> ```
>
> Ohne Hinweis prüfe ich nur, dass die Seite ohne Fehler lädt.

Accept full URLs and plain paths. Strip scheme and host so only the path stays (`https://www.example.org/kontakt` → `/kontakt`); the tests run against both `TESTING_URL` and `PRODUCTION_URL`. A URL with a foreign host is not part of this site: ask instead of dropping it silently. If the user answers "keine" or similar, keep the generic checks only.

Then check each path read-only against production (`curl -s -o /dev/null -w '%{http_code}' <production>/<path>`) and report anything that is not 200 before writing tests for it.

## Turning the list into tests

- **Path without a hint** → add it to `SUBPAGES` in both `smoke.spec.ts` and `production-smoke.spec.ts`. The loop already checks status < 400 and the absence of error phrases.
- **Path with a hint** → its own `test()` in both files, named after page and hint (`Kontaktformular auf /kontakt ist vollständig`). Open the page with Playwright (or `curl`) first and take selectors from the real markup: `name` attributes of form fields, the form's `id`, visible texts. Do not guess selectors from the hint. Prefer stable hooks (`name`, `id`, `data-*`, roles with accessible names) over CSS classes of the theme.
- Every check written into `production-smoke.spec.ts` must pass against the live site before it is committed (a wrong assertion rolls back a good deploy, see [pitfalls.md](pitfalls.md)).
- Show the user the final list (page → what is checked) together with the test run result.

## Typical hints and what to check

| Hint | Checks | Never |
|---|---|---|
| Kontaktformular | form visible; each required field present (`name`, e-mail, message), visible labels; consent checkbox if present; submit button visible and enabled | submit the form |
| Bestellformular / Anmeldeformular | as above, plus product or quantity fields, price or summary text if rendered server-side | submit, place an order, start a payment |
| Formular mit mehreren Schritten | first step complete; "Weiter" button present | step through to the final submit |
| News-Liste | list container visible, at least one entry with a link | assert a specific headline (changes with content) |
| News-Detail | page of the first list entry loads (follow the link from the list, do not hard-code a news URL) | — |
| Suche | search field present; a search for a stable term returns at least one hit | rely on a term that editors may remove |
| Login-Bereich (fe_users) | login form with username and password fields | log in with real credentials |
| Downloads | linked file answers 200 via the `request` fixture (`request.head`/`get`) | download large files on every run |
| Karte, Video, externe Einbettungen | only the placeholder or consent overlay rendered by the site | wait for third-party content (flaky, blocked by consent) |

For a hint not in the table, derive the check from the real page and keep it to what the site itself renders.

## Forms are never submitted

Neither smoke file submits a form. Every deploy, including automerged Renovate updates, would send e-mails, create orders or records. `testing` shares `fileadmin` with production, and finishers may write to production mailboxes or CRMs. If the user explicitly wants a submit test, put it in a separate spec that is not part of the pipeline and only runs locally against DDEV.
