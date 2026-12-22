(function () {
  const TW = window.Thornwall, B = TW.battle;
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
  test('after overtime the weakest tower loses; equal is a draw', () => {
    let m = B.create({ seed: 9 }); m.t = 180; run(m, 0.1); tower(m, 0, 3.5).hp = 900; m.t = 299.9; run(m, 0.5); eq(m.winner, 1); eq(m.reason, 'tiebreak');
    m = B.create({ seed: 9 }); m.t = 180; run(m, 0.1); m.t = 299.9; run(m, 0.5); eq(m.phase, 'over'); eq(m.winner, null);
  });
  test('the opponent cannot see the rival hand or elixir', () => {
    const v = B.viewFor(B.create({ seed: 1 }), 1);
    eq(Object.keys(v).sort().join(), 'canPlace,elixir,entities,hand,rate,t,toBattle');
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
      const m = B.create({ seed: 300 + i }), me = beginner(700 + i), foe = TW.opponent.create({ level: 'easy', seed: 500 + i });
      while (m.phase === 'regulation' && !m.sides[0].towersTaken) {
        [me, foe.think].forEach((think, s) => { const p = think(B.viewFor(m, s)); if (p) B.play(m, s, p.hand, p.x, p.y); });
        B.step(m); m.events.length = 0;
      }
      if (m.sides[0].towersTaken) took++;
    }
    info('beginner v easy: tower within three minutes in ' + took + ' of 20');
    eq(took >= 12, true);
  });

  function duel(a, b, seed) {
    const m = B.create({ seed }), ops = [a, b].map((level, i) => TW.opponent.create({ level, seed: seed * 7 + i }));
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
    const he = series('hard', 'easy', 20), me = series('medium', 'easy', 20), hm = series('hard', 'medium', 20);
    eq(he.a >= 16, true); eq(me.a >= 13, true); eq(hm.a >= 12, true); eq(he.stuck + me.stuck + hm.stuck, 0);
  });
})();
