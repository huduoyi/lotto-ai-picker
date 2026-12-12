const CACHE = 'lotto-v1';
const ASSETS = ['./', './index.html', './data.js', './manifest.json', './icon-192.png', './icon-512.png'];

self.addEventListener('install', e => {
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(ASSETS)).then(() => self.skipWaiting()));
});

self.addEventListener('activate', e => {
  e.waitUntil(
    caches.keys().then(keys => Promise.all(keys.filter(k => k !== CACHE).map(k => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

// data.js 网络优先（保证开奖数据最新），其余缓存优先（离线可用）
self.addEventListener('fetch', e => {
  if (e.request.method !== 'GET') return;
  const isData = e.request.url.endsWith('data.js');
  e.respondWith(
    (isData
      ? fetch(e.request).then(res => {
          if (res.ok) { const clone = res.clone(); caches.open(CACHE).then(c => c.put(e.request, clone)); }
          return res;
        }).catch(() => caches.match(e.request))
      : caches.match(e.request).then(hit => {
          const net = fetch(e.request).then(res => {
            if (res.ok && e.request.url.startsWith(self.location.origin)) {
              const clone = res.clone();
              caches.open(CACHE).then(c => c.put(e.request, clone));
            }
            return res;
          }).catch(() => hit);
          return hit || net;
        })
    )
  );
});
