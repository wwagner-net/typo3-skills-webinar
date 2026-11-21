# Apache `.htaccess` for the MCP Server

Both blocks go into the project's `public/.htaccess` (the TYPO3 default
`.htaccess`). They are safe on any Apache host; on hosts like Mittwald both are needed.

## 1. Forward the Authorization header

Apache with PHP-FPM can drop the `Authorization` header before PHP sees it.
Then every request ends with `401 {"error":"Unauthorized","message":"Missing authentication token"}`
although the client sends a token. Put this directly after
`RewriteEngine On` inside `<IfModule mod_rewrite.c>`:

```apache
	# Enable URL rewriting
	RewriteEngine On

	RewriteCond %{HTTP:Authorization} ^(.*)
	RewriteRule .* - [e=HTTP_AUTHORIZATION:%1]
```

The extension reads the token from the `Authorization` header, then
`HTTP_AUTHORIZATION`, then `REDIRECT_HTTP_AUTHORIZATION`, then the `token`
query parameter (`Classes/Http/McpEndpoint.php`).

## 2. Allow the OAuth discovery paths

MCP clients start OAuth by reading
`/.well-known/oauth-protected-resource/mcp` (announced in the
`WWW-Authenticate` header of the `401`) and
`/.well-known/oauth-authorization-server`. TYPO3 itself answers them in its
middleware, but the request has to reach `index.php` first.

Some hosters deny every path with a dot directory server-wide. Hosting
example Mittwald (observed:
`/.foo`, `/.well-known/foo`, `/.well-known/acme-challenge/test`, all `403`
with the Mittwald error page, `AH01630 client denied by server configuration`
in `error.log`). TYPO3's own `.htaccess` rule already excludes
`/.well-known/`, so the block comes from the server configuration.

Add this block **before** the TYPO3 block `# Apache ≥ 2.3` /
`<IfModule mod_authz_core.c>`:

```apache
# Allow OAuth discovery for the MCP server (RFC 8414 / RFC 9728).
# <If> sections are merged last, so this overrides the hoster's server-wide
# deny for dot-directories for these paths only.
<IfModule mod_authz_core.c>
	<If "%{REQUEST_URI} =~ m#^/\.well-known/(?:oauth-authorization-server|oauth-protected-resource|openid-configuration)#">
		Require all granted
	</If>
</IfModule>
```

Why this works: Apache merges `<If>` sections after `<Directory>`,
`<DirectoryMatch>`, `<Files>` and `<Location>`, even when the `<If>` sits in
an `.htaccess` file, so its `Require all granted` replaces the earlier deny
for matching requests only. Everything else under `/.well-known/` and all
other dot paths stay blocked.

Subdirectory installations: the extension publishes the discovery URLs at the
domain root with the site path appended
(`/.well-known/oauth-authorization-server/<path>`), which the prefix match
above also covers.

## nginx

Not verified. nginx passes the `Authorization` header to PHP-FPM by default;
whether a `location ~ /\.` deny exists depends on the server config.
Unverified — check against the hoster's configuration: make sure
`/.well-known/oauth-*` is routed to `index.php`.
