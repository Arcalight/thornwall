/* Draws a Battle: ground, Towers, Troops, shots, effects and the placement preview. */
(function () {
  const TW = (window.Thornwall = window.Thornwall || {});
  const { W, H, BANK_BOT } = TW.battle, { TEAM, INK } = TW.art;
  const HEIGHTS = { bear: 2.6, boar: 2.4, wizard: 2.4, burrow: 1.75, owl: 3.4, troll: 2.6, druid: 2.5, necromancer: 2.5, sapper: 1.9, ballista: 2.1, wyvern: 3.3, skeleton: 1.5, shields: 2.1, beehive: 2.3, bee: 2.3, treant: 2.9, siegetower: 3.2, soldier: 1.9, bard: 2.6, hextoad: 2.1, griffin: 3.6 }; // where the health bar goes, in tiles above the feet
  const canvas = document.getElementById('field'), c = canvas.getContext('2d');
  const backdrop = document.createElement('canvas');
  const v = { tx: 20, ty: 16, left: 0, top: 0, x: (t) => v.left + t * v.tx, y: (t) => v.top + t * v.ty };
  let dpr = 1, later = [], fx = [], shake = 0, banner = null, clock = 0, frameTime = 0, arena = 'meadow';

  function layout() {
    dpr = Math.min(window.devicePixelRatio || 1, 2.5);
    const w = innerWidth, h = innerHeight, bottom = document.getElementById('panel').getBoundingClientRect().top;
    const head = document.getElementById('hud').getBoundingClientRect().top, room = bottom - head;
    for (const k of [canvas, backdrop]) { k.width = Math.round(w * dpr); k.height = Math.round(h * dpr); }
    v.tx = Math.min(w / (W + 0.5), room / ((H + 2.6) * 0.72));
    v.ty = Math.min(v.tx * 0.9, room / (H + 2.6));
    v.left = (w - W * v.tx) / 2;
    v.top = head + (room - (H + 2.6) * v.ty) / 2 + 2.1 * v.ty; // headroom for the far King Tower
    const b = backdrop.getContext('2d');
    b.setTransform(dpr, 0, 0, dpr, 0, 0);
    TW.art.ground(b, v, w, h, arena);
  }

  const toTile = (px, py) => ({ x: (px - v.left) / v.tx, y: (py - v.top) / v.ty });
  const puff = (x, y, n, color, power, size) => { for (let i = 0; i < n; i++) { const a = Math.random() * 7, s = power * (0.4 + Math.random()); fx.push({ kind: 'bit', x, y, vx: Math.cos(a) * s, vy: Math.sin(a) * s * 0.7 - power * 0.5, life: 0.35 + Math.random() * 0.4, age: 0, color, size: size * (0.6 + Math.random() * 0.7) }); } };

  function react(e) {
    if (e.type === 'hit') { puff(e.x, e.y - 0.5, e.heavy ? 6 : 2, '#fff6cf', e.heavy ? 3 : 2, 0.13); if (e.strong) puff(e.x, e.y - 0.7, 10, '#ffc02e', 4.5, 0.19); }
    else if (e.type === 'play' && TW.cards[e.card].type !== 'spell') puff(e.x, e.y, 9, '#e9dcb0', 2.6, 0.24);
    else if (e.type === 'death') {
      if (e.kind === 'tower') {
        fx.push({ kind: 'falling', x: e.x, y: e.y, side: e.side, tower: e.tower, lean: e.x < 9 ? -1 : 1, age: 0, life: 0.75 });
        for (let k = 1; k < (e.tower === 'king' ? 5 : 3); k++) later.push({ in: k * 0.28, fn: () => { puff(e.x + (Math.random() - 0.5) * 2, e.y - Math.random() * 2, 20, k % 2 ? '#e9dcb0' : '#b8b3c6', 4, 0.42); puff(e.x, e.y - 0.6, 8, TEAM[e.side].main, 5, 0.26); shake = Math.max(shake, 0.25); } });
        if (e.tower === 'side') say(e.side ? 'Tower destroyed!' : 'You lost a tower!');
      }
      if (e.kind === 'troop') puff(e.x, e.y - 0.4, 7, '#ffffff', 2.2, 0.22);
      else { puff(e.x, e.y - 0.8, e.kind === 'tower' ? 40 : 16, '#b8b3c6', 5, 0.34); puff(e.x, e.y - 0.8, 14, TEAM[e.side].main, 5, 0.26); }
      if (e.kind === 'tower') { shake = 0.5; fx.push({ kind: 'rubble', x: e.x, y: e.y, age: 0, life: 1e9 }); }
    } else if (e.type === 'blast') {
      const [color, n] = { spark: ['#ffb13d', 10], frost: ['#c9f4ff', 8], rock: ['#b8b3c6', 12], flame: ['#ff8a35', 11], keg: ['#ff8a35', 22], hex: ['#d45cff', 9] }[e.kind];
      if (e.kind === 'keg') { shake = Math.max(shake, 0.18); puff(e.x, e.y - 0.4, 12, '#6b6678', 4, 0.36); }
      puff(e.x, e.y - 0.4, n, color, e.kind === 'keg' ? 5 : 3, 0.2); fx.push({ kind: 'ring', x: e.x, y: e.y, r: e.r, age: 0, life: 0.25 });
    } else if (e.type === 'spin') fx.push({ kind: 'ring', x: e.x, y: e.y, r: e.r, age: 0, life: 0.25 });
    else if (e.type === 'heal') { fx.push({ kind: 'ring', x: e.x, y: e.y, r: e.r, age: 0, life: 0.4, color: '#a8f06a' }); for (const t of e.on) fx.push({ kind: 'plus', x: t.x, y: t.y - 1, age: 0, life: 0.7 }); }
    else if (e.type === 'mend') fx.push({ kind: 'plus', x: e.x + (Math.random() - 0.5) * 0.8, y: e.y - 1.8, age: 0, life: 0.9 });
    else if (e.type === 'rally') { for (const k of [1, 0.65, 0.3]) fx.push({ kind: 'ring', x: e.x, y: e.y, r: e.radius * k, age: 0, life: 0.55, color: '#ffd34a' }); puff(e.x, e.y - 0.5, 16, '#ffd34a', 4, 0.2); }
    else if (e.type === 'grow') puff(e.x, e.y, 16, '#6fbf4b', 4, 0.2);
    else if (e.type === 'spellHit' && e.card === 'fireball') {
      shake = Math.max(shake, 0.2); fx.push({ kind: 'ring', x: e.x, y: e.y, r: e.radius, age: 0, life: 0.35 });
      puff(e.x, e.y - 0.4, 22, '#ff8a35', 5, 0.36); puff(e.x, e.y - 0.4, 12, '#ffe27a', 4, 0.28);
    }
    else if (e.type === 'emerge') puff(e.x, e.y - 0.6, e.card === 'bee' ? 7 : 12, e.card === 'bee' ? '#ffc02e' : '#e9dcb0', 2.6, e.card === 'bee' ? 0.13 : 0.24);
    else if (e.type === 'unload') { shake = Math.max(shake, 0.12); puff(e.x, e.y - 0.3, 14, '#e9dcb0', 3.4, 0.28); }
    else if (e.type === 'dive') puff(e.x, e.y - 1.4, 8, '#ffffff', 2.4, 0.16);
    else if (e.type === 'spellHit' && e.card === 'gust') {
      fx.push({ kind: 'ring', x: e.x, y: e.y, r: e.radius, age: 0, life: 0.35, color: '#d9f3ff' });
      for (let i = 0; i < 14; i++) { const a = Math.random() * 7, r = Math.sqrt(Math.random()) * e.radius; fx.push({ kind: 'streak', x: e.x + Math.cos(a) * r, y: e.y + Math.sin(a) * r, up: e.side ? 1 : -1, age: -Math.random() * 0.15, life: 0.45 }); }
      puff(e.x, e.y, 9, '#7cc043', 5, 0.15);
    } else if (e.type === 'spellHit') {
      fx.push({ kind: 'ring', x: e.x, y: e.y, r: e.radius, age: 0, life: 0.35 });
      for (let i = 0; i < 26; i++) { const a = Math.random() * 7, r = Math.sqrt(Math.random()) * e.radius; fx.push({ kind: 'stuck', x: e.x + Math.cos(a) * r, y: e.y + Math.sin(a) * r, age: 0, life: 0.7 + Math.random() * 0.4 }); }
    } else if (e.type === 'over') say(e.winner === 0 ? 'Victory!' : e.winner === 1 ? 'Defeat' : 'Draw', '', 9);
    else if (e.type === 'double') say('Double Elixir!');
    else if (e.type === 'overtime') say('Overtime!', 'Next tower wins');
    else if (e.type === 'quiet') banner = null;
    else if (e.type === 'say') say(e.text, e.small, e.face ? 2.8 : 2.2, e.face);
  }
  const say = (text, small = '', life = 2.2, face = null) => { banner = { text, small, face, life: /^\d$/.test(text) ? 0.95 : life, age: 0 }; };
  function reset(where) { arena = where || arena; fx = []; later = []; shake = 0; banner = null; }

  const shadow = (x, y, r, a) => { c.fillStyle = 'rgba(30,50,25,' + (a || 0.28) + ')'; c.beginPath(); c.ellipse(v.x(x), v.y(y), r * v.tx, r * v.tx * 0.55, 0, 0, 7); c.fill(); };

  function bar(x, y, w, frac, side, label, struck) {
    if (struck) { c.fillStyle = '#fff'; c.beginPath(); c.roundRect(x - w / 2 - 4, y - 4, w + 8, 15, 6); c.fill(); }
    const h = label ? 7 : w < v.tx * 0.9 ? 3 : 5;
    c.fillStyle = INK; c.beginPath(); c.roundRect(x - w / 2 - 1.5, y - 1.5, w + 3, h + 3, 3); c.fill();
    c.fillStyle = TEAM[side].main; c.beginPath(); c.roundRect(x - w / 2, y, Math.max(1, w * frac), h, 2); c.fill();
    if (!label) return;
    c.font = '800 ' + Math.max(10, v.tx * 0.55) + 'px ui-rounded, system-ui'; c.textAlign = 'center';
    c.lineWidth = 3; c.strokeStyle = INK; c.strokeText(label, x, y + h - 0.5); c.fillStyle = '#fff'; c.fillText(label, x, y + h - 0.5);
  }

  function thing(e, k, m) {
    const x = e.px + (e.x - e.px) * k, y = e.py + (e.y - e.py) * k, sx = v.x(x), sy = v.y(y);
    const flash = m.phase !== 'over' && m.t - e.hurt < 0.09;
    if (e.kind === 'tower') {
      shadow(x, y + 0.3, e.r * 1.1);
      if (!rendered(e, e.tower + 'tower', sx, sy, m, e.tower === 'king' ? 0.92 : 1, flash)) TW.art.tower(c, e, sx, sy + v.ty * 0.5, v.tx, clock);
      wear(e, sx, sy, e.hp / e.maxHp);
      return;
    }
    if (e.dive) { const to = e.diving || m.t - e.struck < 0.25 ? 1 : 0; swoop.set(e, (swoop.get(e) || 0) + (to - (swoop.get(e) || 0)) * Math.min(1, frameTime * 7)); }
    const lift = e.air ? (1.5 + Math.sin(clock * 5 + e.id) * 0.12) * (1 - 0.6 * (swoop.get(e) || 0)) : 0, landing = e.deploy > 0 ? e.deploy : 0;
    shadow(x, y, e.r * 1.1, e.air ? 0.18 : 0.28);
    if (e.kind === 'troop' && !e.air) { c.strokeStyle = TEAM[e.side].main; c.lineWidth = 2; c.globalAlpha = 0.8; c.beginPath(); c.ellipse(sx, sy, e.r * v.tx * 1.05, e.r * v.tx * 0.55, 0, 0, 7); c.stroke(); c.globalAlpha = 1; }
    if (landing) {
      if (e.first) { c.strokeStyle = '#fff'; c.lineWidth = 3; c.beginPath(); c.arc(sx, sy - v.tx * 2.3, 6, -Math.PI / 2, -Math.PI / 2 + (1 - landing) * Math.PI * 2); c.stroke(); } // one ring a Card
      c.globalAlpha = 0.65;
    }
    const drop = Math.max(0, landing - 0.8) * 10;
    if (!rendered(e, e.card, sx, sy - (lift + drop) * v.tx, m, 1, flash)) TW.art.figure(c, e.card, sx, sy - (lift + drop) * v.tx, v.tx, { side: e.side, face: e.face, time: clock + e.id, step: e.moving ? clock * 9 * Math.max(0.8, e.speed) + e.id : 0, swing: e.open ? 1 : Math.max(0, 1 - (m.t - e.struck) / 0.3) });
    c.globalAlpha = 1;
    if (e.kind === 'troop' && e.slowUntil > m.t) { c.strokeStyle = '#c9f4ff'; c.lineWidth = 2.5; c.setLineDash([4, 4]); c.beginPath(); c.ellipse(sx, sy, e.r * v.tx * 1.35, e.r * v.tx * 0.75, 0, 0, 7); c.stroke(); c.setLineDash([]); }
    if (e.weakUntil > m.t && e.deploy <= 0) { for (const d of [0, 0.33, 0.67]) { const q = (clock * 0.9 + d) % 1, a = d * 19 + e.id; c.globalAlpha = 0.85 * (1 - q); c.fillStyle = '#d45cff'; c.strokeStyle = INK; c.lineWidth = 1.2; c.beginPath(); c.arc(sx + Math.cos(a) * (e.r + 0.1) * v.tx, sy - (0.4 + lift + q * 1.2) * v.tx, 0.13 * v.tx, 0, 7); c.fill(); c.stroke(); } c.globalAlpha = 1; }
    if (e.song && e.deploy <= 0) { const q = (clock * 0.7) % 1; c.globalAlpha = 0.5 * (1 - q); c.strokeStyle = '#ffd34a'; c.lineWidth = 2; c.beginPath(); c.ellipse(sx, sy, (e.r + e.song * q) * v.tx, (e.r + e.song * q) * v.ty, 0, 0, 7); c.stroke(); c.globalAlpha = 1; note(sx + (0.5 + Math.sin(clock * 3) * 0.2) * v.tx, sy - (1.7 + q * 1.1) * v.tx, 1 - q); }
    if (e.songUntil > m.t && e.hasteUntil <= m.t) note(sx + Math.sin(clock * 4 + e.id) * 0.2 * v.tx, sy - (HEIGHTS[e.card] || 2) * v.tx - 6, 0.9);
    if (e.hasteUntil > m.t) { c.strokeStyle = '#ffd34a'; c.lineWidth = 2.5; for (const d of [0, 0.5]) { const q = (clock * 1.6 + d) % 1, w = (e.r + 0.15) * v.tx, up = sy - q * v.tx * 1.3; c.globalAlpha = 1 - q; c.beginPath(); c.moveTo(sx - w, up + w * 0.5); c.lineTo(sx, up - w * 0.1); c.lineTo(sx + w, up + w * 0.5); c.stroke(); } c.globalAlpha = 1; }
    if (TW.battle.charging(e)) { c.strokeStyle = 'rgba(255,255,255,.8)'; c.lineWidth = 2; for (const d of [-0.4, 0, 0.4]) { c.beginPath(); c.moveTo(sx + d * v.tx, sy + (e.side ? -1 : 1) * v.ty * 0.7); c.lineTo(sx + d * v.tx, sy + (e.side ? -1 : 1) * v.ty * 1.6); c.stroke(); } }
  }

  function note(x, y, alpha) {
    const t = v.tx * 0.3;
    c.save(); c.globalAlpha = alpha; c.lineCap = 'round';
    for (const [color, w] of [[INK, 3], ['#ffd34a', 0]]) { c.strokeStyle = c.fillStyle = color; c.lineWidth = v.tx * 0.07 + w; c.beginPath(); c.moveTo(x + t * 0.42, y); c.lineTo(x + t * 0.42, y - t * 1.6); c.lineTo(x + t, y - t * 1.25); c.stroke(); c.beginPath(); c.ellipse(x, y, t * 0.42 + w / 2, t * 0.32 + w / 2, -0.3, 0, 7); c.fill(); }
    c.restore();
  }

  /* Cracks from 60% health down, more from 30%, where it also smokes and burns. */
  const CRACKS = [[[-0.75, -1.35], [-0.5, -1.05], [-0.68, -0.8], [-0.42, -0.45]], [[0.8, -0.9], [0.55, -0.7], [0.68, -0.4], [0.5, -0.1]], [[0.15, -1.4], [0.35, -1.15], [0.2, -0.95]], [[-0.9, -0.5], [-0.7, -0.3], [-0.8, 0]]];
  function wear(e, x, y, health) {
    if (health > 0.6) return;
    const t = v.tx, bad = health < 0.3, wide = e.tower === 'king' ? 1.25 : 1;
    c.lineCap = c.lineJoin = 'round';
    for (const line of CRACKS.slice(0, bad ? 4 : 2)) for (const [color, w, off] of [['rgba(255,255,255,.45)', 0.05, 0.05], ['#3a2c48', 0.075, 0]]) {
      c.strokeStyle = color; c.lineWidth = w * t; c.beginPath(); line.forEach(([a, b], i) => c[i ? 'lineTo' : 'moveTo'](x + (a * wide + off) * t, y + (b + off) * t)); c.stroke();
    }
    if (!bad) return;
    for (const [a, b, s] of [[-0.7, -1.55, 1], [0.75, -1.2, 0.8]]) { // little fires, flickering
      for (const [color, size] of [['#ff7a1a', 0.3], ['#ffe27a', 0.16]]) { const h = size * s * (1 + 0.25 * Math.sin(clock * 13 + a * 9 + size * 20)); c.fillStyle = color; c.beginPath(); c.moveTo(x + (a * wide - size * 0.6 * s) * t, y + b * t); c.quadraticCurveTo(x + (a * wide - size * 0.5 * s) * t, y + (b - h) * t, x + (a * wide + 0.04 * Math.sin(clock * 9)) * t, y + (b - h * 2.1) * t); c.quadraticCurveTo(x + (a * wide + size * 0.6 * s) * t, y + (b - h) * t, x + (a * wide + size * 0.6 * s) * t, y + b * t); c.closePath(); c.fill(); }
      const q = (clock * 0.5 + s) % 1; c.globalAlpha = 0.4 * (1 - q); c.fillStyle = '#4a4458'; c.beginPath(); c.arc(x + (a * wide + q * 0.4) * t, y + (b - 0.7 - q * 1.6) * t, (0.16 + q * 0.3) * t, 0, 7); c.fill(); c.globalAlpha = 1;
    }
  }

  const swoop = new WeakMap(); // how far down a diving flyer is drawn, 0 to 1
  const looks = new WeakMap(); // the way each fighter is seen to face, turning smoothly after its real heading
  function rendered(e, id, x, y, m, size = 1, flash = false) {
    const d = TW.sprites.data[id];
    if (!d) return false;
    let look = looks.get(e);
    if (look === undefined) look = e.heading;
    const off = Math.atan2(Math.sin(e.heading - look), Math.cos(e.heading - look));
    look += Math.max(-9 * frameTime, Math.min(9 * frameTime, off));
    looks.set(e, look);
    const since = m.t - e.struck, strike = e.open ? 7 : TW.sprites.strikeFrame(since, e.cd, !!e.target && e.deploy <= 0);
    let walk;
    if (e.asleep) { walk = 0; look = Math.PI / 2; }
    else if (d.loop) walk = strike ? undefined : clock * d.loop + e.id * 0.37;
    else if (e.moving && since > 0.3) walk = (clock * e.speed) / d.stride + e.id * 0.37;
    const still = walk === undefined && e.kind === 'troop';
    if (!TW.sprites.draw(c, id, x, y, v.tx * size, { side: e.side, look, walk, strike, flash, breath: still ? 1 + Math.sin(clock * 2.6 + e.id) * 0.012 : 1 })) return false;
    if (e.asleep) {
      const k = (clock * 0.6) % 1;
      c.fillStyle = '#fff'; c.font = '800 ' + v.tx * 0.6 + 'px ui-rounded, system-ui'; c.globalAlpha = 1 - k; c.fillText('z', x + (0.7 + k * 0.3) * v.tx, y - (3 + k * 0.7) * v.tx); c.globalAlpha = 1;
    }
    return true;
  }

  /* A growing Bramble Patch lies on the ground, under everyone's feet. */
  function patch(s) {
    const x = v.x(s.x), y = v.y(s.y), q = Math.min(1, (s.total - s.left) * 4, s.left * 3);
    c.globalAlpha = q; c.fillStyle = 'rgba(52,92,40,.45)'; c.strokeStyle = TEAM[s.side].main; c.lineWidth = 2.5; c.beginPath(); c.ellipse(x, y, s.radius * v.tx, s.radius * v.ty, 0, 0, 7); c.fill(); c.stroke();
    for (let i = 0; i < 9; i++) { const a = i * 2.4, r = Math.sqrt((i + 0.3) / 9) * s.radius * 0.8; const px = x + Math.cos(a) * r * v.tx, py = y + Math.sin(a) * r * v.ty; if (!TW.sprites.picture(c, 'bramble', px, py, v.tx * 1.9 * q)) TW.art.figure(c, 'bramble', px, py, v.tx * 0.85 * q, { side: s.side, face: i % 2 ? 1 : -1 }); }
    c.globalAlpha = 1;
  }

  function effects(dt, onGround) {
    for (const f of fx) {
      if ((f.kind === 'rubble' || f.kind === 'ring' || f.kind === 'stuck') !== onGround) continue;
      f.age += dt;
      const left = 1 - f.age / f.life;
      if (left <= 0) continue;
      const x = v.x(f.x), y = v.y(f.y);
      if (f.kind === 'falling') {
        const q = f.age / f.life;
        c.save(); c.beginPath(); c.rect(x - v.tx * 5, y - v.tx * 7, v.tx * 10, v.tx * 7.5); c.clip(); c.globalAlpha = Math.min(1, left * 2.5);
        c.translate(x + Math.sin(f.age * 60) * 2, y + q * q * v.tx * 2.6); c.rotate(f.lean * q * q * 0.3);
        TW.sprites.draw(c, f.tower + 'tower', 0, 0, v.tx * (f.tower === 'king' ? 0.92 : 1), { side: f.side, flash: f.age < 0.12 }); c.restore(); c.globalAlpha = 1;
        continue;
      }
      if (f.kind === 'bit') { f.x += f.vx * dt; f.y += f.vy * dt; f.vy += 9 * dt; c.globalAlpha = Math.min(1, left * 2); c.fillStyle = f.color; c.beginPath(); c.arc(x, y, f.size * v.tx * (0.5 + left / 2), 0, 7); c.fill(); }
      else if (f.kind === 'ring') { c.globalAlpha = left; c.strokeStyle = f.color || '#fff'; c.lineWidth = 4; c.beginPath(); c.ellipse(x, y, f.r * v.tx * (1.1 - left * 0.3), f.r * v.ty * (1.1 - left * 0.3), 0, 0, 7); c.stroke(); }
      else if (f.kind === 'streak') { if (f.age < 0) continue; const go = f.age * 9 * f.up * v.ty; c.globalAlpha = Math.min(1, left * 1.6); c.strokeStyle = '#eefaff'; c.lineWidth = 3; c.lineCap = 'round'; c.beginPath(); c.moveTo(x, y + go); c.quadraticCurveTo(x + v.tx * 0.25, y + go + f.up * v.ty * 0.7, x, y + go + f.up * v.ty * 1.5); c.stroke(); }
      else if (f.kind === 'plus') { const t = v.tx * 0.2, up = y - f.age * v.tx * 1.4; c.globalAlpha = Math.min(1, left * 2); for (const [w, color] of [[6, INK], [3, '#b8ff6a']]) { c.strokeStyle = color; c.lineWidth = w; c.beginPath(); c.moveTo(x - t, up); c.lineTo(x + t, up); c.moveTo(x, up - t); c.lineTo(x, up + t); c.stroke(); } }
      else if (f.kind === 'stuck') { c.globalAlpha = Math.min(1, left * 2); c.strokeStyle = '#7a4a22'; c.lineWidth = 2; c.beginPath(); c.moveTo(x, y); c.lineTo(x - 3, y - v.tx * 0.6); c.stroke(); }
      else { const t = v.tx; for (const [a, b, r] of [[-1.1, 0, 0.8], [0.1, -0.45, 1], [1.05, 0.1, 0.75], [-0.35, 0.35, 0.7], [0.55, 0.5, 0.55], [-0.6, -0.4, 0.5]]) { c.fillStyle = '#a39fb5'; c.strokeStyle = INK; c.lineWidth = 2; c.beginPath(); c.roundRect(x + (a - r / 2) * t, y + (b - r / 2) * t, r * t, r * 0.8 * t, 4); c.fill(); c.stroke(); } }
      c.globalAlpha = 1;
    }
    if (!onGround) fx = fx.filter((f) => f.age < f.life);
  }

  function forbidden(m, g) {
    const card = TW.cards[g.card];
    if (card.type !== 'spell') { // shade where this Card cannot go
      c.fillStyle = 'rgba(210,40,60,.26)';
      for (const lane of [0, 1]) { const front = TW.battle.sideTowerUp(m, 1, lane ? 14 : 3) ? BANK_BOT : 11; c.fillRect(v.x(lane * 9), v.y(0), v.tx * 9, v.y(front) - v.y(0)); }
    }
  }
  function preview(m, g) {
    if (g.x === undefined || g.x === null) return;
    const card = TW.cards[g.card], x = v.x(g.x), y = v.y(g.y), poor = m.sides[0].elixir < card.cost;
    c.strokeStyle = '#fff'; c.lineWidth = 2.5; c.fillStyle = 'rgba(255,255,255,.22)';
    const r = card.radius || (card.shot && !card.buildingsOnly ? card.range + card.r : 0.9);
    c.beginPath(); c.ellipse(x, y, r * v.tx, r * v.ty, 0, 0, 7); c.fill(); c.stroke();
    if (card.type !== 'spell') { c.globalAlpha = poor ? 0.35 : 0.75; if (!TW.sprites.draw(c, g.card, x, y - (card.air ? v.tx * 1.5 : 0), v.tx, { side: 0, look: -Math.PI / 2 })) TW.art.figure(c, g.card, x, y - (card.air ? v.tx : 0), v.tx * 1.1, { side: 0, time: clock }); c.globalAlpha = 1; }
  }

  function draw(m, k, dt, ghost) {
    clock += dt; frameTime = dt;
    for (const l of later) l.in -= dt;
    later.filter((l) => l.in <= 0).forEach((l) => l.fn()); later = later.filter((l) => l.in > 0);
    c.setTransform(1, 0, 0, 1, 0, 0);
    c.drawImage(backdrop, 0, 0);
    shake = Math.max(0, shake - dt);
    const s = shake * 14;
    c.setTransform(dpr, 0, 0, dpr, (Math.random() - 0.5) * s * dpr, (Math.random() - 0.5) * s * dpr);
    c.strokeStyle = 'rgba(255,255,255,.5)'; c.lineWidth = 2; c.lineCap = 'round';
    for (let i = 0; i < 10; i++) { const x = ((i * 1.9 + clock * 0.5) % 17) + 0.2, y = 15.45 + ((i * 7) % 5) * 0.27; if (TW.battle.BRIDGES.some((b) => Math.abs(x + 0.35 - b) < 1.9)) continue; c.beginPath(); c.moveTo(v.x(x), v.y(y)); c.lineTo(v.x(x + 0.7), v.y(y)); c.stroke(); }
    effects(dt, true);
    m.patches.forEach(patch);
    if (ghost && !ghost.still) forbidden(m, ghost);
    for (const p of m.spells) {
      const x = v.x(p.x), y = v.y(p.y), q = 1 - p.left / p.total;
      c.strokeStyle = TEAM[p.side].main; c.lineWidth = 2.5; c.fillStyle = TEAM[p.side].main + '30'; c.beginPath(); c.ellipse(x, y, p.radius * v.tx, p.radius * v.ty, 0, 0, 7); c.fill(); c.stroke();
      if (p.card === 'fireball') { const px = x - (1 - q) * 5 * v.tx, py = y - (1 - q) * 15 * v.ty; if (!TW.sprites.picture(c, 'fireball', px - v.tx * 0.4, py - v.tx * 0.6, v.tx * 2.6)) TW.art.figure(c, 'fireball', px, py, v.tx * 1.5, { side: p.side }); }
      if (p.card !== 'arrowrain') continue;
      c.strokeStyle = '#7a4a22'; for (let i = 0; i < 18; i++) { const a = i * 2.4, r = Math.sqrt((i + 0.5) / 18) * p.radius, up = (1 - q) * 14 + (i % 4) * 0.4; if (q < 0.35) break; c.beginPath(); c.moveTo(x + Math.cos(a) * r * v.tx, y + (Math.sin(a) * r - up) * v.ty); c.lineTo(x + Math.cos(a) * r * v.tx, y + (Math.sin(a) * r - up - 0.9) * v.ty); c.stroke(); }
    }
    for (const e of m.entities.slice().sort((a, b) => !!a.air - !!b.air || a.y - b.y)) thing(e, k, m);
    for (const p of m.shots) {
      const x = v.x(p.px + (p.x - p.px) * k), y = v.y(p.py + (p.y - p.py) * k) - v.tx * 1.1, a = Math.atan2((p.target.y - p.y) * v.ty, (p.target.x - p.x) * v.tx), big = p.kind === 'spear', l = v.tx * (big ? 0.75 : 0.38);
      const ball = { spark: ['#ffb13d', '#fff3b0', 0.26], frost: ['#8fe3ff', '#ffffff', 0.24], rock: ['#a39fb5', '#d8d4e3', 0.34], flame: ['#ff7a1a', '#ffe27a', 0.32], seed: ['#79b83a', '#d8ff9a', 0.18], soul: ['#38c98a', '#d5ffe9', 0.24], hex: ['#d45cff', '#f7d3ff', 0.26] }[p.kind];
      if (p.kind === 'note') { note(x, y + v.tx * 0.2, 1); continue; }
      if (ball) { c.lineWidth = 2; c.strokeStyle = INK; c.fillStyle = ball[0]; c.beginPath(); c.arc(x, y, ball[2] * v.tx, 0, 7); c.fill(); c.stroke(); c.fillStyle = ball[1]; c.beginPath(); c.arc(x - 1, y - 1, ball[2] * v.tx * 0.45, 0, 7); c.fill(); continue; }
      c.strokeStyle = INK; c.lineWidth = big ? 8 : 5; c.beginPath(); c.moveTo(x - Math.cos(a) * l, y - Math.sin(a) * l); c.lineTo(x + Math.cos(a) * l, y + Math.sin(a) * l); c.stroke();
      c.strokeStyle = p.kind === 'bolt' ? TEAM[p.side].light : '#ffd79a'; c.lineWidth = big ? 4.5 : 2.5; c.stroke();
    }
    effects(dt, false);
    for (const e of m.entities) {
      const x = v.x(e.px + (e.x - e.px) * k), y = v.y(e.py + (e.y - e.py) * k);
      if (e.kind === 'tower') { if (e.tower === 'side' || !e.asleep) bar(x, e.side && e.tower === 'side' ? Math.max(4, y - v.tx * 3.75) : y + v.ty * (e.tower === 'king' ? 1.5 : 1.15), v.tx * 2.5, e.hp / e.maxHp, e.side, String(Math.ceil(e.hp)), m.phase !== 'over' && m.t - e.hurt < 0.12); }
      else if (e.hp < e.maxHp && e.deploy <= 0 && (e.kind === 'building' || e.regen || m.t - e.hurt < 2 || e.hp < e.maxHp / 2)) bar(x, y - v.tx * (HEIGHTS[e.card] || (e.kind === 'building' ? 3 : e.air ? 2.7 : e.r < 0.4 ? 1.2 : 2)), v.tx * (e.r > 0.7 ? 1.6 : e.r < 0.42 ? 0.8 : 1), e.hp / e.maxHp, e.side);
    }
    if (ghost) preview(m, ghost);
    if (banner && (banner.age += dt) < banner.life) {
      const q = Math.min(1, banner.age * 5, (banner.life - banner.age) * 4), big = banner.life === 0.95 ? 2.4 : 1;
      c.font = '900 100px ui-rounded, system-ui';
      const size = Math.min(38 * big, ((innerWidth - 40) / c.measureText(banner.text).width) * 100);
      c.globalAlpha = q; c.font = '900 ' + size + 'px ui-rounded, system-ui'; c.textAlign = 'center'; c.lineJoin = 'round';
      c.lineWidth = 8; c.strokeStyle = INK; c.strokeText(banner.text, innerWidth / 2, v.y(13.4)); c.fillStyle = '#ffe27a'; c.fillText(banner.text, innerWidth / 2, v.y(13.4));
      if (banner.face) { c.shadowColor = 'rgba(42,26,51,.6)'; c.shadowBlur = 14; TW.sprites.picture(c, banner.face, innerWidth / 2, v.y(13.4) - size * 1.1 - v.tx * 2.4, v.tx * 4.6); c.shadowBlur = 0; }
      if (banner.small) { c.font = '900 ' + size * 0.6 + 'px ui-rounded, system-ui'; c.lineWidth = 6; c.strokeText(banner.small, innerWidth / 2, v.y(13.4) + size * 0.85); c.fillStyle = '#fff'; c.fillText(banner.small, innerWidth / 2, v.y(13.4) + size * 0.85); }
      c.globalAlpha = 1;
    }
  }

  TW.screen = { canvas, layout, draw, react, reset, toTile };
})();
