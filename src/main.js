/* Menus, the Hand, touch controls and the Battle loop. */
(function () {
  const TW = window.Thornwall, B = TW.battle, S = TW.screen, $ = (id) => document.getElementById(id);
  let match = null, foe = null, level = 'easy', running = false, last = 0, spare = 0;
  let held = null; // { index, card, x, y, dragging, startX, startY } the Card picked up from the Hand

  /* ---- menu ---- */
  const face = (id, w) => { const k = document.createElement('canvas'); k.width = w; k.height = Math.round(w * 1.2); TW.art.cardFace(k, id); return k; };
  const DECK_KEY = 'thornwall-deck';
  let deck = TW.starterDeck.slice(), picked = null; // picked: the Card tapped first when swapping
  try {
    const saved = JSON.parse(localStorage.getItem(DECK_KEY));
    if (Array.isArray(saved) && saved.length === 8 && new Set(saved).size === 8 && saved.every((id) => TW.pool.includes(id))) deck = saved;
  } catch (e) {}
  const describe = (el, id, hint) => el.replaceChildren(Object.assign(document.createElement('b'), { textContent: TW.cards[id].name }), ' · ' + TW.cards[id].blurb + (hint || ''));
  function mini(id, onclick) {
    const card = TW.cards[id], b = document.createElement('button');
    b.className = 'mini'; b.setAttribute('aria-label', card.name + ', costs ' + card.cost + '. ' + card.blurb);
    b.append(face(id, 150), Object.assign(document.createElement('i'), { textContent: card.cost }));
    b.onclick = () => { TW.sound.play('tap'); onclick(b); };
    return b;
  }
  let foeDeck = TW.opponent.deck(Math.random); // drawn before the Battle so its pictures are ready in time
  function paintDeck() {
    TW.sprites.prepare([deck, foeDeck]);
    $('deck').replaceChildren(...deck.map((id) => mini(id, () => describe($('about'), id))));
    const spare = TW.pool.filter((id) => !deck.includes(id));
    for (const [box, ids] of [['chosen', deck], ['spare', spare]]) $(box).replaceChildren(...ids.map((id) => { const b = mini(id, () => pick(id)); b.classList.toggle('picked', id === picked); b.setAttribute('aria-pressed', id === picked); return b; }));
    $('average').textContent = 'Average cost ' + (deck.reduce((n, id) => n + TW.cards[id].cost, 0) / 8).toFixed(1);
  }
  function pick(id) { // tap one Card from each group, in either order, to swap them
    const inDeck = (x) => deck.includes(x);
    if (picked && picked !== id && inDeck(picked) !== inDeck(id)) {
      const out = inDeck(id) ? id : picked, into = out === id ? picked : id;
      deck[deck.indexOf(out)] = into; picked = null;
      try { localStorage.setItem(DECK_KEY, JSON.stringify(deck)); } catch (e) {}
      $('swap').textContent = TW.cards[into].name + ' is in. ' + TW.cards[out].name + ' is out.';
    } else if (picked === id) { picked = null; $('swap').textContent = SWAP_HINT; }
    else { picked = id; describe($('swap'), id, inDeck(id) ? '. Tap another card to take its place.' : '. Tap a deck card to replace.'); }
    paintDeck();
  }
  const SWAP_HINT = 'Tap a card, then tap the one to swap it with.';
  $('edit').onclick = () => { picked = null; $('swap').textContent = SWAP_HINT; paintDeck(); show('decks'); $('decks').scrollTop = 0; };
  $('done').onclick = () => { picked = null; show('menu'); };
  paintDeck();
  let repaint = 0;
  TW.sprites.onLoad((name) => { if (!name.endsWith('-card')) return; clearTimeout(repaint); repaint = setTimeout(() => { paintDeck(); shown.length = 0; }, 30); }); // swap stand-in pictures for finished ones
  document.querySelectorAll('[data-level]').forEach((b) => (b.onclick = () => start(b.dataset.level)));
  $('again').onclick = () => start(level);
  $('home').onclick = $('quit').onclick = () => { match = null; running = false; show('menu'); TW.music.scene('menu'); };
  $('pause').onclick = pause;
  $('resume').onclick = () => { show(null); running = true; last = 0; TW.music.hush(false); };
  const paintMute = () => document.querySelectorAll('.mute').forEach((b) => { b.textContent = TW.sound.muted ? 'Sound: off' : 'Sound: on'; });
  document.querySelectorAll('.mute').forEach((b) => (b.onclick = () => { TW.sound.toggle(); paintMute(); TW.sound.play('tap'); }));
  const paintTune = () => document.querySelectorAll('.tune').forEach((b) => { b.textContent = TW.music.off ? 'Music: off' : 'Music: on'; });
  document.querySelectorAll('.tune').forEach((b) => (b.onclick = () => { TW.music.toggle(); paintTune(); TW.sound.play('tap'); }));
  paintMute(); paintTune(); TW.music.scene('menu');
  addEventListener('pointerdown', TW.sound.wake, true);
  addEventListener('pointerup', TW.sound.wake, true);

  function show(id) { for (const s of ['menu', 'decks', 'paused', 'result']) $(s).hidden = s !== id; document.body.classList.toggle('playing', id !== 'menu' && id !== 'decks'); }
  function pause() { if (!running) return; running = false; drop(); show('paused'); TW.music.hush(true); }
  document.addEventListener('visibilitychange', () => { const ctx = TW.sound.context; if (document.hidden) { pause(); if (ctx) ctx.suspend(); } else if (ctx) TW.sound.wake(); });

  function start(chosen) {
    level = chosen;
    TW.sprites.prepare([deck, foeDeck]);
    match = B.create({ seed: (Math.random() * 1e9) | 0, decks: [deck, foeDeck] });
    foe = TW.opponent.create({ level, seed: (Math.random() * 1e9) | 0 });
    held = null; spare = 0; last = 0; shown.length = 0;
    S.reset(); show(null); S.layout(); running = true;
    TW.sound.play('horn'); TW.music.scene('battle');
  }

  /* ---- the Hand ---- */
  const slots = [...document.querySelectorAll('.slot')], shown = [];
  function paintHand() {
    const me = match.sides[0], ids = me.hand.concat(me.queue[0]);
    ids.forEach((id, i) => {
      if (shown[i] === id) return;
      shown[i] = id;
      const el = i < 4 ? slots[i] : $('next');
      el.querySelector('canvas').replaceWith(face(id, i < 4 ? 200 : 100));
      if (i < 4) { el.querySelector('i').textContent = TW.cards[id].cost; el.querySelector('span').textContent = TW.cards[id].name; el.setAttribute('aria-label', TW.cards[id].name + ', costs ' + TW.cards[id].cost); }
    });
    slots.forEach((el, i) => {
      const cost = TW.cards[me.hand[i]].cost;
      el.style.setProperty('--wait', Math.round((1 - Math.min(1, me.elixir / cost)) * 100) + '%');
      el.classList.toggle('poor', me.elixir < cost);
      el.classList.toggle('held', !!held && held.index === i);
    });
    $('fill').style.width = me.elixir * 10 + '%';
    $('amount').textContent = Math.floor(me.elixir);
    $('meter').classList.toggle('double', B.elixirRate(match) > 1);
    const left = Math.ceil(B.timeLeft(match)), text = Math.floor(left / 60) + ':' + String(left % 60).padStart(2, '0');
    if ($('time').textContent !== text) $('time').textContent = text;
    $('phase').textContent = match.phase === 'overtime' ? 'Overtime' : 'Time left';
    $('clock').classList.toggle('late', match.phase === 'overtime' || left <= 10);
    $('mine').textContent = match.sides[0].towersTaken;
    $('theirs').textContent = match.sides[1].towersTaken;
  }

  /* ---- touch: drag a Card onto the Battlefield, or tap it and then tap a spot ---- */
  function drop() { held = null; }
  function aim(e, lifted) {
    const p = S.toTile(e.clientX, e.clientY - (lifted && e.pointerType === 'touch' ? 26 : 0)); // keep the spot visible above the finger
    const spot = nearest(held.card, Math.max(0.6, Math.min(B.W - 0.6, p.x)), Math.max(0.6, Math.min(B.H - 0.6, p.y)));
    held.x = spot && spot.x; held.y = spot && spot.y;
  }
  function nearest(card, x, y) {
    if (B.canPlace(match, 0, card, x, y)) return { x, y };
    if (TW.cards[card].type !== 'spell' && y < B.BANK_BOT + 0.3) { // too far forward: slide back to the front edge
      const front = !B.sideTowerUp(match, 1, x) && y < 13 ? 11.3 : B.BANK_BOT + 0.3;
      if (B.canPlace(match, 0, card, x, front)) return { x, y: front };
    }
    for (let r = 0.4; r < 5; r += 0.4) for (let i = 0; i < 16; i++) {
      const a = (i / 16) * Math.PI * 2, q = { x: x + Math.cos(a) * r, y: y + Math.sin(a) * r };
      if (B.canPlace(match, 0, card, q.x, q.y)) return q;
    }
    return null;
  }
  function commit() {
    if (!held || held.x === undefined || held.x === null) return drop();
    const r = B.play(match, 0, held.index, held.x, held.y);
    if (!r.ok) { TW.sound.play('deny'); if (r.why === 'elixir') { $('meter').classList.remove('short'); void $('meter').offsetWidth; $('meter').classList.add('short'); } }
    drop();
  }
  const overHand = (e) => e.clientY > $('panel').getBoundingClientRect().top;

  slots.forEach((el, index) => {
    el.onpointerdown = (e) => {
      if (!running) return;
      el.setPointerCapture(e.pointerId);
      const again = held && held.index === index;
      held = { index, card: match.sides[0].hand[index], again, startX: e.clientX, startY: e.clientY };
      TW.sound.play('tap');
    };
    el.onpointermove = (e) => {
      if (!held || held.index !== index || !el.hasPointerCapture(e.pointerId)) return;
      if (!held.dragging && Math.hypot(e.clientX - held.startX, e.clientY - held.startY) < 10) return;
      held.dragging = true;
      if (overHand(e)) held.x = held.y = undefined; else aim(e, true);
    };
    el.onpointerup = (e) => {
      if (!held || held.index !== index) return;
      if (held.dragging) { if (overHand(e)) drop(); else { aim(e, true); commit(); } }
      else if (held.again) drop();
    };
    el.onpointercancel = drop;
  });
  S.canvas.onpointerdown = S.canvas.onpointermove = (e) => { if (running && held && (e.buttons || e.type === 'pointerdown')) aim(e, false); };
  S.canvas.onpointerup = (e) => { if (running && held && !held.dragging) { aim(e, false); commit(); } };
  document.addEventListener('touchmove', (e) => { if (document.body.classList.contains('playing')) e.preventDefault(); }, { passive: false });
  document.addEventListener('gesturestart', (e) => e.preventDefault());
  document.addEventListener('contextmenu', (e) => e.preventDefault());

  /* ---- loop ---- */
  const SOUNDS = { play: 'play', shoot: 'shoot', grow: 'rain', double: 'horn', overtime: 'horn', wake: 'horn' };
  function hear(e) {
    if (e.type === 'hit') TW.sound.play(e.heavy ? 'heavy' : 'hit');
    else if (e.type === 'blast') TW.sound.play(e.kind === 'frost' ? 'hit' : 'heavy');
    else if (e.type === 'death') TW.sound.play(e.kind === 'troop' ? 'death' : 'crash');
    else if (e.type === 'over') TW.sound.play(e.winner === 0 ? 'win' : 'lose');
    else if (e.type === 'spellHit') TW.sound.play(e.card === 'fireball' ? 'crash' : 'rain');
    else if (SOUNDS[e.type]) TW.sound.play(SOUNDS[e.type]);
  }
  function tick() {
    const p = foe.think(B.viewFor(match, 1));
    if (p) B.play(match, 1, p.hand, p.x, p.y);
    B.step(match);
    for (const e of match.events) { S.react(e); hear(e); if (e.type === 'over') { TW.music.scene(null); setTimeout(finish, 1500, match); } }
    match.events.length = 0;
  }
  function finish(ended) {
    if (match !== ended) return;
    running = false; drop();
    const mine = match.sides[0].towersTaken, theirs = match.sides[1].towersTaken;
    $('verdict').textContent = match.winner === 0 ? 'Victory!' : match.winner === 1 ? 'Defeat' : 'Draw';
    $('result').dataset.won = match.winner === 0 ? 'yes' : 'no';
    const won = match.winner === 0;
    $('detail').textContent = match.winner === null ? 'Every weakest Tower was level.' : {
      king: won ? 'You toppled their King Tower.' : 'Your King Tower fell.',
      towers: 'Towers destroyed: ' + mine + ' to ' + theirs + '.',
      overtime: won ? 'You took the deciding Tower in overtime.' : 'They took the deciding Tower in overtime.',
      tiebreak: won ? 'Their weakest Tower had less health than yours.' : 'Your weakest Tower had less health than theirs.',
    }[match.reason];
    show('result'); TW.music.scene('menu');
    foeDeck = TW.opponent.deck(Math.random); TW.sprites.prepare([deck, foeDeck], true);
  }
  function frame(now) {
    requestAnimationFrame(frame);
    if (!match) return;
    const dt = last ? Math.min(0.1, (now - last) / 1000) : 0;
    last = now;
    if (running) { spare += dt; while (spare >= B.DT) { spare -= B.DT; if (match.phase !== 'over') tick(); } }
    if (held && match.sides[0].hand[held.index] !== held.card) drop();
    S.draw(match, match.phase === 'over' ? 1 : spare / B.DT, running ? dt : 0, held);
    paintHand();
    TW.music.rush(B.elixirRate(match) > 1 && match.phase !== 'over');
  }
  addEventListener('resize', S.layout);
  S.layout(); show('menu');
  requestAnimationFrame(frame);
  if ('serviceWorker' in navigator && location.protocol !== 'file:') navigator.serviceWorker.register('sw.js').catch(() => {});
  TW.debug = { get match() { return match; }, start, skip(s) { for (let i = 0; i < s / B.DT && match.phase !== 'over'; i++) tick(); } };
})();
