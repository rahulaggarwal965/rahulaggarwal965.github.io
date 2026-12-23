// Service worker for the room as a home-screen app. Everything is cached as it
// is fetched; nothing is precached by name, so adding a module needs no change here.
//
//  - The site's own files (pages, modules, plants.json, log.json): network first,
//    so a deploy or a new watering shows up on the next launch; the cached copy
//    is used offline or when the network takes more than a few seconds.
//  - three.js and the font from jsDelivr: pinned versions, so cache first.
//  - The GitHub API (logging care) and the weather API: never touched.
const CACHE = 'room-v1';
const CDN = 'https://cdn.jsdelivr.net/';

self.addEventListener('install', () => self.skipWaiting());

self.addEventListener('activate', (e) => {
  e.waitUntil((async () => {
    for (const k of await caches.keys()) if (k !== CACHE) await caches.delete(k);
    await self.clients.claim();
  })());
});

const cacheable = (url) => url.startsWith(self.location.origin + '/') || url.startsWith(CDN);

// The page sends the list of everything it loaded before this worker took over.
self.addEventListener('message', (e) => {
  const urls = (e.data?.cache || []).filter(cacheable);
  e.waitUntil((async () => {
    const cache = await caches.open(CACHE);
    await Promise.all(urls.map(async (u) => {
      if (await cache.match(u)) return;
      try {
        const r = await fetch(u);
        if (r.ok) await cache.put(u, r);
      } catch { /* offline; try again next time */ }
    }));
  })());
});

async function networkFirst(req) {
  const cache = await caches.open(CACHE);
  const net = fetch(req).then((r) => {
    if (r.ok) cache.put(req, r.clone());
    return r;
  });
  net.catch(() => {}); // offline: handled below
  const slow = new Promise((res) => setTimeout(res, 4000));
  try {
    const r = await Promise.race([net, slow]);
    if (r) return r;
  } catch { /* offline */ }
  return (await cache.match(req, { ignoreSearch: req.mode === 'navigate' })) || net;
}

async function cacheFirst(req) {
  const cache = await caches.open(CACHE);
  const hit = await cache.match(req);
  if (hit) return hit;
  const r = await fetch(req);
  if (r.ok) cache.put(req, r.clone());
  return r;
}

self.addEventListener('fetch', (e) => {
  const req = e.request;
  if (req.method !== 'GET') return;
  if (req.url.startsWith(CDN)) e.respondWith(cacheFirst(req));
  else if (req.url.startsWith(self.location.origin + '/')) e.respondWith(networkFirst(req));
});
