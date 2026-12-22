/* Original sound effects, synthesised on the fly. */
(function () {
  const TW = (window.Thornwall = window.Thornwall || {});
  const KEY = 'thornwall-muted';
  let ctx = null, noise = null, muted = false;
  const last = {};
  try { muted = localStorage.getItem(KEY) === '1'; } catch (e) {}

  function wake() { // browsers only allow sound after a touch
    const AC = window.AudioContext || window.webkitAudioContext;
    if (!AC) return;
    if (!ctx) {
      ctx = new AC();
      noise = ctx.createBuffer(1, ctx.sampleRate, ctx.sampleRate);
      const d = noise.getChannelData(0);
      for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
    }
    if (ctx.state !== 'running') ctx.resume().then(() => TW.music.update()).catch(() => {});
    else TW.music.update();
  }
  function env(at, len, vol) {
    const g = ctx.createGain();
    g.gain.setValueAtTime(vol, at);
    g.gain.exponentialRampToValueAtTime(0.001, at + len);
    g.connect(ctx.destination);
    return g;
  }
  function tone(from, to, len, vol, type, wait) {
    const at = ctx.currentTime + (wait || 0), o = ctx.createOscillator();
    o.type = type || 'triangle';
    o.frequency.setValueAtTime(from, at);
    o.frequency.exponentialRampToValueAtTime(to, at + len);
    o.connect(env(at, len, vol)); o.start(at); o.stop(at + len);
  }
  function hiss(freq, len, vol, wait) {
    const at = ctx.currentTime + (wait || 0), s = ctx.createBufferSource(), f = ctx.createBiquadFilter();
    s.buffer = noise; f.type = 'bandpass'; f.frequency.value = freq;
    s.connect(f); f.connect(env(at, len, vol)); s.start(at, Math.random() * 0.5, len);
  }
  const tune = (notes, gap, vol) => notes.forEach((n, i) => tone(n, n, gap * 2.2, vol, 'triangle', i * gap));
  const sounds = {
    tap: () => tone(520, 700, 0.06, 0.12),
    deny: () => tone(190, 140, 0.14, 0.18, 'square'),
    play: () => { tone(170, 70, 0.2, 0.4); hiss(500, 0.14, 0.3); },
    shoot: () => hiss(2600, 0.06, 0.1),
    hit: () => { hiss(1400, 0.05, 0.16); tone(300, 160, 0.05, 0.08, 'square'); },
    heavy: () => { tone(150, 55, 0.16, 0.35); hiss(700, 0.1, 0.3); },
    death: () => tone(420, 110, 0.14, 0.14),
    rain: () => { for (let i = 0; i < 6; i++) hiss(1900 + i * 150, 0.07, 0.25, i * 0.035); },
    crash: () => { hiss(300, 0.8, 0.9); tone(110, 30, 0.7, 0.6, 'sawtooth'); },
    horn: () => tune([392, 523], 0.16, 0.25),
    win: () => tune([392, 494, 587, 784, 988], 0.14, 0.28),
    chest: () => { hiss(900, 0.25, 0.3); tone(180, 320, 0.22, 0.25); tune([523, 659, 784, 1047, 1319], 0.09, 0.22); },
    upgrade: () => { tune([440, 554, 659, 880], 0.08, 0.25); hiss(3200, 0.3, 0.12, 0.2); },
    lose: () => tune([392, 349, 311, 233], 0.22, 0.24),
  };
  function play(name) {
    if (muted || !ctx || ctx.state !== 'running') return;
    const now = ctx.currentTime;
    if (now - (last[name] || -1) < 0.05) return;
    last[name] = now;
    sounds[name]();
  }
  TW.sound = {
    wake, play,
    get context() { return ctx; },
    get muted() { return muted; },
    toggle() { muted = !muted; try { localStorage.setItem(KEY, muted ? '1' : '0'); } catch (e) {} return muted; },
  };
})();
