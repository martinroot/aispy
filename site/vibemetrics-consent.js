(() => {
  'use strict';
  // VibeMetrics site-wide tracker loader. Always on: this portal is public and
  // the operator opted out of a consent gate because pop/CPA traffic made
  // opt-in collection meaningless. Do not put an agent bearer in this file.
  const SITE_ID = "aispy-click";
  const SITE_KEY = "zG-8IiRSPCTY28qYnIHh0Tt8RAmoaJnBJZdXrg1rqNA";
  const TRACKER_URL = 'https://vibemetrics.click/tracker.js';
  const root = document.documentElement;
  let loaderAdded = false;

  function loadTracker() {
    if (loaderAdded) return;
    loaderAdded = true;
    const s = document.createElement('script');
    s.defer = true;
    s.src = TRACKER_URL;
    s.dataset.siteId = SITE_ID;
    s.dataset.siteKey = SITE_KEY;
    s.referrerPolicy = 'strict-origin-when-cross-origin';
    s.addEventListener('load', () => {
      if (location.pathname === '/' || location.pathname.endsWith('/index.php')) {
        window.vibeTrack?.('spa_route', {route: location.hash || '#/'});
      }
    }, {once: true});
    (document.head || document.body).appendChild(s);
  }

  // Single-page navigation changes only the hash, so the tracker sees one URL.
  addEventListener('hashchange', () => {
    window.vibeTrack?.('spa_route', {route: location.hash || '#/'});
  });
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', loadTracker, {once: true});
  } else {
    loadTracker();
  }
})();
