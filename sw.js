/* PROWESS service worker — v0.84
   Bump CACHE with every game version (keep in step with
   PROWESS_VERSION / GAME_VERSION in index.html).
   index/navigation is NETWORK-FIRST so the in-game one-tap
   update check always sees the fresh live version; the cache
   is only an offline fallback. */
const CACHE = 'prowess-v1.14';
/* assets-31.js (club loop video) is runtime-cached on first
   inside-club load, not precached, to keep install light. */
const PRECACHE = [
  './',
  './index.html',
  './manifest.webmanifest',
  './icon-192.png',
  './icon-512.png',
  './icon-maskable-512.png',
  './apple-touch-icon.png',
  './assets/assets-1.js',
  './assets/assets-2.js',
  './assets/assets-3.js',
  './assets/assets-4.js',
  './assets/assets-5.js',
  './assets/assets-6.js',
  './assets/assets-7.js',
  './assets/assets-8.js',
  './assets/assets-9.js',
  './assets/assets-10.js',
  './assets/assets-15.js',
  './assets/assets-12.js',
  './assets/assets-13.js',
  './assets/assets-14.js',
  './assets/assets-16.js',
  './assets/assets-17.js',
  './assets/assets-19.js',
  './assets/assets-18.js',
  './assets/assets-20.js',
  './assets/assets-21.js',
  './assets/assets-22.js',
  './assets/assets-23.js',
  './assets/assets-24.js',
  './assets/assets-25.js',
  './assets/assets-26.js',
  './assets/assets-27.js',
  './assets/assets-28.js',
  './assets/assets-29.js',
  './assets/assets-30.js'
];

self.addEventListener('install', (event) => {
  event.waitUntil(
    caches.open(CACHE)
      .then((cache) => cache.addAll(PRECACHE))
      .then(() => self.skipWaiting())
  );
});

self.addEventListener('activate', (event) => {
  event.waitUntil(
    caches.keys()
      .then((keys) => Promise.all(
        keys.filter((key) => key !== CACHE).map((key) => caches.delete(key))
      ))
      .then(() => self.clients.claim())
  );
});

function isIndexRequest(url) {
  return url.pathname.endsWith('/') || url.pathname.endsWith('/index.html');
}

self.addEventListener('fetch', (event) => {
  const req = event.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  if (url.origin !== self.location.origin) return;

  if (req.mode === 'navigate' || isIndexRequest(url)) {
    // Network-first: fresh version for the update bar, cache only offline.
    event.respondWith(
      fetch(req)
        .then((res) => {
          if (res && res.ok) {
            const copy = res.clone();
            caches.open(CACHE).then((cache) => cache.put('./index.html', copy));
          }
          return res;
        })
        .catch(() => caches.match('./index.html', { ignoreSearch: true })
          .then((cached) => cached || caches.match('./', { ignoreSearch: true })))
    );
    return;
  }

  // Other same-origin assets: stale-while-revalidate.
  event.respondWith(
    caches.match(req, { ignoreSearch: true }).then((cached) => {
      const network = fetch(req)
        .then((res) => {
          if (res && res.ok) {
            const copy = res.clone();
            caches.open(CACHE).then((cache) => cache.put(req, copy));
          }
          return res;
        })
        .catch(() => cached);
      return cached || network;
    })
  );
});
