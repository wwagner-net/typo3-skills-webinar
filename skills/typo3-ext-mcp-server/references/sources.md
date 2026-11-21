# Sources

Verified: 2026-11-11 against hn/typo3-mcp-server 0.7.0 (logiscape/mcp-sdk-php 2.0.2) on TYPO3 14.3.11, PHP 8.5, DDEV apache-fpm (a demo project) and Mittwald shared hosting (the same project in production)
Practical test: passed on 2026-11-11 (local DDEV: install state, curl checks, `mcp:test GetPageTree`; production on Mittwald: `.htaccess` fixes, discovery `200`, Claude.ai connector connected). TYPO3 v13.4 is documentation-based only (composer constraint).

| Claim / section | Source |
|---|---|
| Package, extension key `mcp_server`, constraints `^13.4 \|\| ^14.3`, PHP `>=8.2`, requires `typo3/cms-workspaces` | vendor/hn/typo3-mcp-server/composer.json; https://repo.packagist.org/p2/hn/typo3-mcp-server.json (0.7.0, 2026-10-28) |
| Routes `/mcp`, `/mcp_upload`, `/mcp_oauth/*`, three `/.well-known/*` paths, answered before site resolution | Classes/Middleware/McpServerMiddleware.php; Configuration/RequestMiddlewares.php |
| Token from `Authorization`, `HTTP_AUTHORIZATION`, `REDIRECT_HTTP_AUTHORIZATION`, `token` query param | Classes/Http/McpEndpoint.php (extractToken) |
| `401` messages "Missing authentication token" / "Invalid or expired token", `WWW-Authenticate` with `resource_metadata` | Classes/Http/McpEndpoint.php; curl against DDEV and production 2026-11-11 |
| Four database tables | ext_tables.sql |
| Upgrade wizards `mcpServer_seedWellKnownOAuthClient`, `mcpServer_hashExistingTokens` | Classes/Updates/*.php; `ddev typo3 upgrade:list` |
| CLI commands `mcp:server`, `mcp:test`, `mcp:oauth` and options (url/create/list/revoke/cleanup, `--client-name`, `--token-id`, `--all`, `--ttl-days`) | Configuration/Commands.php; Classes/Command/OAuthManageCommand.php; `ddev typo3 list mcp` |
| `mcp:oauth create` prints the token once and suggests `claude mcp add … --header` | Classes/Command/OAuthManageCommand.php |
| `mcp:test GetPageTree '{}'` output incl. workspace line | run in DDEV 2026-11-11 |
| Code expiry 10 min, token expiry 30 days, tokens hashed | Classes/Service/OAuthService.php; HashExistingTokensUpgradeWizard |
| Default redirect URI for clients without one, redirect URI re-validation | Classes/Http/OAuthRegisterEndpoint.php; Classes/Http/OAuthAuthorizeEndpoint.php |
| Authorize redirects to backend login `loginProvider=1450629977` | Classes/Http/OAuthAuthorizeEndpoint.php |
| Workspace selection order, auto-creation for admins, fallback to 0 | Classes/Service/WorkspaceContextService.php |
| Permission checks (`tables_select`, `tables_modify`, `adminOnly`, `versioningWS`, file mounts) | Classes/Service/TableAccessService.php |
| Extension configuration options and defaults | ext_conf_template.txt; extension README "Configuration" |
| Backend module *[Username] → MCP Server*, discovery URLs incl. subdirectory suffix | Configuration/Backend/Modules.php; Classes/Controller/McpServerModuleController.php |
| stdio config, admin by default; workspace selection not supported | extension README "Usage", "Project Status" |
| `TCEMAIN.preview.<table>` for record URLs | extension README; Documentation/Architecture/RecordUrls.md |
| Tool names `GetPageTree`, `GetPage`, `ReadTable`, `WriteTable`, `ListTables`, … | Classes/MCP/Tool/; connected Claude.ai connector tool list |
| `claude mcp add --transport http`, `--header`, `-s` | `claude mcp add --help` 2026-11-11 |
| Authorization header forwarding needed on Mittwald | practical test on Mittwald shared hosting (2026-11-11); extension token extraction in Classes/Http/McpEndpoint.php |
| Mittwald denies dot directories server-wide, `AH01630`, logs in `~/logs/`, no parent `.htaccess` | SSH check and server logs of the tested Mittwald project (2026-11-11) |
| `<If>` + `Require all granted` overrides it; `/.well-known/foo` stays `403` | practical test on Mittwald shared hosting (2026-11-11); Apache docs "How the sections are merged": https://httpd.apache.org/docs/2.4/sections.html#merging |
| Deployer can run `extension:setup`, `database:updateschema`, `upgrade:run` | `deploy.php` of the tested project (Deployer TYPO3 recipe); see skill `typo3-deployer-deployment` |
| Admin vs. editor account is a team decision | author's judgement; permission model from Classes/Service/TableAccessService.php |
| Clients covered: Claude.ai, Claude Code, local DDEV, ChatGPT/Codex/Cursor | author's test setup (2026-11-11): Claude.ai and Claude Code verified; client-specific steps for ChatGPT/Codex/Cursor not verified |
| nginx behaviour | not verified (marked in skill) |
