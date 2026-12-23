(function () {
  const TW = window.Thornwall, P = TW.progress, B = TW.battle;
  const win = (s, r) => P.settle(s, 'win', r || Math.random, 1);

  test('a win adds trophies and opens a chest with gold, copies and a new card', () => {
    const s = P.fresh(), out = win(s, B.rng(1));
    eq(s.trophies, 30); eq(out.chest.unlocked, 'wizard'); eq(s.cards.wizard.level, 1); eq(s.gold, out.chest.gold); eq(out.chest.copies.length, 3);
    for (const { id, count } of out.chest.copies) eq(s.cards[id].copies, count);
  });
  test('a loss costs a few trophies, still gives gold, and never leaves an arena', () => {
    const s = P.fresh(); s.trophies = s.best = 155;
    eq(P.settle(s, 'loss', Math.random).trophies, -5); eq(s.trophies, 150); eq(s.gold > 0, true); eq(P.arena(s), 1);
    eq(P.settle(s, 'loss', Math.random).trophies, 0); eq(P.settle(s, 'draw', Math.random).trophies, 0);
  });
  test('every card can be unlocked, only from its own arena on', () => {
    const s = P.fresh(), r = B.rng(3); let arenas = 0;
    for (let i = 0; i < 50; i++) { const out = win(s, r); if (out.arena) arenas++; if (out.chest.unlocked) eq(P.arenaOf(out.chest.unlocked) <= P.arena(s), true); }
    eq(arenas, 5); eq(Object.keys(s.cards).length, 32);
  });
  test('every card has a rarity, and rarer ones need and give fewer copies', () => {
    for (const id of TW.pool) eq(TW.rarities.filter((r) => r.cards.includes(id)).length, 1);
    for (let l = 1; l < P.MAX; l++) { const n = ['knight', 'bear', 'wizard', 'troll'].map((id) => P.need(id, l).copies); eq(n.every((x, i) => x >= 1 && (!i || x <= n[i - 1])), true); }
    const s = P.fresh(), r = B.rng(4), seen = {}, got = {}; s.deck = TW.pool.slice(); for (const id of TW.pool) s.cards[id] = { level: 1, copies: 0, wins: 0 };
    for (let i = 0; i < 1500; i++) for (const { id, count } of P.chest(s, r).copies) { const k = TW.cards[id].rarity.id, n = TW.cards[id].rarity.cards.length; seen[k] = (seen[k] || 0) + 1 / n; got[k] = (got[k] || 0) + count / n; }
    eq(seen.common > seen.rare && seen.rare > seen.heroic && seen.heroic > seen.fabled * 1.3, true); near(got.fabled / got.common, 0.2, 0.07);
  });
  test('beyond the last arena every 100 trophies bring a rank and a grand chest', () => {
    const s = P.fresh(), r = B.rng(9); s.trophies = s.best = 1170; eq(P.rank(1099), null); eq(P.rank(1170).next, 'Torchbearer');
    const out = win(s, r); eq(out.rank, 'Torchbearer'); eq(out.chest.grand, true); eq(P.settle(s, 'loss', r).rank, null); eq(win(s, r).rank, null);
    eq(P.rank(1800).name, 'Thornlord 2'); eq(P.rank(1700).name, 'Thornlord');
  });
  test('winning with a card ten times earns its first star and gold', () => {
    const s = P.fresh(), r = B.rng(9); for (let i = 0; i < 9; i++) eq(win(s, r).mastery.length, 0);
    const out = win(s, r); eq(out.mastery.length, 8); eq(P.stars(s, 'bear'), 1); eq(P.stars(s, 'wizard'), 0);
  });
  test('rivals bring cards they like, and a loss offers the same one again', () => {
    const s = P.fresh(), r = B.rng(10); s.trophies = s.best = 1200;
    for (let i = 0; i < 60; i++) { const f = P.rival(s, r); eq(f.who.cards.filter((id) => f.deck.includes(id)).length >= 2, true); eq(P.rival(s, r, f.who, true).who, f.who); eq(P.rival(s, r, f.who).who === f.who, false); }
    for (const who of P.RIVALS) eq(who.cards.every((id) => TW.pool.includes(id) && (P.arenaOf(id) < 0 || P.ARENAS[P.arenaOf(id)].from <= who.from)), true);
  });
  test('an upgrade takes copies and gold, and stops at the top level', () => {
    const s = P.fresh(); eq(P.upgrade(s, 'bear'), false); eq(P.upgrade(s, 'owl'), false);
    s.gold = 20; s.cards.bear.copies = 2; eq(P.upgrade(s, 'bear'), true); eq(s.cards.bear.level, 2); eq(s.cards.bear.copies, 1); eq(s.gold, 0);
    s.gold = 1e6; s.cards.bear.copies = 1e4; while (P.upgrade(s, 'bear')); eq(s.cards.bear.level, P.MAX);
  });
  test('with every card at the top level a chest gives gold only', () => {
    const s = P.fresh(); for (const id of TW.pool) s.cards[id] = { level: P.MAX, copies: 0 };
    const out = P.chest(s, Math.random); eq(out.copies.length, 0); eq(out.gold > 100, true);
  });
  test('the opponent is never far above the level of your own deck', () => {
    const s = P.fresh(), r = B.rng(8); s.trophies = s.best = 1200;
    for (let i = 0; i < 20; i++) eq(Object.values(P.rival(s, r).levels).every((l) => l <= 2), true);
  });
  test('rivals get better bit by bit, with no sudden jump', () => {
    const s = P.fresh(), r = B.rng(12), at = (t) => { s.trophies = s.best = t; return P.rival(s, r).skill; };
    for (let t = 0; t < 1500; t += 10) eq(at(t + 10) >= at(t) && at(t + 10) - at(t) < 0.04, true);
    const push = (k) => TW.opponent.blend(k).pushes; eq(push(0), 0); eq(push(0.51) - push(0.49) < 0.03, true); eq(push(2), 1);
  });
  test('an unopened chest and new cards are remembered', () => {
    const s = P.fresh(); win(s, B.rng(2)); const t = P.repair(JSON.parse(JSON.stringify(s)));
    eq(t.fresh.join(), 'wizard'); eq(t.unopened.chest.unlocked, 'wizard'); eq(P.repair({ unopened: { chest: { copies: [{ id: 'dragon' }] } } }).unopened, null);
  });
  test('damaged or missing saves still load', () => {
    for (const raw of [null, 5, 'x', [], {}, { trophies: 'NaN', cards: 7, deck: [1] }, { trophies: -4, cards: { bear: { level: 99 }, dragon: {} }, deck: ['bear', 'bear'] }]) {
      const s = P.repair(raw); eq(s.deck.length, 8); eq(s.cards.bear.wins, 0); eq(s.trophies, 0); eq(s.deck.every((id) => s.cards[id].level >= 1 && s.cards[id].level <= P.MAX), true); eq('dragon' in s.cards, false);
    }
    const s = P.fresh(); win(s); eq(JSON.stringify(P.repair(JSON.parse(JSON.stringify(s)))), JSON.stringify(s));
  });
  test('the opponent grows with trophies and only uses cards of the arenas so far', () => {
    const s = P.fresh(), r = B.rng(5), at = (t) => { s.trophies = s.best = t; for (const id of s.deck) s.cards[id].level = t > 1000 ? P.MAX : 1; return P.rival(s, r); };
    const a = at(0), z = at(5000), mean = (o) => Object.values(o.levels).reduce((n, l) => n + l, 0) / 8;
    eq(a.skill, 0); eq(mean(a), 1); eq(z.skill, 2); eq(mean(z), P.MAX);
    for (let i = 0; i < 30; i++) eq(at(100).deck.every((id) => P.arenaOf(id) <= 0), true);
  });
  test('the opponent eases off after losses in a row, until the next win', () => {
    const s = P.fresh(), r = B.rng(6); s.trophies = s.best = 400; const before = P.rival(s, r).skill;
    P.settle(s, 'loss', r); P.settle(s, 'loss', r); P.settle(s, 'loss', r); eq(P.rival(s, r).skill < before - 0.2, true);
    win(s, r); eq(s.losses, 0);
  });
  test('card levels strengthen cards, spells, rabbits and towers', () => {
    const levels = Object.fromEntries(TW.pool.map((id) => [id, 3])), m = B.create({ seed: 1, levels: [levels, {}] });
    const give = (side, id, x, y) => { m.sides[side].hand[0] = id; m.sides[side].elixir = 10; eq(B.play(m, side, 0, x, y).ok, true); };
    const up = (v) => Math.round(v * 1.07 * 1.07), towers = (side) => m.entities.find((e) => e.side === side && e.tower === 'side');
    eq(towers(0).hp, up(1400)); eq(towers(1).hp, 1400);
    give(0, 'knight', 9, 20); give(1, 'knight', 9, 12); give(0, 'burrow', 9, 24);
    const [mine, theirs] = m.entities.filter((e) => e.card === 'knight'); eq(mine.hp, up(TW.cards.knight.hp)); eq(mine.dmg, up(TW.cards.knight.dmg)); eq(theirs.hp, TW.cards.knight.hp);
    give(0, 'fireball', 14.5, 6.5); for (let i = 0; i < 80; i++) B.step(m);
    eq(m.entities.find((e) => e.side === 1 && e.x === 14.5 && e.kind === 'tower').hp, 1400 - up(115)); eq(m.entities.find((e) => e.card === 'rabbit').hp, up(70));
  });
})();
