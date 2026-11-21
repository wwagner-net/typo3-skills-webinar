---
name: typo3-ext-mcp-server
description: "Sets up the TYPO3 MCP server extension hn/typo3-mcp-server (EXT:mcp_server) so AI clients (Claude.ai, Claude Code, ChatGPT, Codex, Cursor) can edit TYPO3 through workspaces: Composer install, schema and upgrade wizard, backend user and workspace, extension configuration, Apache .htaccess for the Authorization header, hoster-side server-wide blocks of /.well-known/ that break OAuth discovery (documented example: Mittwald), OAuth or static Bearer token, troubleshooting with curl, mcp:oauth and mcp:test. Use when someone wants to install or connect a TYPO3 MCP server, add a TYPO3 connector to Claude, or sees 'Missing authentication token', 'Invalid or expired token', a 403 on /.well-known/oauth-protected-resource/mcp or /.well-known/oauth-authorization-server, 'AH01630 client denied by server configuration', or a connector that never reaches the TYPO3 login. Do not use for building MCP servers in general, for container hosting as such or for Deployer pipelines as such (use typo3-deployer-deployment)."
license: CC-BY-4.0
compatibility: Requires TYPO3 v13.4 or v14.3 with hn/typo3-mcp-server ^0.7 (verified 0.7.0 on TYPO3 14.3.11, PHP 8.5, Apache); DDEV and Composer locally; curl; SSH for server log checks.
---

# TYPO3 MCP Server (hn/typo3-mcp-server)

Owns the setup of `hn/typo3-mcp-server` (extension key `mcp_server`) in a
Composer-based TYPO3 project, locally in DDEV and on any Apache hosting, up to
a working client connection. Hoster-specific quirks are documented with
Mittwald as the worked example, because it blocks `/.well-known/`
server-wide; the same checks apply to any host with a similar rule. The installed
package in `vendor/hn/typo3-mcp-server/` is the source of truth; its
`README.md` and `TECHNICAL_OVERVIEW.md` beat this skill when they disagree.
Using the MCP tools themselves (editing content through the AI) is out of
scope.

How it works in one paragraph: a PSR-15 middleware answers `/mcp`,
`/mcp_upload`, `/mcp_oauth/*` and three `/.well-known/*` discovery paths
**before** site resolution, so no site configuration or page is needed for the
endpoint. Clients authenticate as a TYPO3 backend user via OAuth (dynamic
client registration, PKCE) or a static Bearer token. All writes go into a
workspace of that user.

## Workflow

1. **Inspect the project (read-only).**
   ```bash
   ddev composer show typo3/cms-core hn/typo3-mcp-server 2>/dev/null | grep -E '^(name|versions)'
   grep -n webserver_type .ddev/config.yaml
   grep -n -i 'HTTP_AUTHORIZATION\|well-known' public/.htaccess
   ddev describe | grep -o 'https://[a-z0-9.-]*ddev.site' | sort -u
   ```
   Note TYPO3 version (needs `^13.4 || ^14.3`), web server (Apache vs nginx),
   hosting provider (and whether it is known to block dot directories, as
   Mittwald does) and whether the site runs in a subdirectory.
   **Complete when:** versions, web server, hosting and local URL are known.

2. **Install the extension (needs approval: Composer change).**
   ```bash
   ddev composer require hn/typo3-mcp-server:^0.7
   ddev typo3 extension:setup
   ddev typo3 database:updateschema '*.add,*.change'
   ddev typo3 upgrade:list          # shows mcpServer_seedWellKnownOAuthClient on fresh installs
   ddev typo3 upgrade:run mcpServer_seedWellKnownOAuthClient
   ddev typo3 cache:flush
   ```
   `typo3/cms-workspaces` comes in as a dependency. The extension creates four
   tables (`tx_mcpserver_oauth_codes`, `tx_mcpserver_access_tokens`,
   `tx_mcpserver_oauth_clients`, `tx_mcpserver_upload_tokens`). If the project
   has Composer scripts or hooks that run after `composer update` (e.g. a
   script that syncs `renovate.json`), commit the files they touch together.
   **Complete when:** `ddev typo3 list mcp` shows `mcp:server`, `mcp:test`,
   `mcp:oauth`.

3. **Verify locally.**
   ```bash
   B=https://<project>.ddev.site
   curl -sk -i -X POST $B/mcp | sed -n '1p;/^www-authenticate/Ip'
   curl -sk -o /dev/null -w '%{http_code}\n' $B/.well-known/oauth-protected-resource/mcp
   curl -sk -o /dev/null -w '%{http_code}\n' $B/.well-known/oauth-authorization-server
   ```
   Expected: `401` with `WWW-Authenticate: Bearer resource_metadata="…/.well-known/oauth-protected-resource/mcp"`,
   then `200` and `200` with JSON. DDEV `apache-fpm` needs no extra rules for this.
   **Complete when:** all three responses match.

4. **Backend user, workspace, configuration.** Read
   [references/backend-setup.md](references/backend-setup.md). Decide which
   backend user the client will log in as (ask the user whether an admin
   account is acceptable under their team's policy; an editor needs table, page and file-mount permissions and membership in a
   custom workspace). Check the extension configuration under
   *Admin Tools → Settings → Extension Configuration → mcp_server*.
   **Complete when:** the user is chosen and it has a writable workspace (admin
   gets one created automatically on first write).

5. **Prepare Apache for production (needs approval: file change + deploy).**
   Add both blocks from
   [references/apache-htaccess.md](references/apache-htaccess.md) to
   `public/.htaccess`:
   - Authorization header forwarding right after `RewriteEngine On`
     (needed on many Apache/PHP-FPM hosts, e.g. Mittwald; harmless elsewhere).
   - The `<If … Require all granted>` block for the three discovery paths,
     placed before TYPO3's `<IfModule mod_authz_core.c>` access block. Required
     on hosts that deny every dot directory server-wide (example: Mittwald);
     harmless on other Apache hosts.
   Then commit and deploy. The deployment must run `extension:setup`,
   `database:updateschema` and `upgrade:run` (a Deployer setup with the
   TYPO3 recipe can do all three, see `typo3-deployer-deployment`).
   **Complete when:** the deploy has finished successfully.

6. **Verify on the server.** Repeat step 3 against the production URL (without
   `-k`). On `403` with a hoster error page for the `/.well-known/` paths,
   follow the hoster diagnosis (Mittwald as worked example) in
   [references/troubleshooting.md](references/troubleshooting.md).
   **Complete when:** `/mcp` → `401` with `WWW-Authenticate`, both discovery
   paths → `200` JSON, and `/.well-known/foo` still → `403` (block stays for
   everything else).

7. **Connect the client.** Follow [references/clients.md](references/clients.md):
   OAuth via the server URL `https://<domain>/mcp` (Claude.ai custom connector,
   `claude mcp add --transport http`, other OAuth-capable clients), or a static
   token from `typo3 mcp:oauth create <be-user>` for clients without OAuth.
   The URL is also shown in the backend under *[Username] → MCP Server*.
   **Complete when:** the client lists the TYPO3 tools (e.g. `GetPageTree`,
   `ReadTable`, `WriteTable`) and a read call such as the page tree works.

8. **Hand over.** Tell the user which backend user and workspace the client
   uses, that changes stay in the workspace until published, how to revoke
   tokens (`mcp:oauth revoke`), and that tokens expire after 30 days.

## Safety

- Composer changes, `.htaccess` changes, commits, pushes and deploys need the
  user's approval. Analysis, curl checks and `ddev typo3 list` are read-only.
- Never widen the discovery override beyond the three discovery paths; the
  dot-directory block protects `.git`, `.env` and similar.
- Tokens are secrets: do not print them into commits, tickets or chat logs
  beyond the one-time output; `mcp:oauth create` shows a token only once.
- `workspacePreviewLinks = 1` creates login-free preview links that show all
  unpublished workspace changes until they expire; mention it when the
  workspace contains confidential content.
- Reading production logs over SSH is a production access: ask first.
- An editor without any workspace membership falls back to the live workspace
  (uid 0) in the extension's workspace selection; ensure step 4 is done before
  the first write.

## References

- [references/backend-setup.md](references/backend-setup.md) — backend user,
  workspace selection, permissions, extension configuration options.
- [references/apache-htaccess.md](references/apache-htaccess.md) — the two
  `.htaccess` blocks, placement, why `<If>` overrides a hoster's server-wide deny.
- [references/clients.md](references/clients.md) — Claude.ai, Claude Code,
  static tokens, local DDEV, stdio, other clients.
- [references/troubleshooting.md](references/troubleshooting.md) — symptom
  table, hoster log diagnosis (Mittwald example), CLI checks.
- [references/sources.md](references/sources.md) — evidence log.

## Related skills

- `typo3-deployer-deployment` — setting up or fixing the Deployer/GitHub
  Actions deployment that ships the extension.

## License

This skill is licensed under CC BY 4.0. Copyright (c) 2026 Wolfgang Wagner.
