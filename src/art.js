/* Stand-in art, drawn in code (see ADR 0002). Figures are drawn in tile units with the feet at 0,0. */
(function () {
  const TW = (window.Thornwall = window.Thornwall || {});
  const INK = '#2a1a33';
  const TEAM = [{ main: '#3f8cff', dark: '#1f56c4', light: '#a9d0ff' }, { main: '#f0494f', dark: '#a81f35', light: '#ffb3ac' }];

  function pen(c) {
    c.lineWidth = 0.075; c.strokeStyle = INK; c.lineJoin = c.lineCap = 'round';
    const done = (fill, line) => { if (fill) { c.fillStyle = fill; c.fill(); } if (line !== false) c.stroke(); };
    return {
      oval(x, y, rx, ry, fill, line, rot) { c.beginPath(); c.ellipse(x, y, rx, ry, rot || 0, 0, 7); done(fill, line); },
      box(x, y, w, h, r, fill, line) { c.beginPath(); c.roundRect(x, y, w, h, r); done(fill, line); },
      poly(pts, fill, line) { c.beginPath(); pts.forEach((p, i) => (i ? c.lineTo(p[0], p[1]) : c.moveTo(p[0], p[1]))); c.closePath(); done(fill, line); },
      line(pts, color, width) { c.save(); c.strokeStyle = color || INK; c.lineWidth = width || 0.075; c.beginPath(); pts.forEach((p, i) => (i ? c.lineTo(p[0], p[1]) : c.moveTo(p[0], p[1]))); c.stroke(); c.restore(); },
      eyes(x, y, d, r) { for (const s of [-1, 1]) { c.beginPath(); c.arc(x + s * d, y, r || 0.06, 0, 7); c.fillStyle = INK; c.fill(); } },
      turned(x, y, a, fn) { c.save(); c.translate(x, y); c.rotate(a); fn(); c.restore(); },
    };
  }

  /* o: { team, step (walk cycle), swing (0..1, 1 = just struck), time } */
  const figures = {
    knight(c, p, o) {
      const T = o.team, l = Math.sin(o.step) * 0.12;
      p.oval(-0.2, -0.08 + Math.min(0, l), 0.17, 0.12, '#6d7490'); p.oval(0.2, -0.08 + Math.min(0, -l), 0.17, 0.12, '#6d7490');
      p.box(-0.42, -0.85, 0.84, 0.74, 0.24, T.main); p.box(-0.42, -0.42, 0.84, 0.13, 0.04, '#6b4226');
      p.turned(0.42, -0.6, -0.5 + o.swing * 2, () => { p.box(-0.06, -0.95, 0.14, 0.85, 0.05, '#eef3fb'); p.box(-0.2, -0.16, 0.42, 0.11, 0.05, '#f4b731'); p.oval(0, 0.02, 0.13, 0.13, '#b9c2d8'); });
      p.oval(-0.42, -0.5, 0.27, 0.33, T.dark); p.oval(-0.42, -0.5, 0.11, 0.13, '#f4b731');
      p.poly([[0, -1.5], [-0.32, -1.78], [-0.42, -1.42], [-0.05, -1.3]], T.main);
      p.box(-0.37, -1.42, 0.74, 0.66, 0.3, '#c6cee0'); p.box(-0.26, -1.16, 0.52, 0.2, 0.08, '#ffd9b5'); p.eyes(0, -1.06, 0.12);
      p.line([[0, -1.4], [0, -1.17]], '#8791ad', 0.09);
    },
    archers(c, p, o) {
      const T = o.team, l = Math.sin(o.step) * 0.1;
      p.oval(-0.14, -0.06 + Math.min(0, l), 0.13, 0.1, '#6b4226'); p.oval(0.14, -0.06 + Math.min(0, -l), 0.13, 0.1, '#6b4226');
      p.poly([[-0.2, -0.85], [0.2, -0.85], [0.36, -0.12], [-0.36, -0.12]], T.main); p.box(-0.29, -0.46, 0.58, 0.1, 0.03, '#6b4226');
      p.oval(0, -0.98, 0.31, 0.3, '#f6c89f'); p.eyes(0.03, -0.95, 0.11);
      p.poly([[-0.36, -0.92], [-0.3, -1.25], [0.02, -1.42], [0.32, -1.2], [0.36, -1.05], [0, -1.14]], T.dark);
      p.line([[0.4, -1.05], [0.62, -0.62], [0.4, -0.2]], INK, 0.15); p.line([[0.4, -1.05], [0.62, -0.62], [0.4, -0.2]], '#b77436', 0.08);
      p.line([[0.4, -1.05], [0.36 - (1 - o.swing) * 0.1, -0.62], [0.4, -0.2]], '#fff', 0.03);
    },
    bear(c, p, o) {
      const T = o.team, l = Math.sin(o.step) * 0.14, fur = '#96603a', pale = '#d9a873';
      p.oval(-0.38, -0.12 + Math.min(0, l), 0.3, 0.2, fur); p.oval(0.38, -0.12 + Math.min(0, -l), 0.3, 0.2, fur);
      p.oval(0, -0.85, 0.82, 0.8, fur); p.box(-0.6, -1.12, 1.2, 0.85, 0.32, T.main); p.oval(0, -0.68, 0.2, 0.2, '#f4b731');
      p.turned(-0.72, -1.1, 0.5 + l, () => p.oval(0, 0.25, 0.24, 0.42, fur));
      p.turned(0.72, -1.1, -0.5 - o.swing * 1.7 + l, () => { p.oval(0, 0.25, 0.24, 0.42, fur); p.oval(0, 0.55, 0.15, 0.1, pale); });
      p.oval(-0.42, -2.02, 0.19, 0.19, fur); p.oval(0.42, -2.02, 0.19, 0.19, fur); p.oval(-0.42, -2.02, 0.09, 0.09, pale, false); p.oval(0.42, -2.02, 0.09, 0.09, pale, false);
      p.oval(0, -1.65, 0.58, 0.5, fur); p.oval(0, -1.48, 0.27, 0.2, pale); p.oval(0, -1.57, 0.11, 0.08, INK); p.eyes(0, -1.75, 0.23, 0.07);
      p.line([[-0.36, -1.94], [-0.13, -1.87]]); p.line([[0.36, -1.94], [0.13, -1.87]]);
    },
    sparrows(c, p, o) {
      const T = o.team, f = Math.sin(o.time * 26) * 0.7;
      p.turned(-0.16, -0.42, f, () => p.poly([[0, 0], [-0.52, -0.22], [-0.44, 0.1]], '#7a4c2b'));
      p.poly([[-0.2, -0.34], [-0.5, -0.24], [-0.24, -0.2]], '#5f3a20');
      p.oval(0, -0.38, 0.29, 0.26, '#a66b3d'); p.oval(0.06, -0.28, 0.17, 0.14, '#f3dcb8', false);
      p.box(-0.18, -0.54, 0.4, 0.11, 0.05, T.main);
      p.oval(0.1, -0.68, 0.22, 0.2, '#a66b3d'); p.poly([[0.29, -0.72], [0.5, -0.64], [0.29, -0.59]], '#f4b731'); p.oval(0.16, -0.71, 0.045, 0.045, INK, false);
      p.turned(0.02, -0.46, -f, () => p.poly([[0, 0], [-0.46, -0.3], [-0.26, 0.1]], '#8a5631'));
    },
    hedgehogs(c, p, o) {
      const T = o.team, hop = Math.abs(Math.sin(o.step)) * 0.1;
      p.oval(-0.17, -0.05, 0.12, 0.08, '#e7b98a'); p.oval(0.17, -0.05, 0.12, 0.08, '#e7b98a');
      c.save(); c.translate(o.swing * 0.2, -hop);
      const spikes = []; for (let i = 0; i <= 18; i++) { const a = Math.PI * (0.88 + (i / 18) * 1.24), r = i % 2 ? 0.38 : 0.57; spikes.push([Math.cos(a) * r - 0.05, Math.sin(a) * r - 0.36]); }
      p.poly(spikes, '#5d4037'); p.oval(0.08, -0.32, 0.33, 0.27, '#f0cda2');
      p.box(-0.21, -0.55, 0.58, 0.12, 0.05, T.main); p.eyes(0.14, -0.35, 0.1, 0.05); p.oval(0.36, -0.26, 0.07, 0.06, INK);
      c.restore();
    },
    fox(c, p, o) {
      const T = o.team, l = Math.sin(o.step) * 0.14, fur = '#ff8a35';
      p.turned(-0.25, -0.35, -0.7 + l, () => { p.oval(-0.12, -0.42, 0.21, 0.46, fur); p.oval(-0.12, -0.72, 0.13, 0.17, '#fff4e2', false); });
      p.oval(-0.15, -0.07 + Math.min(0, l), 0.14, 0.1, '#5d3423'); p.oval(0.15, -0.07 + Math.min(0, -l), 0.14, 0.1, '#5d3423');
      p.poly([[-0.24, -0.92], [0.24, -0.92], [0.33, -0.14], [-0.33, -0.14]], T.main); p.poly([[-0.24, -0.92], [-0.52, -0.25], [-0.2, -0.3]], T.dark);
      p.turned(0.34, -0.62, 0.5 + o.swing * 1.1, () => { p.line([[0, 0], [0, -1.05]], INK, 0.13); p.line([[0, 0], [0, -1.05]], '#f2f6ff', 0.06); p.oval(0, -0.06, 0.15, 0.09, '#f4b731'); });
      p.poly([[-0.4, -1.12], [-0.36, -1.65], [-0.08, -1.36]], fur); p.poly([[0.4, -1.12], [0.36, -1.65], [0.08, -1.36]], fur);
      p.poly([[-0.45, -1.22], [0, -1.45], [0.45, -1.22], [0, -0.78]], fur); p.poly([[-0.3, -1.05], [0, -1.12], [0.3, -1.05], [0, -0.79]], '#fff4e2', false);
      p.eyes(0, -1.17, 0.16); p.oval(0, -0.83, 0.07, 0.06, INK);
    },
    watchtower(c, p, o) {
      const T = o.team;
      for (const s of [-1, 1]) p.line([[s * 0.62, 0], [s * 0.42, -1.4]], INK, 0.24), p.line([[s * 0.62, 0], [s * 0.42, -1.4]], '#8d5a34', 0.13);
      p.line([[-0.55, -0.25], [0.46, -1.1]], '#8d5a34', 0.1); p.line([[0.55, -0.25], [-0.46, -1.1]], '#8d5a34', 0.1);
      p.oval(0, -1.72, 0.27, 0.26, '#f6c89f'); p.eyes(0, -1.72, 0.1);
      p.box(-0.72, -1.55, 1.44, 0.42, 0.08, '#b77a45'); p.line([[-0.24, -1.53], [-0.24, -1.16]]); p.line([[0.24, -1.53], [0.24, -1.16]]);
      p.poly([[-0.86, -1.95], [0, -2.65], [0.86, -1.95]], T.main); p.poly([[-0.3, -1.95], [0, -2.65], [0.3, -1.95]], T.light, false);
    },
    arrowrain(c, p) {
      for (const [x, y] of [[-0.45, 0.1], [0.05, -0.12], [0.5, 0.12], [-0.12, 0.42]]) p.turned(x, y - 0.3, 0.35, () => {
        p.line([[0, -0.75], [0, 0]], INK, 0.16); p.line([[0, -0.75], [0, 0]], '#d99a55', 0.08);
        p.poly([[-0.13, -0.05], [0.13, -0.05], [0, 0.27]], '#e8eef9'); p.poly([[0, -0.6], [-0.16, -0.86], [0, -0.76], [0.16, -0.86]], '#fff');
      });
    },
    wizard(c, p, o) {
      const T = o.team, l = Math.sin(o.step) * 0.1;
      p.oval(-0.15, -0.05 + Math.min(0, l), 0.14, 0.1, '#4b3a5e'); p.oval(0.15, -0.05 + Math.min(0, -l), 0.14, 0.1, '#4b3a5e');
      p.poly([[-0.24, -0.95], [0.24, -0.95], [0.44, -0.1], [-0.44, -0.1]], T.main); p.box(-0.32, -0.5, 0.64, 0.1, 0.03, '#f4b731');
      p.oval(0, -1.05, 0.3, 0.28, '#f6c89f'); p.eyes(0, -1.08, 0.11);
      p.poly([[-0.27, -1], [0.27, -1], [0.14, -0.6], [0, -0.48], [-0.14, -0.6]], '#f3f0fa');
      p.oval(0, -1.25, 0.5, 0.12, T.dark); p.poly([[-0.32, -1.28], [0.32, -1.28], [0.12, -1.75], [-0.18, -2.02]], T.dark); p.oval(0.02, -1.48, 0.08, 0.08, '#f4b731');
      p.turned(0.46, -0.6, 0.15 + o.swing * 0.6, () => { p.line([[0, 0.45], [0, -0.65]], INK, 0.16); p.line([[0, 0.45], [0, -0.65]], '#9a6236', 0.08); p.oval(0, -0.78, 0.17 + o.swing * 0.08, 0.17 + o.swing * 0.08, '#ffb13d'); p.oval(0, -0.76, 0.08, 0.08, '#fff3b0', false); });
    },
    boar(c, p, o) {
      const T = o.team, l = Math.sin(o.step) * 0.16, hide = '#7d5646';
      for (const [x, k] of [[-0.45, l], [-0.2, -l], [0.2, l], [0.42, -l]]) p.box(x - 0.09, -0.32 + Math.min(0, k), 0.18, 0.32, 0.06, '#5f3f33');
      p.line([[-0.7, -0.62], [-0.88, -0.8], [-0.78, -0.92]], INK, 0.08);
      p.oval(-0.08, -0.6, 0.66, 0.42, hide); p.poly([[-0.62, -0.82], [-0.4, -1.12], [-0.2, -0.95], [0, -1.15], [0.2, -0.95]], '#4a2f27');
      p.box(-0.32, -1.02, 0.46, 0.42, 0.12, T.dark);
      p.oval(0.52, -0.62, 0.36, 0.34, hide); p.poly([[0.36, -0.9], [0.42, -1.16], [0.6, -0.93]], hide); p.oval(0.82, -0.54, 0.14, 0.17, '#d99a8a'); p.oval(0.85, -0.54, 0.04, 0.06, INK, false); p.oval(0.58, -0.72, 0.05, 0.05, INK, false);
      p.poly([[0.62, -0.42], [0.82, -0.36], [0.86, -0.68]], '#fff7e2');
      p.box(-0.3, -1.52, 0.42, 0.58, 0.14, T.main); p.oval(-0.08, -1.72, 0.26, 0.25, '#f6c89f'); p.eyes(0, -1.7, 0.09, 0.045);
      p.poly([[-0.36, -1.74], [-0.28, -1.98], [-0.06, -2.06], [0.17, -1.96], [0.2, -1.8]], '#b9c2d8');
      p.turned(0.18, -1.25, 1.15 + o.swing * 0.5, () => { p.line([[0, 0.4], [0, -0.95]], INK, 0.14); p.line([[0, 0.4], [0, -0.95]], '#b77436', 0.07); p.poly([[-0.12, -0.9], [0.12, -0.9], [0, -1.24]], '#eef3fb'); });
    },
    owl(c, p, o) {
      const T = o.team, f = Math.sin(o.time * 9) * 0.45, coat = '#8f86b5';
      p.turned(-0.32, -0.8, f, () => p.poly([[0, -0.14], [-0.82, -0.32], [-0.68, 0.04], [-0.42, 0.16], [0, 0.22]], '#6f6696'));
      p.turned(0.32, -0.8, -f, () => p.poly([[0, -0.14], [0.82, -0.32], [0.68, 0.04], [0.42, 0.16], [0, 0.22]], '#6f6696'));
      p.oval(0, -0.6, 0.42, 0.5, coat); p.poly([[-0.4, -0.78], [0.4, -0.78], [0.3, -0.22], [0, -0.06], [-0.3, -0.22]], T.main);
      p.poly([[-0.42, -1.12], [-0.42, -1.55], [-0.12, -1.36]], coat); p.poly([[0.42, -1.12], [0.42, -1.55], [0.12, -1.36]], coat);
      p.oval(0, -1.1, 0.44, 0.36, coat);
      for (const x of [-0.18, 0.18]) { p.oval(x, -1.12, 0.17, 0.17, '#fff4d0'); p.oval(x, -1.11, 0.08, 0.08, INK, false); }
      p.poly([[-0.07, -1], [0.07, -1], [0, -0.84]], '#f4b731');
      p.oval(0, -0.42, 0.16 + o.swing * 0.1, 0.16 + o.swing * 0.1, '#b9f1ff');
    },
    badger(c, p, o) {
      const T = o.team, l = Math.sin(o.step) * 0.13, spin = o.swing * Math.PI * 2;
      p.oval(-0.24, -0.08 + Math.min(0, l), 0.2, 0.13, '#3d3946'); p.oval(0.24, -0.08 + Math.min(0, -l), 0.2, 0.13, '#3d3946');
      p.oval(0, -0.6, 0.52, 0.52, '#6b6678'); p.box(-0.44, -0.92, 0.88, 0.62, 0.22, T.main); p.box(-0.44, -0.5, 0.88, 0.12, 0.04, '#6b4226');
      p.turned(0, -0.62, -1.1 + spin, () => { p.line([[0.3, 0], [1.02, 0]], INK, 0.16); p.line([[0.3, 0], [1.02, 0]], '#9a6236', 0.08); p.poly([[0.82, -0.05], [0.72, -0.42], [1.16, -0.36], [1.12, -0.05]], '#dfe6f3'); p.oval(0.34, 0, 0.13, 0.13, '#6b6678'); });
      p.oval(-0.32, -1.52, 0.12, 0.12, '#3d3946'); p.oval(0.32, -1.52, 0.12, 0.12, '#3d3946');
      p.oval(0, -1.25, 0.43, 0.38, '#f6f3ee');
      for (const x of [-1, 1]) p.poly([[x * 0.1, -1.59], [x * 0.28, -1.54], [x * 0.3, -1.16], [x * 0.15, -1.02]], '#3d3946', false);
      for (const x of [-0.19, 0.19]) p.oval(x, -1.27, 0.045, 0.045, '#fff', false);
      p.oval(0, -1.02, 0.1, 0.08, INK);
    },
    catapult(c, p, o) {
      const T = o.team, turn = o.step;
      p.line([[-0.7, -0.35], [0.75, -0.35]], INK, 0.3); p.line([[-0.7, -0.35], [0.75, -0.35]], '#a06a3c', 0.2);
      p.poly([[-0.1, -0.4], [0.2, -1.15], [0.42, -1.15], [0.6, -0.4]], '#8d5a34'); p.poly([[0.06, -0.85], [0.5, -0.85], [0.56, -0.5], [-0.04, -0.5]], T.main);
      p.turned(0.3, -0.75, -1.15 + o.swing * 1.5, () => { p.line([[0, 0.15], [0, -1.15]], INK, 0.2); p.line([[0, 0.15], [0, -1.15]], '#b77a45', 0.11); p.oval(0, -1.22, 0.24, 0.14, '#6b4226'); if (o.swing < 0.3) p.oval(0, -1.36, 0.2, 0.19, '#a39fb5'); });
      for (const x of [-0.5, 0.55]) { p.oval(x, -0.24, 0.27, 0.27, '#8d5a34'); p.turned(x, -0.24, turn, () => { p.line([[-0.2, 0], [0.2, 0]]); p.line([[0, -0.2], [0, 0.2]]); }); p.oval(x, -0.24, 0.07, 0.07, '#f4b731'); }
    },
    fireball(c, p) {
      p.poly([[-0.62, -1.15], [-0.18, -0.92], [-0.12, -1.25], [0.2, -0.75], [0.52, -0.3], [0.1, 0.3], [-0.42, 0.12], [-0.52, -0.35], [-0.85, -0.55], [-0.52, -0.72]], '#ff6a2b');
      p.oval(0.08, -0.18, 0.46, 0.44, '#ff9b32'); p.oval(0.14, -0.12, 0.27, 0.26, '#ffe27a', false); p.oval(0.18, -0.1, 0.12, 0.12, '#fffbe0', false);
    },
    bramble(c, p) {
      for (const [a, b] of [[[-0.75, 0.3], [0.7, -0.45]], [[-0.65, -0.45], [0.75, 0.3]]]) {
        const pts = []; for (let i = 0; i <= 8; i++) { const k = i / 8; pts.push([a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k + Math.sin(k * 7) * 0.16]); }
        p.line(pts, INK, 0.24); p.line(pts, '#4f8f3c', 0.14);
        for (let i = 1; i < 8; i++) { const [x, y] = pts[i], s = i % 2 ? -1 : 1; p.poly([[x - 0.07, y], [x + 0.07, y], [x + 0.03, y + s * 0.25]], '#e9f0c9'); }
      }
      p.oval(-0.35, -0.5, 0.13, 0.13, '#a5449b'); p.oval(0.36, 0.32, 0.13, 0.13, '#a5449b'); p.oval(0.02, -0.08, 0.15, 0.15, '#c95bbd');
    },
    burrow(c, p, o) {
      const T = o.team, peek = Math.max(0, Math.sin(o.time * 1.8)) * 0.16;
      p.poly([[-1, 0.12], [-0.88, -0.5], [-0.5, -0.98], [0, -1.12], [0.5, -0.98], [0.88, -0.5], [1, 0.12]], '#9b6b3f');
      p.poly([[-0.9, -0.48], [-0.5, -1], [0, -1.15], [0.5, -1], [0.9, -0.48], [0.5, -0.66], [0.22, -0.56], [0, -0.72], [-0.3, -0.56], [-0.55, -0.68]], '#74b845');
      p.oval(0, -0.14, 0.44, 0.4, '#3a2230');
      p.oval(-0.12, -0.42 - peek, 0.07, 0.2, '#efe3d2'); p.oval(0.12, -0.42 - peek, 0.07, 0.2, '#efe3d2'); p.oval(0, -0.14 - peek, 0.22, 0.2, '#efe3d2'); p.eyes(0, -0.17 - peek, 0.08, 0.04);
      p.box(-0.42, -0.04, 0.84, 0.22, 0.08, '#7e5530');
      p.line([[0.55, -0.9], [0.55, -1.75]], INK, 0.12); p.poly([[0.55, -1.75], [1.1, -1.56], [0.55, -1.36]], T.main);
    },
    rabbit(c, p, o) {
      const T = o.team, hop = Math.abs(Math.sin(o.step)) * 0.18, fur = '#efe3d2';
      c.save(); c.translate(o.swing * 0.15, -hop);
      p.oval(-0.32, -0.24, 0.11, 0.11, '#fff'); p.oval(-0.14, -0.05, 0.17, 0.08, fur); p.oval(0.16, -0.05, 0.13, 0.08, fur);
      p.oval(-0.04, -0.3, 0.3, 0.25, fur); p.box(-0.24, -0.46, 0.42, 0.2, 0.08, T.main);
      p.oval(0.04, -0.95, 0.07, 0.24, fur, true, -0.2); p.oval(0.22, -0.94, 0.07, 0.24, fur, true, 0.15);
      p.oval(0.13, -0.62, 0.23, 0.2, fur); p.eyes(0.16, -0.65, 0.09, 0.045); p.oval(0.17, -0.55, 0.05, 0.035, '#e58a8a', false);
      c.restore();
    },
    pikemen(c, p, o) {
      const T = o.team, l = Math.sin(o.step) * 0.1;
      p.oval(-0.15, -0.06 + Math.min(0, l), 0.14, 0.1, '#6b4226'); p.oval(0.15, -0.06 + Math.min(0, -l), 0.14, 0.1, '#6b4226');
      p.box(-0.3, -0.8, 0.6, 0.68, 0.18, '#e9dcc0'); p.box(-0.3, -0.8, 0.6, 0.4, 0.14, T.main); p.oval(0, -0.98, 0.28, 0.27, '#f6c89f'); p.eyes(0, -0.96, 0.1);
      p.oval(0, -1.16, 0.46, 0.1, '#c6cee0'); p.poly([[-0.28, -1.18], [0, -1.5], [0.28, -1.18]], '#c6cee0');
      p.turned(0.34, -0.5, 0.7 + o.swing * 0.6, () => { p.line([[0, 0.6], [0, -1.3]], INK, 0.13); p.line([[0, 0.6], [0, -1.3]], '#9a6236', 0.07); p.poly([[-0.1, -1.25], [0.1, -1.25], [0, -1.65]], '#eef3fb'); });
    },
    sapper(c, p, o) {
      const T = o.team, l = Math.sin(o.step) * 0.12;
      p.oval(-0.13, -0.05 + Math.min(0, l), 0.13, 0.08, '#6b4226'); p.oval(0.13, -0.05 + Math.min(0, -l), 0.13, 0.08, '#6b4226');
      p.box(-0.24, -0.5, 0.48, 0.42, 0.16, T.main); p.oval(0, -0.62, 0.24, 0.22, '#f6c89f'); p.eyes(0, -0.66, 0.09, 0.045); p.poly([[-0.22, -0.58], [0.22, -0.58], [0, -0.18]], '#ffb04a'); p.oval(0, -0.57, 0.07, 0.06, '#ff9f86');
      p.box(-0.36, -1.24, 0.72, 0.42, 0.14, '#9c5a2b'); p.line([[-0.18, -1.24], [-0.18, -0.82]], '#c6cee0', 0.07); p.line([[0.18, -1.24], [0.18, -0.82]], '#c6cee0', 0.07); p.oval(0.1, -1.4, 0.1, 0.1, '#ffe27a');
    },
    druid(c, p, o) {
      const T = o.team;
      p.poly([[-0.24, -0.95], [0.24, -0.95], [0.4, -0.05], [-0.4, -0.05]], '#c9a06a'); p.poly([[-0.1, -0.6], [0.1, -0.6], [0.14, -0.1], [-0.14, -0.1]], T.main); p.poly([[-0.4, -0.55], [0, -0.98], [0.4, -0.55], [0.2, -0.62], [0, -0.45], [-0.2, -0.62]], '#5f9a30');
      for (const s of [-1, 1]) { p.line([[s * 0.15, -1.3], [s * 0.4, -1.7], [s * 0.36, -1.95]], INK, 0.13); p.line([[s * 0.15, -1.3], [s * 0.4, -1.7], [s * 0.36, -1.95]], '#f3e2bd', 0.07); }
      p.oval(0, -1.15, 0.31, 0.3, '#8a4a22'); p.oval(0, -1.08, 0.25, 0.23, '#f6c89f'); p.eyes(0, -1.1, 0.1);
      p.turned(0.46, -0.6, 0.1 + o.swing * 0.6, () => { p.line([[0, 0.5], [0, -0.6]], INK, 0.15); p.line([[0, 0.5], [0, -0.6]], '#7a5230', 0.08); p.oval(0, -0.72, 0.15, 0.17, '#b8ff6a'); });
    },
    ballista(c, p, o) {
      const T = o.team;
      p.oval(0, -0.05, 0.85, 0.42, '#9d99ad'); p.oval(0, -0.16, 0.68, 0.32, '#c98d4a'); p.box(-0.12, -0.75, 0.24, 0.6, 0.05, '#8d5a34');
      p.line([[-0.85, -0.7], [-0.4, -1.05], [0.4, -1.05], [0.85, -0.7]], INK, 0.22); p.line([[-0.85, -0.7], [-0.4, -1.05], [0.4, -1.05], [0.85, -0.7]], T.main, 0.13); p.line([[-0.85, -0.7], [0, -0.45 - o.swing * 0.3], [0.85, -0.7]], '#fff0d2', 0.04);
      p.box(-0.1, -1.2, 0.2, 0.85, 0.05, '#8d5a34'); p.poly([[-0.12, -1.2], [0.12, -1.2], [0, -1.5]], '#eef3fb');
    },
    troll(c, p, o) {
      const T = o.team, l = Math.sin(o.step) * 0.13, hide = '#6f9a86';
      p.oval(-0.34, -0.1 + Math.min(0, l), 0.27, 0.17, hide); p.oval(0.34, -0.1 + Math.min(0, -l), 0.27, 0.17, hide);
      p.oval(0, -0.85, 0.75, 0.72, hide); p.poly([[-0.3, -0.45], [0.3, -0.45], [0.2, -0.05], [-0.2, -0.05]], T.main); p.oval(0, -0.75, 0.4, 0.36, '#a9c4a4', false);
      p.oval(-0.7, -0.75, 0.22, 0.45, hide); p.poly([[-0.6, -1.4], [-0.3, -1.75], [0, -1.6], [0.3, -1.75], [0.6, -1.4]], '#6fae35');
      p.oval(0, -1.42, 0.4, 0.34, hide); p.eyes(0, -1.5, 0.15); p.oval(0, -1.38, 0.1, 0.13, hide); for (const s of [-1, 1]) p.poly([[s * 0.14, -1.2], [s * 0.26, -1.2], [s * 0.24, -1.42]], '#fff3d6');
      p.turned(0.72, -0.8, 0.4 + o.swing * 1.4, () => { p.line([[0, 0.2], [0, -0.8]], INK, 0.24); p.line([[0, 0.2], [0, -0.8]], '#6d4527', 0.15); p.oval(0, -0.95, 0.24, 0.36, '#6d4527'); p.oval(0, 0.05, 0.18, 0.18, hide); });
    },
    necromancer(c, p, o) {
      const T = o.team;
      p.poly([[-0.26, -1], [0.26, -1], [0.42, -0.05], [0.2, -0.16], [0, -0.02], [-0.2, -0.16], [-0.42, -0.05]], '#4b3a63'); p.poly([[-0.1, -0.7], [0.1, -0.7], [0.14, -0.15], [-0.14, -0.15]], T.main); p.box(-0.3, -0.72, 0.6, 0.1, 0.03, '#f4b731');
      p.poly([[-0.38, -0.92], [-0.34, -1.4], [0.05, -1.8], [0.36, -1.4], [0.38, -0.92]], '#4b3a63'); p.oval(0, -1.14, 0.24, 0.25, INK); for (const x of [-0.09, 0.09]) p.oval(x, -1.15, 0.05, 0.04, '#7dffb0', false);
      p.turned(0.46, -0.6, 0.1 + o.swing * 0.6, () => { p.line([[0, 0.5], [0, -0.6]], INK, 0.13); p.oval(0, -0.78, 0.17, 0.17, '#f4ecd8'); p.eyes(0, -0.78, 0.07, 0.045); });
    },
    skeleton(c, p, o) {
      const T = o.team, l = Math.sin(o.step) * 0.1, bone = '#f4ecd8';
      p.line([[-0.1, -0.3], [-0.13, -0.04 + Math.min(0, l)]], bone, 0.08); p.line([[0.1, -0.3], [0.13, -0.04 + Math.min(0, -l)]], bone, 0.08);
      p.box(-0.16, -0.56, 0.32, 0.24, 0.08, bone); p.poly([[-0.14, -0.36], [0.14, -0.36], [0.1, -0.16], [-0.1, -0.16]], T.main);
      p.turned(0.22, -0.42, 0.3 + o.swing * 1.5, () => { p.box(-0.04, -0.5, 0.09, 0.45, 0.03, '#8b8f9c'); p.box(-0.1, -0.1, 0.2, 0.06, 0.02, '#f4b731'); });
      p.oval(0, -0.74, 0.23, 0.21, bone); p.oval(-0.08, -0.73, 0.065, 0.075, INK, false); p.oval(0.09, -0.73, 0.065, 0.075, INK, false); p.oval(0, -0.89, 0.22, 0.09, T.dark);
    },
    wyvern(c, p, o) {
      const T = o.team, f = Math.sin(o.time * 9) * 0.5, hide = '#3fa06a';
      for (const s of [-1, 1]) p.turned(s * 0.25, -0.75, -s * f, () => p.poly([[0, -0.1], [s * 0.5, -0.4], [s * 1.05, -0.2], [s * 0.8, 0.05], [s * 0.5, 0.02], [s * 0.3, 0.2], [0, 0.15]], T.main));
      p.poly([[-0.2, -0.3], [-0.75, -0.1], [-0.95, -0.35], [-0.6, -0.4], [-0.2, -0.6]], hide); p.oval(0, -0.55, 0.4, 0.42, hide); p.oval(0.04, -0.45, 0.24, 0.28, '#ffe2a0', false);
      for (const s of [-1, 1]) p.poly([[s * 0.12 + 0.1, -1.3], [s * 0.26 + 0.1, -1.26], [s * 0.28 + 0.02, -1.6]], '#fff0cf');
      p.oval(0.1, -1.1, 0.34, 0.28, hide); p.oval(0.24, -0.98, 0.24, 0.15, hide); p.eyes(0.12, -1.16, 0.13, 0.055);
      if (o.swing > 0.2) p.poly([[0.4, -1], [0.95, -0.95], [0.8, -0.8], [0.95, -0.66], [0.38, -0.88]], '#ffa52e');
    },
    warhorn(c, p) {
      p.poly([[-0.75, -0.65], [-0.6, -0.72], [-0.45, -0.2], [-0.05, 0], [0.4, -0.35], [0.8, 0.05], [0.3, 0.45], [-0.3, 0.4], [-0.68, 0]], '#e8cf9c');
      p.oval(0.6, -0.14, 0.14, 0.34, '#f4b731', true, -0.75); p.oval(0.62, -0.16, 0.07, 0.24, '#6b4226', false, -0.75); p.line([[-0.32, -0.12], [-0.45, 0.28]], '#3f8cff', 0.13); p.oval(-0.68, -0.7, 0.1, 0.07, '#f4b731');
      for (const r of [0.3, 0.52]) { c.beginPath(); c.arc(0.72, -0.28, r, -1.5, 0); c.strokeStyle = '#fff3b0'; c.lineWidth = 0.09; c.stroke(); }
    },
  };

  function figure(c, id, x, y, scale, o) {
    c.save(); c.translate(x, y); c.scale(scale * (o.face || 1), scale);
    figures[id](c, pen(c), Object.assign({ step: 0, swing: 0, time: 0 }, o, { team: TEAM[o.side || 0] }));
    c.restore();
  }

  function vine(p, x, y, dir) {
    p.line([[x, y], [x + dir * 0.18, y - 0.4], [x - dir * 0.06, y - 0.8], [x + dir * 0.14, y - 1.2]], '#3d7a35', 0.11);
    for (const [a, b] of [[0.2, -0.35], [-0.08, -0.78], [0.18, -1.18]]) p.oval(x + dir * a, y + b, 0.13, 0.09, '#6fbf4b', true, dir * 0.6);
  }

  function tower(c, e, x, y, scale, time) {
    const T = TEAM[e.side], king = e.tower === 'king', w = king ? 1.65 : 1.2, h = king ? 1.75 : 1.65;
    c.save(); c.translate(x, y); c.scale(scale, scale);
    const p = pen(c); c.lineWidth = 0.1;
    p.box(-w - 0.15, -0.2, 2 * w + 0.3, 0.75, 0.25, '#8d8aa0');
    p.box(-w, -h, 2 * w, h + 0.3, 0.2, '#c9c5d6');
    p.box(-w, -h, w * 0.5, h + 0.3, 0.2, '#e2dfeb', false);
    for (const [a, b] of [[-0.55, -0.35], [0.4, -0.75], [-0.2, -1.05], [0.62, -0.15]]) p.box(a * w - 0.18, b, 0.36, 0.17, 0.05, '#aca8bd', false);
    p.poly([[-0.38, -h + 0.35], [0.38, -h + 0.35], [0.38, -0.35], [0, -0.1], [-0.38, -0.35]], T.main); p.oval(0, -h / 2 - 0.1, 0.17, 0.2, '#f4b731');
    vine(p, -w + 0.1, 0.25, 1); vine(p, w - 0.1, 0.25, -1);
    p.box(-w - 0.16, -h - 0.35, 2 * w + 0.32, 0.5, 0.1, '#d8d4e3');
    if (king) {
      c.save(); c.translate(0, -0.32);
      p.oval(0, -h - 0.62, 0.52, 0.5, '#96603a'); p.oval(-0.36, -h - 1.02, 0.15, 0.15, '#96603a'); p.oval(0.36, -h - 1.02, 0.15, 0.15, '#96603a');
      p.oval(0, -h - 0.5, 0.21, 0.15, '#d9a873'); p.oval(0, -h - 0.57, 0.08, 0.06, INK);
      if (e.asleep) { p.line([[-0.28, -h - 0.74], [-0.12, -h - 0.74]]); p.line([[0.12, -h - 0.74], [0.28, -h - 0.74]]); } else p.eyes(0, -h - 0.76, 0.2, 0.065);
      p.poly([[-0.36, -h - 1.0], [-0.42, -h - 1.42], [-0.16, -h - 1.2], [0, -h - 1.5], [0.16, -h - 1.2], [0.42, -h - 1.42], [0.36, -h - 1.0]], '#f4b731');
      if (e.asleep) { c.fillStyle = '#fff'; c.font = '700 0.55px system-ui'; const k = (time * 0.6) % 1; c.globalAlpha = 1 - k; c.fillText('z', 0.6 + k * 0.3, -h - 1 - k * 0.7); c.globalAlpha = 1; }
      c.restore();
    } else {
      p.oval(0, -h - 0.6, 0.36, 0.34, '#f6c89f'); p.eyes(0, -h - 0.6, 0.13, 0.055);
      p.poly([[-0.42, -h - 0.62], [-0.3, -h - 1.02], [0, -h - 1.18], [0.3, -h - 1.02], [0.42, -h - 0.62], [0, -h - 0.8]], T.dark);
    }
    const n = king ? 5 : 4, gapW = (2 * w + 0.32) / n;
    for (let i = 0; i < n; i++) p.box(-w - 0.16 + i * gapW + gapW * 0.17, -h - 0.5, gapW * 0.66, 0.42, 0.07, '#efedf5');
    c.restore();
  }

  /* How each Arena looks. `trees` surround the Battlefield; `extras` are scattered where nobody walks much. */
  const THEMES = {
    meadow: { trees: ['#2f6b3b', '#2a6136', '#357744', '#3f8a4c'], edge: '#235230', grass: ['#8fd05a', '#99d963'], path: '#d9c184', tuft: '#74b845', flowers: ['#fff', '#ffe27a', '#ffb3d1'], bank: '#b49458', water: '#3fb2e8', deep: '#2b93cc', plank: '#b77a45', post: '#8d5a34' },
    orchard: { trees: ['#a8541f', '#96461a', '#c26a24', '#d98a2e'], edge: '#6e3416', grass: ['#d3b24e', '#dcbd5a'], path: '#b98a52', tuft: '#b48f35', flowers: ['#d9512c', '#f08a2c', '#a8341f'], bank: '#8c6236', water: '#3f9fc4', deep: '#2f82a6', plank: '#a4623a', post: '#743f22' },
    snow: { trees: ['#54809c', '#4a7490', '#6f9bb5', '#e6f1f8'], edge: '#3b6078', grass: ['#dbe9f3', '#e6f1f8'], path: '#b9c9d8', tuft: '#c3d6e4', flowers: ['#fff', '#fff', '#b8dcf2'], bank: '#9db4c6', water: '#62b9e0', deep: '#4a9dc9', plank: '#8f6b52', post: '#64493a' },
    night: { trees: ['#1d2b52', '#182546', '#243664', '#2d4377'], edge: '#121c38', grass: ['#4b8278', '#528b80'], path: '#8a8597', tuft: '#3d7068', flowers: ['#ffe27a', '#c9a2ff', '#8ff0e0'], bank: '#3c4a68', water: '#4657c2', deep: '#3645a0', plank: '#76587a', post: '#4e3857' },
  };
  const extras = {
    meadow(c, p, rand, at) {
      for (const [x, y, s] of [[0.8, 14, 1], [6.6, 18.3, 0.8], [11.8, 13.7, 0.7], [17.2, 18.4, 1], [0.9, 31.2, 1.1], [17.2, 0.9, 1]]) at(x, y, s, () => { p.oval(0, 0.1, 0.55, 0.22, 'rgba(30,60,20,.25)', false); p.oval(-0.12, -0.16, 0.42, 0.32, '#b9b6c6'); p.oval(0.3, -0.04, 0.24, 0.19, '#a5a2b5'); p.oval(-0.2, -0.38, 0.3, 0.12, '#6fbf4b', false); });
      for (let i = 0; i < 26; i++) { const x = rand() * 18, y = rand() * 32; at(x, y, 1, () => { for (let k = 0; k < 5; k++) p.oval(Math.cos(k * 1.26) * 0.13, Math.sin(k * 1.26) * 0.1, 0.085, 0.07, i % 3 ? '#fff' : '#ffb3d1', false); p.oval(0, 0, 0.07, 0.055, '#ffcf4a', false); }); }
    },
    orchard(c, p, rand, at) {
      for (let i = 0; i < 90; i++) at(rand() * 18, rand() * 32, 1, () => p.turned(0, 0, rand() * 6, () => p.oval(0, 0, 0.17, 0.08, ['#d9512c', '#f08a2c', '#a8341f', '#f4b731'][i % 4], false)));
      for (const [x, y, s] of [[0.9, 31.2, 1], [1.9, 31.4, 0.7], [17.2, 0.9, 0.9], [0.8, 18.2, 0.7], [17.2, 13.8, 0.8], [9, 18.1, 0.6]]) at(x, y, s, () => {
        p.oval(0, 0.12, 0.62, 0.3, 'rgba(60,30,10,.3)', false); p.oval(-0.3, -0.25, 0.32, 0.36, '#e8731f'); p.oval(0.3, -0.25, 0.32, 0.36, '#e8731f'); p.oval(0, -0.23, 0.32, 0.4, '#ff9133'); p.line([[0, -0.6], [0.08, -0.82]], '#4f7a2c', 0.13);
      });
    },
    snow(c, p, rand, at) {
      for (let i = 0; i < 26; i++) at(rand() * 18, rand() * 32, 1, () => p.oval(0, 0, 0.5 + rand() * 0.8, 0.16 + rand() * 0.16, 'rgba(255,255,255,.8)', false));
      for (const [x, y, s] of [[1.2, 15.8, 1], [6.4, 16.3, 1.3], [9.2, 15.7, 0.9], [11.6, 16.4, 1.1], [17, 16.2, 1]]) at(x, y, s, () => { p.poly([[-0.8, 0.02], [-0.4, -0.24], [0.35, -0.2], [0.8, 0.05], [0.3, 0.28], [-0.45, 0.26]], '#bcdff2', false); p.poly([[-0.8, -0.05], [-0.4, -0.31], [0.35, -0.27], [0.8, -0.02], [0.3, 0.2], [-0.45, 0.18]], '#f4fbff', false); });
      for (const [x, y, s] of [[0.8, 31.4, 1], [17.3, 1.6, 0.9], [0.7, 14.2, 0.75], [17.3, 18.8, 0.8]]) at(x, y, s, () => {
        p.oval(0, 0.1, 0.6, 0.22, 'rgba(60,90,120,.3)', false);
        for (const [w, b, h] of [[0.62, 0, 0.75], [0.5, -0.42, 0.7], [0.36, -0.82, 0.65]]) { p.poly([[-w, b], [0, b - h], [w, b]], '#3f7f78'); p.poly([[-w * 0.45, b - h * 0.55], [0, b - h], [w * 0.45, b - h * 0.55], [0, b - h * 0.4]], '#fff', false); }
      });
    },
    night(c, p, rand, at) {
      const glow = (r, color) => { const g = c.createRadialGradient(0, 0, 0, 0, 0, r); g.addColorStop(0, color); g.addColorStop(1, color.slice(0, 7) + '00'); c.fillStyle = g; c.beginPath(); c.arc(0, 0, r, 0, 7); c.fill(); };
      for (let i = 0; i < 40; i++) at(rand() * 18, rand() * 32, 1, () => glow(0.35, i % 3 ? '#ffe27acc' : '#8ff0e0cc'));
      for (const [x, y, s] of [[0.8, 30.9, 1], [1.7, 31.3, 0.7], [17.1, 1.4, 0.9], [9, 18.2, 0.6], [16.4, 31.3, 0.7]]) at(x, y, s, () => {
        glow(1.8, '#8ff0e077'); p.box(-0.13, -0.45, 0.26, 0.5, 0.1, '#e8e2f5'); p.oval(0, -0.52, 0.5, 0.32, '#38c5b4'); for (const [a, b] of [[-0.24, -0.55], [0.05, -0.68], [0.25, -0.5]]) p.oval(a, b, 0.07, 0.055, '#d5fff7', false);
      });
      for (const [x, y] of [[0.7, 14], [17.3, 14], [0.7, 18.6], [17.3, 18.6]]) at(x, y, 1, () => {
        c.save(); c.translate(0, -1.15); glow(2.6, '#ffcf6a88'); c.restore();
        p.line([[0, 0], [0, -1.6]], INK, 0.2); p.line([[0, 0], [0, -1.6]], '#5b4468', 0.1); p.box(-0.22, -1.42, 0.44, 0.52, 0.1, '#ffd873'); p.poly([[-0.32, -1.4], [0, -1.72], [0.32, -1.4]], '#5b4468');
      });
    },
  };

  /* Ground, river, bridges and the trees around, painted once per layout. `v` maps tiles to pixels. */
  function ground(c, v, width, height, arena) {
    const rand = TW.battle.rng(11), { W, H, BRIDGES, BRIDGE_HALF } = TW.battle, X = v.x, Y = v.y, t = v.tx, look = THEMES[arena] || THEMES.meadow;
    c.fillStyle = look.trees[0]; c.fillRect(0, 0, width, height);
    for (let i = 0; i < 260; i++) { c.fillStyle = look.trees[1 + (i % 3)]; c.beginPath(); c.arc(rand() * width, rand() * height, t * (0.7 + rand() * 0.9), 0, 7); c.fill(); }
    c.fillStyle = look.edge; c.beginPath(); c.roundRect(X(0) - 5, Y(0) - 5, X(W) - X(0) + 10, Y(H) - Y(0) + 14, t); c.fill();
    c.save(); c.beginPath(); c.roundRect(X(0), Y(0), X(W) - X(0), Y(H) - Y(0), t * 0.8); c.clip();
    for (let i = 0; i < W; i++) for (let j = 0; j < H; j++) { c.fillStyle = look.grass[(i + j + 1) % 2]; c.fillRect(X(i), Y(j), t + 1, v.ty + 1); }
    c.lineCap = 'round'; c.strokeStyle = look.path; c.lineWidth = t * 1.7; c.globalAlpha = 0.75;
    for (const b of BRIDGES) { c.beginPath(); c.moveTo(X(b), Y(6)); c.lineTo(X(b), Y(26)); c.stroke(); }
    for (const y of [6.3, 25.7]) { c.beginPath(); c.moveTo(X(3.5), Y(y)); c.quadraticCurveTo(X(9), Y(y < 16 ? 3 : 29), X(14.5), Y(y)); c.stroke(); }
    c.globalAlpha = 1;
    for (let i = 0; i < 80; i++) { const x = rand() * W, y = rand() * H; c.fillStyle = i % 4 ? look.tuft : look.flowers[i % 3]; c.beginPath(); c.ellipse(X(x), Y(y), t * (i % 4 ? 0.13 : 0.08), t * 0.07, 0, 0, 7); c.fill(); }
    c.fillStyle = look.bank; c.fillRect(X(0), Y(15) - t * 0.18, X(W) - X(0), Y(17) - Y(15) + t * 0.36);
    c.fillStyle = look.water; c.fillRect(X(0), Y(15), X(W) - X(0), Y(17) - Y(15));
    c.fillStyle = look.deep; c.fillRect(X(0), Y(15), X(W) - X(0), t * 0.22);
    extras[arena in extras ? arena : 'meadow'](c, pen(c), rand, (x, y, s, fn) => { c.save(); c.translate(X(x), Y(y)); c.scale(t * s, t * s); pen(c); fn(); c.restore(); });
    c.restore();
    for (const b of BRIDGES) {
      const l = X(b - BRIDGE_HALF - 0.15), w = X(b + BRIDGE_HALF + 0.15) - l, y0 = Y(14.75), h = Y(17.25) - y0;
      c.lineWidth = Math.max(1.5, t * 0.08); c.strokeStyle = INK; c.fillStyle = look.plank; c.beginPath(); c.roundRect(l, y0, w, h, 3); c.fill(); c.stroke();
      for (let i = 1; i < 7; i++) { c.globalAlpha = 0.35; c.beginPath(); c.moveTo(l, y0 + (h * i) / 7); c.lineTo(l + w, y0 + (h * i) / 7); c.stroke(); c.globalAlpha = 1; }
      for (const x of [l, l + w]) { c.fillStyle = look.post; c.beginPath(); c.roundRect(x - t * 0.13, y0 - t * 0.3, t * 0.26, h + t * 0.4, 3); c.fill(); c.stroke(); }
    }
  }

  /* The river crossing of an Arena, filling a canvas: its picture on the menu. */
  function scene(canvas, arena) {
    const { W } = TW.battle, t = canvas.width / (W - 0.6), k = canvas.getContext('2d'), v = { tx: t, ty: t * 0.8, x: (x) => (x - 0.3) * t, y: (y) => canvas.height / 2 + (y - 16.2) * t * 0.8 };
    ground(k, v, canvas.width, canvas.height, arena);
  }

  /* Rarity shows as the colour of the frame and as a gem whose shape differs too, for anyone who cannot tell the colours apart. */
  function frame(c, w, h, rarity) {
    const t = w * 0.05, x = w / 2, y = w * 0.085, r = w * [0.052, 0.075, 0.075, 0.1][rarity.rank], points = [0, 4, 6, 10][rarity.rank];
    if (rarity.rank) { c.strokeStyle = rarity.color; c.lineWidth = t * 2; c.beginPath(); c.roundRect(0, 0, w, h, w * 0.06); c.stroke(); c.strokeStyle = 'rgba(42,26,51,.55)'; c.lineWidth = w * 0.012; c.beginPath(); c.roundRect(t, t, w - 2 * t, h - 2 * t, w * 0.05); c.stroke(); }
    c.beginPath();
    if (!points) c.arc(x, y, r, 0, 7);
    for (let i = 0; i < points; i++) { const a = (i / points) * Math.PI * 2 - Math.PI / 2, q = points === 10 && i % 2 ? r * 0.5 : r; c[i ? 'lineTo' : 'moveTo'](x + Math.cos(a) * q, y + Math.sin(a) * q); }
    c.closePath(); c.lineJoin = 'round'; c.lineWidth = w * 0.035; c.strokeStyle = INK; c.stroke(); c.fillStyle = rarity.color; c.fill();
    c.fillStyle = 'rgba(255,255,255,.75)'; c.beginPath(); c.arc(x - r * 0.2, y - r * 0.25, r * 0.22, 0, 7); c.fill();
  }

  function cardFace(canvas, id) {
    const c = canvas.getContext('2d');
    paintFace(c, id, canvas.width, canvas.height);
    frame(c, canvas.width, canvas.height, TW.cards[id].rarity);
  }
  function paintFace(c, id, w, h) {
    const card = TW.cards[id];
    const g = c.createLinearGradient(0, 0, 0, h), tone = { troop: ['#ffe9b0', '#f0b860'], spell: ['#e0c8ff', '#9a72e0'], building: ['#cfe8f5', '#7fb0cf'] }[card.type];
    g.addColorStop(0, tone[0]); g.addColorStop(1, tone[1]); c.fillStyle = g; c.fillRect(0, 0, w, h);
    c.fillStyle = 'rgba(255,255,255,.28)'; for (let i = 0; i < 9; i += 2) { c.beginPath(); c.moveTo(w / 2, h * 0.6); c.arc(w / 2, h * 0.6, h, (i * Math.PI) / 4.5, ((i + 1) * Math.PI) / 4.5); c.fill(); }
    if (TW.sprites.portrait(c, id, w, h)) return;
    const put = (x, y, s) => figure(c, id, w * x, h * y, w * s, { side: 0, swing: 0.15 });
    ({
      knight: () => put(0.48, 0.9, 0.47), archers: () => { put(0.3, 0.74, 0.38); put(0.62, 0.92, 0.46); }, bear: () => put(0.5, 0.93, 0.4),
      sparrows: () => { put(0.3, 0.45, 0.42); put(0.72, 0.62, 0.42); put(0.4, 0.92, 0.48); }, hedgehogs: () => { put(0.3, 0.6, 0.45); put(0.7, 0.68, 0.45); put(0.45, 0.93, 0.55); },
      fox: () => put(0.5, 0.92, 0.48), arrowrain: () => put(0.5, 0.62, 0.55), watchtower: () => put(0.5, 0.9, 0.31),
      wizard: () => put(0.46, 0.93, 0.41), boar: () => put(0.47, 0.9, 0.4), owl: () => put(0.5, 0.9, 0.47), badger: () => put(0.46, 0.92, 0.48),
      catapult: () => put(0.5, 0.86, 0.5), fireball: () => put(0.54, 0.72, 0.52), bramble: () => put(0.5, 0.58, 0.52), burrow: () => put(0.46, 0.85, 0.4),
      pikemen: () => { put(0.28, 0.72, 0.36); put(0.55, 0.92, 0.44); }, sapper: () => { put(0.3, 0.72, 0.44); put(0.66, 0.92, 0.5); }, druid: () => put(0.46, 0.93, 0.43), ballista: () => put(0.5, 0.82, 0.52),
      troll: () => put(0.46, 0.92, 0.45), necromancer: () => put(0.46, 0.93, 0.45), wyvern: () => put(0.48, 0.88, 0.46), warhorn: () => put(0.48, 0.62, 0.55),
    })[id]();
  }

  TW.art = { figure, tower, ground, scene, cardFace, TEAM, INK };
})();
