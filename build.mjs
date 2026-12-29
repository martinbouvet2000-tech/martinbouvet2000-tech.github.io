// Static site generator. No dependency: `node build.mjs` writes the pages,
// `node build.mjs --check` rebuilds in memory and verifies the result.
import { readFileSync, writeFileSync, mkdirSync, existsSync } from 'node:fs';
import { dirname, join, normalize } from 'node:path';
import { createHash } from 'node:crypto';
import en from './src/content/en.mjs';
import fr from './src/content/fr.mjs';
import { sections, total, active } from './src/content/company.mjs';

const ROOT = import.meta.dirname;
const SITE = 'https://martinbouvet2000-tech.github.io/';
const LINKEDIN = 'https://www.linkedin.com/in/martin-bouvet-2465973aa';
const GITHUB = 'https://github.com/martinbouvet2000-tech';
// Order of the case studies: also drives the "next project" link.
const ORDER = ['founder-os', 'talos', 'nightshift', 'cortex', 'nous-deux', 'diavie', 'hao'];
// Pages of earlier versions that people may have bookmarked.
const REDIRECTS = { 'work/ai-os.html': 'nightshift.html' };

const esc = (s) => String(s).replaceAll('&', '&amp;').replaceAll('<', '&lt;').replaceAll('>', '&gt;').replaceAll('"', '&quot;');
const version = (f) => createHash('sha1').update(readFileSync(join(ROOT, f))).digest('hex').slice(0, 8);
const counts = { total, active };
const hashed = (f) => `${f}?v=${version(f)}`;
// Rendered scenes. Label positions come from the 3D camera, see src/3d.
const views = JSON.parse(readFileSync(join(ROOT, 'src/content/scene.json'), 'utf8'));
const FILMS = { 'founder-os': [1280, 800], talos: [1280, 800], nightshift: [1440, 900], cortex: [1200, 800], 'nous-deux': [800, 1040], diavie: [1200, 800] };
const other = { en: fr, fr: en };

function page(t, { path, title, description, body, cls = '' }) {
  const up = '../'.repeat((t.dir + path).split('/').length - 1);
  const o = other[t.lang];
  const home = up + t.dir || './';
  const url = (x) => SITE + x.dir + (path === 'index.html' ? '' : path);
  const swap = up + o.dir + (path === 'index.html' ? '' : path) || './';
  return `<!doctype html>
<html lang="${t.lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>${esc(title)}</title>
<meta name="description" content="${esc(description)}">
<link rel="canonical" href="${url(t)}">
<link rel="alternate" hreflang="en" href="${url(en)}">
<link rel="alternate" hreflang="fr" href="${url(fr)}">
<link rel="alternate" hreflang="x-default" href="${url(en)}">
<meta property="og:type" content="website">
<meta property="og:title" content="${esc(title)}">
<meta property="og:description" content="${esc(description)}">
<meta property="og:url" content="${url(t)}">
<meta property="og:image" content="${SITE}assets/og-${t.lang}.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#1d2f6f">
<link rel="icon" href="${up}assets/favicon.svg" type="image/svg+xml">
<link rel="preload" href="${up}assets/fonts/mona-sans.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="${up}assets/site.css?v=${version('assets/site.css')}">
</head>
<body class="${cls}">
<a class="skip" href="#main">${esc(t.ui.skip)}</a>
<header class="top"><div class="wrap">
  <a class="brand" href="${home}" aria-label="${esc(t.ui.home)}">Martin Bouvet</a>
  <nav>
    <a href="${home}#work">${esc(t.ui.work)}</a>
    <a href="${home}#about">${esc(t.ui.about)}</a>
    <a href="#contact">${esc(t.ui.contact)}</a>
    <a class="lang" href="${swap}" hreflang="${o.lang}" lang="${o.lang}">${t.other.label}</a>
  </nav>
</div></header>
<main id="main">
${body(up)}
</main>
<footer id="contact"><div class="wrap">
  <h2>${esc(t.contact.title)}</h2>
  <p class="links"><a class="btn" href="${LINKEDIN}">${esc(t.contact.linkedin)}</a><a class="btn quiet" href="${GITHUB}">${esc(t.contact.github)}</a></p>
  <p class="small">${esc(t.contact.foot)} ${esc(t.ui.updated)}.</p>
</div></footer>
</body>
</html>
`;
}

function film(id, t, up, extra = '') {
  const [w, h] = FILMS[id];
  const src = (ext) => `${up}${hashed(`assets/film/${id}.${ext}`)}`;
  return `<div class="film ${id}"><video width="${w}" height="${h}" muted playsinline preload="none" poster="${src('webp')}"${existsSync(join(ROOT, `assets/film/${id}-0.webp`)) ? ` data-first="${up}${hashed(`assets/film/${id}-0.webp`)}"` : ''} aria-label="${esc(t.films[id])}"><source src="${src('mp4')}" type="video/mp4"></video>${extra}</div>`;
}
const talk = (f) => `<div class="bubbles">${f.talk.map(([w, x]) => `<p class="${w}">${esc(x)}</p>`).join('')}</div>`;

const figs = {
  'founder-os': (f) => `<figure class="fig bars"><figcaption>${esc(f.chart)}</figcaption>${f.rows.map(([l, v]) => `<div class="bar"><span>${esc(l)}</span><b style="--v:${v}"><em>${v} s</em></b></div>`).join('')}<p class="target">${esc(f.target)}</p></figure>`,
  talos: (f) => `<figure class="fig talk">${f.talk.map(([w, x]) => `<p class="${w}">${esc(x)}</p>`).join('')}<figcaption>${esc(f.caption)}</figcaption></figure>`,
  nightshift: (f) => `<figure class="fig nights"><div class="grid" aria-hidden="true">${f.legend.map(([, n], k) => `<i class="n${k}"></i>`.repeat(n)).join('')}</div><ul>${f.legend.map(([l, n], k) => `<li><i class="n${k}"></i><b>${n}</b> ${esc(l)}</li>`).join('')}</ul><figcaption>${esc(f.caption)}</figcaption></figure>`,
};

// On the home page each system is a film, with its numbers in plain text next to it.
const under = {
  'founder-os': (f) => `<dl class="trio"><dt>${esc(f.chart)}</dt>${f.rows.map(([l, v]) => `<dd><b>${v} s</b> ${esc(l)}</dd>`).join('')}</dl>`,
  talos: (f) => `<p class="cap">${esc(f.caption)}</p>`,
  nightshift: (f) => `<dl class="trio"><dt>${esc(f.caption)}</dt>${f.legend.map(([l, n]) => `<dd><b>${n}</b> ${esc(l)}</dd>`).join('')}</dl>`,
};

function shot(p, up, lazy = true) {
  const [file, w, h, alt] = p.image;
  return `<img src="${up}assets/img/${file}" width="${w}" height="${h}" alt="${esc(alt)}"${lazy ? ' loading="lazy"' : ''}>`;
}

function home(t) {
  return page(t, { path: 'index.html', title: t.meta.title, description: t.meta.description, cls: 'home', body: (up) => {
    const h = t.hero;
    const p = t.projects;
    const link = (href) => (href.startsWith('http') ? href : href.startsWith('work/') ? href : up + href);
    const product = (id) => `<a class="product ${id}" href="work/${id}.html">${film(id, t, up)}<h3>${esc(p[id].name)}</h3><p>${esc(p[id].line)}</p></a>`;
    const scene = (k) => `${up}${hashed(`assets/scene/${k}.webp`)}`;
    return `<section class="hero" id="stage">
  <div class="view" id="view"><picture><source media="(max-width:860px)" srcset="${scene('m')}" width="${views.m.w}" height="${views.m.h}"><img src="${scene('d')}" width="${views.d.w}" height="${views.d.h}" alt="${esc(h.city)}" fetchpriority="high"></picture>
  <canvas id="scene" aria-hidden="true"></canvas></div>
  <div class="wrap">
    <div class="say"><h1>${esc(h.title).replace(/\S+-\S+/g, '<span class="nb">$&</span>')}</h1>
    <p class="intro">${esc(h.intro(counts))}</p></div>
    <div class="ask" role="group" aria-label="${esc(h.pick)}">${h.questions.map((q, i) => `<button type="button" data-q="${i}" aria-pressed="false">${esc(q.q)}</button>`).join('')}</div>
    <div class="out">
      <p class="idle">${esc(h.idle)}</p>
      <div class="run" hidden><p class="clock"><b id="clock">0.0</b> s <span id="speed"></span></p><div><p class="route" id="route"></p><p class="step" id="step"></p></div></div>
      <div class="ans" id="ans" aria-live="polite"></div>
    </div>
  </div>
  <button type="button" class="pause" id="pause" hidden>${esc(h.pause)}</button>
</section>
<div class="dusk">
<p class="note wrap">${esc(h.note)}</p>
<section class="wrap featured" id="work">
  <div class="lead"><h2>${esc(t.featured.title)}</h2><p>${esc(t.featured.intro)}</p></div>
  ${['founder-os', 'talos', 'nightshift'].map((id) => `<article class="feat ${id}">${film(id, t, up, id === 'talos' ? talk(t.featured.talos) : '')}<div class="txt"><p class="what">${esc(p[id].name)}</p><h3>${esc(t.featured[id].title)}</h3><p>${esc(t.featured[id].text)}</p><p><a class="more" href="work/${id}.html">${esc(t.ui.read)}<span class="vh">: ${esc(p[id].name)}</span></a></p>${under[id](t.featured[id])}</div></article>`).join('\n  ')}
</section>
<section class="wrap products">
  <div class="lead"><h2>${esc(t.products.title)}</h2><p>${esc(t.products.intro)}</p></div>
  <div class="shelf">${['cortex', 'nous-deux', 'diavie'].map(product).join('')}</div>
  <h3 class="alsoh">${esc(t.also.title)}</h3>
  <ul class="also">${t.also.items.map((x) => `<li><a href="${link(x.href)}">${esc(x.name)}</a><span>${esc(x.text)}</span></li>`).join('')}</ul>
</section>
</div>
<section class="where"><div class="wrap">
  <div class="lead"><h2>${esc(t.where.title)}</h2><p>${esc(t.where.text)}</p></div>
  <div class="split">${[t.where.local, t.where.cloud].map(([a, b]) => `<div><h3>${esc(a)}</h3><ul>${b.map((x) => `<li>${esc(x)}</li>`).join('')}</ul></div>`).join('')}<div class="nextq"><h3>${esc(t.where.nextTitle)}</h3><p>${esc(t.where.next)}</p></div></div>
</div></section>
<section class="wrap about" id="about">
  <h2>${esc(t.about.title)}</h2>
  <div>${t.about.text.map((x) => `<p>${esc(x)}</p>`).join('')}</div>
  <dl>${t.about.facts.map(([a, b]) => `<div><dt>${esc(a)}</dt><dd>${esc(b)}</dd></div>`).join('')}</dl>
</section>
<script type="application/json" id="data">${JSON.stringify({ speed: h.speed, questions: h.questions, lang: t.lang, pause: h.pause, play: h.play, names: { db: h.db, desk: h.desk, ...Object.fromEntries(sections.map((x) => [x.id, x[t.lang]])) }, views: Object.fromEntries(Object.entries(views).map(([k, v]) => [k, { ...v, files: Object.fromEntries(['day', 'dusk', 'tint', 'l0', 'l1', 'l2', 'geo'].map((n) => [n, `${up}${hashed(`assets/scene/${k}-${n}.jpg`)}`])) }])) }).replaceAll('<', '\\u003c')}</script>
<script src="${up}assets/site.js?v=${version('assets/site.js')}" defer></script>`;
  } });
}

function work(t, id) {
  const p = t.projects[id];
  const nextId = ORDER[(ORDER.indexOf(id) + 1) % ORDER.length];
  const block = ([h, items]) => `<section><h2>${esc(h)}</h2><div>${Array.isArray(items[0]) ? `<ul class="dec">${items.map(([a, b]) => `<li><b>${esc(a)}</b> ${esc(b)}</li>`).join('')}</ul>` : items.map((x) => `<p>${esc(x)}</p>`).join('')}</div></section>`;
  return page(t, { path: `work/${id}.html`, title: `${p.name}, Martin Bouvet`, description: p.line, cls: 'case', body: (up) => {
    const visual = p.image
      ? `<figure class="visual${p.portrait ? ' portrait' : ''}">${shot(p, up, false)}<figcaption>${esc(p.imageNote)}</figcaption></figure>`
      : figs[id] ? `<div class="visual">${figs[id](t.featured[id])}</div>` : '';
    const opening = FILMS[id] ? `<div class="wrap opening">${film(id, t, up)}</div>` : '';
    return `<header class="chead"><div class="wrap"><h1>${esc(p.name)}</h1><p class="line">${esc(p.line)}</p>${p.links ? `<p class="links">${p.links.map(([a, b], i) => `<a class="btn${i ? ' quiet' : ''}" href="${b}">${esc(a)}</a>`).join('')}</p>` : ''}</div>${opening}</header>
<div class="wrap cbody">
  <dl class="facts" aria-label="${esc(t.ui.facts)}">${p.facts(counts).map(([a, b]) => `<div><dt>${esc(a)}</dt><dd>${esc(b)}</dd></div>`).join('')}</dl>
  ${visual}
  ${p.sections.map(block).join('\n  ')}
  <dl class="numbers">${p.numbers.map(([a, b]) => `<div><dt>${esc(a)}</dt><dd>${esc(b)}</dd></div>`).join('')}</dl>
  <nav class="pn"><a href="../#work">${esc(t.ui.back)}</a><a class="nx" href="${nextId}.html"><span>${esc(t.ui.next)}</span><u>${esc(t.projects[nextId].name)}</u></a></nav>
</div>${FILMS[id] ? `\n<script src="${up}assets/site.js?v=${version('assets/site.js')}" defer></script>` : ''}`;
  } });
}

const out = {};
for (const t of [en, fr]) {
  out[`${t.dir}index.html`] = home(t);
  for (const id of ORDER) out[`${t.dir}work/${id}.html`] = work(t, id);
  for (const [from, to] of Object.entries(REDIRECTS)) {
    out[t.dir + from] = `<!doctype html><html lang="${t.lang}"><head><meta charset="utf-8"><title>Martin Bouvet</title><meta name="robots" content="noindex"><link rel="canonical" href="${SITE}${t.dir}work/${to}"><meta http-equiv="refresh" content="0; url=${to}"></head><body><a href="${to}">${to}</a></body></html>\n`;
  }
}
// GitHub Pages serves 404.html at any depth, so its links are absolute.
out['404.html'] = `<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>${esc(en.ui.notfound)}</title><meta name="robots" content="noindex"><link rel="icon" href="/assets/favicon.svg"><link rel="stylesheet" href="/assets/site.css?v=${version('assets/site.css')}"></head><body class="lost"><main class="wrap"><h1>${esc(en.ui.notfound)}</h1><p lang="fr">${esc(fr.ui.notfound)}</p><p class="links"><a class="btn" href="/">${esc(en.ui.notfoundLink)}</a><a class="btn quiet" href="/fr/" lang="fr">${esc(fr.ui.notfoundLink)}</a></p></main></body></html>\n`;
const urls = Object.keys(out).filter((f) => !out[f].includes('noindex')).map((f) => SITE + f.replace(/index\.html$/, ''));
out['sitemap.xml'] = `<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">${[...urls, `${SITE}ville/`].map((u) => `<url><loc>${u}</loc></url>`).join('')}</urlset>\n`;

function check() {
  const errors = [];
  for (const [f, html] of Object.entries(out)) {
    if (!existsSync(join(ROOT, f)) || readFileSync(join(ROOT, f), 'utf8') !== html) errors.push(`${f}: out of date, run node build.mjs`);
    if (/[\u2013\u2014]/.test(html)) errors.push(`${f}: contains a long dash`);
    if (/undefined|\[object/.test(html)) errors.push(`${f}: missing content`);
    if (/[\w.]+@[\w-]+\.\w|\.ts\.net/.test(html)) errors.push(`${f}: looks like an e-mail or a private host`);
    if (!f.endsWith('.html')) continue;
    for (const [, href] of html.matchAll(/(?:href|src|poster|srcset)="([^"]*)"/g)) {
      if (/^(https?:|#)/.test(href)) continue;
      const [path] = href.split(/[?#]/);
      let target = normalize(path.startsWith('/') ? path.slice(1) || '.' : join(dirname(f), path));
      if (path.endsWith('/') || path === '' || target === '.') target = join(target, 'index.html');
      if (!out[target] && !existsSync(join(ROOT, target))) errors.push(`${f}: broken link ${href}`);
    }
  }
  const shape = (v) => (typeof v === 'function' ? shape(v(counts)) : Array.isArray(v) ? v.map(shape) : v && typeof v === 'object' ? Object.fromEntries(Object.entries(v).map(([k, x]) => [k, shape(x)])) : typeof v);
  if (JSON.stringify(shape(en)) !== JSON.stringify(shape(fr))) errors.push('content: English and French do not have the same structure');
  if (errors.length) { console.error(errors.join('\n')); process.exit(1); }
  console.log(`ok: ${Object.keys(out).length} files, ${active} of ${total} agents active`);
}

if (process.argv.includes('--check')) check();
else {
  for (const [f, html] of Object.entries(out)) { mkdirSync(dirname(join(ROOT, f)), { recursive: true }); writeFileSync(join(ROOT, f), html); }
  check();
}
