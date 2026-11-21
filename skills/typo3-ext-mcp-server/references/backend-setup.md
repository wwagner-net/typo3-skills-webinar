# Backend User, Workspace and Extension Configuration

## Which backend user the client acts as

- **OAuth:** the user who logs in to the TYPO3 backend during the OAuth flow
  (`/mcp_oauth/authorize` redirects to `/typo3/?loginProvider=1450629977`
  when nobody is logged in, then shows a consent page).
- **Static token:** the user named in `typo3 mcp:oauth create <username>`.
- **stdio (`typo3 mcp:server`):** admin privileges by default (extension
  README).

Whether connecting with an admin account is acceptable is a team decision;
ask the user. For least privilege use an editor; the normal TYPO3
permissions apply (see below).

## Workspace selection (code: `Classes/Service/WorkspaceContextService.php`)

On every record tool call the extension calls `switchToOptimalWorkspace()`:

1. If the user is already in a workspace (> 0), it stays there.
2. Otherwise the **first workspace** where the user is listed in
   `adminusers` (owner) or `members` and has write access is used.
3. If none is found and the user can create workspaces (admin), a workspace
   is created automatically ("Automatically created workspace for Model
   Context Protocol operations").
4. If none is found and the user cannot create one, the workspace id stays
   `0` (live).

Consequences:

- Admin: nothing to prepare; a workspace appears on first use.
- Editor: create a custom workspace in *Web → List* on the root (pid 0,
  record type *Workspace*) and add the user or its group as **member** or
  **owner** before connecting. Otherwise step 4 applies.
- Workspace selection by the client is not supported (extension README:
  "Currently uses the first writable workspace of the user").
- Changes become visible on the website only after publishing in the
  *Workspaces* module.

## Permissions for editors (code: `Classes/Service/TableAccessService.php`)

- Tables: `tables_select` for reading, `tables_modify` for writing
  (backend group *Access Lists*).
- Only workspace-capable tables (`versioningWS` in TCA) are writable. Tables
  listed in `additionalReadOnlyTables` are readable only.
- `adminOnly` tables are hidden from non-admins.
- Files: the user's file mounts restrict `sys_file` access; a user without
  file mounts sees no files.
- Page tree: DB mounts and page permissions apply as in the backend.

## Extension configuration

*Admin Tools → Settings → Extension Configuration → mcp_server*
(source: `ext_conf_template.txt`):

| Setting | Default | Purpose |
|---|---|---|
| `additionalReadOnlyTables` | `sys_file` | Non-workspace tables exposed read-only (lets the AI browse files) |
| `additionalStandaloneTables` | `sys_file_metadata` | `hideTable` tables exposed as independent tables (edit titles/alt texts) |
| `maxFileSizeMb` | `500` | Limit for files fetched from URLs or uploaded via upload link |
| `workspacePreviewLinks` | `1` | Adds login-free workspace preview links; anyone with the link sees all unpublished changes until it expires (workspace "Preview link lifetime", default 48 h) |

The defaults work out of the box. Frontend URLs for records other than pages
and content elements need `TCEMAIN.preview.<table>` in Page TSconfig
(extension README, `Documentation/Architecture/RecordUrls.md`).

## Token lifetime

From `Classes/Service/OAuthService.php`: authorization codes expire after 10
minutes, access tokens after 30 days (`--ttl-days` changes it for
`mcp:oauth create`). Tokens are stored hashed.
