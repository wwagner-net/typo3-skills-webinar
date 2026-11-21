# Sources

Verified: 2026-10-13 against thieleundklose/autotranslate 3.6.0 on TYPO3 13.4.35 (DDEV copy of a
multilingual customer project, Content Blocks collections); repository tags v1.3.0–v3.6.0 / v2.12.0
Practical test: passed on 2026-10-13 (customer project: moved 10 collection tables from
`additionalTables` to `additionalReferenceTables`; adding an item to a translated productlist
element produced correctly attached translations; diagnosis query verified against the previously
broken rows)

| Claim / section | Source |
|---|---|
| Extension settings, defaults and labels | vendor/thieleundklose/autotranslate/ext_conf_template.txt (3.6.0); identical in tag v2.12.0 |
| Record vs. relation tables, fields per type, "For nested Content Blocks collections …" | Documentation/Configuration/ExtensionConfiguration/Readme.md |
| Relation children lose exclude/language fields; exclude parent instead | Documentation/Configuration/ExcludingRecords/Readme.md; Configuration/TCA/Overrides/additional_reference_tables.php |
| Standalone path copies foreign field | Classes/Utility/Translator.php `translateWithResult()` → `DataHandler::localize()`; observed in DB (foreign_table_parent_uid = default parent) |
| Relation path re-links to localised parent | Classes/Utility/Translator.php `translateAdditionalReferences()`, `ensureLocalizedInlineReferenceRecord()`, `buildInlineReferenceLocalizationUpdateFields()` |
| Parent columns detected via TCA inline/select/group | Classes/Utility/TranslationHelper.php `translationReferenceColumns()` |
| Relation tables ignore Enabled checkbox | Classes/Utility/TranslationHelper.php `translationSettingsDefaults()`; CHANGELOG 2.7.0 |
| Site key naming `autotranslate<Table>…` | Classes/Utility/TranslationHelper.php `configurationFieldname()`; site `config.yaml` of the test project |
| Site keys deeplAuthKey, deeplSourceLang, deeplTargetLang, glossary, slug | Configuration/SiteConfiguration/Overrides/sites.php |
| deeplAuthKey overrides apiKey | Classes/Utility/TranslationHelper.php `apiKey()` |
| Default languages via TCAdefaults page TSconfig | Classes/TsConfig/Loader.php |
| Hook only for default-language records with languages set; changed-fields filter | Classes/Hooks/DataHandler.php; Classes/Utility/Translator.php |
| Commands `autotranslate:batch:run`, `autotranslate:slugs:repair` | Configuration/Services.yaml; Documentation/BatchTranslation/Readme.md; Documentation/Configuration/TranslatableElements/Fields.md |
| Backend module `web_autotranslate`, label "Batch Translations" | Configuration/Backend/Modules.php; Resources/Private/Language/locallang_mod.xlf |
| Messages and severities, `autotranslate_last` update rule | Documentation/BatchTranslation/Readme.md |
| File metadata settings | Documentation/Configuration/ExtensionConfiguration/Readme.md |
| Glossary requirements | Documentation/Configuration/Glossary/Readme.md |
| AfterTranslateEvent API | Documentation/Configuration/Events/Readme.md |
| TYPO3/PHP constraints | composer.json of tags v3.6.0 and v2.12.0; README.md compatibility table; Packagist p2 metadata |
| Version history | `git log -S additionalReferenceTables`, `git log -S additionalTables`, `git tag --contains`, CHANGELOG.md in the repository |
| GitHub issues #78, #103, #136, #169, #170 | `gh issue view` on thieleundklose/tk-typo3-autotranslate, 2026-10-13 |
| Wrong-parent symptom, "Translation skipped … tt_content" message, diagnosis/repair SQL | practical test on the customer project, 2026-10-13 |
| Pattern seen in several TYPO3 instances; editors usually deleted the wrong rows by hand | author's project experience (2026-10) |
| Collection table name derived from identifier | observed in the test project (collection identifier = table name with `prefixFields: false`); Content Blocks documentation, field type Collection (docs.typo3.org, friendsoftypo3/content-blocks) |
| Mask migration keeps `tx_mask_*` names (`prefixFields: false`, identifier = Mask field key) | github.com/nhovratov/mask-to-content-blocks, Classes/Command/MaskToContentBlocksCommand.php (commit 30aa4e4, 2026-08-13) |
