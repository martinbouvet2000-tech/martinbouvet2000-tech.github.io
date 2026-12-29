// The city in the hero is lit in real time. Each section of the company was rendered once with only
// its own lights on; adding those renders together, in linear light, relights the scene for real.
// Without JavaScript or WebGL the page shows a still image and stays complete.
(() => {
  const $ = (id) => document.getElementById(id);
  const wait = (ms) => new Promise((done) => setTimeout(done, ms));
  const root = document.documentElement;
  const calm = root.classList.contains('calm'); // the choice made here, else the system setting (see the script in <head>)

  // Many computers have their animations switched off to run faster. The page then moves nothing by itself, and offers to.
  document.querySelectorAll('.anim').forEach((b) => {
    if (calm) b.textContent = b.dataset.on;
    b.hidden = !calm && b.classList.contains('go');
    b.addEventListener('click', () => {
      const next = calm ? 'on' : 'off';
      try {
        localStorage.setItem('motion', next);
        if (!b.classList.contains('go')) sessionStorage.setItem('back', '1');
        location.reload();
      } catch { location.search = `?motion=${next}`; }
    });
  });

  try {
    if (sessionStorage.getItem('back')) document.querySelector('.small .anim').focus({ preventScroll: true }); // the keyboard stays where it was
    sessionStorage.removeItem('back');
  } catch { /* no storage */ }

  // Films: play once when they come into view, again on hover. Nothing loads before that.
  const films = [...document.querySelectorAll('.film video')];
  const play = (v) => { v.closest('.film').classList.remove('playing'); void v.offsetWidth; v.closest('.film').classList.add('playing'); v.currentTime = 0; v.play().catch((e) => { if (e.name === 'NotAllowedError' && v.dataset.last) { v.poster = v.dataset.last; v.load(); } }); };
  if (!calm && 'IntersectionObserver' in window) {
    root.classList.add('motion');
    const near = new IntersectionObserver((all) => all.forEach((e) => { if (e.isIntersecting) { e.target.preload = 'auto'; near.unobserve(e.target); } }), { rootMargin: '900px 0px' });
    const seen = new IntersectionObserver((all) => all.forEach((e) => { if (e.isIntersecting) { play(e.target); seen.unobserve(e.target); } }), { threshold: 0.45 });
    films.forEach((v) => { if (v.dataset.first) { v.dataset.last = v.poster; v.poster = v.dataset.first; } near.observe(v); seen.observe(v); v.closest('a, .film').addEventListener('mouseenter', () => { if (v.ended) play(v); }); });
  }

  // The rented card: off until someone switches it on, like the real one.
  document.querySelectorAll('.switch').forEach((b) => {
    b.hidden = false;
    b.addEventListener('click', () => {
      const on = b.getAttribute('aria-pressed') !== 'true';
      b.setAttribute('aria-pressed', on);
      b.textContent = on ? b.dataset.off : b.dataset.on;
      b.closest('.scale').classList.toggle('powered', on);
    });
  });

  /* The shot: the page scroll moves one camera from the city to the chip */
  const trip = $('trip');
  let gone = 0;
  if (trip) {
    const width = matchMedia('(max-width: 860px)');
    const narrow = width.matches;
    width.addEventListener('change', () => setTimeout(() => { if (width.matches !== narrow && !matchMedia('print').matches) location.reload(); }, 400)); // phone and desktop use different films and views
    const screen = trip.querySelector('.screen');
    const aimAt = (el, n) => {
      const k = Math.min((n - 1) / 60, 1);
      const e = k * k * (3 - 2 * k);
      el.style.objectPosition = `${80 - 30 * e}% ${100 - 50 * e}%`;
    };
    const beats = [...trip.querySelectorAll('.beat')];
    const far = $('far');
    const FRAMES = 300;
    const START = narrow ? 14 : 1;
    const say = new Intl.NumberFormat(root.lang, { maximumSignificantDigits: 2 });
    const DIST = JSON.parse($('data').textContent).far;
    let reel = null;
    // Until the film is ready, or if it never is, the stills carry the story.
    const plates = JSON.parse(screen.dataset.steps).map(([n, wide, tall]) => {
      const img = Object.assign(document.createElement('img'), { alt: '' });
      if (!narrow) aimAt(img, n);
      screen.append(img);
      return { n, img, src: narrow ? tall : wide };
    });
    const plate = () => {
      const i = plates.reduce((best, p, k) => (Math.abs(p.n - want) < Math.abs(plates[best].n - want) ? k : best), 0);
      plates.forEach((p, k) => {
        if ((k === i || calm) && !p.img.src) p.img.src = p.src;
        p.img.classList.toggle('on', k <= i); // each one fades in over the one before
      });
      if (calm) at = plates[i].n;
    };
    const hero = document.querySelector('.hero');
    const pin = () => { if (!narrow) hero.style.top = `${Math.min(0, innerHeight - hero.offsetHeight)}px`; }; // taller than the screen: let it scroll to its end first
    let want = START;
    let at = START;
    const load = async (src) => {
      const v = Object.assign(document.createElement('video'), { muted: true, playsInline: true, preload: 'auto' });
      v.setAttribute('playsinline', '');
      v.src = URL.createObjectURL(await (await fetch(src)).blob());
      v.style.opacity = 0;
      screen.append(v);
      const wake = () => v.play().then(() => v.pause()).catch(() => {});
      const loaded = new Promise((ok, no) => { v.onloadeddata = ok; v.onerror = no; });
      v.load();
      if (narrow) { wake(); addEventListener('touchend', wake, { once: true }); } // iPhones may wait for a play, or for a touch, before decoding
      await loaded.catch((e) => { v.remove(); throw e; });
      v.currentTime = (at - 0.5) / 24;
      await new Promise((ok) => { v.onseeked = ok; setTimeout(ok, 1500); });
      v.onseeked = null;
      v.style.opacity = 1;
      const old = reel;
      reel = v;
      if (old) setTimeout(() => { URL.revokeObjectURL(old.src); old.remove(); }, 400);
      trip.classList.add('ready');
    };
    const { d, s, m } = screen.dataset;
    const slow = navigator.connection?.saveData;
    const begin = () => (narrow ? load(m) : load(s).then(() => (slow ? 0 : load(d)))).catch(() => {});
    root.classList.add('shot');
    if (calm) trip.classList.add('ready');
    else if (document.readyState === 'complete') begin(); else addEventListener('load', begin);
    const read = () => {
      const r = trip.getBoundingClientRect();
      const y = -r.top;
      const h = innerHeight;
      gone = narrow ? 0 : Math.max(0, y / h);
      const lead = narrow ? 0 : 0.3 * h; // the film first covers the hero, frame for frame
      const p = Math.min(Math.max((y - lead) / (r.height - h - lead - 0.25 * h), 0), 1);
      want = START + p * (FRAMES - START);
      trip.style.setProperty('--show', narrow ? 1 : Math.min(Math.max(y / (0.22 * h), 0), 1).toFixed(3));
      trip.classList.toggle('on', y > 4 && r.bottom > 0);
      document.body.classList.toggle('away', !narrow && y > 0.05 * h);
      beats.forEach((b) => b.classList.toggle('in', want >= b.dataset.in && want <= b.dataset.out));
      trip.classList.toggle('moving', want > START + 3);
      if (!reel && (narrow || y > 0)) {
        plate();
      }
    };
    (function roll() {
      requestAnimationFrame(roll);
      if (!calm) at += (want - at) * 0.16;
      if (Math.abs(want - at) < 0.05) at = want;
      const cm = DIST[Math.min(Math.round(at), FRAMES) - 1];
      far.textContent = cm >= 100 ? `${say.format(cm / 100)} m` : `${say.format(cm)} cm`;
      far.parentElement.classList.toggle('near', cm < 200);
      if (!reel || reel.seeking) return;
      const time = (Math.round(at) - 0.5) / 24;
      if (Math.abs(reel.currentTime - time) > 0.02) reel.currentTime = time;
      if (!narrow) { // start on the crop of the hero, then centre the frame on the way in
        aimAt(reel, at);
      }
    })();
    addEventListener('scroll', read, { passive: true });
    addEventListener('resize', () => { pin(); read(); });
    if ('ResizeObserver' in window) new ResizeObserver(() => { pin(); read(); }).observe(hero); // an answer makes it taller
    pin();
    read();
  }

  const stage = $('stage');
  if (!stage) return;
  const data = JSON.parse($('data').textContent);
  const phone = matchMedia('(max-width: 860px)').matches;
  const view = data.views[phone ? 'm' : 'd'];
  const box = $('view');
  const canvas = $('scene');
  const buttons = [...document.querySelectorAll('[data-q]')];
  const number = new Intl.NumberFormat(data.lang, { minimumFractionDigits: 1, maximumFractionDigits: 1 });
  const IDS = ['patron', 'db', 'desk', 'documents', 'business', 'school', 'studio', 'doctor'];
  const BASE = [0.95, 0.5, 0.5, 0.85, 0.85, 0.85, 0.85, 0.85];

  /* Lights: current level, target level, one per section */
  const now = BASE.slice();
  let aim = BASE.slice();
  let night = 1;
  let nightAim = 1;
  let zoom = 0;
  let rise = 0; // the name comes up from behind the skyline
  let risen = 1;
  const name = document.querySelector('.name');
  const mouse = [0, 0];
  const mouseAim = [0, 0];
  let paused = calm;

  /* Name tags follow the same crop as the picture */
  const tags = {};
  for (const [id, name] of Object.entries(data.names)) {
    tags[id] = Object.assign(document.createElement('span'), { className: 'tag', textContent: name });
    box.append(tags[id]);
  }
  function crop() {
    const w = box.clientWidth;
    const h = box.clientHeight;
    const k = Math.max(w / view.w, h / view.h);
    return { w, h, k, x: (w - view.w * k) * view.fx, y: (h - view.h * k) * view.fy };
  }
  function place() {
    const c = crop();
    for (const [id, tag] of Object.entries(tags)) {
      const [x0, y0, x1] = view.pos[id];
      tag.style.transform = `translate(${c.x + ((x0 + x1) / 2) * view.w * c.k}px, ${c.y + y0 * view.h * c.k}px) translate(-50%, -100%)`;
    }
  }
  place();
  new ResizeObserver(place).observe(box);

  const VERT = 'attribute vec2 p;varying vec2 v;void main(){v=p;gl_Position=vec4(p,0.,1.);}';
  const FRAG = `precision highp float;varying vec2 v;
uniform sampler2D day,dusk,tint,l0,l1,l2,geo;uniform vec4 fit;uniform vec2 shift;uniform vec4 a,b;uniform float night,time,zoom,dim,rise;uniform sampler2D name;uniform vec4 at;
vec3 sq(vec3 c){return c*c;}
vec3 cb(vec3 c){return c*c*c;}
vec3 agx(vec3 c){
 c=mat3(.6274,.0691,.0164,.3293,.9195,.0880,.0433,.0113,.8956)*c;
 c=mat3(.856627153315983,.137318972929847,.11189821299995,.0951212405381588,.761241990602591,.0767994186031903,.0482516061458583,.101439036467562,.811302368396859)*c;
 c=clamp((log2(max(c,1e-10))+12.47393)/16.499999,0.,1.);
 vec3 x2=c*c,x4=x2*x2;c=15.5*x4*x2-40.14*x4*c+31.96*x4-6.868*x2*c+.4298*x2+.1191*c-.00232;
 c=mat3(1.1271005818144368,-.1413297634984383,-.14132976349843826,-.11060664309660323,1.157823702216272,-.11060664309660294,-.016493938717834573,-.016493938717834257,1.2519364065950405)*c;
 c=pow(max(c,0.),vec3(2.2));
 c=clamp(mat3(1.6605,-.1246,-.0182,-.5876,1.1329,-.1006,-.0728,-.0083,1.1187)*c,0.,1.);
 return mix(1.055*pow(c,vec3(1./2.4))-.055,c*12.92,step(c,vec3(.0031308)));}
float hash(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}
void main(){
 vec2 uv=vec2(v.x*.5+.5,.5-v.y*.5)*fit.xy+fit.zw;
 vec2 g=texture2D(geo,uv).rg;
 vec2 q=uv+shift*(g.r-.45);
 q=mix(q,vec2(.6,.72)+(q-vec2(.6,.72))*.955,zoom*(.35+g.r));
 g=texture2D(geo,q).rg;
 float far=clamp((q.y-.74)*4.,.12,1.);
 q+=g.g*far*vec2(sin(q.y*420.+time*1.1+q.x*9.)*.0004,sin(q.y*260.-time*1.4+q.x*7.)*.0006);
 vec3 amb=mix(sq(texture2D(day,q).rgb)*2.6,sq(texture2D(dusk,q).rgb)*1.4*dim,night);
 vec3 m0=cb(texture2D(l0,q).rgb),m1=cb(texture2D(l1,q).rgb),m2=cb(texture2D(l2,q).rgb);
 float lamp=dot(m0,a.xyz)+dot(m1,vec3(a.w,b.xy))+dot(m2.xy,b.zw);
 vec3 c=agx(amb+texture2D(tint,q).rgb*lamp*9.);
 vec2 n=(vec2(v.x*.5+.5,.5-v.y*.5)-at.xy+shift*.9)/at.zw;n.y-=(1.-rise)*1.25;
 if(n.x>0.&&n.x<1.&&n.y>0.&&n.y<1.){float ink=texture2D(name,n).r*(1.-texture2D(l2,q).b)*smoothstep(0.,.35,rise);c=mix(c,mix(vec3(1.,.985,.96),c*1.25+.12,.10+.16*n.y),ink);}
 gl_FragColor=vec4(c+(hash(gl_FragCoord.xy)-.5)/170.,1.);}`;

  let draw = () => {};
  async function start() {
    const gl = canvas.getContext('webgl', { alpha: false, antialias: false, powerPreference: 'high-performance' });
    if (!gl || gl.getParameter(gl.MAX_TEXTURE_SIZE) < view.w) throw new Error('no webgl');
    const names = ['day', 'dusk', 'tint', 'l0', 'l1', 'l2', 'geo', 'name'];
    const images = await Promise.all(names.map((n) => new Promise((ok, no) => {
      const i = new Image();
      i.onload = () => ok(i);
      i.onerror = no;
      i.src = view.files[n];
    })));
    await Promise.all(images.map((i) => i.decode?.()));
    const program = gl.createProgram();
    for (const [type, text] of [[gl.VERTEX_SHADER, VERT], [gl.FRAGMENT_SHADER, FRAG]]) {
      const s = gl.createShader(type);
      gl.shaderSource(s, text);
      gl.compileShader(s);
      if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(s));
      gl.attachShader(program, s);
    }
    gl.linkProgram(program);
    gl.useProgram(program);
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
    gl.enableVertexAttribArray(0);
    gl.bindAttribLocation(program, 0, 'p');
    gl.vertexAttribPointer(gl.getAttribLocation(program, 'p'), 2, gl.FLOAT, false, 0, 0);
    images.forEach((img, i) => {
      gl.activeTexture(gl.TEXTURE0 + i);
      gl.bindTexture(gl.TEXTURE_2D, gl.createTexture());
      gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL, gl.NONE);
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, img);
      for (const [a, b] of [[gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE], [gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR]]) gl.texParameteri(gl.TEXTURE_2D, a, b);
      gl.uniform1i(gl.getUniformLocation(program, names[i]), i);
    });
    const u = Object.fromEntries(['fit', 'shift', 'a', 'b', 'night', 'time', 'zoom', 'dim', 'rise', 'at'].map((n) => [n, gl.getUniformLocation(program, n)]));
    canvas.addEventListener('webglcontextlost', () => { draw = () => {}; stage.classList.remove('live'); });
    let dim = 1;
    draw = (t) => {
      const c = crop();
      const ratio = Math.min(devicePixelRatio || 1, phone ? 2 : 1.6);
      const w = Math.round(c.w * ratio);
      const h = Math.round(c.h * ratio);
      if (canvas.width !== w || canvas.height !== h) { canvas.width = w; canvas.height = h; gl.viewport(0, 0, w, h); }
      dim += ((stage.classList.contains('busy') ? 0.62 : 1) - dim) * 0.05;
      gl.uniform4f(u.fit, c.w / (view.w * c.k), c.h / (view.h * c.k), -c.x / (view.w * c.k), -c.y / (view.h * c.k));
      gl.uniform2f(u.shift, mouse[0], mouse[1]);
      gl.uniform4f(u.a, ...now.slice(0, 4));
      gl.uniform4f(u.b, ...now.slice(4));
      gl.uniform1f(u.night, night);
      gl.uniform1f(u.time, t / 1000);
      gl.uniform1f(u.zoom, zoom);
      gl.uniform1f(u.dim, dim);
      const aimed = stage.classList.contains('asked') || gone > 0.02 ? 0 : risen;
      rise += (aimed - rise) * (calm ? 1 : 0.055);
      gl.uniform1f(u.rise, rise);
      const [o, n] = [box.getBoundingClientRect(), name.getBoundingClientRect()];
      gl.uniform4f(u.at, (n.left - o.left) / o.width, (n.top - o.top) / o.height, n.width / o.width, n.height / o.height);
      gl.drawArrays(gl.TRIANGLES, 0, 3);
    };
    return true;
  }

  let visible = true;
  new IntersectionObserver(([e]) => { visible = e.isIntersecting; }).observe(stage);
  let last = 0;
  let clock = 0;
  function frame(t) {
    requestAnimationFrame(frame);
    const dt = Math.min(t - last, 60);
    last = t;
    if (!visible || document.hidden) return;
    const settle = Math.abs(rise - (stage.classList.contains('asked') || gone > 0.02 ? 0 : risen)) > 0.004 || now.some((n, i) => Math.abs(n - aim[i]) > 0.003) || Math.abs(night - nightAim) > 0.002;
    if (paused && !settle && !(calm && !clock)) return;
    if (!paused || !clock) clock += dt || 1;
    const ease = 1 - Math.exp(-dt / 150);
    now.forEach((n, i) => { now[i] += (aim[i] - n) * (calm ? 1 : ease); });
    if (!paused) {
      const sway = phone ? Math.sin(t / 3400) * 0.0045 : 0;
      mouse[0] += (mouseAim[0] + sway - mouse[0]) * 0.05;
      mouse[1] += (mouseAim[1] - mouse[1]) * 0.05;
    }
    draw(clock);
  }
  if (!phone) {
    addEventListener('pointermove', (e) => {
      mouseAim[0] = (e.clientX / innerWidth - 0.5) * 0.017;
      mouseAim[1] = (e.clientY / innerHeight - 0.5) * 0.006;
    }, { passive: true });
  }

  /* Opening: the afternoon ends, then the active agents switch their lights on */
  let opening = false;
  async function open() {
    opening = true;
    night = 0; nightAim = 1; zoom = 1; risen = 0;
    now.fill(0);
    aim = now.slice();
    draw(0);
    stage.classList.add('live');
    const begin = performance.now();
    (function dusk() {
      const k = Math.min((performance.now() - begin - 350) / 3000, 1);
      const s = k <= 0 ? 0 : k * k * (3 - 2 * k);
      night = opening ? s : 1;
      const z = Math.min((performance.now() - begin) / 5200, 1);
      zoom = (1 - z) ** 3;
      if (z < 1) requestAnimationFrame(dusk);
    })();
    await wait(900);
    risen = 1;
    await wait(600);
    for (const i of [5, 4, 6, 1, 3, 7, 2, 0]) {
      if (!opening) return;
      now[i] = BASE[i] * 0.55;
      aim[i] = 0;
      await wait(70);
      if (!opening) return;
      aim[i] = BASE[i];
      await wait(i === 2 ? 420 : 190);
    }
    opening = false;
  }

  const still = stage.querySelector('img');
  if (!calm) stage.classList.add('dark');
  const late = setTimeout(() => stage.classList.remove('dark'), 5000);
  start().then(() => {
    clearTimeout(late);
    requestAnimationFrame(frame);
    if (calm || !stage.classList.contains('dark') || run) { stage.classList.add('live'); draw(1); } else open();
    stage.classList.remove('dark');
    $('pause').hidden = calm;
  }).catch(() => { clearTimeout(late); stage.classList.remove('dark', 'live'); still.loading = 'eager'; });

  $('pause').addEventListener('click', () => {
    paused = !paused;
    $('pause').textContent = paused ? data.play : data.pause;
  });

  /* The replay: light goes where the question goes */
  let run = 0;
  async function ask(i) {
    const id = ++run;
    const live = () => id === run;
    const q = data.questions[i];
    const total = calm ? 0 : (q.seconds * 1000) / q.rate;
    opening = false;
    buttons.forEach((b, k) => b.setAttribute('aria-pressed', k === i));
    document.querySelector('.idle').hidden = true;
    document.querySelector('.run').hidden = false;
    stage.classList.add('busy', 'asked');
    if (phone) document.querySelector('.out').scrollIntoView({ block: 'end', behavior: calm ? 'auto' : 'smooth' });
    Object.values(tags).forEach((t) => t.classList.remove('hit'));
    $('ans').textContent = '';
    $('route').textContent = q.route;
    $('speed').textContent = q.rate > 1 && !calm ? data.speed : '';
    aim = BASE.map((b) => b * 0.07);

    const begin = performance.now();
    (function tick() {
      if (!live()) return;
      const t = total ? Math.min((performance.now() - begin) / total, 1) : 1;
      $('clock').textContent = number.format(t * q.seconds);
      $('step').textContent = q.steps[Math.min(Math.floor(t * q.steps.length), q.steps.length - 1)];
      if (t < 1) requestAnimationFrame(tick);
    })();
    for (const [k, target] of q.target.entries()) {
      await wait(k ? total * 0.5 : Math.min(260, total * 0.3));
      if (!live()) return;
      aim[IDS.indexOf(target)] = 2.1;
      tags[target].classList.add('hit');
    }
    await wait(Math.max(0, begin + total - performance.now()));
    if (!live()) return;
    stage.classList.remove('busy');
    aim = BASE.map((b, k) => (q.target.includes(IDS[k]) ? 1.9 : b * 0.1));
    const answer = document.createElement('p');
    answer.textContent = q.a;
    const bill = document.createElement('p');
    bill.textContent = `${q.time}, ${q.cost}`;
    $('ans').append(answer, bill);
  }
  buttons.forEach((b, i) => b.addEventListener('click', () => ask(i)));
})();
