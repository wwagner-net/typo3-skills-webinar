/**
 * Cookieless Matomo tracker loader.
 *
 * Include with:
 * <script src="…/matomo.js" data-matomo-url="/statistik/" data-matomo-site-id="1" defer></script>
 * data-matomo-url must end with a slash (subdirectory "/statistik/" or
 * subdomain "https://statistik.example.de/").
 */
(function () {
  var script = document.currentScript;
  if (!script) {
    return;
  }
  var url = script.getAttribute('data-matomo-url');
  var siteId = script.getAttribute('data-matomo-site-id');
  if (!url || !siteId) {
    return;
  }

  var _paq = window._paq = window._paq || [];
  _paq.push(['disableCookies']);
  _paq.push(['disableBrowserFeatureDetection']);
  _paq.push(['trackPageView']);
  _paq.push(['enableLinkTracking']);
  _paq.push(['setTrackerUrl', url + 'matomo.php']);
  _paq.push(['setSiteId', siteId]);

  var tracker = document.createElement('script');
  tracker.async = true;
  tracker.src = url + 'matomo.js';
  document.head.appendChild(tracker);
})();
