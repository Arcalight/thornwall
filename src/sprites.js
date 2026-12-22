/* Finished characters: Blender renders on sprite sheets (see ADR 0002 and art/). A character without a sheet,
   or whose sheet has not loaded yet, falls back to its stand-in from art.js. */
(function () {
  const TW = (window.Thornwall = window.Thornwall || {});
  const TEAMS = ['blue', 'red'], images = {}, waiting = [], data = TW.spriteData || {};
  function load(name) {
    if (images[name]) return;
    const im = (images[name] = new Image());
    im.onload = () => {
      const use = (pic) => { if (images[name] !== im) return pic.close && pic.close(); pic.ready = true; images[name] = pic; waiting.forEach((fn) => fn(name)); };
      if (name.endsWith('-card') || !window.createImageBitmap) return use(im);
      createImageBitmap(im).then(use, () => use(im)); // unpacked now, not at the first blow of a Battle
    };
    im.src = 'sprites/' + name + '.webp';
  }
  for (const id of TW.pool) load(id + '-card');

  /* Sheets are large once unpacked, so only those of the two Decks about to meet are kept.
     `keepOld` leaves the current ones too, for the Battle still on show behind the result. */
  function prepare(decks, keepOld) {
    const keep = new Set();
    decks.forEach((deck, side) => {
      const ids = deck.concat('sidetower', 'kingtower', deck.map((id) => TW.cards[id].spawn || TW.cards[id].swarm || TW.cards[id].unload).filter(Boolean).map((s) => s.card));
      for (const id of ids) if (data[id]) keep.add(id + '-' + TEAMS[side]);
    });
    if (!keepOld) for (const name in images) if (!name.endsWith('-card') && !keep.has(name)) { if (images[name].close) images[name].close(); delete images[name]; }
    keep.forEach(load);
  }

  /* Draws with the feet at x,y; `scale` is pixels per tile. `o`: { side, look (radians, down = +90 degrees), walk (cycles, or undefined when still), strike (frame), breath }.
     Returns false when there is nothing to draw yet. */
  function draw(c, id, x, y, scale, o) {
    const d = data[id], im = d && images[id + '-' + TEAMS[o.side || 0]];
    if (!im || !im.ready) return false;
    const look = o.look === undefined ? Math.PI / 2 : o.look, right = d.rows === 1 || Math.cos(look) >= -0.001;
    const turn = Math.acos(Math.max(-1, Math.min(1, Math.sin(look)))); // 0 = facing us, PI = facing away
    const row = d.rows === 1 ? 0 : Math.round(turn / (Math.PI / 4));
    const walking = d.walk && (o.walk !== undefined || !d.strike);
    const col = walking ? Math.floor(((((o.walk || 0) % 1) + 1) % 1) * d.walk) % d.walk : d.walk + (o.strike || 0);
    const k = scale / d.tile;
    c.save();
    c.translate(x, y);
    c.scale(right ? k : -k, k * (o.breath || 1));
    c.drawImage(im, col * d.w, row * d.h, d.w, d.h, -d.footX, -d.footY, d.w, d.h);
    if (o.flash) { c.globalCompositeOperation = 'lighter'; c.globalAlpha *= 0.45; c.drawImage(im, col * d.w, row * d.h, d.w, d.h, -d.footX, -d.footY, d.w, d.h); }
    c.restore();
    return true;
  }

  /* Draws a Card's picture `size` wide or high (whichever is larger), centred on x,y. */
  function picture(c, id, x, y, size) {
    const im = images[id + '-card'];
    if (!im || !im.ready) return false;
    const k = size / Math.max(im.width, im.height);
    c.drawImage(im, x - (im.width * k) / 2, y - (im.height * k) / 2, im.width * k, im.height * k);
    return true;
  }

  /* Fills a Card face, with one figure for each fighter it puts down. Returns false when there is no picture yet. */
  const GROUPS = { 1: [[0.5, 0.98, 0.96, 0.86]], 2: [[0.3, 0.76, 0.62, 0.56], [0.62, 0.98, 0.76, 0.68]], 3: [[0.3, 0.52, 0.6, 0.42], [0.7, 0.68, 0.6, 0.42], [0.42, 0.98, 0.72, 0.5]] };
  function portrait(c, id, w, h) {
    const im = images[id + '-card'], card = TW.cards[id];
    if (!im || !im.ready) return false;
    if (card.type === 'spell') return picture(c, id, w / 2, h * 0.5, Math.min(w * 0.94, h * 0.86));
    for (let [x, y, wide, high] of GROUPS[Math.min(3, card.count)]) {
      if (card.air && card.count === 1) y = 0.84; // a flyer hangs above the name

      const k = Math.min((w * wide) / im.width, (h * high) / im.height);
      c.drawImage(im, w * x - (im.width * k) / 2, h * y - im.height * k, im.width * k, im.height * k);
    }
    return true;
  }

  /* Which frame of the strike to show: a wind-up just before the blow, then the follow-through. */
  function strikeFrame(since, cooldown, ready) {
    if (since < 0.5) return since < 0.07 ? 3 : since < 0.2 ? 4 : since < 0.3 ? 5 : since < 0.4 ? 6 : 7;
    return ready && cooldown > 0 && cooldown < 0.4 ? (cooldown > 0.22 ? 1 : 2) : 0;
  }

  TW.sprites = { prepare, draw, picture, portrait, strikeFrame, data, onLoad: (fn) => waiting.push(fn) };
})();
