<?php

declare(strict_types=1);

namespace Vendor\SitePackage\ViewHelpers\Backend;

use TYPO3\CMS\Backend\Utility\BackendUtility;
use TYPO3\CMS\Core\Authentication\BackendUserAuthentication;
use TYPO3\CMS\Core\LinkHandling\Exception\UnknownLinkHandlerException;
use TYPO3\CMS\Core\LinkHandling\LinkService;
use TYPO3\CMS\Core\LinkHandling\TypolinkParameter;
use TYPO3\CMS\Core\Resource\File;
use TYPO3\CMS\Core\Resource\Folder;
use TYPO3Fluid\Fluid\Core\ViewHelper\AbstractViewHelper;

/**
 * Resolves a link field value into editor-friendly information for backend previews.
 *
 * Returns an array with the keys:
 *  - type:   link type (page, url, email, telephone, file, folder, record, inpage, unknown)
 *  - label:  human readable target (page title, URL, e-mail address, file name, ...)
 *  - path:   page tree path for page links, e.g. "/Home/Services/Contact/"
 *  - anchor: content element anchor (e.g. "c137"), if set
 *  - missing: true if the target page could not be found
 *
 * Usage:
 *   <f:variable name="target" value="{sp:backend.linkTarget(parameter: item.link)}"/>
 */
final class LinkTargetViewHelper extends AbstractViewHelper
{
    public function __construct(
        private readonly LinkService $linkService,
    ) {}

    public function initializeArguments(): void
    {
        $this->registerArgument('parameter', 'mixed', 'Link field value (TypolinkParameter or typolink string)', true);
    }

    /**
     * @return array{type: string, label: string, path: string, anchor: string, missing: bool}|null
     */
    public function render(): ?array
    {
        $parameter = $this->arguments['parameter'];
        $url = $parameter instanceof TypolinkParameter ? $parameter->url : trim((string)$parameter);
        if ($url === '') {
            return null;
        }

        $result = ['type' => LinkService::TYPE_UNKNOWN, 'label' => $url, 'path' => '', 'anchor' => '', 'missing' => false];
        try {
            $linkDetails = $this->linkService->resolve($url);
        } catch (UnknownLinkHandlerException|\InvalidArgumentException) {
            return $result;
        }

        $result['type'] = (string)($linkDetails['type'] ?? LinkService::TYPE_UNKNOWN);
        $result['anchor'] = (string)($linkDetails['fragment'] ?? '');

        switch ($result['type']) {
            case LinkService::TYPE_PAGE:
                $pageUid = (int)($linkDetails['pageuid'] ?? 0);
                $page = $pageUid > 0 ? BackendUtility::getRecord('pages', $pageUid, 'uid,title') : null;
                if ($page === null) {
                    $result['label'] = 'Seite [' . $pageUid . ']';
                    $result['missing'] = true;
                    break;
                }
                $result['label'] = (string)$page['title'];
                $result['path'] = (string)BackendUtility::getRecordPath($pageUid, $this->getPermissionClause(), 0);
                break;
            case LinkService::TYPE_URL:
                $result['label'] = (string)($linkDetails['url'] ?? $url);
                break;
            case LinkService::TYPE_EMAIL:
                $result['label'] = (string)($linkDetails['email'] ?? $url);
                break;
            case LinkService::TYPE_TELEPHONE:
                $result['label'] = (string)($linkDetails['telephone'] ?? $url);
                break;
            case LinkService::TYPE_FILE:
                $file = $linkDetails['file'] ?? null;
                $result['label'] = $file instanceof File ? $file->getName() : $url;
                $result['missing'] = !$file instanceof File;
                break;
            case LinkService::TYPE_FOLDER:
                $folder = $linkDetails['folder'] ?? null;
                $result['label'] = $folder instanceof Folder ? $folder->getReadablePath() : $url;
                $result['missing'] = !$folder instanceof Folder;
                break;
            case LinkService::TYPE_RECORD:
                $result['label'] = ($linkDetails['identifier'] ?? 'record') . ' [' . ($linkDetails['uid'] ?? '?') . ']';
                break;
        }

        return $result;
    }

    private function getPermissionClause(): string
    {
        $backendUser = $GLOBALS['BE_USER'] ?? null;
        return $backendUser instanceof BackendUserAuthentication ? $backendUser->getPagePermsClause(1) : '1=1';
    }
}
