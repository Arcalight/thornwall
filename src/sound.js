/* Original sound effects: files in sounds/ (written by sounds/make.py), loaded once sound may start. */
(function () {
  const TW = (window.Thornwall = window.Thornwall || {});
  const KEY = 'thornwall-muted';
  /* name: loudness and the files to choose from */
  const SOUNDS = {
    tap: [0.35], deny: [0.5], troop: [0.75], building: [0.75], spell: [0.5], arrow: [0.3], bolt: [0.3], sling: [0.5], spark: [0.35], frost: [0.3],
    blade: [0.3, 'blade1', 'blade2', 'blade3'], claw: [0.4, 'claw1', 'claw2'], peck: [0.22], stone: [0.45, 'stone1', 'stone2'], heavy: [0.8], spin: [0.4],
    fall: [0.4], splinter: [0.7], tower: [1], fireball: [0.95], rock: [0.7], burst: [0.55], rain: [0.7], grow: [0.6],
    coin: [0.4], chest: [0.8], upgrade: [0.7], flame: [0.5], seed: [0.3], soul: [0.35], ballista: [0.6], keg: [0.9], heal: [0.22], rally: [0.75], armour: [0.4], quiver: [0.35], growl: [0.6], grunt: [0.65], snort: [0.5], yip: [0.4], hoot: [0.45], chirp: [0.3], rustle: [0.4], magic: [0.35], bones: [0.45], screech: [0.5], fuse: [0.45], creak: [0.45],
    lute: [0.35], croak: [0.4], hex: [0.4], sting: [0.2], ramp: [0.8], dive: [0.5], gust: [0.8], shields: [0.5], bees: [0.4], treant: [0.65], song: [0.5], ribbit: [0.5], eagle: [0.5],
    flip1: [0.5], flip2: [0.55], flip3: [0.65], flip4: [0.8], drum: [1], bell: [0.7], draw: [0.65], horn: [0.6], alarm: [0.7], cheer: [0.7], win: [0.75], lose: [0.65],
  };
  const files = Object.entries(SOUNDS).flatMap(([name, [, ...list]]) => (list.length ? list : [name]));
  let ctx = null, out = null, muted = false;
  const last = {}, clips = {};
  try { muted = localStorage.getItem(KEY) === '1'; } catch (e) {}

  function wake() { // browsers only allow sound after a touch
    const AC = window.AudioContext || window.webkitAudioContext;
    if (!AC) return;
    if (!ctx) {
      ctx = new AC();
      out = ctx.createDynamicsCompressor(); // holds a busy fight together, so nothing crackles
      out.threshold.value = -14; out.knee.value = 10; out.ratio.value = 5; out.attack.value = 0.004; out.release.value = 0.14;
      out.connect(ctx.destination);
      files.forEach(load);
    }
    if (ctx.state !== 'running') ctx.resume().then(() => TW.music.update()).catch(() => {});
    else TW.music.update();
  }
  async function load(name) {
    try {
      const res = await fetch('sounds/' + name + '.mp3');
      if (!res.ok) return;
      const data = await res.arrayBuffer(), buffer = await new Promise((ok, no) => ctx.decodeAudioData(data, ok, no)), d = buffer.getChannelData(0);
      let from = 0;
      while (from < d.length && Math.abs(d[from]) < 0.01) from++; // the silence an MP3 adds in front would sound like lag
      clips[name] = { buffer, from: Math.max(0, from / buffer.sampleRate - 0.002) };
    } catch (e) {} // a missing effect is only silence
  }
  /* `share` of its loudness, and at `pitch` times its speed */
  function play(name, share = 1, pitch = 1) {
    if (muted || !ctx || ctx.state !== 'running') return;
    const [loud, ...list] = SOUNDS[name], now = ctx.currentTime, clip = clips[list.length ? list[Math.floor(Math.random() * list.length)] : name];
    if (!clip || now - (last[name] || -1) < 0.06) return;
    last[name] = now;
    const s = ctx.createBufferSource(), g = ctx.createGain();
    s.buffer = clip.buffer;
    s.playbackRate.value = pitch * (loud < 0.6 || name === 'heavy' ? 0.93 + Math.random() * 0.14 : 1); // no two blows quite alike
    g.gain.value = share * loud * (0.88 + Math.random() * 0.12);
    s.connect(g); g.connect(out); s.start(now, clip.from);
  }
  TW.sound = {
    wake, play, files,
    get ready() { return Object.keys(clips).length; },
    get context() { return ctx; },
    get muted() { return muted; },
    toggle() { muted = !muted; try { localStorage.setItem(KEY, muted ? '1' : '0'); } catch (e) {} return muted; },
  };
})();
