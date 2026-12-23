/* The computer Opponent. It only ever sees a view from battle.viewFor: its own Hand and Elixir plus
   what is on the Battlefield. In that view its home is always the bottom (large y). */
(function () {
  const TW = (window.Thornwall = window.Thornwall || {});
  /* `line`: how close attackers may come before it defends (its Towers help near home). `alarm`: Elixir worth of
     danger it lets the Towers handle alone. `thrift`: how good a target a Spell needs.
     `pushes`: how often, when it could back up an attack under way with a second wave, it does.
     `notice` is the chance of ever reacting to a given enemy fighter; the rest walk by unanswered. */
  const LEVELS = {
    easy: { think: 2.4, react: 2.2, notice: 0.4, slip: 0.4, attackAt: 9.5, line: 13.5, alarm: 0.9, thrift: 1, spells: false, pushes: 0 },
    medium: { think: 1.7, react: 1.5, notice: 0.8, slip: 0.2, attackAt: 8.5, line: 13.5, alarm: 0.9, thrift: 1, spells: true, pushes: 1 },
    hard: { think: 0.55, react: 0.45, notice: 1, slip: 0, attackAt: 9, line: 18.5, alarm: 1.6, thrift: 1.8, spells: true, pushes: 1 },
  };
  LEVELS.easy.simple = true;
  /* Skill 0 is easy, 1 medium, 2 hard; in between, every habit is blended. */
  function blend(skill) {
    const [a, b, k] = skill < 1 ? [LEVELS.easy, LEVELS.medium, skill] : [LEVELS.medium, LEVELS.hard, Math.min(1, skill - 1)], out = {};
    for (const key in b) out[key] = typeof b[key] === 'number' ? a[key] + (b[key] - a[key]) * k : k < 0.5 ? a[key] : b[key];
    out.simple = skill < 0.5;
    out.pushes = Math.pow(Math.max(0, Math.min(1, (skill - 0.2) / 0.9)), 2); // second waves come in bit by bit: all at once they were a wall
    return out;
  }
  const SPELL_BAR = { arrowrain: 1.9, fireball: 3, bramble: 2.2, warhorn: 5.5, gust: 2 }; // Elixir worth of Troops a Spell should catch (its own, for the War Horn)
  const SIEGE = ['bear', 'boar', 'catapult', 'sapper', 'siegetower']; // Cards that go for Towers
  const LANES = [3.5, 14.5];
  const laneOf = (x) => (x < 9 ? 0 : 1);
  const worth = (e) => { const c = TW.cards[e.card]; return (c.cost / c.count) * (0.4 + 0.6 * (e.hp / e.maxHp)); };
  const sum = (a) => a.reduce((n, e) => n + worth(e), 0);

  function create({ level = 'medium', skill, seed = 1, habit = {} } = {}) {
    const L = Object.assign({}, skill === undefined ? LEVELS[level] : blend(skill)), rand = TW.battle.rng(seed), seen = new Map();
    L.attackAt = Math.min(9.7, L.attackAt + (habit.attackAt || 0)); // eager or patient
    let next = 1.5 + rand(), opening = rand() < 0.5; // half the time it plays something light straight away

    function think(v) {
      for (const e of v.entities) if (!e.mine && e.kind !== 'tower' && !seen.has(e.id)) seen.set(e.id, L.notice < 1 && rand() >= L.notice ? Infinity : v.t);
      if (v.t < next) return null;
      next = v.t + L.think * (0.7 + rand() * 0.6);
      const foes = v.entities.filter((e) => !e.mine && e.kind !== 'tower' && v.t - seen.get(e.id) >= L.react);
      const mine = v.entities.filter((e) => e.mine && e.kind !== 'tower');
      const plan = (L.spells && (spell(v, foes) || rally(v, mine))) || defend(v, foes, mine) || attack(v, foes, mine);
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

    /* The War Horn, for a good crowd of its own that is about to reach a Tower. */
    function rally(v, mine) {
      if (!ready(v).includes('warhorn')) return null;
      const c = TW.cards.warhorn, near = (f) => mine.filter((e) => e.kind === 'troop' && Math.hypot(e.x - f.x, e.y - f.y) <= c.radius);
      const lead = mine.filter((e) => e.kind === 'troop' && e.y < 15 && e.y > 5).sort((a, b) => sum(near(b)) - sum(near(a)))[0];
      return lead && sum(near(lead)) >= SPELL_BAR.warhorn ? { card: 'warhorn', x: lead.x, y: lead.y } : null;
    }

    function spell(v, foes) {
      const have = ready(v).filter((id) => TW.cards[id].type === 'spell' && !TW.cards[id].haste);
      for (const id of have) {
        const c = TW.cards[id], tower = v.entities.find((e) => !e.mine && e.kind === 'tower' && e.hp <= v.atLevel(id, c.towerDmg));
        if (tower && !c.lasts) return { card: id, x: tower.x, y: tower.y };
      }
      let best = null, bestGain = 0;
      for (const id of have) {
        const c = TW.cards[id], dmg = v.atLevel(id, c.dmg), total = c.lasts ? dmg * (c.lasts / c.every) * 0.7 : dmg;
        const gain = (e) => c.push ? (e.y > 19 ? worth(e) * 0.5 : 0) : worth(e) * Math.min(1, total / e.hp) * (c.lasts && e.hp > total ? 1.6 : 1); // slowing is worth something too
        const troops = foes.filter((e) => e.kind === 'troop' && !(c.groundOnly && e.air) && (!c.lasts || e.y > 15) && (c.lasts || c.push || e.hp <= dmg * 1.6));
        for (const f of troops) {
          const near = troops.filter((e) => Math.hypot(e.x - f.x, e.y - f.y) <= c.radius - 0.3), value = near.reduce((n, e) => n + gain(e), 0) - SPELL_BAR[id] * L.thrift;
          if (value >= bestGain) { bestGain = value; best = { id, near }; }
        }
      }
      if (!best) return null;
      const near = best.near, mid = (k) => near.reduce((n, e) => n + e[k], 0) / near.length;
      const lead = mid('y') < 20 ? Math.min(1.5, mid('speed')) * TW.cards[best.id].delay : 0;
      return { card: best.id, x: mid('x'), y: mid('y') + lead };
    }

    function defend(v, foes, mine) {
      const near = foes.filter((e) => e.kind === 'troop' && e.y > L.line);
      let lane = -1, worst = L.alarm;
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
      if (card === 'beehive') return { card, x: lane ? 11 : 7, y: 20.5 };
      if (card === 'ballista') return { card, x: lane ? 10.4 : 7.6, y: 22.5 };
      if (card === 'burrow') return { card, x: lane ? 11.5 : 6.5, y: 23 };
      const inward = lane ? -1 : 1;
      if (TW.cards[card].shot) return { card, x: main.x + inward * 2, y: Math.min(29, Math.max(20, main.y + 4)) };
      return { card, x: main.x + inward * 0.5, y: Math.min(29, Math.max(17.6, main.y + 1.6)) };
    }

    function counter(id, foe, many) {
      const c = TW.cards[id];
      if (foe.air) return c.hitsAir ? { archers: 4, wizard: 4, owl: 3.4, watchtower: 2.5, sparrows: 2.4, wyvern: 3.4, ballista: foe.maxHp > 300 ? 3.2 : 1, necromancer: 2.8, druid: 2.2, griffin: 3.6, hextoad: 2.6, bard: 1.8 }[id] || 1 : -9;
      if (SIEGE.includes(id)) return -9;
      if (foe.buildingsOnly) return { fox: 4.6, hedgehogs: 3.4, sparrows: 3.6, watchtower: 3.6, knight: 2.4, archers: 2.6, badger: 2.8, wizard: 2.6, owl: 3, burrow: 2.6, pikemen: foe.maxHp > 700 ? 5 : 2.4, ballista: foe.maxHp > 700 ? 4.4 : 1.4, troll: 2.6, wyvern: 3.4, necromancer: 3.4, druid: 1.8, griffin: 3.8, hextoad: 2, bard: 1.2, treant: 2.6, shields: 2.8, beehive: 3 }[id] || 1;
      if (many >= 3) return { knight: 3, sparrows: 3, watchtower: 2.4, archers: 2.4, hedgehogs: 1.6, fox: 1.2, badger: 4.4, wizard: 4.2, owl: 3, burrow: 1.8, pikemen: 2.4, ballista: 0.8, troll: 2.6, wyvern: 4.4, necromancer: 2.6, druid: 1.6, griffin: 2, hextoad: 3.6, bard: 1.2, treant: 2.8, shields: 3, beehive: 2.6 }[id] || 1;
      if (['archers', 'wizard', 'druid', 'necromancer', 'hextoad', 'bard'].includes(foe.card)) return { knight: 3.2, hedgehogs: 2.6, fox: 2.8, sparrows: 1, archers: 2, badger: 3, wizard: 2.6, owl: 2.4, burrow: 1.4, pikemen: 2.6, ballista: 2, troll: 2.2, wyvern: 3.4, necromancer: 2.4, druid: 1.8, griffin: 3.2, hextoad: 2.2, bard: 1.2, treant: 2.2, shields: 4, beehive: 1.6 }[id] || 1;
      return { sparrows: 3, knight: 2.9, fox: 3, archers: 2.8, hedgehogs: 2.2, watchtower: 2.4, badger: 2.8, wizard: 2.6, owl: 2.8, burrow: 1.6, pikemen: foe.card === 'troll' ? 5 : 3, ballista: foe.maxHp > 700 ? 3.8 : 2, troll: 2.8, wyvern: 3.2, necromancer: 3, druid: 1.8, griffin: 3.6, hextoad: 3.2, bard: 1.4, treant: 2.9, shields: 3, beehive: 2.6 }[id] || 1;
    }

    function attack(v, foes, mine) {
      const options = ready(v).filter((id) => TW.cards[id].type === 'troop');
      if (!options.length) return null;
      const pick = (order) => (rand() < L.slip ? options[Math.floor(rand() * options.length)] : order.find((id) => options.includes(id)));
      if (rand() < L.pushes) { // back up a sturdy Troop once it nears the river
        const lead = mine.filter((e) => e.kind === 'troop' && e.maxHp > 400 && e.y < 20.5 && e.hp > e.maxHp * 0.3).sort((a, b) => b.maxHp - a.maxHp)[0];
        const party = lead ? mine.filter((e) => Math.hypot(e.x - lead.x, e.y - lead.y) < 7) : [];
        const card = lead && sum(party) < 13 && pick(lead.buildingsOnly ? ['wizard', 'wyvern', 'bard', 'griffin', 'necromancer', 'fox', 'hextoad', 'druid', 'owl', 'archers', 'pikemen', 'shields', 'badger', 'knight', 'sparrows', 'hedgehogs'] : ['druid', 'bard', 'wizard', 'wyvern', 'hextoad', 'necromancer', 'archers', 'owl', 'pikemen', 'sparrows', 'fox', 'hedgehogs']);
        if (card) return { card, x: lead.x, y: Math.max(17.6, lead.y + (TW.cards[card].shot ? 3 : 1.8)) };
      }
      if (opening && v.t > 2.5) {
        opening = false;
        const light = options.filter((id) => TW.cards[id].cost <= 4 && !SIEGE.includes(id));
        if (v.t < 9 && light.length) return { card: light[Math.floor(rand() * light.length)], x: LANES[Math.floor(rand() * 2)], y: L.simple ? 20 : 24 };
      }
      if (v.elixir < (v.rate > 1 ? L.attackAt - 1 : L.attackAt)) return null;
      const towers = [0, 1].map((l) => v.entities.find((e) => !e.mine && e.tower === 'side' && laneOf(e.x) === l));
      const weak = (t) => (t ? t.hp : 5000);
      let lane = weak(towers[0]) === weak(towers[1]) ? Math.floor(rand() * 2) : weak(towers[0]) < weak(towers[1]) ? 0 : 1;
      if (L.simple) lane = Math.floor(rand() * 2);
      const easy = L.simple;
      if (ready(v).includes('burrow')) return { card: 'burrow', x: lane ? 12 : 6, y: 23 };
      if (options.includes('bear')) return { card: 'bear', x: LANES[lane], y: easy ? 19 : v.rate > 1 ? 23 : 28.5 };
      if (options.includes('siegetower')) return { card: 'siegetower', x: LANES[lane], y: easy ? 19 : 22 };
      if (options.includes('treant')) return { card: 'treant', x: LANES[lane], y: easy ? 19 : v.rate > 1 ? 23 : 28.5 };
      if (options.includes('troll')) return { card: 'troll', x: LANES[lane], y: easy ? 19 : v.rate > 1 ? 23 : 28.5 };
      if (options.includes('griffin')) return { card: 'griffin', x: LANES[lane], y: 21 };
      if (options.includes('boar')) return { card: 'boar', x: LANES[lane], y: 19.5 };
      if (options.includes('catapult')) return { card: 'catapult', x: LANES[lane], y: 19 };
      if (options.includes('sapper')) return { card: 'sapper', x: LANES[lane], y: 18 };
      if (!easy && v.elixir < 9.5) return null; // nothing for Towers in Hand: wait, then cycle something from the back
      const card = pick(easy ? ['knight', 'shields', 'wyvern', 'pikemen', 'badger', 'necromancer', 'hextoad', 'druid', 'fox', 'hedgehogs', 'archers', 'owl', 'wizard', 'sparrows', 'bard'] : ['necromancer', 'archers', 'druid', 'shields', 'hextoad', 'knight', 'pikemen', 'badger', 'wyvern', 'owl', 'fox', 'wizard', 'hedgehogs', 'sparrows', 'bard']);
      return card && { card, x: LANES[lane], y: easy ? 18 : 27 };
    }

    return { think };
  }

  /* A fair, varied Deck: something for Towers, answers to flyers, and no heavier than `limit` on average. `likes`: Cards to build it round. */
  function deck(rand, pool = TW.pool, { likes = [], limit = 4.1 } = {}) {
    for (let tries = 0; ; tries++) {
      const rest = pool.slice(), d = [], keep = likes.filter((id) => pool.includes(id));
      while (keep.length > Math.max(0, 5 - Math.floor(tries / 60))) keep.splice(Math.floor(rand() * keep.length), 1); // give way if nothing fits round them
      for (const id of keep) d.push(rest.splice(rest.indexOf(id), 1)[0]);
      while (d.length < 8) d.push(rest.splice(Math.floor(rand() * rest.length), 1)[0]);
      const count = (f) => d.filter((id) => f(TW.cards[id], id)).length, cost = d.reduce((n, id) => n + TW.cards[id].cost, 0) / 8;
      const spells = count((c) => c.type === 'spell'), siege = count((c, id) => SIEGE.includes(id));
      if (siege >= 1 && siege <= 2 && spells >= 1 && spells <= 2 && count((c) => c.hitsAir) >= 2 && count((c) => c.type === 'building') <= 1 && cost <= limit) return d;
    }
  }

  TW.opponent = { create, deck, blend, levels: Object.keys(LEVELS) };
})();
