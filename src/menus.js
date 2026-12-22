/* Every sheet outside the Battle: the menu, Practice, the Cards (Deck, Card Levels) and what a Battle earned. */
(function () {
  const TW = window.Thornwall, P = TW.progress, $ = (id) => document.getElementById(id);
  const SHEETS = ['menu', 'practice', 'decks', 'paused', 'result'];
  const el = (tag, cls, text) => { const e = document.createElement(tag); if (cls) e.className = cls; if (text !== undefined) e.textContent = text; return e; };
  const image = (name, cls) => Object.assign(el('img', cls), { src: 'sprites/' + name + '.webp', alt: '' });
  const plural = (n, word) => n + ' ' + word + (n === 1 ? '' : 's');
  let me = P.load();

  function show(id) {
    for (const s of SHEETS) $(s).hidden = s !== id;
    document.body.classList.toggle('playing', !['menu', 'practice', 'decks'].includes(id));
    if (id === 'menu') paintMenu();
    if (id === 'practice') paintPractice();
    if (id === 'decks') paintCards();
  }

  /* ---- Decks: one for Trophies out of the Cards owned, one for Practice out of the whole Pool ---- */
  const PRACTICE_KEY = 'thornwall-deck';
  let practiceDeck = TW.starterDeck.slice();
  try {
    const saved = JSON.parse(localStorage.getItem(PRACTICE_KEY));
    if (Array.isArray(saved) && saved.length === 8 && new Set(saved).size === 8 && saved.every((id) => TW.pool.includes(id))) practiceDeck = saved;
  } catch (e) {}

  /* The next rivals are drawn ahead of time, so their pictures are ready when the Battle starts. */
  let rival = P.rival(me, Math.random), sparring = TW.opponent.deck(Math.random);
  const prepare = (keepOld) => TW.sprites.prepare([me.deck, rival.deck], keepOld);
  function trophyBattle() { prepare(); return { trophies: true, skill: rival.skill, habit: rival.habit, who: rival.who, decks: [me.deck.slice(), rival.deck], levels: [P.levels(me), rival.levels], arena: arenaId() }; }
  function practiceBattle(level) { TW.sprites.prepare([practiceDeck, sparring]); return { trophies: false, level, decks: [practiceDeck.slice(), sparring], levels: [{}, {}], arena: arenaId() }; }
  const arenaId = () => P.ARENAS[P.arena(me)].id;

  /* ---- pieces ---- */
  const face = (id, w) => { const k = el('canvas'); k.width = w; k.height = Math.round(w * 1.2); TW.art.cardFace(k, id); return k; };
  const glint = (node, id) => { if (TW.cards[id].rarity.id === 'fabled') node.classList.add('fabled'); return node; }; // a light passes over Fabled Cards
  const rank = (id) => { const r = TW.cards[id].rarity, s = el('span', 'rarity', r.name); s.style.color = r.color; return s; };
  function mini(id, o) {
    const card = TW.cards[id], owned = me.cards[id], b = el(o.onclick ? 'button' : 'div', 'mini' + (o.locked ? ' locked' : ''));
    b.append(face(id, 150)); if (!o.locked) glint(b, id);
    if (!o.locked) b.append(el('i', '', card.cost));
    if (o.level) b.append(el('span', '', 'Level ' + owned.level));
    if (o.level && me.fresh.includes(id)) b.append(el('em', '', 'New'));
    else if ((o.level || o.ready) && P.canUpgrade(me, id)) b.append(el('u', '', '▲'));
    if (o.note) b.append(el('span', '', o.note));
    if (o.level !== undefined || o.locked) b.append(el('strong', '', card.name));
    b.setAttribute('aria-label', card.name + ', ' + card.rarity.name + ', costs ' + card.cost + (o.level ? ', level ' + owned.level : '') + (o.note ? ', ' + o.note : '') + '. ' + card.blurb);
    if (o.onclick) b.onclick = () => { TW.sound.play('tap'); o.onclick(id); };
    return b;
  }
  const paintPurse = () => document.querySelectorAll('.purse').forEach((p) => {
    const part = (pic, n, name) => { const s = el('span'); s.append(image(pic), el('b', '', n)); s.setAttribute('aria-label', n + ' ' + name); return s; };
    p.replaceChildren(part('trophy', me.trophies, 'trophies'), part('coin', me.gold, 'gold'));
  });
  const upgradable = () => Object.keys(me.cards).filter((id) => P.canUpgrade(me, id));

  /* ---- menu ---- */
  let sceneShown = '';
  function paintMenu() {
    const at = P.arena(me), here = P.ARENAS[at], next = P.ARENAS[at + 1];
    paintPurse();
    if (sceneShown !== here.id) { TW.art.scene($('scene'), here.id); sceneShown = here.id; }
    $('where').textContent = 'Arena ' + (at + 1) + ': ' + here.name;
    $('climb').style.width = (next ? Math.max(0, (me.trophies - here.from) / (next.from - here.from)) * 100 : 100) + '%';
    $('ahead').textContent = next ? next.from - me.trophies + ' trophies to ' + next.name : '';
    if (!next) { // past the last Arena the climb goes on, Rank by Rank
      const now = P.rank(me.best), left = now.to - me.trophies;
      if (now.name) $('where').textContent = now.name + ' · ' + here.name;
      $('climb').style.width = Math.max(0, me.trophies - now.from) / (now.to - now.from) * 100 + '%';
      $('ahead').textContent = left + ' trophies to ' + now.next + ' and a grand chest';
    }
    $('foe').textContent = 'against ' + rival.who.name;
    $('deck').replaceChildren(...me.deck.map((id) => mini(id, { ready: true, onclick: () => { mode = 'trophies'; picked = id; show('decks'); $('decks').scrollTop = 0; } })));
    const n = upgradable().length, f = me.fresh.length;
    $('edit').textContent = f ? 'Cards: ' + plural(f, 'new card') : n ? 'Cards: ' + plural(n, 'upgrade') + ' ready' : 'Cards';
    $('edit').classList.toggle('ready', n + f > 0);
    $('unsaved').hidden = P.saving;
  }
  function paintPractice() { TW.sprites.prepare([practiceDeck, sparring]); $('spar').replaceChildren(...practiceDeck.map((id) => mini(id, {}))); }

  /* ---- the Cards ---- */
  let mode = 'trophies', picked = null, moving = false; // picked: the Card shown below; moving: the next tap names its swap
  const deckNow = () => (mode === 'trophies' ? me.deck : practiceDeck);
  function paintCards() {
    const deck = deckNow(), real = mode === 'trophies', have = real ? TW.pool.filter((id) => me.cards[id]) : TW.pool;
    const card = (id) => { const b = mini(id, { level: real, onclick: pick }); b.classList.toggle('picked', id === picked); b.setAttribute('aria-pressed', id === picked); return b; };
    const spare = have.filter((id) => !deck.includes(id)), locked = TW.pool.filter((id) => !have.includes(id));
    paintPurse(); $('decks').querySelector('.purse').hidden = !real;
    $('decksTitle').textContent = real ? 'Cards' : 'Practice deck';
    $('chosen').replaceChildren(...deck.map(card));
    $('spare').replaceChildren(...spare.map(card)); $('spareBox').hidden = !spare.length;
    $('locked').replaceChildren(...locked.sort((a, b) => P.arenaOf(a) - P.arenaOf(b)).map((id) => { const b = mini(id, { locked: true, note: 'Arena ' + (P.arenaOf(id) + 1), onclick: pick }); b.classList.toggle('picked', id === picked); return b; }));
    $('lockedBox').hidden = !locked.length;
    $('average').textContent = 'Average cost ' + (deck.reduce((n, id) => n + TW.cards[id].cost, 0) / 8).toFixed(1);
    paintDetail();
  }
  const usable = (id) => mode === 'practice' || !!me.cards[id];
  function pick(id) {
    const deck = deckNow(), inDeck = (x) => deck.includes(x);
    if (moving && usable(id) && inDeck(picked) !== inDeck(id)) {
      const out = inDeck(id) ? id : picked, into = out === id ? picked : id, swap = (d) => { d[d.indexOf(out)] = into; };
      if (mode === 'trophies') { P.change((s) => swap(s.deck)); prepare(); }
      else { swap(practiceDeck); try { localStorage.setItem(PRACTICE_KEY, JSON.stringify(practiceDeck)); } catch (e) {} }
      picked = null; moving = false; paintCards();
      $('about').replaceChildren(el('p', '', TW.cards[into].name + ' is in. ' + TW.cards[out].name + ' is out.'));
      return;
    }
    moving = false;
    picked = id;
    seen(id);
    paintCards();
  }
  const seen = (id) => { if (mode === 'trophies' && me.fresh.includes(id)) P.change((s) => { s.fresh = s.fresh.filter((x) => x !== id); }); };
  const change = (now, then) => (then && then !== now ? now + ' → ' + then : '' + now);
  function paintDetail() {
    const box = $('about');
    if (!picked) return box.replaceChildren(el('p', '', 'Tap a card to see it, upgrade it or swap it.'));
    const inside = deckNow().includes(picked), c = TW.cards[picked], own = mode === 'trophies' ? me.cards[picked] : null, level = own ? own.level : 1, next = own && P.need(picked, level);
    const title = el('p'); title.append(el('b', '', c.name), ' · ', rank(picked), (own ? ' · Level ' + level + (next ? '' : ' (top level)') : '') + ' · ' + c.blurb);
    const at = (v) => change(TW.battle.atLevel(v, level), next && TW.battle.atLevel(v, level + 1));
    const brood = c.spawn || c.swarm || c.unload; // the fighters that come out of it
    const stats = el('p', 'stats', [c.hp && 'Health ' + at(c.hp), c.dmg && 'Damage ' + at(c.dmg) + (c.lasts ? ' every ' + c.every + ' s' : ''), c.heal && 'Heals ' + at(c.heal.hp) + ' a second', c.regen && 'Heals itself ' + at(c.regen) + ' a second',
      c.haste && 'Lasts ' + change(TW.battle.hasteTime(c, level).toFixed(1), next && TW.battle.hasteTime(c, level + 1).toFixed(1)) + ' s', brood && TW.cards[brood.card].name + ' health ' + at(TW.cards[brood.card].hp), brood && !c.spawn && TW.cards[brood.card].name + ' damage ' + at(TW.cards[brood.card].dmg)].filter(Boolean).join(' · '));
    if (moving) return box.replaceChildren(title, el('p', 'stats', inside ? 'Now tap the card that should take its place.' : 'Now tap the deck card it should replace.'));
    box.replaceChildren(title, stats);
    if (own) {
      const n = P.stars(me, picked), goal = P.MASTERY[n], line = el('p', 'stats mastery');
      line.append(el('b', '', '★'.repeat(n) + '☆'.repeat(P.MASTERY.length - n)), goal ? ' Win ' + (goal.wins - own.wins) + ' more with it for ' + goal.gold + ' gold' : ' Mastered');
      box.append(line);
    }
    const swap = el('button', 'upgrade swap', inside ? 'Swap out' : 'Put in deck');
    swap.onclick = () => { moving = true; TW.sound.play('tap'); paintDetail(); if (!inside) $('decks').scrollTop = 0; };
    swap.hidden = !usable(picked) || (inside && !$('spare').children.length);
    if (mode === 'trophies' && !own) return box.append(el('p', 'stats', 'Win a chest in ' + P.ARENAS[P.arenaOf(picked)].name + ' or beyond to unlock it.'));
    if (next) {
      const b = el('button', 'upgrade'), short = next.gold - me.gold, few = next.copies - own.copies, bar = el('span', 'copies'), fill = el('s');
      fill.style.width = Math.min(1, own.copies / next.copies) * 100 + '%'; bar.append(fill, el('b', '', few > 0 ? own.copies + ' of ' + next.copies + ' copies' : own.copies + ' copies (' + next.copies + ' needed)'));
      b.append('Upgrade ', image('coin'), ' ' + next.gold); b.disabled = !P.canUpgrade(me, picked);
      b.onclick = () => { if (!P.change((s) => P.upgrade(s, picked))) return; TW.sound.play('upgrade'); paintCards(); box.classList.remove('glow'); void box.offsetWidth; box.classList.add('glow'); };
      const row = el('div', 'raise'); row.append(b, swap); box.append(bar, row);
      if (b.disabled) box.append(el('p', 'stats', few > 0 ? 'Chests hold more copies.' : 'You need ' + short + ' more gold.'));
    } else { const row = el('div', 'raise'); row.append(swap); box.append(row); }
  }
  $('edit').onclick = () => { mode = 'trophies'; picked = me.fresh[0] || upgradable()[0] || null; show('decks'); if (picked) seen(picked); $('decks').scrollTop = 0; };
  $('sparEdit').onclick = () => { mode = 'practice'; picked = null; show('decks'); $('decks').scrollTop = 0; };
  $('done').onclick = () => { picked = null; moving = false; show(mode === 'trophies' ? 'menu' : 'practice'); };
  $('train').onclick = () => show('practice');
  $('back').onclick = () => { prepare(); show('menu'); };

  /* ---- what a Battle earned ---- */
  /* Called the moment a Battle for Trophies is over: settles and saves it, and draws the next rival. */
  function settle(winner, towers) {
    const out = P.change((s) => P.settle(s, winner === 0 ? 'win' : winner === 1 ? 'loss' : 'draw', Math.random, towers));
    rival = P.rival(me, Math.random, rival.who, winner === 1); // whoever beat the Player offers a rematch
    return out;
  }
  function reward(out) { // `out` is null after Practice
    const box = $('earned'), signed = (n) => (n > 0 ? '+' : n < 0 ? '−' : '') + Math.abs(n);
    const pay = (pic, text) => { const s = el('span', 'pay'); s.append(image(pic), el('b', '', text)); return s; };
    const buttons = (on) => { $('again').hidden = $('home').hidden = !on; };
    box.replaceChildren(); buttons(true); $('again').textContent = out && out.result === 'loss' ? 'Rematch' : 'Play again';
    if (!out) { sparring = TW.opponent.deck(Math.random); TW.sprites.prepare([practiceDeck, sparring], true); return; }
    prepare(true);
    const row = el('div', 'pays'); row.append(pay('trophy', signed(out.trophies)));
    if (out.gold) row.append(pay('coin', '+' + out.gold));
    box.append(row);
    if (!out.chest) return;
    buttons(false);
    const got = out.chest, order = got.copies.slice().sort((a, b) => TW.cards[a.id].rarity.rank - TW.cards[b.id].rarity.rank); // the best comes last
    const best = Math.max(...order.concat(got.unlocked ? { id: got.unlocked } : []).map((x) => TW.cards[x.id].rarity.rank), 0);
    if (out.rank) box.append(el('p', 'rankup', 'New rank: ' + out.rank));
    const chest = el('button', 'chest' + (got.grand ? ' grand' : '')); chest.append(image('chest'), el('b', '', got.grand ? 'A grand chest! Tap to open' : 'Tap to open'));
    chest.style.setProperty('--glow', TW.rarities[best].color); if (best) chest.classList.add('glowing'); // a hint of what is inside
    box.append(chest);
    chest.onclick = () => {
      TW.sound.play('chest'); P.change((s) => { s.unopened = null; });
      const gold = pay('coin', '+' + got.gold); gold.classList.add('fresh'); row.append(gold);
      const loot = el('div', 'loot'), hidden = order.map(({ id, count }) => {
        const d = el('div', 'item down'); d.append(el('i', 'back'), el('b', '', ' ')); loot.append(d);
        return { rank: TW.cards[id].rarity.rank, show() { glint(d, id).classList.remove('down'); d.classList.add('up'); d.replaceChildren(face(id, 150), rank(id), el('b', '', count + ' × ' + TW.cards[id].name)); } };
      });
      if (got.unlocked) hidden.push({ rank: Math.max(2, TW.cards[got.unlocked].rarity.rank), show() { const h = hero(got.unlocked); box.querySelector('.opened').remove(); loot.after(h); h.scrollIntoView({ block: 'nearest' }); } });
      chest.replaceWith(image('chest-open', 'opened small'), loot);
      let timer = 0;
      const turn = () => { // one at a time; a tap turns the next one straight away
        clearTimeout(timer);
        const next = hidden.shift();
        if (next) { next.show(); TW.sound.play('flip' + (next.rank + 1)); }
        if (hidden.length) timer = setTimeout(turn, 420 + hidden[0].rank * 170); else { box.onclick = null; settled(); }
      };
      box.onclick = turn; timer = setTimeout(turn, 650);
    };
    const settled = () => {
      for (const m of out.mastery || []) box.append(el('p', 'mastery', '★'.repeat(m.stars) + ' ' + TW.cards[m.id].name + ' mastery: +' + m.gold + ' gold'));
      if (out.arena) { // reaching an Arena gets a page of its own
        const on = el('button', 'big medium', 'Continue');
        on.onclick = () => {
          const up = el('div', 'newArena'), k = el('canvas'), can = el('div', 'loot'), at = P.ARENAS.findIndex((a) => a.id === out.arena.id);
          k.width = 840; k.height = 380; TW.art.scene(k, out.arena.id); up.append(k, el('b', '', out.arena.name));
          for (const id of P.ARENAS[at].cards) { const d = glint(el('div', 'item'), id); d.append(face(id, 150), rank(id), el('b', '', TW.cards[id].name)); can.append(d); }
          $('verdict').textContent = 'New arena!'; $('detail').textContent = 'These cards can now be found in chests:';
          TW.sound.play('win'); box.replaceChildren(up, can); buttons(true); $('result').scrollTop = 0;
        };
        box.append(on);
      } else buttons(true);
      const n = upgradable().length; $('home').textContent = n ? 'Menu: ' + plural(n, 'upgrade') + ' ready' : 'Menu';
    };
  }
  /* A new Card's big entrance. */
  function hero(id) {
    const c = TW.cards[id], d = el('div', 'hero'), side = el('div'), use = el('button', 'upgrade swap', 'Put in deck');
    d.style.setProperty('--glow', c.rarity.color);
    side.append(el('small', '', 'New card'), el('b', '', c.name), rank(id), el('p', '', c.blurb));
    use.onclick = (e) => { e.stopPropagation(); TW.sound.play('tap'); TW.menus.onDeck(); mode = 'trophies'; picked = id; moving = true; seen(id); show('decks'); $('decks').scrollTop = 0; };
    side.append(use); d.append(glint(el('div', 'item'), id), side); d.firstChild.append(face(id, 260));
    return d;
  }

  /* A Chest won just before the game was closed is still there to open. */
  function resume() {
    const out = me.unopened;
    if (!out) return false;
    $('verdict').textContent = 'Your chest'; $('detail').textContent = 'You won this last time.'; $('result').dataset.won = 'yes';
    reward(out); $('again').hidden = true; show('result'); document.body.classList.remove('playing'); document.body.classList.add('resumed');
    return true;
  }

  let repaint = 0;
  TW.sprites.onLoad((name) => { if (!name.endsWith('-card')) return; clearTimeout(repaint); repaint = setTimeout(() => { for (const id of ['menu', 'practice', 'decks']) if (!$(id).hidden) show(id); }, 30); }); // swap stand-in pictures for finished ones
  prepare();
  if (navigator.storage && navigator.storage.persist) addEventListener('pointerup', () => navigator.storage.persist().catch(() => {}), { once: true }); // ask the browser to keep the save
  TW.menus = { show, face, trophyBattle, practiceBattle, settle, reward, resume, onDeck() {} };
})();
