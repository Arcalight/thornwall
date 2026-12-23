(function () {
  const TW = window.Thornwall, B = TW.battle, C = TW.cards;
  const run = (m, s) => { for (let i = 0; i < Math.round(s / B.DT) && m.phase !== 'over'; i++) B.step(m); };
  const give = (m, side, id) => { m.sides[side].hand[0] = id; m.sides[side].elixir = 10; };
  const put = (m, side, id, x, y) => { give(m, side, id); return B.play(m, side, 0, x, y); };
  const tower = (m, side, x) => m.entities.find((e) => e.side === side && e.kind === 'tower' && e.x === x);
  const kill = (m, side, x) => { const t = tower(m, side, x); t.hp = 1; const s = { side: 1 - side, card: 'arrowrain', x: t.x, y: t.y, radius: 1, left: 0.01, total: 1 }; m.spells.push(s); B.step(m); };

  test('elixir starts at 5, refills one per 2.8 s, doubles in the last minute, stops at 10', () => {
    const m = B.create({ seed: 1 });
    run(m, 2.8); near(m.sides[0].elixir, 6, 0.05);
    m.sides[0].elixir = 0; m.t = 121; run(m, 2.8); near(m.sides[0].elixir, 2, 0.05);
    run(m, 40); eq(m.sides[0].elixir, 10);
  });
  test('a played card costs elixir, is replaced, and returns after four other plays', () => {
    const m = B.create({ seed: 2 }), s = m.sides[0], first = s.hand[0], next = s.queue[0];
    s.elixir = 10; eq(B.play(m, 0, 0, 9, 22).ok, true);
    eq(s.elixir, 10 - TW.cards[first].cost); eq(s.hand[0], next);
    for (let i = 0; i < 4; i++) { eq(s.hand.includes(first), false); s.elixir = 10; B.play(m, 0, 0, 2 + i * 3, 21); }
    eq(s.hand.includes(first), true);
  });
  test('cannot play without the elixir', () => {
    const m = B.create({ seed: 2 }); m.sides[0].hand[0] = 'bear'; m.sides[0].elixir = 4.9;
    eq(B.play(m, 0, 0, 9, 22).why, 'elixir');
  });
  test('troops go on your own half only; spells go anywhere', () => {
    const m = B.create({ seed: 3 });
    eq(B.canPlace(m, 0, 'knight', 3, 20), true); eq(B.canPlace(m, 0, 'knight', 3, 12), false);
    eq(B.canPlace(m, 0, 'knight', 3.5, 16), false); eq(B.canPlace(m, 0, 'knight', 9, 29), false);
    eq(B.canPlace(m, 1, 'knight', 3, 12), true); eq(B.canPlace(m, 1, 'knight', 3, 20), false);
    eq(B.canPlace(m, 0, 'arrowrain', 3, 5), true);
  });
  test('taking a side tower opens the pocket in that lane only and wakes the king', () => {
    const m = B.create({ seed: 3 }); kill(m, 1, 3.5);
    eq(B.canPlace(m, 0, 'knight', 3, 12), true); eq(B.canPlace(m, 0, 'knight', 15, 12), false);
    eq(B.canPlace(m, 0, 'knight', 3, 9), false); eq(tower(m, 1, 9).asleep, false); eq(tower(m, 0, 9).asleep, true);
  });
  test('an unanswered knight reaches a side tower by the bridge and damages it', () => {
    const m = B.create({ seed: 4 }); put(m, 0, 'knight', 6, 20);
    let wet = false;
    for (let i = 0; i < 30 * 25; i++) { B.step(m); for (const e of m.entities) if (e.kind === 'troop' && e.y > 15.01 && e.y < 16.99 && !B.BRIDGES.some((b) => Math.abs(e.x - b) <= 1.35)) wet = true; }
    eq(wet, false); eq(tower(m, 1, 3.5).hp < 1400, true);
  });
  test('the bear walks past troops to hit buildings', () => {
    const m = B.create({ seed: 5 }); put(m, 0, 'bear', 3.5, 18); put(m, 1, 'knight', 3.5, 13); run(m, 14);
    const k = m.entities.find((e) => e.card === 'knight'); eq(tower(m, 1, 3.5).hp < 1400, true); eq(k.hp > 0, true);
  });
  test('ground fighters cannot hit flyers', () => {
    const m = B.create({ seed: 6 }); put(m, 0, 'knight', 9, 18); put(m, 1, 'sparrows', 9, 14); run(m, 4);
    eq(m.entities.filter((e) => e.card === 'sparrows').length, 5);
  });
  test('arrow rain kills sparrows but only scratches towers', () => {
    const m = B.create({ seed: 7 }); put(m, 1, 'sparrows', 3.5, 8); put(m, 0, 'arrowrain', 3.5, 7.5); run(m, 1.1);
    eq(m.entities.filter((e) => e.card === 'sparrows').length, 0); eq(tower(m, 1, 3.5).hp, 1360);
  });
  test('the watchtower crumbles after 30 seconds', () => {
    const m = B.create({ seed: 8 }); put(m, 0, 'watchtower', 9, 21); run(m, 30); eq(m.entities.some((e) => e.kind === 'building'), true);
    run(m, 1.5); eq(m.entities.some((e) => e.kind === 'building'), false);
  });
  test('destroying the king wins at once', () => {
    const m = B.create({ seed: 9 }); kill(m, 1, 9); eq(m.phase, 'over'); eq(m.winner, 0); eq(m.sides[0].towersTaken, 3);
  });
  test('more towers at three minutes wins; level goes to overtime where the next tower wins', () => {
    let m = B.create({ seed: 9 }); kill(m, 1, 3.5); m.t = 179.9; run(m, 0.5); eq(m.winner, 0); eq(m.reason, 'towers');
    m = B.create({ seed: 9 }); m.t = 179.9; run(m, 0.5); eq(m.phase, 'overtime'); kill(m, 0, 14.5); eq(m.winner, 1); eq(m.reason, 'overtime');
  });
  test('the clock keeps its time when a battle ends', () => {
    const m = B.create({ seed: 9 }); run(m, 3); kill(m, 1, 9); eq(m.phase, 'over'); near(B.timeLeft(m), 177, 0.2);
    const n = B.create({ seed: 9 }); n.t = 179.9; run(n, 5); kill(n, 1, 3.5); eq(n.phase, 'over'); near(B.timeLeft(n), 115, 0.3);
  });
  test('after overtime the weakest tower loses; equal is a draw', () => {
    let m = B.create({ seed: 9 }); m.t = 180; run(m, 0.1); tower(m, 0, 3.5).hp = 900; m.t = 299.9; run(m, 0.5); eq(m.winner, 1); eq(m.reason, 'tiebreak');
    m = B.create({ seed: 9 }); m.t = 180; run(m, 0.1); m.t = 299.9; run(m, 0.5); eq(m.phase, 'over'); eq(m.winner, null);
  });
  test('the opponent cannot see the rival hand or elixir', () => {
    const v = B.viewFor(B.create({ seed: 1 }), 1);
    eq(Object.keys(v).sort().join(), 'atLevel,canPlace,elixir,entities,hand,rate,t,toBattle');
    eq(v.entities.find((e) => e.mine && e.tower === 'king').y, 29);
  });

  /* Someone new to the game: drops a random Card near an attacker, or at a random bridge once Elixir builds up. */
  function beginner(seed) {
    const r = B.rng(seed);
    let next = 2;
    return (v) => {
      if (v.t < next) return null;
      next = v.t + 3 * (0.6 + r() * 0.8);
      const can = v.hand.filter((id) => TW.cards[id].type === 'troop' && TW.cards[id].cost <= v.elixir), id = can[Math.floor(r() * can.length)];
      const foe = v.entities.find((e) => !e.mine && e.kind === 'troop' && e.y > 16);
      if (!id || (!foe && v.elixir < 7)) return null;
      const x = foe ? foe.x : B.BRIDGES[r() < 0.5 ? 0 : 1], y = foe ? Math.max(18, Math.min(24, foe.y + 2)) : 18;
      return { hand: v.hand.indexOf(id), x, y };
    };
  }
  test('a beginner usually destroys a tower on easy before time runs out', () => {
    let took = 0;
    for (let i = 0; i < 20; i++) {
      const m = B.create({ seed: 300 + i, decks: [TW.starterDeck, TW.opponent.deck(B.rng(i))] }), me = beginner(700 + i), foe = TW.opponent.create({ level: 'easy', seed: 500 + i });
      while (m.phase === 'regulation' && !m.sides[0].towersTaken) {
        [me, foe.think].forEach((think, s) => { const p = think(B.viewFor(m, s)); if (p) B.play(m, s, p.hand, p.x, p.y); });
        B.step(m); m.events.length = 0;
      }
      if (m.sides[0].towersTaken) took++;
    }
    info('beginner v easy: tower within three minutes in ' + took + ' of 20');
    eq(took >= 12, true);
  });

  const all = (m, id) => m.entities.filter((e) => e.card === id);
  test('the pool has 32 cards and the starter deck uses eight of them', () => {
    eq(TW.pool.length, 32); eq(TW.starterDeck.every((id) => TW.pool.includes(id)), true); eq(['rabbit', 'skeleton', 'bee', 'soldier'].some((id) => TW.pool.includes(id)), false);
  });
  test('the wizard blasts a whole group', () => {
    const m = B.create({ seed: 11 }); put(m, 0, 'wizard', 9, 18.5); put(m, 1, 'hedgehogs', 9, 14); run(m, 6);
    eq(all(m, 'hedgehogs').length, 0); eq(all(m, 'wizard').length, 1);
  });
  test('the boar rider hits twice as hard after a run-up', () => {
    const m = B.create({ seed: 12 }); put(m, 0, 'boar', 3.5, 18); const t = tower(m, 1, 3.5);
    while (t.hp === 1400 && m.t < 20) B.step(m);
    eq(t.hp, 1400 - 250); run(m, 1.7); eq(t.hp, 1400 - 375);
  });
  test('the owl slows what it hits', () => {
    const m = B.create({ seed: 13 }); put(m, 0, 'owl', 9, 18); put(m, 1, 'knight', 9, 14); run(m, 3.5);
    eq(all(m, 'knight')[0].slowUntil > m.t, true);
  });
  test('the badger hits everyone around it, but not flyers', () => {
    const m = B.create({ seed: 14 }); put(m, 0, 'badger', 3.5, 18); put(m, 1, 'hedgehogs', 3.5, 14); run(m, 5.5); eq(all(m, 'hedgehogs').length, 0);
    const n = B.create({ seed: 14 }); put(n, 0, 'badger', 9, 18); put(n, 1, 'sparrows', 9, 14); run(n, 4); eq(all(n, 'sparrows').length, 5);
  });
  test('the catapult outranges a side tower', () => {
    const m = B.create({ seed: 15 }); put(m, 0, 'catapult', 3.5, 18); run(m, 20);
    eq(tower(m, 1, 3.5).hp < 1400, true); eq(all(m, 'catapult')[0].hp, TW.cards.catapult.hp);
  });
  test('the fireball hits hard but is weaker on towers', () => {
    const m = B.create({ seed: 16 }); put(m, 1, 'knight', 3.5, 9); put(m, 0, 'fireball', 3.5, 8); run(m, 1.3);
    eq(all(m, 'knight')[0].hp, C.knight.hp - 330); eq(tower(m, 1, 3.5).hp, 1400 - 115);
  });
  test('the bramble patch slows and hurts ground troops only, then withers', () => {
    const m = B.create({ seed: 17 }); put(m, 1, 'knight', 9, 13); put(m, 1, 'owl', 9, 13); put(m, 0, 'bramble', 9, 13); run(m, 2);
    eq(all(m, 'knight')[0].hp < C.knight.hp, true); eq(all(m, 'knight')[0].slowUntil > m.t, true); eq(all(m, 'owl')[0].hp, 400);
    run(m, 5); eq(m.patches.length, 0);
  });
  test('the rabbit burrow sends out pairs until it crumbles', () => {
    const m = B.create({ seed: 18 }); put(m, 0, 'burrow', 9, 21); run(m, 2.5); eq(all(m, 'rabbit').length, 2); run(m, 5.5); eq(all(m, 'rabbit').length, 4);
    run(m, 30); eq(all(m, 'burrow').length, 0);
  });
  test('a bear is not trapped between a tower and a burrow', () => {
    const m = B.create({ seed: 19 }); put(m, 0, 'bear', 3.5, 28.5); put(m, 0, 'burrow', 6, 23); run(m, 20);
    eq(all(m, 'bear')[0].y < 20, true);
  });
  test('archers walk along the bank to reach a flyer over the river', () => {
    const m = B.create({ seed: 20 }); put(m, 0, 'archers', 3.5, 17.5); put(m, 1, 'owl', 9, 14); run(m, 1.1);
    const owl = all(m, 'owl')[0]; owl.speed = 0; owl.y = 16; owl.dmg = 0; run(m, 14); eq(owl.hp < 400, true);
  });
  test('pikemen hit big troops twice as hard', () => {
    const m = B.create({ seed: 21 }); put(m, 0, 'pikemen', 9, 18.5); put(m, 1, 'bear', 9, 14); run(m, 1.1);
    const [a, b] = all(m, 'pikemen'), bear = all(m, 'bear')[0]; b.hp = 0; bear.speed = 0; bear.x = a.x; bear.y = a.y - 1.5; while (bear.hp === C.bear.hp && m.t < 6) B.step(m); eq(bear.hp, C.bear.hp - 144);
  });
  test('gnome sappers blow up on a tower and hurt who stands by', () => {
    const m = B.create({ seed: 22 }); put(m, 0, 'sapper', 3.5, 18); const t = tower(m, 1, 3.5); run(m, 3); put(m, 1, 'knight', 3.5, 9); all(m, 'knight')[0].dmg = 0; run(m, 7);
    eq(all(m, 'sapper').length, 0); eq(t.hp <= 1400 - C.sapper.dmg, true); eq(m.entities.filter((e) => e.card === 'knight')[0].hp < C.knight.hp, true);
  });
  test('the druid heals friends, not itself, and never above full health', () => {
    const m = B.create({ seed: 23 }); put(m, 0, 'druid', 9, 24); put(m, 0, 'knight', 8, 24); run(m, 1.1);
    const k = all(m, 'knight')[0], d = all(m, 'druid')[0]; k.hp = 600; d.hp = 300; run(m, 2.2); eq(k.hp > 600, true); run(m, 3); eq(k.hp, C.knight.hp); eq(d.hp, 300);
  });
  test('the troll heals only when left alone', () => {
    const m = B.create({ seed: 24 }); put(m, 0, 'troll', 9, 27); run(m, 1.1); const t = all(m, 'troll')[0]; t.hp = 1000; t.hurt = m.t; run(m, 1.8); eq(t.hp, 1000); run(m, 1.2); eq(t.hp > 1040, true);
  });
  test('the necromancer raises skeletons and still walks and fights', () => {
    const m = B.create({ seed: 25 }); put(m, 0, 'necromancer', 9, 24); run(m, 2.5); eq(all(m, 'skeleton').length, 2); eq(all(m, 'necromancer')[0].y < 24, true); run(m, 6); eq(all(m, 'skeleton').length, 4);
  });
  test('the ballista strikes hard and the wyvern burns a group from the air', () => {
    const m = B.create({ seed: 26 }); put(m, 0, 'ballista', 9, 20); put(m, 1, 'knight', 9, 14); run(m, 2.2); eq(all(m, 'knight')[0].hp, C.knight.hp - 215);
    const n = B.create({ seed: 26 }); put(n, 0, 'wyvern', 9, 18.5); put(n, 1, 'hedgehogs', 9, 14); run(n, 7); eq(all(n, 'hedgehogs').length, 0); eq(all(n, 'wyvern')[0].hp, TW.cards.wyvern.hp);
  });
  test('the war horn speeds up friends only, for a while', () => {
    const go = (horn) => { const m = B.create({ seed: 27 }); put(m, 0, 'knight', 3.5, 20); put(m, 1, 'knight', 14.5, 12); run(m, 1.1); if (horn) put(m, 0, 'warhorn', 3.5, 20); run(m, 4.5); return all(m, 'knight').sort((a, b) => a.side - b.side).map((e) => (e.side ? e.y - 12 : 20 - e.y)); };
    const [a, b] = go(false), [c, d] = go(true); near(c / a, 1.35, 0.07); eq(d, b);
  });
  test('opponent decks hold eight different cards with a tower attacker and answers to flyers', () => {
    const r = B.rng(1);
    for (let i = 0; i < 50; i++) { const d = TW.opponent.deck(r); eq(new Set(d).size, 8); eq(d.some((id) => TW.cards[id].buildingsOnly), true); eq(d.filter((id) => TW.cards[id].hitsAir).length >= 2, true); }
  });

  /* Seeds come in pairs that share two Decks, so with the levels swapped each level plays both. */
  function duel(a, b, seed) {
    const r = B.rng(seed >> 1), m = B.create({ seed, decks: [TW.opponent.deck(r), TW.opponent.deck(r)] }), ops = [a, b].map((level, i) => TW.opponent.create({ level, seed: seed * 7 + i }));
    const still = new Map(); let stuck = 0, plays = 0, most = 0;
    while (m.phase !== 'over') {
      for (const s of [0, 1]) { const p = ops[s].think(B.viewFor(m, s)); if (p) { const r = B.play(m, s, p.hand, p.x, p.y); if (!r.ok) throw Error('illegal play: ' + r.why); plays++; } }
      B.step(m); m.events.length = 0; most = Math.max(most, m.entities.length);
      for (const e of m.entities) {
        if (e.kind !== 'troop') continue;
        if (!isFinite(e.x + e.y)) throw Error('lost troop');
        const p = still.get(e.id);
        const held = m.entities.some((o) => o.side !== e.side && o.kind === 'troop' && Math.hypot(o.x - e.x, o.y - e.y) < 3);
        if (!p || !e.moving || held || Math.hypot(p.x - e.x, p.y - e.y) > 0.4) still.set(e.id, { x: e.x, y: e.y, t: m.t });
        else if (m.t - p.t > 6) { stuck++; info('stuck ' + e.card + ' at ' + e.x.toFixed(1) + ',' + e.y.toFixed(1) + ' seed ' + seed); still.set(e.id, { x: e.x, y: e.y, t: m.t }); }
      }
    }
    return { winner: m.winner, reason: m.reason, t: m.t, stuck, plays, most };
  }
  function series(a, b, n) {
    const out = { a: 0, b: 0, draw: 0, stuck: 0, t: 0, plays: 0, most: 0, why: {} };
    for (let i = 0; i < n; i++) {
      const flip = i % 2, r = duel(flip ? b : a, flip ? a : b, 100 + i);
      out[r.winner === null ? 'draw' : (r.winner === 0) === !flip ? 'a' : 'b']++;
      out.stuck += r.stuck; out.t += r.t / n; out.plays += r.plays / n; out.most = Math.max(out.most, r.most); out.why[r.reason] = (out.why[r.reason] || 0) + 1;
    }
    info(a + ' v ' + b + ' ' + JSON.stringify(out));
    return out;
  }
  test('harder opponents beat easier ones and nobody gets stuck', () => {
    const he = series('hard', 'easy', 20), me = series('medium', 'easy', 20), hm = series('hard', 'medium', 60);
    eq(he.a >= 16, true); eq(me.a >= 13, true); eq(hm.a >= 34, true); eq(he.stuck + me.stuck + hm.stuck, 0);
  });

  test('shields halve what shots do, and only shots', () => {
    const m = B.create({ seed: 31 }); put(m, 1, 'shields', 9, 13); run(m, 1.1); const s = all(m, 'shields'); eq(s.length, 3);
    put(m, 0, 'ballista', 9, 19); run(m, 2.5); eq(s.some((e) => e.hp === 330 - 215 / 2), true);
    const n = B.create({ seed: 31 }); put(n, 1, 'shields', 9, 8); put(n, 0, 'arrowrain', 9, 8); run(n, 1.1); eq(all(n, 'shields').every((e) => e.hp === 330 - 115), true);
  });
  test('a beehive is quiet until it is hit, and what sets the bees loose does not hit them', () => {
    const m = B.create({ seed: 32 }); put(m, 1, 'beehive', 9, 10); run(m, 4); eq(all(m, 'bee').length, 0);
    put(m, 0, 'arrowrain', 9, 10); run(m, 1.1); eq(all(m, 'bee').length, 3); eq(all(m, 'bee').every((e) => e.hp === 24), true);
    const h = all(m, 'beehive')[0]; h.hp = 5; h.swarmAt = m.t + 9; run(m, 1.2); eq(all(m, 'beehive').length, 0); eq(all(m, 'bee').length, 6);
  });
  test('a gust blows rivals back towards their own side, big ones half as far, and stops at the river', () => {
    const m = B.create({ seed: 33 }); put(m, 1, 'knight', 7, 13); put(m, 1, 'bear', 11, 13); put(m, 0, 'knight', 9, 18); run(m, 1.1);
    const [mine, k, b] = [m.entities.find((e) => e.card === 'knight' && e.side === 0), m.entities.find((e) => e.card === 'knight' && e.side === 1), all(m, 'bear')[0]];
    k.x = 7; k.y = b.y = 13; b.x = 11; mine.x = 9; mine.y = 14; put(m, 0, 'gust', 9, 13); run(m, 0.4); const y = mine.y; run(m, 0.4);
    near(13 - k.y, 4, 1.2); near(13 - b.y, 2, 1.2); eq(k.hp, C.knight.hp - 30); eq(mine.hp, C.knight.hp); eq(Math.abs(mine.y - y) < 1.5, true);
    const n = B.create({ seed: 34 }); put(n, 1, 'knight', 9, 13); run(n, 1.1); const q = all(n, 'knight')[0]; q.y = q.py = 17.5; put(n, 0, 'gust', 9, 18); run(n, 0.9); eq(q.y >= B.BANK_BOT, true);
  });
  test('a treant leaves brambles where it falls', () => {
    const m = B.create({ seed: 35 }); put(m, 0, 'treant', 9, 22); run(m, 1.1); all(m, 'treant')[0].hp = 10; put(m, 1, 'arrowrain', 9, 22); run(m, 1.1);
    eq(all(m, 'treant').length, 0); eq(m.patches.length, 1); eq(m.patches[0].side, 0); run(m, 4.2); eq(m.patches.length, 0);
  });
  test('a siege tower lands four soldiers at a building, then falls apart', () => {
    const m = B.create({ seed: 36 }); put(m, 0, 'siegetower', 3.5, 18); let t = 0; while (!all(m, 'soldier').length && (t += 1) < 30) run(m, 1);
    eq(all(m, 'soldier').length, 4); eq(all(m, 'siegetower')[0].open, true); run(m, 9); eq(all(m, 'siegetower').length, 0); eq(tower(m, 1, 3.5) === undefined || tower(m, 1, 3.5).hp < 1000, true);
    const n = B.create({ seed: 37 }); put(n, 0, 'siegetower', 9, 24); run(n, 1.1); all(n, 'siegetower')[0].hp = 10; put(n, 1, 'arrowrain', 9, 24); run(n, 1.1); eq(all(n, 'soldier').length, 2);
  });
  test('a bard speeds up troops near it, but not itself or another bard', () => {
    const go = (bard) => { const m = B.create({ seed: 38 }); put(m, 0, 'knight', 3.5, 28); if (bard) { put(m, 0, 'bard', 3.5, 29.4); put(m, 0, 'bard', 4.5, 29.4); } run(m, 5); return { y: all(m, 'knight')[0].y, bards: all(m, 'bard') }; };
    const a = go(false), b = go(true); eq(b.y < a.y - 0.5, true); eq(b.bards.every((e) => e.songUntil < 0), true);
  });
  test('a hex toad makes its target hit more weakly for a while', () => {
    const m = B.create({ seed: 39 }); put(m, 0, 'hextoad', 9, 18.5); put(m, 1, 'knight', 9, 14.8); run(m, 1.8); const k = all(m, 'knight')[0]; eq(k.weakUntil > m.t, true);
    all(m, 'hextoad')[0].hp = 0.1; const f = B.create({ seed: 39 }); put(f, 0, 'bear', 9, 20); put(f, 1, 'knight', 9, 14.6); run(f, 1.1);
    const [b, e] = [all(f, 'bear')[0], all(f, 'knight')[0]]; e.x = b.x; e.y = b.y - 1.5; e.weakUntil = f.t + 9; e.cd = 0; run(f, 0.2); eq(b.hp, C.bear.hp - C.knight.dmg * 0.65);
  });
  test('a griffin rider dives after a run-up and its first blow is far heavier', () => {
    const m = B.create({ seed: 40 }); put(m, 0, 'griffin', 3.5, 20); const t = tower(m, 1, 3.5); let first = 0; for (let i = 0; i < 900 && !first; i++) { B.step(m); if (t.hp < 1400) first = 1400 - t.hp; }
    near(first, C.griffin.dmg * 2.2, 0.5); const at = t.hp; run(m, 1.7); eq(at - t.hp, C.griffin.dmg);
  });
})();
