/* The Player's progress: Trophies, Arenas, gold, Card Levels and unlocks. No DOM. Every change goes through `change`,
   which saves it at once, so closing the game never loses a reward. */
(function () {
  const TW = (window.Thornwall = window.Thornwall || {});
  const KEY = 'thornwall-progress', MAX = 8;
  const WIN = 30, LOSS = [10, 10, 12, 15, 15, 20]; // Trophies; a loss by Arena
  const ARENAS = [ // `cards` can come out of a Chest from this Arena on
    { id: 'meadow', name: 'Mossy Meadow', from: 0, cards: ['wizard', 'badger', 'pikemen', 'boar'] },
    { id: 'orchard', name: 'Amber Orchard', from: 150, cards: ['owl', 'sapper', 'bramble', 'druid'] },
    { id: 'snow', name: 'Frostmere', from: 350, cards: ['troll', 'fireball', 'ballista', 'burrow'] },
    { id: 'night', name: 'Lantern Wood', from: 600, cards: ['necromancer', 'catapult', 'wyvern', 'warhorn'] },
    { id: 'honey', name: 'Honeyhollow', from: 850, cards: ['shields', 'beehive', 'treant', 'gust'] },
    { id: 'crag', name: 'Stormcrag', from: 1100, cards: ['siegetower', 'bard', 'griffin', 'hextoad'] },
  ];
  // what raising a Common Card from Level 1, 2, 3... takes; rarer Cards need a smaller share of the copies, as Chests hold fewer of them
  const COPIES = [2, 4, 8, 14, 22, 32, 45], GOLD = [20, 45, 90, 150, 240, 360, 500];

  const LADDER = 100, RANKS = ['Torchbearer', 'Gatewarden', 'Bannerlord', 'Moonwarden', 'Stagcrown', 'Thornlord']; // beyond the last Arena: a Rank every so many Trophies
  const MASTERY = [{ wins: 10, gold: 100 }, { wins: 30, gold: 250 }, { wins: 75, gold: 600 }]; // for winning with a Card in the Deck
  /* Who the Player meets. `cards` is what each likes to bring, `habit` changes how the Opponent plays (see opponent.js). */
  const RIVALS = [
    { name: 'Pip Nettlewick', face: 'hedgehogs', from: 0, cards: ['hedgehogs', 'sparrows', 'archers', 'boar', 'arrowrain'], habit: { attackAt: -1.5 } },
    { name: 'Dame Oakhelm', face: 'knight', from: 0, cards: ['knight', 'watchtower', 'archers', 'pikemen', 'bear'], habit: { attackAt: 0.4 } },
    { name: 'Old Grumblepaw', face: 'bear', from: 0, cards: ['bear', 'badger', 'fox', 'wizard', 'arrowrain'], habit: {} },
    { name: 'Tamsin Reed', face: 'archers', from: 0, cards: ['archers', 'fox', 'boar', 'sparrows', 'wizard'], habit: { attackAt: -0.7 } },
    { name: 'Brother Moss', face: 'druid', from: 150, cards: ['druid', 'bramble', 'badger', 'bear', 'owl'], habit: { attackAt: 0.4 } },
    { name: 'Fizzle Sootcap', face: 'sapper', from: 150, cards: ['sapper', 'boar', 'hedgehogs', 'wizard', 'arrowrain'], habit: { attackAt: -1.5 } },
    { name: 'Marshal Frostbarrel', face: 'ballista', from: 350, cards: ['ballista', 'pikemen', 'fireball', 'bear', 'archers'], habit: { attackAt: 0.4 } },
    { name: 'Grimble Bridgekeeper', face: 'troll', from: 350, cards: ['troll', 'druid', 'wizard', 'archers', 'boar'], habit: {} },
    { name: 'Mother Hollowbone', face: 'necromancer', from: 600, cards: ['necromancer', 'burrow', 'hedgehogs', 'bramble', 'troll'], habit: { attackAt: -0.7 } },
    { name: 'Captain Emberwing', face: 'wyvern', from: 600, cards: ['wyvern', 'owl', 'sparrows', 'fireball', 'bear'], habit: {} },
    { name: 'Siegemaster Quill', face: 'catapult', from: 600, cards: ['catapult', 'ballista', 'knight', 'wizard', 'fireball'], habit: { attackAt: 0.4 } },
    { name: 'Lady Hornsong', face: 'warhorn', from: 600, cards: ['warhorn', 'bear', 'pikemen', 'wizard', 'druid'], habit: {} },
    { name: 'Sergeant Bulwark', face: 'shields', from: 850, cards: ['shields', 'knight', 'watchtower', 'boar', 'archers'], habit: { attackAt: 0.4 } },
    { name: 'Auntie Honeydew', face: 'beehive', from: 850, cards: ['beehive', 'bear', 'sparrows', 'druid', 'gust'], habit: { attackAt: -0.7 } },
    { name: 'Elder Rootbeard', face: 'treant', from: 850, cards: ['treant', 'bramble', 'druid', 'hedgehogs', 'boar'], habit: {} },
    { name: 'Warden Highgate', face: 'siegetower', from: 1100, cards: ['siegetower', 'shields', 'archers', 'fireball', 'knight'], habit: { attackAt: 0.4 } },
    { name: 'Merry Tobin Lark', face: 'bard', from: 1100, cards: ['bard', 'pikemen', 'boar', 'hedgehogs', 'archers'], habit: { attackAt: -1.5 } },
    { name: 'Granny Wartwick', face: 'hextoad', from: 1100, cards: ['hextoad', 'necromancer', 'bramble', 'bear', 'owl'], habit: {} },
    { name: 'Sky Marshal Talon', face: 'griffin', from: 1100, cards: ['griffin', 'wyvern', 'sparrows', 'gust', 'sapper'], habit: { attackAt: -0.7 } },
  ];

  const blank = (level = 1) => ({ level, copies: 0, wins: 0 });
  const fresh = () => ({ v: 1, trophies: 0, best: 0, gold: 0, battles: 0, wins: 0, losses: 0, fresh: [], unopened: null, deck: TW.starterDeck.slice(), cards: Object.fromEntries(TW.starterDeck.map((id) => [id, blank()])) });

  /* Whatever was stored, damaged or from an older version, comes back as something playable. */
  function repair(raw) {
    const s = fresh(), whole = (n, lo, hi) => Math.max(lo, Math.min(hi, Math.floor(Number(n)) || 0));
    if (!raw || typeof raw !== 'object') return s;
    for (const k of ['trophies', 'best', 'gold', 'battles', 'wins', 'losses']) s[k] = whole(raw[k], 0, 1e9);
    s.best = Math.max(s.best, s.trophies);
    for (const id of TW.pool) { const c = raw.cards && raw.cards[id]; if (c) s.cards[id] = { level: whole(c.level, 1, MAX), copies: whole(c.copies, 0, 1e6), wins: whole(c.wins, 0, 1e6) }; }
    if (Array.isArray(raw.fresh)) s.fresh = raw.fresh.filter((id) => s.cards[id]);
    const u = raw.unopened, c = u && u.chest; // a Chest won but not looked into yet
    if (c && Array.isArray(c.copies) && c.copies.every((x) => x && s.cards[x.id]) && (!c.unlocked || s.cards[c.unlocked])) s.unopened = u;
    if (Array.isArray(raw.deck) && raw.deck.length === 8 && new Set(raw.deck).size === 8 && raw.deck.every((id) => s.cards[id])) s.deck = raw.deck.slice();
    return s;
  }

  const arenaAt = (trophies) => ARENAS.reduce((n, a, i) => (trophies >= a.from ? i : n), 0);
  const arena = (s) => arenaAt(s.best); // once reached, never lost
  const top = ARENAS[ARENAS.length - 1].from;
  /* The Rank held at this many Trophies: { name, from, next }, or null before the last Arena. `next` is the name of the one above. */
  function rank(trophies) {
    const n = Math.floor((trophies - top) / LADDER), name = (i) => RANKS[Math.min(i, RANKS.length - 1)] + (i >= RANKS.length ? ' ' + (i - RANKS.length + 2) : '');
    return n < 0 ? null : { n, name: n ? name(n - 1) : '', from: top + n * LADDER, to: top + (n + 1) * LADDER, next: name(n) };
  }
  const stars = (s, id) => MASTERY.filter((m) => s.cards[id] && s.cards[id].wins >= m.wins).length;
  const arenaOf = (id) => ARENAS.findIndex((a) => a.cards.includes(id)); // -1: a starting Card
  const portion = (id, n) => Math.max(1, Math.round(n * TW.cards[id].rarity.copies));
  const need = (id, level) => (level >= MAX ? null : { copies: portion(id, COPIES[level - 1]), gold: GOLD[level - 1] });
  const canUpgrade = (s, id) => { const c = s.cards[id], n = c && need(id, c.level); return !!n && c.copies >= n.copies && s.gold >= n.gold; };
  function upgrade(s, id) {
    if (!canUpgrade(s, id)) return false;
    const c = s.cards[id], n = need(id, c.level);
    c.copies -= n.copies; s.gold -= n.gold; c.level++;
    return true;
  }

  function draw(ids, random) { // rarer Cards come up less often
    let at = random() * ids.reduce((n, id) => n + TW.cards[id].rarity.odds, 0);
    return ids.find((id) => (at -= TW.cards[id].rarity.odds) < 0) || ids[ids.length - 1];
  }

  /* A Chest: gold, a new Card while this Arena still has one to give, and copies of Cards the Player owns. A grand one, for a new Rank, holds far more. */
  function chest(s, random, towers = 1, grand = false) {
    const at = arena(s), size = grand ? 2.5 : 1, out = { grand, gold: Math.round((50 + at * 65 + towers * 10) * size), unlocked: null, copies: [] };
    const waiting = ARENAS.slice(0, at + 1).flatMap((a) => a.cards).filter((id) => !s.cards[id]);
    if (waiting.length) { out.unlocked = waiting[0]; s.cards[waiting[0]] = blank(); s.fresh.push(waiting[0]); }
    const open = Object.keys(s.cards).filter((id) => s.cards[id].level < MAX && id !== out.unlocked);
    for (const share of [6, 4, 3].map((n) => (n + at * 2) * size)) {
      if (!open.length) { out.gold += share * 8; continue; } // every Card is at the top: gold instead
      const mine = open.filter((id) => s.deck.includes(id)), from = mine.length && random() < 0.7 ? mine : open; // mostly for the Deck in use
      const id = draw(from, random);
      open.splice(open.indexOf(id), 1);
      const r = TW.cards[id].rarity, count = Math.max(1, Math.round((share * r.copies) / r.odds));
      s.cards[id].copies += count;
      out.copies.push({ id, count });
    }
    s.gold += out.gold;
    return out;
  }

  /* Settles a Battle for Trophies. `result`: 'win', 'loss' or 'draw'. */
  function settle(s, result, random, towers = 0) {
    const before = s.trophies, was = arena(s), held = rank(s.best), out = { result, chest: null, gold: 0, arena: null, rank: null, mastery: [] };
    s.battles++;
    s.losses = result === 'loss' ? s.losses + 1 : result === 'win' ? 0 : s.losses; // in a row
    if (result === 'win') {
      s.wins++; s.trophies += WIN; s.best = Math.max(s.best, s.trophies);
      if (arena(s) > was) out.arena = ARENAS[arena(s)];
      const now = rank(s.best);
      if (now && now.n && now.n > (held ? held.n : 0)) out.rank = now.name;
      for (const id of s.deck) {
        const n = ++s.cards[id].wins, step = MASTERY.findIndex((m) => m.wins === n);
        if (step >= 0) { out.mastery.push({ id, stars: step + 1, gold: MASTERY[step].gold }); s.gold += MASTERY[step].gold; }
      }
      out.chest = chest(s, random, towers, !!out.rank);
    } else {
      if (result === 'loss') s.trophies = Math.max(ARENAS[was].from, s.trophies - LOSS[was]);
      out.gold = (result === 'loss' ? 15 : 25) + was * 10 + towers * 5;
      s.gold += out.gold;
    }
    out.trophies = s.trophies - before;
    if (out.chest) s.unopened = out;
    return out;
  }

  /* The Opponent for this many Trophies: how well it plays (0 easy, 1 medium, 2 hard), its Card Levels and its Cards.
     After two or more losses in a row it eases off, so nobody is stuck at the foot of an Arena they cannot leave. */
  function rival(s, random, last = null, rematch = false) {
    const t = Math.max(0, s.trophies - 60 * Math.max(0, s.losses - 1)), skill = t < 350 ? t / 350 : Math.min(2, 1 + (t - 350) / 1200), own = s.deck.reduce((n, id) => n + s.cards[id].level, 0) / 8;
    const strength = Math.min(MAX, 1 + Math.max(0, Math.min(t, 600) - 30) / 160 + Math.max(0, t - 600) / 280, own + 0.5); // never far above the Player's own Deck
    const pool = TW.starterDeck.concat(ARENAS.slice(0, arenaAt(s.trophies) + 1).flatMap((a) => a.cards));
    const about = RIVALS.filter((r) => r.from <= s.trophies && (!last || r.name !== last.name)), who = rematch && last ? last : about[Math.floor(random() * about.length)];
    const deck = TW.opponent.deck(random, pool, { likes: who.cards, limit: 3.9 + 0.8 * Math.min(1, t / 900) }), levels = {};
    for (const id of deck) levels[id] = Math.min(MAX, Math.floor(strength) + (random() < strength % 1 ? 1 : 0));
    return { skill, deck, levels, who, habit: who.habit };
  }
  const levels = (s) => Object.fromEntries(s.deck.map((id) => [id, s.cards[id].level]));

  let state = null, saving = true;
  function load() { let raw = null; try { raw = JSON.parse(localStorage.getItem(KEY)); } catch (e) {} return (state = repair(raw)); }
  function change(fn) { const out = fn(state); try { localStorage.setItem(KEY, JSON.stringify(state)); saving = true; } catch (e) { saving = false; } return out; }

  TW.progress = { ARENAS, MAX, MASTERY, RIVALS, rank, stars, fresh, repair, arena, arenaOf, need, canUpgrade, upgrade, chest, settle, rival, levels, load, change, loss: (s) => Math.min(LOSS[arena(s)], s.trophies - ARENAS[arena(s)].from), get saving() { return saving; }, get state() { return state || load(); } };
})();
