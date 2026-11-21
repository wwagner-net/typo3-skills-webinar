# Server prerequisites for the testing instance

Done by the user (hosting panel, SSH on the server). The agent prepares the exact values and checks the result read-only. Both reference projects run testing and production on the same server and SSH user (Mittwald shared hosting; the `/home/www/<user>/html/…` layout below follows its conventions, adapt it to your host); the deploy paths differ.

## Layout

```text
/home/www/<user>/html/<project>/
├── testing/                 # Deployer deploy_path of host "testing"
│   ├── .htaccess            # HTTP Basic Auth (above current/, TYPO3's .htaccess stays untouched)
│   ├── .htpasswd
│   ├── current -> releases/N
│   ├── releases/
│   └── shared/
│       ├── .env                           # TYPO3_CONTEXT=Development/Testing
│       ├── config/system/additional.php   # testing database credentials
│       └── public/fileadmin -> /home/www/<user>/html/<project>/production/shared/public/fileadmin
└── production/              # deploy_path of host "production"
    └── shared/
        ├── .env                           # TYPO3_CONTEXT=Production
        └── config/system/additional.php   # production database credentials
```

## Checklist

1. **Subdomain** `testing.<domain>` with document root `<deploy_path testing>/current/public` and an SSL certificate. Ask which domain the user can actually route: when the customer's DNS is out of reach, use a subdomain of an agency domain (e.g. `<project>-testing.agency.example`). Hoster-internal preview domains often get no SSL certificate (e.g. Mittwald's `*.webspaceconfig.de`) and do not work for the HTTPS-only pipeline. On hosts like Mittwald the domain can only point to `current/public` after the first `dep deploy testing` has created that path: the first run then fails at `playwright-tests` (production untouched); route the domain and run `gh run rerun <id> --failed`.
2. **Shared fileadmin**: `testing/shared/public/fileadmin` is a symlink to production's, so testing sees the same files without copying gigabytes. Set it up before the first testing deploy (or replace the directory a deploy already created; check its contents first):

   ```bash
   cd /home/www/<user>/html/<project>/testing/shared/public
   ls -la fileadmin                 # must be empty or disposable
   rm -rf fileadmin                 # or: mv fileadmin fileadmin.bak
   ln -s /home/www/<user>/html/<project>/production/shared/public/fileadmin fileadmin
   ls -la fileadmin/                # shows production's files
   ```

   Deployer's `deploy:shared` only checks `[ -d … ]`, which a symlink to a directory satisfies, so it keeps the link. Testing writes its own processed images into production's `fileadmin/_processed_`; they are registered only in the testing database, so `cleanup:localprocessedfiles` on production deletes them as orphans. Harmless (testing regenerates them), but mention it. Tell the user that files must never be deleted, renamed or moved in the testing backend (it changes production) and record that in the project `CLAUDE.md`/README. `typo3temp` stays separate per instance. Projects with other shared upload folders (e.g. a second storage) get the same treatment.
3. **Own database** for testing. Never point testing at the production database: the deploy runs `upgrade:run` and `database:updateschema` against it.
4. **`shared/config/system/additional.php`** in both deploy paths, created before the first `dep deploy` of that host (it is a shared file and excluded from rsync, so the first deploy has no other source):

   ```php
   <?php
   $GLOBALS['TYPO3_CONF_VARS'] = array_replace_recursive(
       $GLOBALS['TYPO3_CONF_VARS'],
       [
           'DB' => [
               'Connections' => [
                   'Default' => [
                       'dbname' => '<testing-db>',
                       'driver' => 'mysqli',
                       'host' => '<db-host>',
                       'password' => '<password>',
                       'port' => '3306',
                       'user' => '<db-user>',
                   ],
               ],
           ],
       ]
   );
   ```

   Permissions `chmod 600`. The `additional.php` committed in the repository is the DDEV variant only (guarded by `getenv('IS_DDEV_PROJECT')`). Projects with MONT3 keep its keys in the production copy only (`typo3-mont3-monitoring`).
5. **Every other shared file** listed in `shared_files` of `deploy.php` gets a copy from production, created before the first testing deploy (Deployer would create it empty):

   ```bash
   cd /home/www/<user>/html/<project>
   mkdir -p testing/shared/public testing/shared/config/sites/<site>
   cp production/shared/public/.htaccess testing/shared/public/.htaccess
   cp production/shared/config/sites/<site>/settings.yaml testing/shared/config/sites/<site>/settings.yaml
   ```

   Generate one `cp` line per entry of the project's list.
6. **`shared/.env`** with `TYPO3_CONTEXT=Development/Testing` (testing) and `TYPO3_CONTEXT=Production` (production). Requires `helhum/dotenv-connector` in the project; without it the file is ignored.
7. **HTTP Basic Auth** for testing (recommended): `.htaccess` in the testing root, next to `current/`:

   ```apache
   AuthType Basic
   AuthName "Testing Environment - Restricted Access"
   AuthUserFile /home/www/<user>/html/<project>/testing/.htpasswd
   Require valid-user
   ```

   and the password file in the same directory:

   ```bash
   cd /home/www/<user>/html/<project>/testing
   htpasswd -c .htpasswd <auth-user>   # -c creates the file; omit it when adding more users
   chmod 644 .htaccess .htpasswd
   ```

   Apache also evaluates `.htaccess` files in directories above the document root, so the protection survives every deploy and TYPO3's own `public/.htaccess` stays untouched. The credentials go into the GitHub secrets `HTTP_AUTH_USER` / `HTTP_AUTH_PASS`.
8. **Content for testing**: copy the production database to the testing database, so the smoke tests see real pages. Do it on the server, so the data never passes the local machine: dump the production database and import it into the testing database (for example `mysqldump --no-tablespaces <live-db> | mysql <testing-db>` with credentials from a local, untracked config file holding `TESTING_DB_*` variables). That config file holds credentials and stays out of Git. Without a copy the testing instance runs on an empty or outdated database and project-specific tests fail.

   One-off copy, run via SSH on the server (database hosts come from the two `additional.php` files):

   ```bash
    mysqldump --single-transaction --no-tablespaces --routines --triggers \
     -h <prod-db-host> -u <prod-db-user> -p'<prod-db-password>' <prod-db-name> \
     | mysql -h <testing-db-host> -u <testing-db-user> -p'<testing-db-password>' <testing-db-name>
   ```

   The leading space keeps the passwords out of the shell history (with `HISTCONTROL=ignorespace`/`ignoreboth`). `--no-tablespaces` is required for MySQL 8 users without the `PROCESS` privilege (common on shared hosting, e.g. Mittwald), `--single-transaction` dumps InnoDB consistently without locking production. Afterwards flush the testing caches once the first release exists: `<testing>/current/vendor/bin/typo3 cache:flush`. Double-check source and target before running: swapping them overwrites production.

## Read-only checks

In auto mode the classifier blocks SSH reads on the production server, even after the user agreed in chat. Hand the SSH check over as a `!` command (the output lands in the conversation); run only the `curl` checks yourself.

```bash
! ssh <user>@<host> 'cd /home/www/<user>/html/<project> && cat {testing,production}/shared/.env && ls -la {testing,production}/shared/config/system/additional.php testing/shared/public/fileadmin <one path per further shared file under testing/shared>'
curl -s -o /dev/null -w '%{http_code}\n' https://testing.<domain>/               # 401 with Basic Auth
curl -s -o /dev/null -w '%{http_code}\n' -u '<user>:<pass>' https://testing.<domain>/   # 200 after first deploy
```
