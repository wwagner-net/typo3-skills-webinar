# Upgrading Existing Forms to TYPO3 v14

Use this reference when a project with existing `EXT:form` forms moves to TYPO3 v14 (usually from v12 or v13), or when file-mount forms (`fileadmin/form_definitions/*.form.yaml`) must be moved to another storage. Every statement below is backed by a core changelog entry; check `vendor/typo3/cms-core/Documentation/Changelog/14.*` in the project for the installed release.

## 1. Inventory First

Run these checks before changing anything:

```bash
# Where do the forms live?
ls public/fileadmin/form_definitions/ 2>/dev/null
grep -rn "allowedFileMounts\|allowedExtensionPaths" packages/ config/
ddev typo3 form:definition:transfer --source=filemount --target=database --dry-run   # 14.2+

# How is the form setup YAML registered? (TypoScript registration is deprecated since 14.2)
grep -rn "yamlConfigurations" packages/ config/

# Which content elements mount which form?
ddev mysql -e "SELECT uid,pid,ExtractValue(pi_flexform,'//field[@index=\"settings.persistenceIdentifier\"]/value') AS form FROM tt_content WHERE CType='form_formframework' AND deleted=0"

# Is frontend CSS or JS bound to the form ID? The ID is "<formIdentifier>-<tt_content uid>".
grep -rn "contact-[0-9]" packages/*/Resources/Public/ --include=*.css --include=*.scss --include=*.js
```

Save the rendered HTML of every page that contains a form, plus an element screenshot of each form, as the baseline for comparison after the upgrade.

## 2. Storage: File Mount → Database (14.2+)

File-mount storage is deprecated since 14.2 and removed in v15 (Deprecation-108653). Extension-path forms (`allowedExtensionPaths`) are **not** affected. Database storage (`form_definition` table) is what the core recommends for forms that editors maintain in the backend.

Do not migrate yet if backend groups are separated by file mount (different groups see different form folders). The database storage has no equivalent permission concept yet (warning in Deprecation-108653).

Two migration routes, both update the `persistenceIdentifier` in `tt_content` (`CType` `form_formframework`) automatically, nothing else:

- Upgrade wizard *Migrate file-based forms to database storage* (deletes the YAML files after success).
- CLI `form:definition:transfer` (Feature-108653), scriptable and reproducible:

```bash
ddev snapshot --name=pre-form-transfer
ddev typo3 form:definition:transfer --source=filemount --target=database --dry-run
ddev typo3 form:definition:transfer --source=filemount --target=database --move
# Single form: add -f <identifier>
```

### Pitfall: copy renames the identifier, `--move` does not

Without `--move`, the transfer service checks the identifier against **all** storages, finds the source file still there, and appends a suffix: `contact` becomes `contact_1` (`FormTransferService::transfer()`; with `--move` only the target storage is checked). Because the frontend form ID is `<identifier>-<tt_content uid>`, the form ID changes from `contact-2171` to `contact_1-2171`, and every CSS/JS selector, anchor and tracking rule bound to it silently stops matching.

So:

- Use `--move` when the identifier must stay the same (the normal case). Copy the YAML file away first if you want to keep it as a backup.
- If a copy run already happened, restore the snapshot and run again with `--move`. Do not rename the identifier by hand in the database.
- After the run, check `SELECT uid, identifier, label FROM form_definition;` and the rendered form ID.

### Verify the content, not only the rendering

The `configuration` column stores JSON. Compared with the YAML file it differs only in format: `{"__jsonKeyOrderProtected": true, "order": [...], "values": {...}}` wrappers around maps, escaped slashes, and an added empty `variants: []`. Parse both and compare the normalised structures. All finishers (recipients, sender, template paths) must survive.

Then render the form page and diff it against the baseline. Only the random honeypot name and the signed `__state` may differ.

### Afterwards

- Remove `persistenceManager.allowedFileMounts` from the form setup or set it to `~` (Deprecation-108653).
- Database copies to another environment carry the forms with them, but the file storage there does not change. If production still has the old `fileadmin/form_definitions/*.form.yaml`, delete it there after go-live. Leaving it is harmless for the frontend (the content element points to the database record), but as long as file mounts are allowed the Form Manager may still offer the stale file form next to the database record (not verified).
- `form_definition` records are edited only through the Form Manager; the record list links to the Form Editor and offers no delete action (Feature-108653).

## 3. Registration: TypoScript → Form Sets (14.2+)

`plugin.tx_form.settings.yamlConfigurations` and `module.tx_form.settings.yamlConfigurations` are deprecated since 14.2 and removed in v15 (Deprecation-109412). They still load, but trigger `E_USER_DEPRECATED`. Look for them in `setup.typoscript`, site sets and old `ext_typoscript_setup.txt` files.

Migration:

1. Create `EXT:site_package/Configuration/Form/<SetName>/config.yaml`.
2. Put `name` (unique, vendor/name), optional `label` and `priority` (default 100; core base set is 10) on top, then the content of the old setup YAML below.
3. Delete both TypoScript registrations. The set is loaded for frontend and backend automatically.

Merge order (`EXT:form` `ConfigurationManager::getYamlConfiguration()`, 14.3): all form sets first, sorted by `priority`, then every file still registered via TypoScript is appended. A TypoScript-registered file therefore overrides **every** form set for the keys it defines, whatever the set's priority. Third-party extensions may still register this way (for example `blueways/bw-captcha` 5.4.3). After moving your own setup into a form set, a key that both your set and such an extension define now takes the extension's value. Diff the effective configuration (Form Editor or the rendered markup) before and after. The deprecation warning of a third-party registration belongs to that extension, not to the project.

## 4. Frontend Markup Change (Breaking in 14.0)

TYPO3 v14 removed the legacy form templates and the `renderingOptions.templateVariant` option (Breaking-106596). The former `FrontendVersion2` templates (Bootstrap 5, accessible) moved to the original paths and are now the only templates. A site that rendered the legacy templates under v12/v13 gets different markup after the upgrade, while its CSS still targets the old classes.

| Element | Legacy markup (v12/v13 default) | v14 markup |
| --- | --- | --- |
| Field wrapper | `div.form-group` > `label.form-label` + `div.input` > control | `div.form-element.form-element-<type>.mb-3` > `label.form-label` + control |
| Text/Textarea | `input.form-control` | `input.form-control` (unchanged) |
| Select | `select.form-control` (no arrow) | `select.form-select` (Bootstrap arrow) |
| Checkbox | `div.form-group` > `div.input.checkbox` > `div.form-check` > `label.add-on.form-check-label` > `input.add-on` + `span` | `div.form-element.form-element-check.mb-3` > `div.form-check-wrapping-label` > `input.form-check-input` + `label.form-check-label` |
| Static text | `div.clearfix` > `p` | `div.form-element.form-element-statictext.mb-3` > `div` |
| Navigation | `nav.form-navigation` > `div.btn-toolbar` > `div.btn-group` > `span.btn-group.next.submit` > `button` | `nav.form-navigation[aria-label]` > `button` |

Consequences to check:

- **Spacing:** `.mb-3` is `margin-bottom: 1rem !important` in Bootstrap. Old rules such as `.form-group { margin-top: 15px }` no longer match; to restore the previous rhythm, target `.form-element` and override `mb-3` with `!important`.
- **Checkbox contrast:** `.form-check-input` uses `appearance: none` with a `--bs-border-color` border (#dee2e6 on white with stock Bootstrap). That is below the 3:1 non-text contrast of WCAG 1.4.11. Either give it a darker border, or restore the native control with `appearance: auto; width: auto; height: auto;` scoped to the form.
- **Hidden labels:** sites that hid all labels via `.form-label { display: none }` (placeholder-only design) now show labels whose element lost the `form-label` class (see section 5).
- Prefer CSS adjustments over a template override. Forking the core partials to get the legacy markup back means maintaining core templates in the project.

## 5. Third-Party Form Elements Built on `templateVariant`

Extensions that set their Bootstrap classes inside a variant with the condition `getRootFormProperty("renderingOptions.templateVariant") == "version2"` lose those classes in v14, because the option no longer exists and the variant never matches. Example: `blueways/bw-captcha` 5.4.3, whose `Captcha` element then renders an unclassed wrapper and `<label class="">`.

Check the extension's form YAML for `templateVariant`. Fix it in the project's form set by setting the properties directly, which is exactly the migration from Breaking-106596:

```yaml
prototypes:
  standard:
    formElementsDefinition:
      Captcha:
        properties:
          containerClassAttribute: 'form-element form-element-text mb-3'
          elementClassAttribute: form-control
          elementErrorClassAttribute: 'is-invalid'
          labelClassAttribute: form-label
          errorMsgClassAttribute: invalid-feedback
          descriptionClassAttribute: form-text
          requiredMarkClassAttribute: required
          visuallyHiddenClassAttribute: visually-hidden
```

This works from a form set even though bw-captcha registers via TypoScript and is merged later: its base `properties` only define `fluidAdditionalAttributes`, so the class keys from the project set survive the recursive merge. If an extension defines the same keys outside a variant, the TypoScript-registered file wins (see section 3). Verify the rendered classes afterwards.

## 6. Further v14 Changes Worth Grepping For

| Search for | Change | Source |
| --- | --- | --- |
| `type: DatePicker` | Deprecated since 14.2; use `type: Date` (native `input type="date"`, no jQuery). `dateFormat`/`enableDatePicker` are dropped. | Deprecation-109152 |
| `__inheritances` | Deprecated since 14.0; use YAML anchors/aliases, or `imports` plus `%…%` placeholders across files. | Deprecation-97857 |
| `fieldExplanationText` | Renamed to `description` in form editor definitions since 14.2 (auto-migrated at load, removed in v15). | Deprecation-107068 |
| `$GLOBALS['TYPO3_CONF_VARS']['SC_OPTIONS']['ext/form']` hooks | Removed in 14.0 (`beforeFormCreate`, `beforeFormSave`, `afterSubmit`, `beforeRendering`, `initializeFormElement`, …); use the PSR-14 events (`BeforeFormIsSavedEvent`, `BeforeRenderableIsRenderedEvent`, …). | Breaking-107343 ff. |
| `getTypoScriptFrontendController()` in custom finishers | Removed from `AbstractFinisher` in 14.0. | Breaking-107507 |
| `{selectField}` in email subject/message | Since 14.3.x, human-read finisher options resolve select/radio/checkbox placeholders to the translated **label**, not the option key. Recipient and redirect options keep the raw value. | Important-106903 |
| Honeypot with page cache / staticfilecache | Since 14.3.x the honeypot name lives in the signed form state, not in the session, so it works on cached pages. Flush all page and static caches after the update; forms rendered before it are rejected once. | Important-101562 |

## 7. Verification Checklist

1. `SELECT identifier FROM form_definition` matches the old identifiers; content elements point to the records.
2. Rendered form HTML diffed against the baseline (form ID, field names, finisher-relevant fields).
3. Element screenshot of each form compared with the baseline; check spacing, labels, checkbox and select.
4. One real submission per form into Mailpit: both mails, subject placeholders, confirmation message.
5. Deprecation log free of form entries from the project (`var/log/typo3_deprecations_*.log`).
6. Backend Form Manager lists every form once and opens it in the Form Editor.
