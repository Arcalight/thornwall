/* Service worker: newest version when online, saved copy when offline. Add every new file to SHELL.
   Other apps share this origin, so only ever touch caches that start with "thornwall-". */
const CACHE = 'thornwall-shell-v5';
const CAST = ['bear', 'knight', 'archers', 'sparrows', 'hedgehogs', 'fox', 'watchtower', 'wizard', 'boar', 'owl', 'badger', 'catapult', 'burrow'];
const SHELL = [
  './', 'index.html', 'manifest.webmanifest', 'styles/app.css',
  'src/cards.js', 'src/battle.js', 'src/opponent.js', 'src/progress.js', 'src/art.js', 'src/sprite-data.js', 'src/sprites.js', 'src/sound.js', 'src/music.js', 'src/screen.js', 'src/menus.js', 'src/main.js',
  ...CAST.concat('rabbit', 'sidetower', 'kingtower').flatMap((n) => ['sprites/' + n + '-blue.webp', 'sprites/' + n + '-red.webp']),
  ...CAST.concat('arrowrain', 'fireball', 'bramble').map((n) => 'sprites/' + n + '-card.webp'),
  'sprites/chest.webp', 'sprites/chest-open.webp', 'sprites/coin.webp', 'sprites/trophy.webp',
  'music/menu.mp3', 'music/battle.mp3', 'music/battle-rush.mp3',
  'icons/icon-192.png', 'icons/icon-512.png', 'icons/apple-touch-icon.png',
];
self.addEventListener('install', (e) => {
  e.waitUntil(caches.open(CACHE).then((c) => c.addAll(SHELL.map((u) => new Request(u, { cache: 'reload' })))).then(() => self.skipWaiting()));
});
self.addEventListener('activate', (e) => {
  e.waitUntil(caches.keys().then((ks) => Promise.all(ks.filter((k) => k.startsWith('thornwall-') && k !== CACHE).map((k) => caches.delete(k)))).then(() => self.clients.claim()));
});
self.addEventListener('fetch', (e) => {
  if (e.request.method !== 'GET' || new URL(e.request.url).origin !== self.location.origin) return;
  e.respondWith((async () => {
    const cache = await caches.open(CACHE);
    try {
      const fresh = await fetch(e.request.url, { cache: 'no-cache' });
      if (fresh.ok) await cache.put(e.request.url, fresh.clone());
      return fresh;
    } catch (err) {
      return (await cache.match(e.request, { ignoreSearch: true })) || Response.error();
    }
  })());
});
