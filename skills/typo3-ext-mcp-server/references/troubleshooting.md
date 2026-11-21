# Troubleshooting

## Symptom table

| Symptom | Likely cause | Check / fix |
|---|---|---|
| `POST /mcp` → `401 "Missing authentication token"` without token | Expected | Nothing to fix; check the `WWW-Authenticate` header is present |
| `401 "Missing authentication token"` although the client sends a token | Apache drops the `Authorization` header | Add block 1 from [apache-htaccess.md](apache-htaccess.md) |
| `401 "Invalid or expired token"` | Token revoked, expired (30 days) or from another instance | Reconnect the client, or create a new token |
| `/.well-known/oauth-*` → `403` with hoster error page | Server-wide dot-directory deny by the hoster (e.g. Mittwald) | Add block 2 from [apache-htaccess.md](apache-htaccess.md); diagnose below |
| `/.well-known/oauth-*` → `404` from TYPO3 | Extension not active, or request bypasses the middleware | `typo3 extension:list | grep mcp_server`, `cache:flush` |
| Connector never opens the TYPO3 login | Discovery fails (see above) | curl both discovery paths |
| "MCP endpoint not found" for a DDEV URL | Wrong or old DDEV hostname | `ddev describe`, update the client entry |
| `User '<name>' not found or disabled` from `mcp:oauth` | Username does not exist in this database | Use an existing backend username |
| Writes appear on the live site immediately | Editor without workspace membership (live = 0) | See [backend-setup.md](backend-setup.md) |

## Quick checks

```bash
B=https://<domain>
curl -s -i -X POST $B/mcp | sed -n '1p;/^www-authenticate/Ip'
curl -s -i $B/.well-known/oauth-protected-resource/mcp | head -5
curl -s -i $B/.well-known/oauth-authorization-server | head -5
curl -s -o /dev/null -w '%{http_code}\n' $B/.well-known/foo   # should stay 403 on hosts with a dot-directory deny
```

A `403` page in the hoster's design (not TYPO3's error page) points to the
server configuration. Example: a page whose HTML links
`/mittwald_system_pages/` comes from Apache on Mittwald, not from TYPO3.

## Prove the server-level deny (needs approval: production access)

Worked example for Mittwald shared hosting; on other hosts adapt the log
paths (ask the hoster or check the control panel).

```bash
P="/.well-known/mcp-probe-$(date +%s)"; curl -s -o /dev/null -w '%{http_code}\n' "https://<domain>$P"
ssh <ssh-alias> "grep -F mcp-probe ~/logs/access.log | tail -1; tail -n 5 ~/logs/error.log"
```

Mittwald shared hosting keeps logs in `/home/www/p<NUMBER>/logs/`
(`access.log`, `error.log`). The deny shows as:

```text
mod_authz_core.c(879): AH01630: client denied by server configuration: …/current/public/.well-known
```

Also check that no `.htaccess` above the document root interferes:

```bash
ssh <ssh-alias> 'for d in ~ ~/html ~/html/<project> ~/html/<project>/production ~/html/<project>/production/current; do [ -f $d/.htaccess ] && echo "== $d"; done'
```

If the deny persists after adding the `<If>` block, ask Mittwald support to
allow `/.well-known/oauth-*` for the domain and quote the `AH01630` line.

## CLI checks (no HTTP involved)

```bash
ddev typo3 list mcp
ddev typo3 mcp:test GetPageTree '{}'        # runs a tool directly, read-only
ddev typo3 upgrade:list                      # mcpServer_* wizards still pending?
```

`mcp:test` takes the tool name as the client sees it (`GetPageTree`,
`GetPage`, `ReadTable`, `ListTables`, …) plus JSON parameters. It runs on the
CLI as an admin context and prints the workspace in the first line
(`[WORKSPACE: "MCP Workspace for unknown_user" …]`). Avoid `WriteTable` here
unless the user approves a test write.

If `/mcp` works on the CLI but not over HTTP, the problem is in the web
server layer, not in TYPO3.
