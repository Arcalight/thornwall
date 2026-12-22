/* The Hand, touch controls and the Battle loop. */
(function () {
  const TW = window.Thornwall, B = TW.battle, S = TW.screen, M = TW.menus, $ = (id) => document.getElementById(id);
  let match = null, foe = null, battle = null, earned = null, running = false, last = 0, spare = 0, played = false;
  let waiting = null; // a Card put down up to one Elixir too early: { index, card, x, y }
  let held = null; // { index, card, x, y, dragging, startX, startY } the Card picked up from the Hand

  /* ---- starting and leaving ---- */
  const again = () => start(!battle || battle.trophies ? M.trophyBattle() : M.practiceBattle(battle.level));
  const leave = () => { match = null; running = false; M.show('menu'); TW.music.scene('menu'); };
  $('battle').onclick = () => start(M.trophyBattle());
  document.querySelectorAll('[data-level]').forEach((b) => (b.onclick = () => start(M.practiceBattle(b.dataset.level))));
  TW.sprites.onLoad((name) => { if (name.endsWith('-card')) shown.length = 0; });
  $('again').onclick = again;
  $('home').onclick = leave;
  M.onDeck = () => { match = null; running = false; }; // straight from a Chest to the Deck
  let sure = 0; // giving up takes two taps
  $('quit').onclick = () => {
    if (battle.trophies && match.phase !== 'over' && Date.now() > sure) {
      sure = Date.now() + 3000; $('quit').textContent = 'Tap again to give up: −' + TW.progress.loss(TW.progress.state) + ' trophies';
      setTimeout(() => { if (Date.now() >= sure) labelQuit(); }, 3050);
      return;
    }
    if (battle.trophies && match.phase !== 'over') { B.concede(match, 0); running = true; last = 0; tick(); finish(match); } else if (!battle.trophies) leave(); else finish(match);
  };
  const labelQuit = () => { $('quit').textContent = battle.trophies ? 'Give up' : 'Quit battle'; };
  $('pause').onclick = pause;
  $('resume').onclick = () => { M.show(null); running = true; last = 0; TW.music.hush(false); };
  const paintMute = () => document.querySelectorAll('.mute').forEach((b) => { b.textContent = TW.sound.muted ? 'Sound: off' : 'Sound: on'; });
  document.querySelectorAll('.mute').forEach((b) => (b.onclick = () => { TW.sound.toggle(); paintMute(); TW.sound.play('tap'); }));
  const paintTune = () => document.querySelectorAll('.tune').forEach((b) => { b.textContent = TW.music.off ? 'Music: off' : 'Music: on'; });
  document.querySelectorAll('.tune').forEach((b) => (b.onclick = () => { TW.music.toggle(); paintTune(); TW.sound.play('tap'); }));
  paintMute(); paintTune(); TW.music.scene('menu');
  addEventListener('pointerdown', TW.sound.wake, true);
  addEventListener('pointerup', TW.sound.wake, true);

  function pause() { if (!running) return; running = false; drop(); sure = 0; labelQuit(); M.show('paused'); TW.music.hush(true); }
  document.addEventListener('visibilitychange', () => { const ctx = TW.sound.context; if (document.hidden) { pause(); if (ctx) ctx.suspend(); } else if (ctx) TW.sound.wake(); });

  /* `chosen`: { trophies, skill or level, decks, levels, arena } */
  function start(chosen) {
    battle = chosen; earned = null;
    match = B.create({ seed: (Math.random() * 1e9) | 0, decks: battle.decks, levels: battle.levels });
    foe = TW.opponent.create({ level: battle.level, skill: battle.skill, habit: battle.habit, seed: (Math.random() * 1e9) | 0 });
    held = waiting = null; weak.clear(); spare = 0; last = 0; shown.length = 0; played = false;
    S.reset(battle.arena); M.show(null); S.layout(); running = true;
    guide = battle.trophies && TW.progress.state.battles === 0 ? 0 : 9; paintGuide();
    if (battle.trophies && guide === 9) S.react({ type: 'say', text: battle.who.name, small: 'Level ' + Math.round(match.sides[1].towerLevel), face: battle.who.face });
    TW.sound.play('horn'); TW.music.scene('battle');
  }

  /* ---- the first Battle ever explains itself, a line at a time ---- */
  const GUIDE = ['Drag a card onto your half of the field.', 'Cards cost elixir. It refills by itself.', 'Destroy more towers than your rival before time runs out!'];
  let guide = 9, guideUntil = 0;
  const paintGuide = () => { $('hint').hidden = guide >= GUIDE.length; $('hint').textContent = GUIDE[guide] || ''; $('hint').classList.toggle('point', guide === 0); };
  function guideOn() {
    if (guide >= GUIDE.length) return;
    if (guide ? match.t > guideUntil : played) { guide++; guideUntil = match.t + 6; paintGuide(); }
  }

  /* ---- the Hand ---- */
  const slots = [...document.querySelectorAll('.slot')], shown = [];
  function paintHand() {
    const me = match.sides[0], ids = me.hand.concat(me.queue[0]);
    ids.forEach((id, i) => {
      if (shown[i] === id) return;
      shown[i] = id;
      const el = i < 4 ? slots[i] : $('next');
      el.querySelector('canvas').replaceWith(M.face(id, i < 4 ? 200 : 100));
      if (i < 4) { el.querySelector('i').textContent = TW.cards[id].cost; el.querySelector('span').textContent = TW.cards[id].name; el.querySelector('span').classList.toggle('long', TW.cards[id].name.length > 10); el.setAttribute('aria-label', TW.cards[id].name + ', costs ' + TW.cards[id].cost); }
    });
    slots.forEach((el, i) => {
      const cost = TW.cards[me.hand[i]].cost;
      el.style.setProperty('--wait', Math.round((1 - Math.min(1, me.elixir / cost)) * 100) + '%');
      el.classList.toggle('poor', me.elixir < cost);
      el.classList.toggle('held', (held || waiting || {}).index === i);
    });
    $('fill').style.width = me.elixir * 10 + '%';
    $('amount').textContent = Math.floor(me.elixir);
    $('meter').classList.toggle('double', B.elixirRate(match) > 1);
    const left = Math.ceil(B.timeLeft(match)), text = Math.floor(left / 60) + ':' + String(left % 60).padStart(2, '0');
    if ($('time').textContent !== text) $('time').textContent = text;
    $('phase').textContent = B.extra(match) ? 'Overtime' : 'Time left';
    $('clock').classList.toggle('late', B.extra(match) || left <= 10);
    for (const [id, side] of [['mine', 0], ['theirs', 1]]) {
      const n = String(match.sides[side].towersTaken), at = $(id);
      if (at.textContent === n) continue;
      at.textContent = n; at.classList.remove('pop'); void at.offsetWidth; if (n !== '0') at.classList.add('pop');
    }
  }

  /* ---- touch: drag a Card onto the Battlefield, or tap it and then tap a spot ---- */
  function drop() { held = null; }
  function arrive() { // play the waiting Card as soon as there is Elixir for it
    const w = waiting;
    if (!w || match.sides[0].elixir < TW.cards[w.card].cost) return;
    waiting = null;
    const at = match.sides[0].hand[w.index] === w.card && nearest(w.card, w.x, w.y);
    if (at && B.play(match, 0, w.index, at.x, at.y).ok) played = true;
  }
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
    const cost = TW.cards[held.card].cost, need = cost - match.sides[0].elixir;
    if (need > 0 && need <= 1 && match.phase !== 'over') { waiting = { index: held.index, card: held.card, x: held.x, y: held.y, still: true }; return drop(); }
    const r = B.play(match, 0, held.index, held.x, held.y);
    if (r.ok) played = true;
    else { TW.sound.play('deny'); if (r.why === 'elixir') { $('short').textContent = 'Need ' + Math.ceil(cost - match.sides[0].elixir) + ' more elixir'; $('meter').classList.remove('short'); void $('meter').offsetWidth; $('meter').classList.add('short'); if (!held.dragging) { held.x = held.y = undefined; return; } } } // a tapped Card stays picked up
    drop();
  }
  const overHand = (e) => e.clientY > $('panel').getBoundingClientRect().top;

  slots.forEach((el, index) => {
    el.onpointerdown = (e) => {
      if (!running) return;
      el.setPointerCapture(e.pointerId);
      waiting = null;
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
  const SOUNDS = { grow: 'grow', double: 'alarm', overtime: 'alarm', wake: 'horn', spin: 'spin', heal: 'heal', mend: 'heal', rally: 'rally', unload: 'ramp', dive: 'dive' };
  const VOICES = { knight: 'armour', pikemen: 'armour', archers: 'quiver', bear: 'growl', badger: 'growl', troll: 'grunt', boar: 'snort', fox: 'yip', owl: 'hoot', sparrows: 'chirp', hedgehogs: 'rustle', wizard: 'magic', druid: 'magic', necromancer: 'bones', wyvern: 'screech', sapper: 'fuse', catapult: 'creak', ballista: 'creak', shields: 'shields', beehive: 'bees', treant: 'treant', siegetower: 'creak', bard: 'song', hextoad: 'ribbit', griffin: 'eagle' };
  const SHOTS = { arrow: 'arrow', bolt: 'bolt', spark: 'spark', frost: 'frost', rock: 'sling', flame: 'flame', seed: 'seed', soul: 'soul', spear: 'ballista', note: 'lute', hex: 'croak' }, BLASTS = { hex: 'hex', spark: 'burst', frost: 'frost', rock: 'rock', flame: 'burst', keg: 'keg' };
  const BLOWS = { knight: 'blade', fox: 'blade', badger: 'blade', boar: 'blade', pikemen: 'blade', skeleton: 'blade', sparrows: 'peck', shields: 'blade', soldier: 'blade', bee: 'sting' }; // anyone else uses claws or fists
  function hear(e) {
    if (e.type === 'hit') TW.sound.play(e.heavy ? 'heavy' : e.on !== 'troop' ? 'stone' : e.shot ? 'peck' : BLOWS[e.by] || 'claw');
    else if (e.type === 'blast') TW.sound.play(BLASTS[e.kind] || 'burst');
    else if (e.type === 'shoot') TW.sound.play(SHOTS[e.kind] || 'arrow');
    else if (e.type === 'play') {
      const theirs = e.side === 1; // the rival's arrivals sound lower and further off
      TW.sound.play(TW.cards[e.card].type, theirs ? 0.6 : 1, theirs ? 0.88 : 1);
      if (VOICES[e.card]) TW.sound.play(VOICES[e.card], theirs ? 0.6 : 1, theirs ? 0.88 : 1);
    }
    else if (e.type === 'death') { TW.sound.play(e.kind === 'troop' ? 'fall' : e.kind === 'tower' ? 'tower' : 'splinter'); if (e.kind === 'tower' && e.side === 1 && match.phase !== 'over') setTimeout(() => TW.sound.play('cheer'), 700); }
    else if (e.type === 'over') TW.sound.play(e.winner === 0 ? 'win' : e.winner === 1 ? 'lose' : 'draw');
    else if (e.type === 'spellHit') TW.sound.play({ fireball: 'fireball', gust: 'gust' }[e.card] || 'rain');
    else if (e.type === 'emerge') TW.sound.play(e.card === 'bee' ? 'bees' : 'armour');
    else if (SOUNDS[e.type]) TW.sound.play(SOUNDS[e.type]);
  }
  const weak = new Set(); // the Player's Towers that have already rung the bell
  function tick() {
    const p = guide === 0 && match.t < 8 ? null : foe.think(B.viewFor(match, 1)); // a newcomer gets a moment to find their feet
    if (p) B.play(match, 1, p.hand, p.x, p.y);
    const before = Math.ceil(B.timeLeft(match));
    B.step(match);
    const left = Math.ceil(B.timeLeft(match));
    if (left < before && match.phase !== 'over') {
      if (left <= 5 && left > 0) { S.react({ type: 'say', text: String(left), small: '' }); TW.sound.play('drum', 1, 0.8 + (5 - left) * 0.09); }
      else if (left === 20 && match.phase === 'overtime') S.react({ type: 'say', text: 'Weakest tower loses', small: '20 seconds left' });
    }
    for (const t of match.entities) if (t.kind === 'tower' && t.side === 0 && t.hp < t.maxHp * 0.3 && !weak.has(t.id)) { weak.add(t.id); TW.sound.play('bell'); }
    guideOn();
    for (const e of match.events) { S.react(e); hear(e); if (e.type === 'over') { if (battle.trophies) earned = M.settle(match.winner, match.sides[0].towersTaken); TW.music.scene(null); guide = 9; paintGuide(); setTimeout(finish, e.reason === 'king' ? 2400 : 1900, match); } }
    match.events.length = 0;
  }
  function finish(ended) {
    if (match !== ended || !$('result').hidden) return;
    running = false; drop(); S.react({ type: 'quiet' });
    const mine = match.sides[0].towersTaken, theirs = match.sides[1].towersTaken;
    $('verdict').textContent = match.winner === 0 ? 'Victory!' : match.winner === 1 ? 'Defeat' : 'Draw';
    $('result').dataset.won = match.winner === 0 ? 'yes' : 'no';
    const won = match.winner === 0;
    $('detail').textContent = match.winner === null ? 'Your weakest towers had equal health.' : {
      quit: 'You gave up.',
      king: won ? 'You toppled their King Tower.' : 'Your King Tower fell.',
      towers: 'Towers destroyed: ' + mine + ' to ' + theirs + '.',
      overtime: won ? 'You took the deciding Tower in overtime.' : 'They took the deciding Tower in overtime.',
      tiebreak: won ? 'Their weakest Tower had less health than yours.' : 'Your weakest Tower had less health than theirs.',
    }[match.reason];
    M.reward(earned); M.show('result'); $('result').scrollTop = 0; TW.music.scene('menu');
  }
  function frame(now) {
    requestAnimationFrame(frame);
    if (!match) return;
    const dt = last ? Math.min(0.1, (now - last) / 1000) : 0;
    last = now;
    if (running) { spare += dt; while (spare >= B.DT) { spare -= B.DT; if (match.phase !== 'over') tick(); } }
    if (running && match.phase !== 'over') arrive(); else if (match.phase === 'over') waiting = null;
    if (held && match.sides[0].hand[held.index] !== held.card) drop();
    S.draw(match, match.phase === 'over' ? 1 : spare / B.DT, running ? dt : 0, held || waiting);
    paintHand();
    TW.music.rush(B.elixirRate(match) > 1 && match.phase !== 'over');
  }
  addEventListener('resize', () => { S.layout(); if (innerWidth > innerHeight && innerHeight < 420) pause(); });
  S.layout(); if (!M.resume()) M.show('menu');
  requestAnimationFrame(frame);
  if ('serviceWorker' in navigator && location.protocol !== 'file:') {
    const old = navigator.serviceWorker.controller; // the saved copy is used first, so a new version has to be picked up
    navigator.serviceWorker.register('sw.js', { updateViaCache: 'none' }).then((r) => document.addEventListener('visibilitychange', () => { if (!document.hidden) r.update().catch(() => {}); })).catch(() => {});
    let once = false;
    navigator.serviceWorker.addEventListener('controllerchange', () => { const go = () => { if (once) return; if (match || !$('decks').hidden) return setTimeout(go, 3000); once = true; location.reload(); }; if (old) go(); });
  }
  TW.debug = { get match() { return match; }, practice: (level) => start(M.practiceBattle(level)), skip(s) { for (let i = 0; i < s / B.DT && match.phase !== 'over'; i++) tick(); } };
})();
