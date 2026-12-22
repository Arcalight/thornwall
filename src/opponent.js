/* The computer Opponent. It only ever sees a view from battle.viewFor: its own Hand and Elixir plus
   what is on the Battlefield. In that view its home is always the bottom (large y). */
(function () {
  const TW = (window.Thornwall = window.Thornwall || {});
  /* `notice` is the chance of ever reacting to a given enemy fighter; the rest walk by unanswered. */
  const LEVELS = {
    easy: { think: 2.4, react: 2.2, notice: 0.4, slip: 0.4, attackAt: 9.5, spells: false, pushes: false },
    medium: { think: 1.3, react: 1.1, notice: 1, slip: 0.12, attackAt: 8, spells: true, pushes: true },
    hard: { think: 0.55, react: 0.45, notice: 1, slip: 0, attackAt: 7, spells: true, pushes: true },
  };
  const LANES = [3.5, 14.5];
  const laneOf = (x) => (x < 9 ? 0 : 1);
  const worth = (e) => { const c = TW.cards[e.card]; return (c.cost / c.count) * (0.4 + 0.6 * (e.hp / e.maxHp)); };
  const sum = (a) => a.reduce((n, e) => n + worth(e), 0);

  function create({ level = 'medium', seed = 1 } = {}) {
    const L = LEVELS[level], rand = TW.battle.rng(seed), seen = new Map();
    let next = 1.5 + rand();

    function think(v) {
      for (const e of v.entities) if (!e.mine && e.kind !== 'tower' && !seen.has(e.id)) seen.set(e.id, L.notice < 1 && rand() >= L.notice ? Infinity : v.t);
      if (v.t < next) return null;
      next = v.t + L.think * (0.7 + rand() * 0.6);
      const foes = v.entities.filter((e) => !e.mine && e.kind !== 'tower' && v.t - seen.get(e.id) >= L.react);
      const mine = v.entities.filter((e) => e.mine && e.kind !== 'tower');
      const plan = (L.spells && spell(v, foes)) || defend(v, foes, mine) || attack(v, foes, mine);
      if (!plan) return null;
      const hand = v.hand.indexOf(plan.card), spot = settle(v, plan);
      return hand < 0 || !spot ? null : Object.assign({ hand }, v.toBattle(spot.x, spot.y));
    }

    const ready = (v) => v.hand.filter((id) => TW.cards[id].cost <= v.elixir);

    function settle(v, p) { // nearest legal spot to the one we wanted
      for (let ring = 0; ring < 7; ring++) for (let i = 0; i < 8; i++) {
        const a = (i / 8) * Math.PI * 2, x = Math.max(0.6, Math.min(17.4, p.x + Math.cos(a) * ring * 0.7)), y = p.y + Math.sin(a) * ring * 0.7;
        if (v.canPlace(p.card, x, y)) return { x, y };
      }
      return null;
    }

    function spell(v, foes) {
      if (!ready(v).includes('arrowrain')) return null;
      const c = TW.cards.arrowrain;
      const tower = v.entities.find((e) => !e.mine && e.kind === 'tower' && e.hp <= c.towerDmg);
      if (tower) return { card: 'arrowrain', x: tower.x, y: tower.y };
      const troops = foes.filter((e) => e.kind === 'troop' && e.hp <= c.dmg);
      let best = null, bestValue = 1.9;
      for (const f of troops) {
        const near = troops.filter((e) => Math.hypot(e.x - f.x, e.y - f.y) <= c.radius - 0.3), value = sum(near);
        if (value >= bestValue) { bestValue = value; best = near; }
      }
      if (!best) return null;
      const mid = (k) => best.reduce((n, e) => n + e[k], 0) / best.length;
      const lead = mid('y') < 20 ? Math.min(1.5, mid('speed')) : 0;
      return { card: 'arrowrain', x: mid('x'), y: mid('y') + lead };
    }

    function defend(v, foes, mine) {
      const near = foes.filter((e) => e.kind === 'troop' && e.y > 13.5);
      let lane = -1, worst = 0.9;
      for (const l of [0, 1]) {
        const danger = sum(near.filter((e) => laneOf(e.x) === l)) - 0.9 * sum(mine.filter((e) => laneOf(e.x) === l && e.y > 14 || e.kind === 'building'));
        if (danger > worst) { worst = danger; lane = l; }
      }
      if (lane < 0) return null;
      const threats = near.filter((e) => laneOf(e.x) === lane).sort((a, b) => worth(b) - worth(a)), main = threats[0];
      const options = ready(v).filter((id) => TW.cards[id].type !== 'spell');
      if (!options.length) return null;
      let card = options[Math.floor(rand() * options.length)];
      if (rand() >= L.slip) {
        const ranked = options.map((id) => [counter(id, main, threats.length) - 0.2 * TW.cards[id].cost, id]).sort((a, b) => b[0] - a[0]);
        if (ranked[0][0] < 0) return null;
        card = ranked[0][1];
      }
      if (card === 'watchtower') return { card, x: lane ? 10.2 : 7.8, y: 21.5 };
      const inward = lane ? -1 : 1;
      if (card === 'archers') return { card, x: main.x + inward * 2, y: Math.min(29, Math.max(20, main.y + 4)) };
      return { card, x: main.x + inward * 0.5, y: Math.min(29, Math.max(17.6, main.y + 1.6)) };
    }

    function counter(id, foe, many) {
      const c = TW.cards[id];
      if (foe.air) return c.hitsAir ? { archers: 4, watchtower: 2.5, sparrows: 2.4 }[id] || 1 : -9;
      if (id === 'bear') return -9;
      if (foe.buildingsOnly) return { fox: 4.6, hedgehogs: 3.4, sparrows: 3.6, watchtower: 3.6, knight: 2.4, archers: 2.6 }[id] || 1;
      if (many >= 3) return { knight: 3, sparrows: 3, watchtower: 2.4, archers: 2.4, hedgehogs: 1.6, fox: 1.2 }[id] || 1;
      if (foe.card === 'archers') return { knight: 3.2, hedgehogs: 2.6, fox: 2.8, sparrows: 1, archers: 2 }[id] || 1;
      return { sparrows: 3, knight: 2.9, fox: 3, archers: 2.8, hedgehogs: 2.2, watchtower: 2.4 }[id] || 1;
    }

    function attack(v, foes, mine) {
      const options = ready(v).filter((id) => TW.cards[id].type === 'troop');
      if (!options.length) return null;
      const pick = (order) => (rand() < L.slip ? options[Math.floor(rand() * options.length)] : order.find((id) => options.includes(id)));
      if (L.pushes) { // back up a sturdy Troop once it nears the river
        const lead = mine.filter((e) => e.kind === 'troop' && e.maxHp > 400 && e.y < 20.5 && e.hp > e.maxHp * 0.3).sort((a, b) => b.maxHp - a.maxHp)[0];
        const party = lead ? mine.filter((e) => Math.hypot(e.x - lead.x, e.y - lead.y) < 7) : [];
        const card = lead && sum(party) < 13 && pick(lead.buildingsOnly ? ['fox', 'archers', 'knight', 'sparrows', 'hedgehogs'] : ['archers', 'sparrows', 'fox', 'hedgehogs']);
        if (card) return { card, x: lead.x, y: Math.max(17.6, lead.y + (card === 'archers' ? 3 : 1.8)) };
      }
      if (v.elixir < (v.rate > 1 ? L.attackAt - 1 : L.attackAt)) return null;
      const towers = [0, 1].map((l) => v.entities.find((e) => !e.mine && e.tower === 'side' && laneOf(e.x) === l));
      const weak = (t) => (t ? t.hp : 5000);
      let lane = weak(towers[0]) === weak(towers[1]) ? Math.floor(rand() * 2) : weak(towers[0]) < weak(towers[1]) ? 0 : 1;
      if (level === 'easy') lane = Math.floor(rand() * 2);
      if (options.includes('bear')) return { card: 'bear', x: LANES[lane], y: level === 'easy' ? 19 : v.rate > 1 ? 23 : 28.5 };
      if (level !== 'easy' && v.elixir < 9.5) return null; // no Bear in Hand: wait, then cycle something from the back
      const card = pick(level === 'easy' ? ['knight', 'fox', 'hedgehogs', 'archers', 'sparrows'] : ['archers', 'knight', 'fox', 'hedgehogs', 'sparrows']);
      return card && { card, x: LANES[lane], y: level === 'easy' ? 18 : 27 };
    }

    return { think };
  }

  TW.opponent = { create, levels: Object.keys(LEVELS) };
})();
