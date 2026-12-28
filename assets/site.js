// The replay in the hero. Everything else on the site works without JavaScript.
(() => {
  const $ = (id) => document.getElementById(id);
  const data = JSON.parse($('data').textContent);
  const city = $('city');
  const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const buttons = [...document.querySelectorAll('[data-q]')];
  const number = new Intl.NumberFormat(data.lang, { minimumFractionDigits: 1, maximumFractionDigits: 1 });
  let run = 0;
  let spark;

  // Opening: the agents on duty switch their lights on.
  document.documentElement.classList.add('js');
  city.querySelectorAll('.on').forEach((w, i) => { w.style.transitionDelay = still ? '0s' : `${0.25 + ((i * 7) % 17) * 0.07}s`; });
  requestAnimationFrame(() => requestAnimationFrame(() => city.classList.add('awake')));
  setTimeout(() => city.querySelectorAll('.on').forEach((w) => { w.style.transitionDelay = ''; }), 2200);

  const wait = (ms) => new Promise((done) => setTimeout(done, ms));
  const building = (id) => city.querySelector(`[data-id="${id}"]`);
  const light = (id) => building(id).classList.add('hit');

  function centre(el) {
    const a = el.getBoundingClientRect();
    const c = city.getBoundingClientRect();
    return [a.left - c.left + a.width / 2, a.top - c.top + a.height / 2];
  }

  async function fly(from, to, ms) {
    if (still) return;
    spark?.remove();
    spark = Object.assign(document.createElement('span'), { className: 'spark' });
    city.append(spark);
    const [x0, y0] = centre(from);
    const [x1, y1] = centre(to);
    const top = Math.min(y0, y1) - 30;
    const frames = Array.from({ length: 21 }, (_, i) => {
      const t = i / 20;
      const x = x0 + (x1 - x0) * t;
      const y = (1 - t) ** 2 * y0 + 2 * t * (1 - t) * top + t ** 2 * y1;
      return { transform: `translate(${x}px, ${y}px)` };
    });
    const own = spark;
    await own.animate(frames, { duration: ms, easing: 'cubic-bezier(.4,0,.3,1)', fill: 'forwards' }).finished.catch(() => {});
    own.remove();
  }

  async function play(i) {
    const id = ++run;
    const live = () => id === run;
    const q = data.questions[i];
    const total = still ? 0 : (q.seconds * 1000) / q.rate;
    buttons.forEach((b, k) => b.setAttribute('aria-pressed', k === i));
    document.querySelector('.idle').hidden = true;
    document.querySelector('.run').hidden = false;
    city.classList.add('busy');
    city.querySelectorAll('.hit').forEach((b) => b.classList.remove('hit'));
    spark?.remove();
    $('ans').textContent = '';
    $('route').textContent = q.route;
    $('speed').textContent = q.rate > 1 && !still ? data.speed : '';

    const start = performance.now();
    (function tick() {
      if (!live()) return;
      const t = total ? Math.min((performance.now() - start) / total, 1) : 1;
      $('clock').textContent = number.format(t * q.seconds);
      $('step').textContent = q.steps[Math.min(Math.floor(t * q.steps.length), q.steps.length - 1)];
      if (t < 1) requestAnimationFrame(tick);
    })();

    let from = buttons[i];
    const hop = Math.min(700, total * 0.6);
    for (const [k, target] of q.target.entries()) {
      if (k) await wait(total * 0.45);
      if (!live()) return;
      await fly(from, building(target).querySelector('i'), hop);
      if (!live()) return;
      light(target);
      from = building(target).querySelector('i');
    }
    await wait(Math.max(0, start + total - performance.now()));
    if (!live()) return;
    city.classList.remove('busy');
    const answer = document.createElement('p');
    answer.textContent = q.a;
    const bill = document.createElement('p');
    bill.textContent = `${q.time}, ${q.cost}`;
    $('ans').append(answer, bill);
  }

  buttons.forEach((b, i) => b.addEventListener('click', () => play(i)));
})();
