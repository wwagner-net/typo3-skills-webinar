# Source map and version discipline

Research date: **2026-10-18**. The user supplied the
[official main documentation](https://docs.typo3.org/p/t3g/blog/main/en-us/) and
[TYPO3GmbH/blog repository](https://github.com/TYPO3GmbH/blog).
The inspected repository default branch was `master`, at commit
`702c6ee6b0168e9e3b6aa0b7b692fec74867ff55` (14.0 development line).
This is a research baseline, not a required installation version or a stable
compatibility guarantee. Prefer installed source and matching release docs.

## Conceptual documentation

- [Installation](https://docs.typo3.org/p/t3g/blog/main/en-us/Installation/Index.html)
- [Manual integration setup](https://docs.typo3.org/p/t3g/blog/main/en-us/Setup/Manual/Index.html)
- [Setup wizard](https://docs.typo3.org/p/t3g/blog/main/en-us/Setup/Wizard/Index.html)
- [Plugins and page composition](https://docs.typo3.org/p/t3g/blog/main/en-us/Plugins/Index.html)
- [Creating posts](https://docs.typo3.org/p/t3g/blog/main/en-us/Guides/Posts/Index.html)

## Pinned implementation evidence

| Topic | Primary source |
| --- | --- |
| Dependency constraints and license | [composer.json](https://github.com/TYPO3GmbH/blog/blob/702c6ee6b0168e9e3b6aa0b7b692fec74867ff55/composer.json) |
| Sets and scalar setting definitions | [Configuration/Sets](https://github.com/TYPO3GmbH/blog/tree/702c6ee6b0168e9e3b6aa0b7b692fec74867ff55/Configuration/Sets) |
| View roots, widget paths/order, setting names and assets | [Static setup](https://github.com/TYPO3GmbH/blog/blob/702c6ee6b0168e9e3b6aa0b7b692fec74867ff55/Configuration/Sets/Static/setup.typoscript) |
| Page selector assumptions and conditions | [Integration setup](https://github.com/TYPO3GmbH/blog/blob/702c6ee6b0168e9e3b6aa0b7b692fec74867ff55/Configuration/TypoScript/Integration/setup.typoscript) |
| Blog list/post composition | [Page templates](https://github.com/TYPO3GmbH/blog/tree/702c6ee6b0168e9e3b6aa0b7b692fec74867ff55/Resources/Private/Templates/Page) |
| Sidebar object-path iteration | [Post/Sidebar.html](https://github.com/TYPO3GmbH/blog/blob/702c6ee6b0168e9e3b6aa0b7b692fec74867ff55/Resources/Private/Templates/Post/Sidebar.html) |
| Synthetic record data and `listType` argument | [ContentListOptionsViewHelper](https://github.com/TYPO3GmbH/blog/blob/702c6ee6b0168e9e3b6aa0b7b692fec74867ff55/Classes/ViewHelpers/Data/ContentListOptionsViewHelper.php) |
| Widgets and their variables | [WidgetController](https://github.com/TYPO3GmbH/blog/blob/702c6ee6b0168e9e3b6aa0b7b692fec74867ff55/Classes/Controller/WidgetController.php), [widget templates](https://github.com/TYPO3GmbH/blog/tree/702c6ee6b0168e9e3b6aa0b7b692fec74867ff55/Resources/Private/Templates/Widget) |
| Post discussion/form gates | [Comment templates](https://github.com/TYPO3GmbH/blog/tree/702c6ee6b0168e9e3b6aa0b7b692fec74867ff55/Resources/Private/Templates/Comment) |
| Form wrapper and anchors | [Comment partials](https://github.com/TYPO3GmbH/blog/tree/702c6ee6b0168e9e3b6aa0b7b692fec74867ff55/Resources/Private/Partials/Comments) |
| Generated form and rendering prototype | [CommentFormFactory](https://github.com/TYPO3GmbH/blog/blob/702c6ee6b0168e9e3b6aa0b7b692fec74867ff55/Classes/Domain/Factory/CommentFormFactory.php) |
| Storage/moderation and notification effects | [CommentService](https://github.com/TYPO3GmbH/blog/blob/702c6ee6b0168e9e3b6aa0b7b692fec74867ff55/Classes/Service/CommentService.php), [CommentFormFinisher](https://github.com/TYPO3GmbH/blog/blob/702c6ee6b0168e9e3b6aa0b7b692fec74867ff55/Classes/Domain/Finisher/CommentFormFinisher.php) |
| Comment visibility and direct-child scope behavior | [CommentRepository](https://github.com/TYPO3GmbH/blog/blob/702c6ee6b0168e9e3b6aa0b7b692fec74867ff55/Classes/Domain/Repository/CommentRepository.php) |
| Route import set | [Configuration/Routes/Default.yaml](https://github.com/TYPO3GmbH/blog/blob/702c6ee6b0168e9e3b6aa0b7b692fec74867ff55/Configuration/Routes/Default.yaml) |

## Known drift to resolve per project

- Public documentation can lag the source or refer to development changes.
- Legacy `list_type` and newer CType registration require different effective
  rendering paths. The helper's argument name alone does not identify the era.
- The inspected manual has author/tag placeholder labels reversed. Map by the
  actual setting definition and target page purpose.
- The integration assumes `page.10`, `Default`/`Main` and an existing
  `lib.dynamicContent`. These are not universal site-package contracts.
- Comment field markup belongs to Form Framework, even though its wrapper is a
  blog partial. The inspected factory selects `standard` programmatically.

If offline, use installed source plus this snapshot and report what could not
be verified. Do not imply that a remembered object path is valid for every release.
