/* Background music: loops from music/ (written by music/compose.py). Shares the audio context of sound.js, which
   only starts after a touch. The Battle has two layers in step; the second fades in when Elixir doubles. */
(function () {
  const TW = (window.Thornwall = window.Thornwall || {});
  const KEY = 'thornwall-music-off', VOLUME = 0.36, RUSH = 0.9;
  const FROM = 0.15; // loop from a little way in, clear of the silence an MP3 adds at its start
  const SCENES = { menu: { files: ['menu'], loop: (32 * 3 * 60) / 104 }, battle: { files: ['battle', 'battle-rush'], loop: (32 * 4 * 60) / 132 } };
  let off = false, want = null, playing = null, rushing = false, quiet = false, loading = null;
  try { off = localStorage.getItem(KEY) === '1'; } catch (e) {}

  const glide = (param, to, seconds) => { const now = TW.sound.context.currentTime; param.cancelScheduledValues(now); param.setTargetAtTime(to, now, seconds / 3); };
  const level = () => VOLUME * (quiet ? 0.35 : 1);

  function stop() {
    if (!playing) return;
    const old = playing, end = TW.sound.context.currentTime + 1;
    playing = null;
    glide(old.gain.gain, 0, 0.5);
    old.parts.forEach((p) => p.source.stop(end));
    setTimeout(() => old.gain.disconnect(), 1500);
  }
  async function load(name) {
    const ctx = TW.sound.context;
    return Promise.all(SCENES[name].files.map(async (f) => {
      const res = await fetch('music/' + f + '.mp3');
      if (!res.ok) throw Error(f);
      const data = await res.arrayBuffer();
      return new Promise((ok, no) => ctx.decodeAudioData(data, ok, no)); // older Safari has no promise form
    }));
  }
  /* Brings what is heard in line with what is wanted. Safe to call at any time. */
  async function update() {
    const ctx = TW.sound.context, name = off ? null : want;
    if (!ctx || ctx.state !== 'running') return;
    if (playing && playing.name !== name) stop();
    if (!name || playing || loading === name) return;
    loading = name;
    let buffers = null;
    try { buffers = await load(name); } catch (e) {} // no music is fine; the next scene tries again
    if (loading === name) loading = null;
    if (!buffers || playing || off || want !== name) return;
    const gain = ctx.createGain(), at = ctx.currentTime + 0.05;
    gain.gain.value = 0;
    gain.connect(ctx.destination);
    const parts = buffers.map((buffer, i) => {
      const source = ctx.createBufferSource(), part = ctx.createGain();
      source.buffer = buffer; source.loop = true; source.loopStart = FROM; source.loopEnd = FROM + SCENES[name].loop;
      part.gain.value = i ? (rushing ? RUSH : 0) : 1;
      source.connect(part); part.connect(gain); source.start(at, FROM);
      return { source, part };
    });
    playing = { name, gain, parts };
    glide(gain.gain, level(), 0.6);
  }

  TW.music = {
    get off() { return off; },
    get playing() { return playing && { name: playing.name, rush: rushing, volume: playing.gain.gain.value }; },
    update,
    /* 'menu', 'battle' or null for silence */
    scene(name) { want = name; rushing = false; quiet = false; update(); },
    rush(on) { if (on === rushing) return; rushing = on; if (playing && playing.parts[1]) glide(playing.parts[1].part.gain, on ? RUSH : 0, 1.5); },
    hush(on) { quiet = on; if (playing) glide(playing.gain.gain, level(), 0.4); },
    toggle() { off = !off; try { localStorage.setItem(KEY, off ? '1' : '0'); } catch (e) {} update(); return off; },
  };
})();
