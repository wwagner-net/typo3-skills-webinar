# typo3-ext-mcp-server

Agent skill for setting up the TYPO3 MCP server extension
`hn/typo3-mcp-server` (EXT:mcp_server) locally in DDEV and on Apache hosting,
including the `.htaccess` fixes some hosters need (documented with Mittwald
as the example), and for connecting AI clients to it.

## What this skill solves

Installing the extension is one Composer command, but getting a remote client
connected often fails silently: Apache drops the `Authorization` header, and
some hosters (e.g. Mittwald) block `/.well-known/` server-wide so OAuth
discovery returns `403`.
The skill walks through installation, backend user and workspace, the two
`.htaccess` blocks, verification with curl, client connection and
troubleshooting.

## Use when

- A TYPO3 v13.4/v14.3 project should get an MCP server for Claude.ai, Claude
  Code, ChatGPT, Codex or Cursor.
- A connector does not reach the TYPO3 login, or `/.well-known/oauth-*`
  returns `403`.
- Requests end with `401 Missing authentication token` despite a token.
- Tokens need to be created, listed or revoked.

## Expected outputs

- Extension installed, schema updated, upgrade wizard run.
- `public/.htaccess` with Authorization forwarding and the discovery
  override (after approval).
- curl evidence: `/mcp` → `401` with `WWW-Authenticate`, discovery → `200`.
- A connected client and a short hand-over (user, workspace, token handling).

## Context requirements

- Composer-based TYPO3 v13.4 or v14.3 project, ideally with DDEV.
- Apache (verified) or nginx (not verified).
- For hoster-side diagnosis: SSH access to the server (with approval).

## Installation

Copy the whole folder into `~/.claude/skills/typo3-ext-mcp-server/`
(personal) or `.claude/skills/typo3-ext-mcp-server/` in a project.

## Example prompts

- "Richte im Projekt die Extension hn/typo3-mcp-server ein und verbinde sie mit Claude."
- "Der TYPO3-Connector in Claude.ai kommt nie bis zum Login, /.well-known/oauth-protected-resource/mcp gibt 403."
- "Erstell mir einen MCP-Token für den Backend-User redakteur und trag ihn in Claude Code ein."
- "Set up the TYPO3 MCP server on our Apache shared hosting."

## Validation

- `references/sources.md` lists the evidence for every claim and the
  practical test.
- `evals/evals.json` contains representative, edge-case and near-miss cases.

## Related skills

- `typo3-deployer-deployment`

## License

CC BY 4.0. Copyright (c) 2026 Wolfgang Wagner.
