/* Finished characters: Blender renders on sprite sheets (see ADR 0002 and art/). A character without a sheet,
   or whose sheet has not loaded yet, falls back to its stand-in from art.js. */
(function () {
  const TW = (window.Thornwall = window.Thornwall || {});
  const TEAMS = ['blue', 'red'], images = {}, waiting = [];
  const load = (name) => {
    const im = new Image();
    im.onload = () => { im.ready = true; waiting.forEach((fn) => fn()); };
    im.src = 'sprites/' + name + '.webp';
    images[name] = im;
  };
  for (const id in TW.spriteData) for (const part of [...TEAMS, 'card']) load(id + '-' + part);

  /* Draws with the feet at x,y; `scale` is pixels per tile. `o`: { side, look (radians, down = +90 degrees), walk (cycles), strike (frame or undefined) }.
     Returns false when there is nothing to draw yet. */
  function draw(c, id, x, y, scale, o) {
    const d = TW.spriteData[id], im = d && images[id + '-' + TEAMS[o.side || 0]];
    if (!im || !im.ready) return false;
    const look = o.look === undefined ? Math.PI / 2 : o.look, right = Math.cos(look) >= -0.001;
    const turn = Math.acos(Math.max(-1, Math.min(1, Math.sin(look)))); // 0 = facing us, PI = facing away
    const row = Math.round(turn / (Math.PI / 4));
    const col = o.walk === undefined ? d.walk + (o.strike || 0) : Math.floor((((o.walk % 1) + 1) % 1) * d.walk) % d.walk;
    const k = scale / d.tile;
    c.save();
    c.translate(x, y);
    c.scale(right ? k : -k, k * (o.breath || 1));
    c.drawImage(im, col * d.w, row * d.h, d.w, d.h, -d.footX, -d.footY, d.w, d.h);
    c.restore();
    return true;
  }

  /* Fills the lower part of a Card picture. Returns false when there is no portrait yet. */
  function portrait(c, id, w, h) {
    const im = images[id + '-card'];
    if (!im || !im.ready) return false;
    const k = Math.min((w * 0.98) / im.width, (h * 0.86) / im.height);
    c.drawImage(im, (w - im.width * k) / 2, h * 0.97 - im.height * k, im.width * k, im.height * k);
    return true;
  }

  /* Which frame of the strike to show: a wind-up just before the blow, then the follow-through. */
  function strikeFrame(since, cooldown, ready) {
    if (since < 0.5) return since < 0.07 ? 3 : since < 0.2 ? 4 : since < 0.3 ? 5 : since < 0.4 ? 6 : 7;
    return ready && cooldown > 0 && cooldown < 0.4 ? (cooldown > 0.22 ? 1 : 2) : 0;
  }

  TW.sprites = { draw, portrait, strikeFrame, has: (id) => !!(TW.spriteData && TW.spriteData[id]), onLoad: (fn) => waiting.push(fn) };
})();
