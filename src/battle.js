/* The rules of a Battle. No DOM, no drawing: the screen reads the state and drains `events`.
   The Battlefield is 18 x 32 tiles. Side 0 (Player) holds the bottom, side 1 (Opponent) the top. */
(function () {
  const TW = (window.Thornwall = window.Thornwall || {});
  const W = 18, H = 32, BANK_TOP = 15, BANK_BOT = 17;
  const BRIDGES = [3.5, 14.5], BRIDGE_HALF = 1.3;
  const DT = 1 / 30;
  const REGULATION = 180, OVERTIME = 120, DOUBLE_AT = 120;
  const ELIXIR_MAX = 10, ELIXIR_START = 5, ELIXIR_TIME = 2.8, DEPLOY_TIME = 1, SHOT_SPEED = 11;
  const PER_LEVEL = 1.07; // each Card Level adds 7% health and damage
  const SLOWED = 0.6, HASTE = 1.4, SONG = 1.25; // how fast a slowed or hastened fighter moves and strikes, or one near a Bard
  const WEAKENED = 0.65, BLOWN = 0.4; // the damage a cursed fighter still does; seconds a Gust carries a Troop
  const BIG = 8, LEFT_ALONE = 2; // the mass from which a Troop counts as big; seconds without a scratch before a Troll heals

  const TOWER = {
    side: { hp: 1400, dmg: 50, hitTime: 0.8, range: 6, r: 1.4 },
    king: { hp: 2400, dmg: 60, hitTime: 1, range: 5.5, r: 1.8 },
  };

  function rng(seed) {
    let a = seed >>> 0;
    return () => {
      a = (a + 0x6d2b79f5) | 0;
      let t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const dist = (a, b) => Math.hypot(a.x - b.x, a.y - b.y);
  const gap = (a, b) => dist(a, b) - a.r - b.r;
  const alive = (e) => e && e.hp > 0;
  const atLevel = (value, level) => Math.round(value * Math.pow(PER_LEVEL, (level || 1) - 1));

  const hasteTime = (c, level) => c.haste + 0.4 * ((level || 1) - 1); // a War Horn has no damage to raise, so it lasts longer

  /* `levels`: for each side, Card Levels by Card (1 where missing). Towers are as strong as the Deck's average Card. */
  function create({ seed = Date.now(), decks = [TW.starterDeck, TW.starterDeck], levels = [{}, {}] } = {}) {
    const m = {
      t: 0, phase: 'regulation', winner: null, reason: '', random: rng(seed), nextId: 1,
      entities: [], shots: [], spells: [], patches: [], births: [], events: [], sides: [],
    };
    for (let s = 0; s < 2; s++) {
      const cycle = decks[s].slice();
      for (let i = cycle.length - 1; i > 0; i--) {
        const j = Math.floor(m.random() * (i + 1));
        [cycle[i], cycle[j]] = [cycle[j], cycle[i]];
      }
      m.sides.push({ elixir: ELIXIR_START, hand: cycle.slice(0, 4), queue: cycle.slice(4), towersTaken: 0, levels: levels[s], towerLevel: decks[s].reduce((n, id) => n + (levels[s][id] || 1), 0) / decks[s].length });
      addTower(m, s, 'side', 3.5, 25.5);
      addTower(m, s, 'side', 14.5, 25.5);
      addTower(m, s, 'king', 9, 29);
    }
    return m;
  }

  function addTower(m, side, tower, x, y) {
    const d = TOWER[tower], level = m.sides[side].towerLevel;
    add(m, { side, kind: 'tower', tower, x, y: side ? H - y : y, r: d.r, hp: atLevel(d.hp, level), dmg: atLevel(d.dmg, level), hitTime: d.hitTime, range: d.range, sight: d.range, hitsAir: true, shot: 'bolt', asleep: tower === 'king', deploy: 0, speed: 0, mass: 1e9 });
  }

  function add(m, e) {
    Object.assign(e, { id: m.nextId++, maxHp: e.hp, px: e.x, py: e.y, cd: 0, target: null, scan: 0, slowUntil: -9, hasteUntil: -9, songUntil: -9, weakUntil: -9, swarmAt: -9, blown: 0, run: 0, moving: false, struck: -9, hurt: -9, face: e.side ? 1 : -1, heading: e.side ? Math.PI / 2 : -Math.PI / 2 });
    m.entities.push(e);
    return e;
  }

  const towersOf = (m, side) => m.entities.filter((e) => e.kind === 'tower' && e.side === side);
  const sideTowerUp = (m, side, x) => m.entities.some((e) => e.kind === 'tower' && e.tower === 'side' && e.side === side && alive(e) && (e.x < 9) === (x < 9));

  /* May `side` play this Card here? */
  function canPlace(m, side, cardId, x, y) {
    if (!(x >= 0 && x <= W && y >= 0 && y <= H)) return false;
    const c = TW.cards[cardId];
    if (c.type === 'spell') return true;
    const depth = side ? H - y : y; // seen from this side's own end: big = home
    const front = sideTowerUp(m, 1 - side, x) ? BANK_BOT : 11;
    if (depth < front + 0.2 || depth > H - 0.5) return false;
    if (depth < BANK_BOT + 0.2 && depth > BANK_TOP - 0.2) return false; // the river itself
    if (x < 0.5 || x > W - 0.5) return false;
    const room = c.type === 'building' ? c.r : 0.2;
    return !m.entities.some((e) => e.kind !== 'troop' && alive(e) && dist(e, { x, y }) < e.r + room);
  }

  function play(m, side, handIndex, x, y) {
    const s = m.sides[side], id = s.hand[handIndex], c = TW.cards[id], level = s.levels[id] || 1;
    if (m.phase === 'over' || !c) return { ok: false, why: 'over' };
    if (s.elixir < c.cost) return { ok: false, why: 'elixir' };
    if (!canPlace(m, side, id, x, y)) return { ok: false, why: 'place' };
    s.elixir -= c.cost;
    s.hand[handIndex] = s.queue.shift();
    s.queue.push(id);
    m.events.push({ type: 'play', side, card: id, x, y });
    if (c.type === 'spell') {
      m.spells.push({ side, card: id, level, x, y, radius: c.radius, left: c.delay, total: c.delay });
      return { ok: true };
    }
    field(m, side, c, level, c.count, x, y, DEPLOY_TIME);
    return { ok: true };
  }

  /* Put a Card's fighters (or Building) on the Battlefield. */
  function field(m, side, c, level, count, x, y, deploy) {
    for (let i = 0; i < count; i++) {
      const a = (i / count) * Math.PI * 2 + (count === 2 ? 0 : -Math.PI / 2), spread = count > 1 ? 0.5 + count * 0.08 : 0;
      add(m, {
        side, kind: c.type, card: c.id, level, x: clamp(x + Math.cos(a) * spread, 0.5, W - 0.5), y: clamp(y + Math.sin(a) * spread, 0.5, H - 0.5),
        r: c.r, hp: atLevel(c.hp, level), dmg: atLevel(c.dmg, level), hitTime: c.hitTime, range: c.range, sight: c.sight, speed: c.speed, mass: c.mass,
        air: c.air, hitsAir: c.hitsAir, buildingsOnly: c.buildingsOnly, shot: c.shot, splash: c.splash, slow: c.slow, around: c.around,
        charge: c.charge, big: c.big, keg: c.keg, regen: c.regen && atLevel(c.regen, level), heal: c.heal && Object.assign({}, c.heal, { hp: atLevel(c.heal.hp, level) }), healIn: 1, spawn: c.spawn, spawnIn: 1, life: c.life, deploy, first: i === 0,
        guard: c.guard, swarm: c.swarm, leaves: c.leaves, unload: c.unload, song: c.song, weaken: c.weaken, dive: c.dive,
      });
    }
  }

  /* Fighters that come out of another. They wait for the end of the step, so that whatever set them loose does not hit them too. */
  const release = (m, e, brood, count) => m.births.push({ side: e.side, card: brood.card, level: e.level, count, x: e.x, y: e.y + (e.side ? 1 : -1) * e.r });
  function born(m) {
    for (const b of m.births) { field(m, b.side, TW.cards[b.card], b.level, b.count, b.x, b.y, 0.3); m.events.push({ type: 'emerge', card: b.card, side: b.side, x: b.x, y: b.y }); }
    m.births.length = 0;
  }

  function hurt(m, t, amount, byShot) {
    if (!alive(t)) return;
    t.hp -= amount * (byShot && t.guard ? t.guard : 1);
    t.hurt = m.t;
    if (t.swarm && (m.t >= t.swarmAt || t.hp <= 0)) { t.swarmAt = m.t + t.swarm.every; release(m, t, t.swarm, t.swarm.count); }
    if (t.asleep) wake(m, t);
    if (t.hp > 0) return;
    t.hp = 0;
    m.events.push({ type: 'death', id: t.id, kind: t.kind, tower: t.tower, card: t.card, side: t.side, x: t.x, y: t.y, r: t.r });
    if (t.unload) release(m, t, t.unload, t.unload.early);
    if (t.leaves) { m.patches.push({ side: t.side, card: t.leaves.card, level: t.level, x: t.x, y: t.y, radius: t.leaves.radius, left: t.leaves.lasts, total: t.leaves.lasts, tick: 0 }); m.events.push({ type: 'grow', card: t.leaves.card, x: t.x, y: t.y }); }
    if (t.kind !== 'tower') return;
    const foe = m.sides[1 - t.side];
    if (t.tower === 'king') foe.towersTaken = 3;
    else {
      foe.towersTaken++;
      const king = towersOf(m, t.side).find((e) => e.tower === 'king');
      if (king && king.asleep) wake(m, king);
    }
  }
  function wake(m, king) {
    king.asleep = false;
    king.cd = 1;
    m.events.push({ type: 'wake', side: king.side, x: king.x, y: king.y });
  }

  const canHit = (e, t) => alive(t) && t.side !== e.side && t.deploy <= 0 && (!t.air || e.hitsAir) && (!e.buildingsOnly || t.kind !== 'troop');

  function acquire(m, e) {
    let best = null, bestD = Infinity;
    for (const t of m.entities) {
      if (!canHit(e, t)) continue;
      const d = gap(e, t);
      if (d <= e.sight && d < bestD) { best = t; bestD = d; }
    }
    if (best || e.kind !== 'troop') return best;
    for (const t of m.entities) { // nothing in sight: march on the nearest Tower
      if (t.kind !== 'tower' || !canHit(e, t)) continue;
      const d = dist(e, t);
      if (d < bestD) { best = t; bestD = d; }
    }
    return best;
  }

  /* Damage from `from` (a fighter or its shot) to every rival within `reach` of a point. */
  function burst(m, from, dmg, x, y, reach, byShot) {
    for (const t of m.entities) {
      if (t.side === from.side || !alive(t) || t.deploy > 0 || (t.air && !from.hitsAir) || Math.hypot(t.x - x, t.y - y) - t.r > reach) continue;
      hurt(m, t, dmg, byShot);
      if (from.slow) t.slowUntil = m.t + from.slow;
      if (from.weaken) t.weakUntil = m.t + from.weaken;
    }
  }
  const pace = (m, e) => (e.slowUntil > m.t ? SLOWED : 1) * (e.hasteUntil > m.t ? HASTE : e.songUntil > m.t ? SONG : 1);
  const power = (m, e) => e.dmg * (e.weakUntil > m.t ? WEAKENED : 1);
  const charging = (e) => !!e.charge && e.run >= e.charge;

  const zone = (y) => (y >= BANK_BOT ? 1 : y <= BANK_TOP ? -1 : 0);
  const onBridge = (x) => BRIDGES.find((b) => Math.abs(x - b) <= BRIDGE_HALF + 0.01);

  /* Where to walk right now to reach `t`: over a bridge if needed, and round any structure in the way. */
  function waypoint(m, e, t) {
    if (e.air) return t;
    const ze = zone(e.y), zt = zone(t.y);
    let goal = { x: t.x, y: t.y };
    if (zt === 0 && !onBridge(t.x)) { // a flyer over open water: shoot from the bank
      const home = ze || (e.y >= (BANK_TOP + BANK_BOT) / 2 ? 1 : -1), bank = home > 0 ? BANK_BOT + 0.3 : BANK_TOP - 0.3;
      goal = { x: ze ? t.x : e.x, y: bank };
    } else if (ze === 0) {
      const b = onBridge(e.x), same = zt === 0 && onBridge(t.x) === b;
      if (!same) {
        const down = zt === 0 ? t.y > e.y : zt > 0;
        goal = { x: e.x, y: down ? BANK_BOT + 0.3 : BANK_TOP - 0.3 };
      }
    } else if (ze !== zt) {
      const cost = (b) => Math.abs(e.x - b) + Math.abs(t.x - b);
      // once on its way to a bridge it stays with that one, or a target seen from only one of them would turn it round for ever
      const b = zt === 0 ? onBridge(t.x) || BRIDGES[0] : e.bridge || (cost(BRIDGES[0]) <= cost(BRIDGES[1]) ? BRIDGES[0] : BRIDGES[1]);
      if (zt !== 0) e.bridge = b;
      const x = clamp(e.x, b - BRIDGE_HALF + 0.3, b + BRIDGE_HALF - 0.3), bank = ze > 0 ? BANK_BOT : BANK_TOP;
      const lined = Math.abs(e.x - x) < 0.35;
      goal = { x, y: lined ? (ze > 0 ? BANK_TOP - 0.3 : BANK_BOT + 0.3) : bank + ze * 0.2 };
    }
    if (ze === 0 || ze === zt) e.bridge = 0;
    const dx = goal.x - e.x, dy = goal.y - e.y, len = Math.hypot(dx, dy);
    if (len < 0.01) return goal;
    const ux = dx / len, uy = dy / len;
    let first = null, firstAlong = Infinity;
    for (const o of m.entities) {
      if (o.kind === 'troop' || !alive(o) || o === t) continue;
      const ox = o.x - e.x, oy = o.y - e.y, along = ox * ux + oy * uy, across = ox * -uy + oy * ux;
      if (along <= 0 || along > Math.min(len, 3.5) || Math.abs(across) >= o.r + e.r) continue;
      if (along < firstAlong) { firstAlong = along; first = { o, across }; }
    }
    if (!first) return goal;
    // structures too close together to squeeze between count as one obstacle
    const block = [first.o];
    for (const q of block) for (const o of m.entities) if (o.kind !== 'troop' && alive(o) && o !== t && !block.includes(o) && gap(o, q) < 2 * e.r + 0.1) block.push(o);
    const way = (dir) => { // the point that clears the whole obstacle on one side
      let far = null, most = -Infinity;
      for (const o of block) { const out = ((o.x - e.x) * -uy + (o.y - e.y) * ux) * dir + o.r + e.r + 0.25; if (out > most) { most = out; far = o; } }
      const reach = far.r + e.r + 0.25, p = { x: far.x - uy * reach * dir, y: far.y + ux * reach * dir };
      if (p.x < e.r || p.x > W - e.r) most += 50;
      return { p, most };
    };
    const a = way(1), b = way(-1);
    if (Math.abs(a.most - b.most) < 0.3) return (9 - first.o.x) * -uy >= 0 ? a.p : b.p; // dead ahead: pass on the inside
    return a.most < b.most ? a.p : b.p;
  }

  function act(m, e) {
    if (e.blown > 0) { // carried by a Gust: it can do nothing else
      e.blown -= DT;
      e.y += (e.side ? -1 : 1) * e.gust * DT;
      e.moving = e.diving = false; e.run = 0; e.bridge = 0; e.target = null; e.scan = 0; e.cd = Math.max(e.cd, 0.3);
      if (e.deploy > 0) e.deploy -= DT;
      return;
    }
    if (e.deploy > 0) { e.deploy -= DT; return; }
    e.cd = Math.max(0, e.cd - DT * pace(m, e));
    e.moving = false;
    if (e.life) {
      e.hp -= (e.maxHp / e.life) * DT;
      if (e.hp <= 0) { e.hp = 1; hurt(m, e, 1); return; }
    }
    if (e.spawn) {
      e.spawnIn -= DT;
      if (e.spawnIn <= 0) { e.spawnIn = e.spawn.every; field(m, e.side, TW.cards[e.spawn.card], e.level, e.spawn.count, e.x, e.y + (e.side ? 1 : -1) * (e.r + 0.4), 0.4); }
      if (e.kind === 'building') return;
    }
    if (e.open) return; // a Siege Tower with its ramp down
    if (e.song) for (const t of m.entities) if (t !== e && !t.song && t.side === e.side && t.kind === 'troop' && gap(e, t) <= e.song) t.songUntil = m.t + 0.2;
    if (e.regen && e.hp < e.maxHp && m.t - e.hurt > LEFT_ALONE) {
      e.hp = Math.min(e.maxHp, e.hp + e.regen * DT);
      if ((e.healIn -= DT) <= 0) { e.healIn = 1; m.events.push({ type: 'mend', x: e.x, y: e.y }); }
    }
    if (e.heal && (e.healIn -= DT) <= 0) {
      e.healIn = e.heal.every;
      const sore = m.entities.filter((t) => t !== e && t.side === e.side && t.kind === 'troop' && alive(t) && t.hp < t.maxHp && gap(e, t) <= e.heal.reach);
      for (const t of sore) t.hp = Math.min(t.maxHp, t.hp + e.heal.hp);
      if (sore.length) m.events.push({ type: 'heal', x: e.x, y: e.y, r: e.r + e.heal.reach, on: sore.map((t) => ({ x: t.x, y: t.y })) });
    }
    if (e.asleep) return;
    e.scan -= DT;
    const t = e.target, inReach = canHit(e, t || {}) && gap(e, t) <= e.range;
    if (!inReach && (e.scan <= 0 || !canHit(e, t || {}))) {
      e.target = acquire(m, e);
      e.scan = 0.3;
    }
    const foe = e.target;
    if (!foe) return;
    if (gap(e, foe) <= e.range) {
      e.heading = Math.atan2(foe.y - e.y, foe.x - e.x);
      if (Math.abs(foe.x - e.x) > 0.1) e.face = foe.x > e.x ? 1 : -1;
      if (e.cd > 0) return;
      e.cd = e.hitTime;
      e.struck = m.t;
      if (e.keg) { // goes up with its own keg
        burst(m, e, power(m, e), e.x, e.y, e.r + e.keg);
        m.events.push({ type: 'blast', kind: 'keg', x: e.x, y: e.y, r: e.r + e.keg });
        hurt(m, e, e.hp);
        return;
      }
      if (e.unload) { // lets everyone out, then stands as cover until it falls apart
        release(m, e, e.unload, e.unload.count);
        e.open = true; e.life = (e.unload.stands * e.maxHp) / e.hp; e.unload = null; e.speed = 0; e.mass = 1e6;
        m.events.push({ type: 'unload', x: e.x, y: e.y });
        return;
      }
      if (e.shot) {
        m.shots.push({ side: e.side, kind: e.shot, x: e.x, y: e.y, px: e.x, py: e.y, target: foe, dmg: power(m, e), splash: e.splash, slow: e.slow, weaken: e.weaken, hitsAir: e.hitsAir });
        m.events.push({ type: 'shoot', kind: e.shot, x: e.x, y: e.y });
      } else {
        const rush = charging(e) || !!e.diving, strong = !!e.big && foe.mass >= BIG && foe.kind === 'troop';
        if (e.around) { burst(m, e, power(m, e), e.x, e.y, e.r + e.around); m.events.push({ type: 'spin', x: e.x, y: e.y, r: e.r + e.around }); }
        else hurt(m, foe, power(m, e) * (e.diving ? e.dive.power : rush ? 2 : 1) * (strong ? e.big : 1));
        m.events.push({ type: 'hit', by: e.card, on: foe.kind, x: foe.x, y: foe.y, heavy: e.dmg > 100 || rush || strong, strong });
      }
      e.run = 0; e.diving = false;
      return;
    }
    if (!e.speed) return;
    const g = waypoint(m, e, foe), dx = g.x - e.x, dy = g.y - e.y, len = Math.hypot(dx, dy);
    if (len < 0.001) return;
    if (e.dive) {
      const diving = e.run >= e.dive.after && gap(e, foe) <= e.dive.from;
      if (diving && !e.diving) m.events.push({ type: 'dive', x: e.x, y: e.y });
      e.diving = diving;
    }
    const slowed = e.slowUntil > m.t, step = Math.min(len, e.speed * (charging(e) ? 1.6 : e.diving ? 2.2 : 1) * pace(m, e) * DT);
    e.run = slowed ? 0 : e.run + step;
    e.heading = Math.atan2(dy, dx);
    e.x += (dx / len) * step;
    e.y += (dy / len) * step;
    e.moving = true;
    e.cd = Math.max(e.cd, 0.3); // a short wind-up after arriving
    if (Math.abs(dx / len) > 0.25) e.face = dx > 0 ? 1 : -1;
  }

  function separate(m) {
    const es = m.entities;
    for (let i = 0; i < es.length; i++) for (let j = i + 1; j < es.length; j++) {
      const a = es[i], b = es[j];
      if ((a.kind !== 'troop' && b.kind !== 'troop') || !!a.air !== !!b.air) continue;
      let dx = b.x - a.x, dy = b.y - a.y, d = Math.hypot(dx, dy);
      const over = a.r + b.r - d;
      if (over <= 0) continue;
      if (d < 0.001) { dx = 0.7; dy = 0.7; d = 1; }
      const fixed = a.kind !== 'troop' || b.kind !== 'troop', push = over * (fixed ? 1 : 0.4);
      const wa = a.kind !== 'troop' ? 0 : b.kind !== 'troop' ? 1 : b.mass / (a.mass + b.mass), wb = b.kind !== 'troop' ? 0 : 1 - wa;
      a.x -= (dx / d) * push * wa; a.y -= (dy / d) * push * wa;
      b.x += (dx / d) * push * wb; b.y += (dy / d) * push * wb;
      if (a.side === b.side && !fixed && a.moving !== b.moving) { // queued behind a friend who is busy striking: slip past
        const [q, k] = a.moving ? [a, -1] : [b, 1], slip = 0.6 * DT * k;
        q.x += (dy / d) * slip; q.y -= (dx / d) * slip;
      }
      if (a.side !== b.side && !fixed) { // rivals meeting head-on slide past each other, each to its own right
        const slip = 0.6 * DT;
        if (a.moving) { a.x -= (dy / d) * slip; a.y += (dx / d) * slip; }
        if (b.moving) { b.x += (dy / d) * slip; b.y -= (dx / d) * slip; }
      }
    }
    for (const e of es) {
      if (e.kind !== 'troop') continue;
      e.x = clamp(e.x, e.r, W - e.r);
      e.y = clamp(e.y, e.r, H - e.r);
      if (e.air || zone(e.y) !== 0 || onBridge(e.x) !== undefined) continue;
      const beside = BRIDGES.find((b) => Math.abs(e.x - b) < BRIDGE_HALF + 0.5);
      if (beside !== undefined) e.x = clamp(e.x, beside - BRIDGE_HALF, beside + BRIDGE_HALF); // clipped a corner: stay on
      else if (e.py >= BANK_BOT) e.y = BANK_BOT;
      else if (e.py <= BANK_TOP) e.y = BANK_TOP;
      else {
        const b = Math.abs(e.x - BRIDGES[0]) < Math.abs(e.x - BRIDGES[1]) ? BRIDGES[0] : BRIDGES[1];
        e.x = clamp(e.x, b - BRIDGE_HALF, b + BRIDGE_HALF);
      }
    }
  }

  const elixirRate = (m) => (m.t >= DOUBLE_AT ? 2 : 1);

  function step(m) {
    if (m.phase === 'over') return;
    const wasSingle = elixirRate(m) === 1;
    m.t += DT;
    if (wasSingle && elixirRate(m) === 2) m.events.push({ type: 'double' });
    for (const s of m.sides) s.elixir = Math.min(ELIXIR_MAX, s.elixir + (DT / ELIXIR_TIME) * elixirRate(m));

    for (const e of m.entities) { e.px = e.x; e.py = e.y; }
    for (const e of m.entities) if (alive(e)) act(m, e);
    for (const p of m.shots) {
      p.px = p.x; p.py = p.y;
      const d = dist(p, p.target), s = SHOT_SPEED * DT;
      if (d <= s + 0.2) {
        p.done = true;
        if (p.splash) { burst(m, p, p.dmg, p.target.x, p.target.y, p.splash, true); m.events.push({ type: 'blast', kind: p.kind, x: p.target.x, y: p.target.y, r: p.splash }); }
        else { hurt(m, p.target, p.dmg, true); m.events.push({ type: 'hit', on: p.target.kind, shot: true, heavy: p.kind === 'spear', x: p.target.x, y: p.target.y }); }
      }
      else { p.x += ((p.target.x - p.x) / d) * s; p.y += ((p.target.y - p.y) / d) * s; }
    }
    m.shots = m.shots.filter((p) => !p.done && (p.splash || alive(p.target))); // a splash shot still lands where its target fell
    for (const s of m.spells) {
      s.left -= DT;
      if (s.left > 0) continue;
      const c = TW.cards[s.card];
      if (c.lasts) { m.patches.push({ side: s.side, card: s.card, level: s.level, x: s.x, y: s.y, radius: c.radius, left: c.lasts, total: c.lasts, tick: 0 }); m.events.push({ type: 'grow', card: s.card, x: s.x, y: s.y }); continue; }
      if (c.haste) {
        for (const e of m.entities) if (e.side === s.side && e.kind === 'troop' && alive(e) && dist(e, s) <= s.radius + e.r) e.hasteUntil = m.t + hasteTime(c, s.level);
        m.events.push({ type: 'rally', x: s.x, y: s.y, radius: s.radius });
        continue;
      }
      for (const e of m.entities) if (e.side !== s.side && alive(e) && dist(e, s) <= s.radius + e.r) hurt(m, e, atLevel(e.kind === 'tower' ? c.towerDmg : c.dmg, s.level));
      if (c.push) for (const e of m.entities) if (e.side !== s.side && e.kind === 'troop' && alive(e) && !e.open && dist(e, s) <= s.radius + e.r) { e.blown = BLOWN; e.gust = (c.push * (e.mass >= BIG ? 0.5 : 1)) / BLOWN; }
      m.events.push({ type: 'spellHit', side: s.side, card: s.card, x: s.x, y: s.y, radius: s.radius });
    }
    m.spells = m.spells.filter((s) => s.left > 0);
    for (const s of m.patches) {
      const c = TW.cards[s.card], bite = (s.tick -= DT) <= 0;
      s.left -= DT;
      if (bite) s.tick += c.every;
      for (const e of m.entities) {
        if (e.side === s.side || !alive(e) || (e.air && c.groundOnly) || dist(e, s) > s.radius + e.r) continue;
        if (e.kind === 'troop') e.slowUntil = Math.max(e.slowUntil, m.t + 0.2);
        if (bite) hurt(m, e, atLevel(e.kind === 'tower' ? c.towerDmg : c.dmg, s.level));
      }
    }
    m.patches = m.patches.filter((s) => s.left > 0);
    m.entities = m.entities.filter((e) => alive(e));
    born(m);
    separate(m);
    judge(m);
  }

  function judge(m) {
    const [a, b] = m.sides.map((s) => s.towersTaken);
    const kings = [0, 1].map((s) => towersOf(m, s).some((e) => e.tower === 'king'));
    if (!kings[0] || !kings[1]) return finish(m, kings[0] ? 0 : kings[1] ? 1 : null, 'king');
    if (m.phase === 'regulation' && m.t >= REGULATION) {
      if (a !== b) return finish(m, a > b ? 0 : 1, 'towers');
      m.phase = 'overtime';
      m.events.push({ type: 'overtime' });
    } else if (m.phase === 'overtime') {
      if (a !== b) return finish(m, a > b ? 0 : 1, 'overtime');
      if (m.t >= REGULATION + OVERTIME) {
        const [x, y] = [0, 1].map((s) => Math.ceil(Math.min(...towersOf(m, s).map((e) => e.hp))));
        finish(m, x === y ? null : x > y ? 0 : 1, 'tiebreak');
      }
    }
  }
  const concede = (m, side) => { if (m.phase !== 'over') finish(m, 1 - side, 'quit'); };
  function finish(m, winner, reason) {
    m.phase = 'over';
    m.winner = winner;
    m.reason = reason;
    m.events.push({ type: 'over', winner, reason });
  }

  const extra = (m) => m.phase === 'overtime' || m.reason === 'overtime' || m.reason === 'tiebreak' || m.t > REGULATION + 1; // in or after Overtime
  const timeLeft = (m) => Math.max(0, (extra(m) ? REGULATION + OVERTIME : REGULATION) - m.t);

  /* Everything one side may fairly know, turned so that side always sits at the bottom. */
  function viewFor(m, side) {
    const fx = (x) => (side ? W - x : x), fy = (y) => (side ? H - y : y);
    return {
      t: m.t, elixir: m.sides[side].elixir, hand: m.sides[side].hand.slice(), rate: elixirRate(m),
      atLevel: (card, value) => atLevel(value, m.sides[side].levels[card]), // its own Cards' strength
      entities: m.entities.map((e) => ({ id: e.id, mine: e.side === side, kind: e.kind, tower: e.tower, card: e.card, x: fx(e.x), y: fy(e.y), hp: e.hp, maxHp: e.maxHp, air: !!e.air, buildingsOnly: !!e.buildingsOnly, speed: e.speed })),
      canPlace: (card, x, y) => canPlace(m, side, card, fx(x), fy(y)),
      toBattle: (x, y) => ({ x: fx(x), y: fy(y) }),
    };
  }

  TW.battle = { W, H, BANK_TOP, BANK_BOT, BRIDGES, BRIDGE_HALF, DT, ELIXIR_MAX, atLevel, hasteTime, charging, create, step, play, concede, canPlace, sideTowerUp, elixirRate, extra, timeLeft, viewFor, rng };
})();
