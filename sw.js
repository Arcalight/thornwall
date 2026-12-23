/* Service worker: plays from the saved copy. A new CACHE name is what delivers an update, so raise it with every
   release, and add every new file to SHELL.
   Other apps share this origin, so only ever touch caches that start with "thornwall-". */
const CACHE = 'thornwall-shell-v10';
const CAST = ['bear', 'knight', 'archers', 'sparrows', 'hedgehogs', 'fox', 'watchtower', 'wizard', 'boar', 'owl', 'badger', 'catapult', 'burrow', 'pikemen', 'sapper', 'druid', 'ballista', 'troll', 'necromancer', 'wyvern', 'shields', 'beehive', 'treant', 'siegetower', 'bard', 'hextoad', 'griffin'];
const NOISES = ['tap', 'deny', 'troop', 'building', 'spell', 'arrow', 'bolt', 'sling', 'spark', 'frost', 'blade1', 'blade2', 'blade3', 'claw1', 'claw2', 'peck', 'stone1', 'stone2', 'heavy', 'spin', 'fall', 'splinter', 'tower', 'fireball', 'rock', 'burst', 'rain', 'grow', 'flame', 'seed', 'soul', 'ballista', 'keg', 'heal', 'rally', 'armour', 'quiver', 'growl', 'grunt', 'snort', 'yip', 'hoot', 'chirp', 'rustle', 'magic', 'bones', 'screech', 'fuse', 'creak', 'lute', 'croak', 'hex', 'sting', 'ramp', 'dive', 'gust', 'shields', 'bees', 'treant', 'song', 'ribbit', 'eagle', 'flip1', 'flip2', 'flip3', 'flip4', 'drum', 'bell', 'draw', 'coin', 'chest', 'upgrade', 'horn', 'alarm', 'cheer', 'win', 'lose'];
const SHELL = [
  './', 'index.html', 'manifest.webmanifest', 'styles/app.css',
  'src/cards.js', 'src/battle.js', 'src/opponent.js', 'src/progress.js', 'src/art.js', 'src/sprite-data.js', 'src/sprites.js', 'src/sound.js', 'src/music.js', 'src/screen.js', 'src/menus.js', 'src/main.js',
  ...CAST.concat('rabbit', 'skeleton', 'bee', 'soldier', 'sidetower', 'kingtower').flatMap((n) => ['sprites/' + n + '-blue.webp', 'sprites/' + n + '-red.webp']),
  ...CAST.concat('arrowrain', 'fireball', 'bramble', 'warhorn', 'gust').map((n) => 'sprites/' + n + '-card.webp'),
  'sprites/chest.webp', 'sprites/chest-open.webp', 'sprites/coin.webp', 'sprites/trophy.webp',
  ...NOISES.map((n) => 'sounds/' + n + '.mp3'),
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
  // One whole version at a time, straight from the saved copy: never a mix, and no waiting on a weak connection.
  e.respondWith(caches.open(CACHE).then((c) => c.match(e.request, { ignoreSearch: true })).then((saved) => saved || fetch(e.request)));
});
