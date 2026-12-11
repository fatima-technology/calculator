/* Asaan Calculator — service worker
   Maqsad: aik dafa khul jaye to baghair internet ke bhi chale.
   Page (navigation) network-first hai taake naya version foran mile,
   internet na ho to cache wala page khul jata hai.
   Icons/manifest cache-first hain.
   OCR (tesseract CDN) aur fonts cache NAHI hote — photo wala feature
   internet maangta hai, baqi sab offline chalta hai.
   Naya version bhejna ho to CACHE ka version number barha do,
   purana cache activate par khud saaf ho jayega. */
'use strict';

var CACHE = 'asaan-calc-v1';
var CORE = [
  './',
  './index.html',
  './manifest.webmanifest',
  './icons/icon-192.png',
  './icons/icon-512.png',
  './icons/maskable-192.png',
  './icons/maskable-512.png'
];

self.addEventListener('install', function (event) {
  event.waitUntil(
    caches.open(CACHE)
      .then(function (cache) { return cache.addAll(CORE); })
      .then(function () { return self.skipWaiting(); })
  );
});

self.addEventListener('activate', function (event) {
  event.waitUntil(
    caches.keys()
      .then(function (names) {
        return Promise.all(names.map(function (name) {
          return name === CACHE ? null : caches.delete(name);
        }));
      })
      .then(function () { return self.clients.claim(); })
  );
});

self.addEventListener('fetch', function (event) {
  var req = event.request;
  if (req.method !== 'GET') return;

  var url = new URL(req.url);
  // Doosri sites (OCR CDN, Google Fonts) seedha network se — cache nahi.
  if (url.origin !== self.location.origin) return;

  if (req.mode === 'navigate') {
    // Page: pehle network (naya version), na mile to cache.
    event.respondWith(
      fetch(req)
        .then(function (res) {
          var copy = res.clone();
          caches.open(CACHE).then(function (cache) {
            cache.put('./index.html', copy);
          });
          return res;
        })
        .catch(function () {
          return caches.match('./index.html', { ignoreSearch: true });
        })
    );
    return;
  }

  // Baqi apni files (icons, manifest): cache-first, peeche se refresh.
  event.respondWith(
    caches.match(req, { ignoreSearch: true }).then(function (hit) {
      var refresh = fetch(req).then(function (res) {
        if (res && res.ok) {
          var copy = res.clone();
          caches.open(CACHE).then(function (cache) { cache.put(req, copy); });
        }
        return res;
      }).catch(function () { return hit; });
      return hit || refresh;
    })
  );
});
