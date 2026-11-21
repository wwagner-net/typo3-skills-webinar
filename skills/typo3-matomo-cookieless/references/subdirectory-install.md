# Subdirectory installation (Matomo under /statistik/)

Use this variant when the domain management is not accessible. Matomo lives
in a folder outside the TYPO3 releases (e.g.
`/home/www/<account>/html/matomo/`) and every release gets a symlink
`public/statistik` pointing to it. Path and name `statistik` are examples;
keep them consistent across all four places below.

## 1. Deployer task (`deploy.php`)

```php
// Matomo lives outside the releases and is linked into the docroot as /statistik/
set('matomo_path', '/home/www/<account>/html/matomo');
set('matomo_link', '{{release_path}}/{{typo3_webroot}}/statistik');

desc('Link Matomo into the docroot');
task('matomo:symlink', function () {
    if (!test('[ -d {{matomo_path}} ]')) {
        warning('Matomo not found in {{matomo_path}}, /statistik/ is not linked.');
        return;
    }
    run('ln -sfn {{matomo_path}} {{matomo_link}}');
});
```

Invoke it before `deploy:symlink`, e.g. inside an existing
`before('deploy:symlink', function () { … })` block right after a
permissions task:

```php
invoke('matomo:symlink');
```

The task only warns when the folder is missing, so the project can be
deployed before Matomo is installed. `{{typo3_webroot}}` must be set
(usually `public`); otherwise write the path out.

If a permissions task runs `find {{release_path}} …`, it does not follow
symlinks by default and leaves the Matomo folder untouched.

## 2. rsync exclude

Add the link path to the rsync `exclude` list so a local folder of that
name never reaches the server:

```php
'/public/statistik',
```

## 3. `public/.htaccess`

Add the directory to the rule that stops TYPO3 rewriting, so missing Matomo
paths return a real 404 instead of a TYPO3 page. The rule differs between
TYPO3 versions; extend the one that is in the project:

```apache
# v12/v13 template
RewriteRule ^(?:fileadmin/|typo3conf/|typo3temp/|uploads/|statistik/) - [L]
# v14 template
RewriteRule ^(?:fileadmin/|typo3conf/|typo3temp/|_assets/|_assets_install/|statistik/) - [L]
```

Check that `public/.htaccess` is versioned and deployed (not a shared file);
if it is a shared file, the change has to be made on the server.

The web server must follow symlinks. The docroot of a Deployer setup is
itself reached through the `current` symlink, so this usually works when
owner of link and target are the same user.

## 4. `robots.txt`

If `robots.txt` is a `staticText` route in `config/sites/<site>/config.yaml`,
add a line:

```yaml
content: "User-agent: *\nDisallow: /typo3/\nDisallow: /statistik/\n…"
```

## 5. First deploy and installer

Deploy once, then open `https://www.example.de/statistik/` to run the
installer. To test before the next deploy, the user can create the link by
hand:

```bash
ln -sfn /home/www/<account>/html/matomo <deploy_path>/current/public/statistik
```
