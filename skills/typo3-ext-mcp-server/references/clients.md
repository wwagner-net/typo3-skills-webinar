# Connecting Clients

Server URL for every remote client: `https://<domain>/mcp`
(also shown in the backend under *[Username] → MCP Server*, together with the
discovery URLs and the list of tools).

## Claude.ai (custom connector)

Add a custom connector with the server URL. Claude.ai registers itself via
dynamic client registration (`/mcp_oauth/register`), opens the TYPO3 backend
login, shows the consent page and stores the token. The connector then also
appears in Claude Code as `claude.ai <name>`.

Verified: production connector on Mittwald shared hosting connected after the `.htaccess`
fixes (2026-11-11).

## Claude Code (direct)

OAuth (the browser opens for the TYPO3 login on first use, or via `/mcp`):

```bash
claude mcp add --transport http typo3-<project> https://<domain>/mcp
```

Static token (no browser flow; e.g. CI or clients without OAuth):

```bash
ddev typo3 mcp:oauth create <be-username> --client-name "Claude Code" --ttl-days 30
claude mcp add --transport http typo3-<project> https://<domain>/mcp \
  --header "Authorization: Bearer <token>"
```

`-s user` makes the server available in all projects, `-s project` writes
`.mcp.json` into the repository (do not commit static tokens).

## Local DDEV

Same as above with `https://<project>.ddev.site/mcp`. The URL must match the
current DDEV hostname (`ddev describe`); a renamed project leaves stale client
entries that fail with "MCP endpoint not found".

## stdio (local CLI process)

From the extension README; runs as admin by default:

```json
{
  "mcpServers": {
    "<project>": {
      "command": "php",
      "args": ["vendor/bin/typo3", "mcp:server"]
    }
  }
}
```

In DDEV the command runs inside the container, e.g.
`"command": "ddev", "args": ["typo3", "mcp:server"]` with the project
directory as working directory. Unverified — check against the client.

## ChatGPT, Codex, Cursor and other clients

Use the client's option for a remote MCP server over HTTP with OAuth and the
server URL above; if the client only supports static headers, use a token
from `mcp:oauth create`. Exact menus and commands were not verified for this
skill — follow the client's current documentation.

## Token management

```bash
ddev typo3 mcp:oauth list <be-username>                       # tokens of a user
ddev typo3 mcp:oauth revoke <be-username> --token-id <id>     # one token
ddev typo3 mcp:oauth revoke <be-username> --all               # all tokens
ddev typo3 mcp:oauth cleanup                                  # remove expired codes/tokens
ddev typo3 mcp:oauth url <be-username> --client-name "<name>" # manual authorization URL
```

On the server, use `vendor/bin/typo3` in the current release instead of
`ddev typo3`.
