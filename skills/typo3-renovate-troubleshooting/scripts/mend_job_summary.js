// Summarise the latest Renovate job of one repository from the Mend portal.
//
// Run in the browser on https://developer.mend.io/github/<org>/<repo> while
// logged in (e.g. via javascript_exec of the built-in browser). The job list
// is rendered by the app and the job UUIDs appear in the page source; the log
// endpoint /api/repos/github/<org>/<repo>/jobs/<uuid>/logs works with the
// portal session cookie (the job list endpoint does not: it needs a header).
//
// Returns the first of the last four jobs that ran Composer: PHP version,
// Composer stderr (the real error, logged at DEBUG level only), branches that
// ended in "Detected empty commit" and the repository result.
(async () => {
  await new Promise(r => setTimeout(r, 3000)); // let the job list render
  const [, , org, repo] = location.pathname.split('/');
  const ids = [...new Set(document.documentElement.outerHTML.match(
    /[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}/g) || [])];
  for (const id of ids.slice(0, 4)) {
    const text = await (await fetch(`/api/repos/github/${org}/${repo}/jobs/${id}/logs`)).text();
    const lines = text.split('\n').filter(Boolean)
      .map(l => { try { return JSON.parse(l); } catch (e) { return null; } }).filter(Boolean);
    const php = lines.find(l => l.command && /install-tool php/.test(l.command));
    const errors = lines.filter(l => l.err && l.err.stderr && /composer/.test(l.err.cmd || ''))
      .map(l => l.err.stderr.replace(/update \[--with[\s\S]*$/, '').slice(0, 1500));
    if (php || errors.length) {
      return {
        repo, job: id, started: lines[0] && lines[0].time,
        php: php && php.command,
        composerErrors: [...new Set(errors)],
        emptyCommit: lines.filter(l => /empty commit/.test(l.msg || '')).map(l => l.branch),
        hostErrors: lines.filter(l => /external-host-error/.test(JSON.stringify(l))).length,
        result: (lines.find(l => /Repository result/.test(l.msg || '')) || {}).msg,
      };
    }
  }
  return { repo, note: 'no Composer run in the last four jobs', jobs: ids.slice(0, 4) };
})();
