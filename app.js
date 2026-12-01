{
const $ = s => document.querySelector(s);
const esc = v => String(v ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const lang = document.documentElement.lang === 'en' ? 'en' : 'it';
const BASE = document.documentElement.dataset.base || '';
const t = v => (v && typeof v === 'object') ? (v[lang] ?? v.it) : v;
const UI = {
  it: { n: { concerts: ['concerto', 'concerti'], cities: ['città', 'città'], countries: ['paese', 'paesi'] }, all: 'Tutti', showall: n => `Mostra tutti (${n})`, inyear: y => y === 'all' ? 'Tutti gli anni' : `Nel ${y}`, details: 'Dettagli', more: 'Scopri di più', playVideo: 'Guarda il video', playAlbum: 'Ascolta il disco', none: 'Nessun concerto con questi filtri.', menuOpen: 'Apri il menu', menuClose: 'Chiudi il menu',
        C: { IT: 'Italia', IE: 'Irlanda', FR: 'Francia', DE: 'Germania', CH: 'Svizzera', ES: 'Spagna', SI: 'Slovenia' } },
  en: { n: { concerts: ['concert', 'concerts'], cities: ['city', 'cities'], countries: ['country', 'countries'] }, all: 'All', showall: n => `Show all (${n})`, inyear: y => y === 'all' ? 'All years' : `In ${y}`, details: 'Details', more: 'Learn more', playVideo: 'Play video', playAlbum: 'Play album', none: 'No concerts match these filters.', menuOpen: 'Open menu', menuClose: 'Close menu',
        C: { IT: 'Italy', IE: 'Ireland', FR: 'France', DE: 'Germany', CH: 'Switzerland', ES: 'Spain', SI: 'Slovenia' } }
};
const u = () => UI[lang];
const pl = (k, n) => u().n[k][n === 1 ? 0 : 1];
const fmt = (d, o) => new Intl.DateTimeFormat(lang === 'it' ? 'it-IT' : 'en-GB', o).format(new Date(d + 'T12:00:00'));

let C = null, map = null, layer = null, markers = {}, year = 'all', hidden = new Set(), lastByCity = {};
const projById = id => C.projects.find(p => p.id === id) || C.projectOther;
const pname = p => t(p.name);
const cityName = g => (lang === 'en' && g.cityEn) || g.city;
const venueName = g => (lang === 'en' && g.venueEn) || g.venue;
const place = g => {
  const country = u().C[g.country] || g.country;
  if (!g.city || g.city === 'Francia') return country;
  if (lang === 'en') return `${cityName(g)} (${country})`;
  if (g.country !== 'IT') return `${g.city} (${country})`;
  return g.prov ? `${g.city} (${g.prov})` : g.city;
};

const externalLinks = (root = document) => root.querySelectorAll('a[href^="http"]').forEach(a => {
  if (a.host === location.host) return;
  a.target = '_blank';
  a.rel = 'noopener noreferrer';
});
new MutationObserver(ms => ms.forEach(m => m.addedNodes.forEach(n => { if (n.nodeType === 1) externalLinks(n.matches && n.matches('a') ? n.parentNode : n); })))
  .observe(document.body, { childList: true, subtree: true });
externalLinks();

{
  const a = $('#mail');
  if (a) try {
    const m = atob(a.dataset.m).split('').reverse().join('');
    a.href = 'mailto:' + m;
    a.textContent = m;
    a.hidden = false;
  } catch (e) {}
}

const nav = $('#nav'), burger = $('#burger');
const setSolid = () => nav.classList.toggle('solid', scrollY > 40);
setSolid(); addEventListener('scroll', setSolid, { passive: true });
const closeMenu = () => { nav.classList.remove('open'); burger.setAttribute('aria-expanded', 'false'); burger.setAttribute('aria-label', u().menuOpen); };
burger.addEventListener('click', () => {
  const o = nav.classList.toggle('open');
  burger.setAttribute('aria-expanded', String(o));
  burger.setAttribute('aria-label', o ? u().menuClose : u().menuOpen);
});
document.querySelectorAll('#menu a').forEach(a => a.addEventListener('click', closeMenu));
addEventListener('keydown', e => { if (e.key === 'Escape') closeMenu(); });

const links = [...document.querySelectorAll('#menu a')];
const spy = new IntersectionObserver(es => es.forEach(e => {
  if (e.isIntersecting) links.forEach(a => a.classList.toggle('on', a.getAttribute('href') === '#' + e.target.id));
}), { rootMargin: '-45% 0px -50% 0px' });
document.querySelectorAll('main section[id]').forEach(s => spy.observe(s));

const rv = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add('in'); rv.unobserve(e.target); } }), { rootMargin: '0px 0px -8% 0px' });
document.querySelectorAll('.reveal').forEach(el => rv.observe(el));
$('#year').textContent = new Date().getFullYear();

document.querySelectorAll('.lang a').forEach(a => a.addEventListener('click', () => {
  try { localStorage.setItem('lang', a.getAttribute('hreflang')); } catch (e) {}
}));

const PLAY = '<span class="play"><svg viewBox="0 0 24 24"><path d="M6 4v16l14-8z"/></svg></span>';
function renderListen() {
  $('#videos').innerHTML = C.listen.map((m, i) => {
    const p = projById(m.project);
    const who = m.name || pname(p);
    const label = `${who} · ${t(m.meta)}`;
    return `<div>
      <button class="video" type="button" data-i="${i}" aria-label="${esc((m.type === 'spotify' ? u().playAlbum : u().playVideo) + ': ' + label)}">
        ${m.poster ? `<img src="${esc(BASE + m.poster)}" alt="" loading="lazy">` : '<span class="poster-type" aria-hidden="true"></span>'}${PLAY}
        <span class="cap"><b>${esc(who)}</b><span>${esc(t(m.meta))}</span></span>
      </button>
      <div class="vfoot"><span></span><a href="${esc(m.more)}">${esc(t(m.moreLabel))} →</a></div>
    </div>`;
  }).join('');
}
$('#videos').addEventListener('click', e => {
  const b = e.target.closest('button.video'); if (!b) return;
  const m = C.listen[+b.dataset.i];
  const f = document.createElement('iframe');
  f.title = b.getAttribute('aria-label');
  if (m.type === 'spotify') {
    f.className = 'spotify';
    f.src = `https://open.spotify.com/embed/album/${encodeURIComponent(m.id)}?theme=0`;
    f.allow = 'autoplay; clipboard-write; encrypted-media; fullscreen; picture-in-picture';
  } else {
    f.className = 'video';
    f.src = `https://www.youtube-nocookie.com/embed/${encodeURIComponent(m.id)}?autoplay=1&rel=0`;
    f.allow = 'autoplay; encrypted-media; picture-in-picture; fullscreen';
    f.allowFullscreen = true;
  }
  f.loading = 'lazy';
  b.replaceWith(f);
  f.focus();
});

function renderProjects() {
  $('#project-list').innerHTML = C.projects.map(p => `
    <article class="project">
      <figure><img src="${esc(BASE + p.img)}" alt="${esc(p.name)}" width="${+p.w}" height="${+p.h}" loading="lazy"${p.focus ? ` style="object-position:${esc(p.focus)}"` : ''}></figure>
      <div class="body">
        <h3>${esc(p.name)}</h3>
        <p>${esc(t(p.text))}</p>
        <a class="more" href="${esc(p.url)}">${esc(u().more)} <span aria-hidden="true">→</span></a>
      </div>
    </article>`).join('');
  const track = $('#project-list'), cards = [...track.children];
  $('#pager').innerHTML = cards.map((c, i) => `<button type="button" aria-label="${esc(C.projects[i].name)}" aria-current="${i === 0}"><i></i></button>`).join('');
  const dots = [...$('#pager').children];
  dots.forEach((d, i) => d.addEventListener('click', () => track.scrollTo({ left: cards[i].offsetLeft - track.offsetLeft - (track.clientWidth - cards[i].clientWidth) / 2, behavior: 'smooth' })));
  track.onscroll = () => {
    const mid = track.scrollLeft + track.clientWidth / 2;
    let best = 0, bd = 1e9;
    cards.forEach((c, i) => { const d = Math.abs(c.offsetLeft - track.offsetLeft + c.clientWidth / 2 - mid); if (d < bd) { bd = d; best = i; } });
    dots.forEach((d, i) => d.setAttribute('aria-current', String(i === best)));
  };
}

function renderUpcoming() {
  const today = new Date().toISOString().slice(0, 10);
  const list = C.upcoming;
  $('#upcoming').hidden = !list.length;
  $('#upcoming').innerHTML = list.map(g => {
    const p = projById(g.project);
    return `<li>
      <div class="when"><b>${esc(fmt(g.date, { day: 'numeric' }))}</b><span>${esc(fmt(g.date, { month: 'short', year: 'numeric' }))}</span></div>
      <div class="where"><b>${esc(place(g))}</b><span><i class="dot" style="background:${esc(p.color)}"></i>${esc([g.name || pname(p), venueName(g)].filter(Boolean).join(' · '))}</span></div>
      ${(g.link || p.url) ? `<a class="btn ghost" href="${esc(g.link || p.url)}">${esc(u().details)}</a>` : ''}
    </li>`;
  }).join('');
}

function renderGear() {
  $('#gear-list').innerHTML = C.gear.map(g => `
    <section><h3>${esc(t(g.group))}</h3><ul>
      ${g.items.map(i => `<li><b>${esc(t(i.name))}</b>${i.url ? `<a href="${esc(i.url)}">${esc(i.maker)}</a>` : `<span>${esc(i.maker)}</span>`}</li>`).join('')}
    </ul></section>`).join('');
}

const touch = matchMedia('(pointer: coarse)').matches;
const mapwrap = $('#mapwrap');
function initMap(geo) {
  map = L.map('map', {
    scrollWheelZoom: false, dragging: !touch, touchZoom: !touch, doubleClickZoom: !touch, tap: false,
    boxZoom: false, minZoom: 3, maxZoom: 9, zoomSnap: .5, maxBounds: [[28, -30], [68, 42]], maxBoundsViscosity: .8
  });
  map.attributionControl.setPrefix('').addAttribution('Natural Earth · Leaflet');
  const cv = n => getComputedStyle(document.documentElement).getPropertyValue(n).trim();
  const land = L.geoJSON(geo, { interactive: false }).addTo(map);
  window.restyleMap = () => {
    land.setStyle(f => ({ color: cv('--border'), weight: .8, fillColor: f.properties.n === 'Italy' ? cv('--land-hi') : cv('--land'), fillOpacity: 1 }));
    layer && layer.eachLayer(m => m.setStyle({ color: cv('--bg') }));
  };
  restyleMap();
  layer = L.layerGroup().addTo(map);
  if (touch) {
    mapwrap.classList.add('touch');
    const on = v => {
      mapwrap.classList.toggle('active', v);
      ['dragging', 'touchZoom', 'doubleClickZoom'].forEach(h => map[h][v ? 'enable' : 'disable']());
    };
    $('#unlock').addEventListener('click', () => on(true));
    $('#lock').addEventListener('click', () => on(false));
  } else {
    map.on('click focus', () => map.scrollWheelZoom.enable());
    mapwrap.addEventListener('mouseleave', () => map.scrollWheelZoom.disable());
  }
}

const filtered = () => C.past.filter(g => (year === 'all' || g.date.startsWith(year)) && !hidden.has(g.project))
  .sort((a, b) => b.date.localeCompare(a.date));

function renderFilters() {
  const years = [...new Set(C.past.map(g => g.date.slice(0, 4)))].sort().reverse();
  $('#years').innerHTML = ['all', ...years].map(y => `<button class="chip" type="button" data-y="${esc(y)}" aria-pressed="${y === year}">${esc(y === 'all' ? u().all : y)}</button>`).join('');
  const projs = [...C.projects, C.projectOther].filter(p => C.past.some(g => g.project === p.id));
  $('#legend').innerHTML = projs.map(p => `<button type="button" data-p="${esc(p.id)}" aria-pressed="${!hidden.has(p.id)}"><i class="dot" style="background:${esc(p.color)}"></i>${esc(pname(p))}</button>`).join('');
}
$('#years').addEventListener('click', e => { const b = e.target.closest('[data-y]'); if (!b) return; year = b.dataset.y; renderFilters(); renderGigs(true); });
$('#legend').addEventListener('click', e => {
  const b = e.target.closest('[data-p]'); if (!b) return;
  hidden.has(b.dataset.p) ? hidden.delete(b.dataset.p) : hidden.add(b.dataset.p);
  renderFilters(); renderGigs(true);
});

function renderGigs(fit) {
  const all = filtered();
  const gigs = all.filter(g => 'lat' in g);
  const byCity = {};
  gigs.forEach(g => { const k = g.lat + ',' + g.lng; (byCity[k] ||= { city: g.city, cityEn: g.cityEn, prov: g.prov, country: g.country, lat: g.lat, lng: g.lng, gigs: [] }).gigs.push(g); });

  $('#stats').innerHTML = `
    <div><b>${all.length}</b>${esc(pl('concerts', all.length))}</div>
    <div><b>${Object.keys(byCity).length}</b>${esc(pl('cities', Object.keys(byCity).length))}</div>
    <div><b>${new Set(gigs.map(g => g.country)).size}</b>${esc(pl('countries', new Set(gigs.map(g => g.country)).size))}</div>`;

  lastByCity = byCity;
  if (map) drawMarkers(fit);

  $('#gigshead').textContent = `${u().inyear(year)} · ${all.length} ${pl('concerts', all.length)}`;
  let html = '', cur = '', i = 0;
  gigs.forEach(g => {
    const y = g.date.slice(0, 4);
    if (y !== cur) { html += `<li class="yr${i >= 8 ? ' hide' : ''}">${y}</li>`; cur = y; }
    html += `<li${i >= 8 ? ' class="hide"' : ''}><button type="button" data-k="${g.lat},${g.lng}">
      <span class="d">${esc(fmt(g.date, { day: '2-digit', month: '2-digit' }))}</span>
      <span><span class="c">${esc(place(g))}</span><span class="v">${esc([venueName(g), g.name].filter(Boolean).join(' · ') || pname(projById(g.project)))}</span></span>
      <i class="dot" style="background:${esc(projById(g.project).color)}" title="${esc(pname(projById(g.project)))}"></i></button></li>`;
    i++;
  });
  $('#giglist').innerHTML = html || `<li style="padding:18px;color:var(--muted)">${esc(u().none)}</li>`;
  $('#gig-panel').classList.toggle('clip', gigs.length > 8);
  $('#showall').textContent = u().showall(gigs.length);
}

function drawMarkers(fit) {
  const byCity = lastByCity;
  layer.clearLayers(); markers = {};
  Object.entries(byCity).sort((a, b) => a[1].gigs.length - b[1].gigs.length).forEach(([k, c]) => {
    const count = {}; c.gigs.forEach(g => count[g.project] = (count[g.project] || 0) + 1);
    const main = Object.entries(count).sort((a, b) => b[1] - a[1])[0][0];
    const m = L.circleMarker([c.lat, c.lng], {
      radius: 6 + 3.2 * Math.sqrt(c.gigs.length - 1), color: getComputedStyle(document.documentElement).getPropertyValue('--bg').trim(), weight: 2, fillColor: projById(main).color, fillOpacity: .95
    }).bindPopup(`<b>${esc(place(c))}</b><br><span style="color:var(--soft)">${c.gigs.length} ${esc(pl('concerts', c.gigs.length))}</span>
      <ul>${c.gigs.map(g => `<li><i class="dot" style="background:${esc(projById(g.project).color)}"></i>${esc([fmt(g.date, { day: 'numeric', month: 'short', year: 'numeric' }), venueName(g), g.name || (g.project === 'other' ? '' : pname(projById(g.project)))].filter(Boolean).join(' · '))}</li>`).join('')}</ul>`, { maxWidth: 260 });
    if (!touch) m.bindTooltip(place(c), { direction: 'top', offset: [0, -8], className: 'city-label' });
    m.addTo(layer); markers[k] = m;
  });
  if (fit) {
    const pts = Object.values(byCity).map(c => [c.lat, c.lng]);
    if (pts.length > 1) map.flyToBounds(pts, { padding: [40, 40], maxZoom: 7, duration: .6 });
    else if (pts.length === 1) map.flyTo(pts[0], 6, { duration: .6 });
  }

}
$('#showall').addEventListener('click', () => $('#gig-panel').classList.remove('clip'));
$('#giglist').addEventListener('click', e => {
  const b = e.target.closest('[data-k]'); if (!b) return;
  document.querySelectorAll('#giglist button.sel').forEach(x => x.classList.remove('sel'));
  b.classList.add('sel');
  if (!map) { loadMap().then(() => b.click()); return; }
  const m = markers[b.dataset.k]; if (!m) return;
  if (matchMedia('(max-width: 960px)').matches) mapwrap.scrollIntoView({ behavior: 'smooth', block: 'center' });
  map.flyTo(m.getLatLng(), Math.max(map.getZoom(), 6), { duration: .6 });
  map.once('moveend', () => m.openPopup());
});

function renderAll() { renderListen(); renderProjects(); renderUpcoming(); renderGear(); renderFilters(); if (C.past) renderGigs(false); }

let mapLoading = null;
function loadMap() {
  if (mapLoading) return mapLoading;
  const css = document.createElement('link');
  css.rel = 'stylesheet'; css.href = BASE + 'vendor/leaflet.css';
  document.head.append(css);
  const js = new Promise((ok, ko) => { const sc = document.createElement('script'); sc.src = BASE + 'vendor/leaflet.js'; sc.onload = ok; sc.onerror = ko; document.body.append(sc); });
  mapLoading = Promise.all([js, fetch(BASE + 'data/europe.json').then(r => r.json())]).then(([, geo]) => {
    initMap(geo);
    drawMarkers(false);
    const pts = C.past.filter(g => 'lat' in g).map(g => [g.lat, g.lng]);
    map.fitBounds(pts, { padding: [30, 30] });
    new ResizeObserver(() => map.invalidateSize()).observe(mapwrap);
  }).catch(err => { console.error(err); mapLoading = null; });
  return mapLoading;
}

Promise.all(['data/content.json', 'data/gigs.json'].map(f => fetch(BASE + f).then(r => r.json())))
  .then(([content, gigData]) => {
    C = content;
    const today = new Date().toISOString().slice(0, 10);
    C.past = gigData.gigs.filter(g => g.date < today);
    C.upcoming = gigData.gigs.filter(g => g.date >= today);
    renderAll();
    renderGigs(false);
    const near = new IntersectionObserver(es => { if (es.some(e => e.isIntersecting)) { near.disconnect(); loadMap(); } }, { rootMargin: '900px 0px' });
    near.observe(mapwrap);
  })
  .catch(err => { console.error(err); $('#gigshead').textContent = lang === 'en' ? 'Could not load the data.' : 'Errore nel caricamento dei dati.'; });
}
