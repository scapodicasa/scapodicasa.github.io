#!/usr/bin/env python3
import html, json, os, re
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UI = {
    'it': dict(site='Sito', details='Dettagli', read='Mostra la descrizione', play_video='Guarda il video', play_album='Ascolta il disco',
               months='gen feb mar apr mag giu lug ago set ott nov dic'.split(),
               countries={'IT': 'Italia', 'FR': 'Francia', 'CH': 'Svizzera', 'DE': 'Germania', 'SI': 'Slovenia', 'IE': 'Irlanda', 'ES': 'Spagna'}),
    'en': dict(site='Website', details='Details', read='Show description', play_video='Play video', play_album='Play album',
               months='Jan Feb Mar Apr May Jun Jul Aug Sept Oct Nov Dec'.split(),
               countries={'IT': 'Italy', 'FR': 'France', 'CH': 'Switzerland', 'DE': 'Germany', 'SI': 'Slovenia', 'IE': 'Ireland', 'ES': 'Spain'}),
}
PLAY = '<span class="play"><svg viewBox="0 0 24 24"><path d="M6 4v16l14-8z"/></svg></span>'
EXT = ' target="_blank" rel="noopener noreferrer"'
ICONS = {
    'site': (None, '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.6 2.5 3.8 5.5 3.8 9s-1.2 6.5-3.8 9c-2.6-2.5-3.8-5.5-3.8-9S9.4 5.5 12 3z"/>'),
    'youtube': ('YouTube', '<rect x="2.5" y="5.5" width="19" height="13" rx="4"/><path class="f" d="M10 9.2v5.6l4.8-2.8z"/>'),
    'instagram': ('Instagram', '<rect x="3.5" y="3.5" width="17" height="17" rx="5"/><circle cx="12" cy="12" r="4"/><circle class="f" cx="17.2" cy="6.8" r=".9"/>'),
    'spotify': ('Spotify', '<circle cx="12" cy="12" r="9"/><path d="M7.5 9.6c3-.9 6.4-.6 9 .9M8 12.6c2.5-.7 5.2-.4 7.3.8M8.6 15.3c1.9-.5 3.9-.3 5.5.6"/>'),
}
e = lambda s: html.escape(str(s or ''), quote=True)


def render(lang, C, gigs, base):
    ui = UI[lang]
    t = lambda v: v.get(lang, v.get('it')) if isinstance(v, dict) else v
    proj = {p['id']: p for p in C['projects']}
    other = C['projectOther']
    pname = lambda p: t(p['name'])

    def place(g):
        country = ui['countries'].get(g.get('country'), g.get('country', ''))
        city = (lang == 'en' and g.get('cityEn')) or g.get('city')
        if not g.get('city') or g.get('city') == 'Francia':
            return country
        if lang == 'en' or g.get('country') != 'IT':
            return f'{city} ({country})'
        return f"{city} ({g['prov']})" if g.get('prov') else city

    out = {}
    items = []
    for m in C['listen']:
        p = proj.get(m['project'], other)
        who = m.get('name') or pname(p)
        focus = f' style="object-position:{e(m["focus"])}"' if m.get('focus') else ''
        img = f'<img src="{e(base + m["poster"])}" alt="" loading="lazy"{focus}>' if m.get('poster') else '<span class="poster-type" aria-hidden="true"></span>'
        label = (ui['play_album'] if m['type'] == 'spotify' else ui['play_video']) + ': ' + who + ' · ' + t(m['meta'])
        items.append(f'<article class="project"><figure><a class="video" href="{e(m["more"])}"{EXT} aria-label="{e(label)}">{img}{PLAY}</a></figure>'
                     f'<div class="body"><h3>{e(who)}</h3><p>{e(t(m["meta"]))}</p>'
                     f'<a class="more" href="{e(m["more"])}"{EXT}>{e(t(m["moreLabel"]))} <span aria-hidden="true">→</span></a></div></article>')
    out['videos'] = ''.join(items)

    out['project-list'] = ''.join(
        f'<article class="project"><figure><img src="{e(base + p["img"])}" alt="{e(p["name"])}" width="{int(p["w"])}" height="{int(p["h"])}" loading="lazy"'
        + (f' style="object-position:{e(p["focus"])}"' if p.get('focus') else '') + '></figure>'
        f'<div class="body"><h3>{e(p["name"])}</h3><p>{e(t(p["text"]))}</p>'
        f'<div class="icons">'
        + ''.join(f'<a href="{e(url)}"{EXT} aria-label="{e(p["name"])} · {e(ICONS[k][0] or ui["site"])}"><svg viewBox="0 0 24 24" aria-hidden="true">{ICONS[k][1]}</svg></a>'
                  for k, url in {'site': p['url'], **p.get('links', {})}.items())
        + '</div></div></article>'
        for p in C['projects'])

    out['gear-list'] = ''.join(
        f'<section><h3>{e(t(g["group"]))}</h3><ul>' + ''.join(
            f'<li><div><b>{e(t(i["name"]))}</b>' + (f'<a href="{e(i["url"])}"{EXT}>{e(i["maker"])}</a>' if i.get('url') else f'<span>{e(i["maker"])}</span>') + (f'<small>{e(t(i["specs"]))}</small>' if i.get('specs') else '') + (f'<button class="toggle" type="button" aria-expanded="false" aria-label="{ui["read"]}"></button>' if i.get('note') else '') + '</div>'
            + (f'<p>{e(t(i["note"]))}</p>' if i.get('note') else '') + '</li>'
            for i in g['items']) + '</ul></section>'
        for g in C['gear'])

    today = date.today().isoformat()
    up = []
    for g in sorted((g for g in gigs if g['date'] >= today), key=lambda g: g['date']):
        p = proj.get(g['project'], other)
        y, mth, d = g['date'].split('-')
        venue = (lang == 'en' and g.get('venueEn')) or g.get('venue')
        sub = ' · '.join(x for x in [g.get('name') or pname(p), venue] if x)
        link = g.get('link') or p.get('url')
        up.append(f'<li><div class="when"><b>{int(d)}</b><span>{ui["months"][int(mth) - 1]} {y}</span></div>'
                  f'<div class="where"><b>{e(place(g))}</b><span><i class="dot" style="background:{e(p["color"])}"></i>{e(sub)}</span></div>'
                  + (f'<a class="btn ghost" href="{e(link)}"{EXT}>{e(ui["details"])}</a>' if link else '') + '</li>')
    out['upcoming'] = ''.join(up)
    return out


SITE = 'https://simonecapodicasa.music'
SUFFIX = ' · Simone Capodicasa'
PAGES = [
    dict(id='home', it=dict(path='/', title='Simone Capodicasa · musica irlandese a Torino e nel Nord Italia',
                            description='Flauto irlandese e uilleann pipes con Duilleoga, The Cracking Reeds e Bards from Yesterday. Da Torino a festival in Italia e in Europa.'),
         en=dict(path='/en/', title='Simone Capodicasa · Irish music from Turin, Italy',
                 description='Irish flute and uilleann pipes with Duilleoga, The Cracking Reeds and Bards from Yesterday. From Turin to festivals across Italy and Europe.')),
    dict(id='listen', it=dict(path='/ascolta/', label='Ascolta',
                              description='Video con Duilleoga, The Cracking Reeds e il Sunshine Gospel Choir: flauto irlandese e uilleann pipes.'),
         en=dict(path='/en/listen/', label='Listen',
                 description='Videos with Duilleoga, The Cracking Reeds and the Sunshine Gospel Choir: Irish flute and uilleann pipes.')),
    dict(id='projects', it=dict(path='/progetti/', label='Progetti',
                                description='Duilleoga, The Cracking Reeds e Bards from Yesterday: i gruppi di musica irlandese e folk in cui suono flauto e uilleann pipes.'),
         en=dict(path='/en/projects/', label='Projects',
                 description='Duilleoga, The Cracking Reeds and Bards from Yesterday: the Irish and folk bands I play flute and uilleann pipes with.')),
    dict(id='gigs', it=dict(path='/concerti/', label='Concerti',
                            description='Prossime date e mappa dei concerti con Duilleoga, The Cracking Reeds e Bards from Yesterday, in Italia e in Europa.'),
         en=dict(path='/en/concerts/', label='Live', title='Concerts' + SUFFIX,
                 description='Upcoming dates and a map of concerts with Duilleoga, The Cracking Reeds and Bards from Yesterday, across Italy and Europe.')),
    dict(id='gear', it=dict(path='/strumenti/', label='Strumenti',
                            description='I flauti irlandesi, i whistle e le uilleann pipes che suono: chi li ha costruiti e la storia di alcuni di loro.'),
         en=dict(path='/en/gear/', label='Gear',
                 description='The Irish flutes, whistles and uilleann pipes I play: who made them, and the stories behind some of them.')),
    dict(id='bio', it=dict(path='/bio/', label='Bio',
                           description='Dal flauto traverso classico al flauto irlandese e alle uilleann pipes: la storia di Simone Capodicasa, musicista di Torino.'),
         en=dict(path='/en/about/', label='About',
                 description='From classical flute to Irish flute and uilleann pipes: the story of Simone Capodicasa, a musician from Turin, Italy.')),
    dict(id='contact', it=dict(path='/contatti/', label='Contatti',
                               description='Flauto irlandese, whistle e uilleann pipes per registrazioni in studio, concerti, eventi e collaborazioni. Scrivimi.'),
         en=dict(path='/en/contact/', label='Contact',
                 description='Irish flute, whistles and uilleann pipes for studio recordings, concerts, events and collaborations. Get in touch.')),
    dict(id='privacy', menu=False, it=dict(path='/privacy/', label='Privacy',
                                           description='Quali dati tratta il sito di Simone Capodicasa: hosting, video di YouTube ed email.'),
         en=dict(path='/en/privacy/', label='Privacy',
                 description='What data Simone Capodicasa’s website handles: hosting, YouTube videos and email.')),
]
MENU = [p for p in PAGES if p['id'] != 'home' and p.get('menu', True)]
STRINGS = {
    'it': dict(nav_label='Principale', lang_label='Lingua', menu_open='Apri il menu', og_locale='it_IT', og_locale_alt='en_GB',
               og_image_alt='Simone Capodicasa, flauto irlandese e uilleann pipes', job='Musicista: flauto irlandese e uilleann pipes',
               credits='Foto: Filippo De Dionigi, Alessio Morabito · Immagine del video “Biko”: Sunshine Gospel Choir'),
    'en': dict(nav_label='Main', lang_label='Language', menu_open='Open menu', og_locale='en_GB', og_locale_alt='it_IT',
               og_image_alt='Simone Capodicasa, Irish flute and uilleann pipes', job='Musician: Irish flute and uilleann pipes',
               credits='Photos: Filippo De Dionigi, Alessio Morabito · “Biko” video image: Sunshine Gospel Choir'),
}
BOTS = 'bot|crawl|spider|slurp|preview'
JSONLD = ('<script type="application/ld+json">\n'
          '{"@context":"https://schema.org","@type":"Person","name":"Simone Capodicasa","url":"https://simonecapodicasa.music/","image":"https://simonecapodicasa.music/img/og.jpg",\n'
          ' "jobTitle":"%s",\n'
          ' "memberOf":[{"@type":"MusicGroup","name":"Duilleoga","url":"https://duilleoga.it"},{"@type":"MusicGroup","name":"The Cracking Reeds","url":"https://www.thecrackingreeds.band"},{"@type":"MusicGroup","name":"Bards from Yesterday","url":"https://bardsfromyesterday.weebly.com/"}],\n'
          ' "sameAs":["https://www.instagram.com/cheip/","https://www.facebook.com/homechief/"]}\n'
          '</script>\n')


def fill(path, body, parts):
    for key, content in parts.items():
        pat = re.compile(r'(<(div|ol)\b[^>]*\bid="' + key + r'"[^>]*?)( hidden)?>(?:<!--gen-->.*?<!--/gen-->)?(</\2>)', re.S)
        hidden = ' hidden' if key == 'upcoming' and not content else ''
        body, n = pat.subn(lambda m: f'{m.group(1)}{hidden}><!--gen-->{content}<!--/gen-->{m.group(4)}', body)
        if n > 1:
            raise SystemExit(f'{path}: section "{key}" found {n} times')
    return body


def redirect(page, lang):
    hashes = {}
    if page['id'] == 'home':
        hashes = {'#' + p['id']: [p['it']['path'], p['en']['path']] for p in MENU}
    h = json.dumps(hashes, separators=(',', ':'))
    if lang == 'en':
        if not hashes:
            return ''
        return f'<script>(function(){{var h={h}[location.hash];if(h)location.replace(h[1]);}})();</script>\n'
    return ('<script>\n'
            f'(function(){{var h={h}[location.hash],p;try{{\n'
            f'  if(!/{BOTS}/i.test(navigator.userAgent)){{p=localStorage.getItem(\'lang\');\n'
            '  if(!p){var l=(navigator.languages&&navigator.languages.length?navigator.languages:[navigator.language||\'\']).map(function(x){return String(x).toLowerCase()});\n'
            '    var x=l.filter(function(x){return x.indexOf(\'it\')===0||x.indexOf(\'en\')===0})[0];p=x&&x.indexOf(\'it\')===0?\'it\':\'en\'}}\n'
            '}catch(e){}\n'
            f'var u=p===\'en\'?(h?h[1]:\'{page["en"]["path"]}\'):h&&h[0];if(u)location.replace(u);}})();\n'
            '</script>\n')


def page_html(layout, page, lang, parts):
    meta, S = page[lang], STRINGS[lang]
    other = 'en' if lang == 'it' else 'it'
    body = open(os.path.join(ROOT, 'tools', 'site', f'{page["id"]}.{lang}.html'), encoding='utf-8').read()
    body = fill(meta['path'], body, parts)
    menu = '\n'.join(
        f'      <li><a href="{p[lang]["path"]}"' + (' aria-current="page"' if p is page else '') + f'>{e(p[lang]["label"])}</a></li>'
        for p in MENU)
    values = dict(
        lang=lang, title=e(meta.get('title') or meta['label'] + SUFFIX), description=e(meta['description']),
        url=SITE + meta['path'], url_it=SITE + page['it']['path'], url_en=SITE + page['en']['path'],
        redirect=redirect(page, lang), jsonld=JSONLD % S['job'] if page['id'] == 'home' else '',
        og_image_alt=e(S['og_image_alt']), og_locale=S['og_locale'], og_locale_alt=S['og_locale_alt'],
        nav_label=S['nav_label'], lang_label=S['lang_label'], menu_open=S['menu_open'], home=PAGES[0][lang]['path'],
        privacy=next(p for p in PAGES if p['id'] == 'privacy')[lang]['path'],
        menu=menu, path_it=page['it']['path'], path_en=page['en']['path'],
        current_it=str(lang == 'it').lower(), current_en=str(lang == 'en').lower(),
        main=body, year=date.today().year, credits=e(S['credits']))
    return re.sub(r'\{\{(\w+)\}\}', lambda m: str(values[m.group(1)]), layout)


def not_found_html(layout):
    home = page_html(layout, PAGES[0], 'it', {})
    parts = {tag: re.search(rf'<{tag}\b.*?</{tag}>', home, re.S).group(0) for tag in ('nav', 'footer')}
    source = open(os.path.join(ROOT, 'tools', 'site', '404.html'), encoding='utf-8').read()
    return re.sub(r'\{\{(\w+)\}\}', lambda m: parts[m.group(1)], source)


def main():
    C = json.load(open(os.path.join(ROOT, 'data', 'content.json'), encoding='utf-8'))
    gigs = json.load(open(os.path.join(ROOT, 'data', 'gigs.json'), encoding='utf-8'))['gigs']
    layout = open(os.path.join(ROOT, 'tools', 'site', 'layout.html'), encoding='utf-8').read()
    smap = os.path.join(ROOT, 'sitemap.xml')
    old = dict(re.findall(r'<loc>(.*?)</loc>\s*<lastmod>(.*?)</lastmod>', open(smap, encoding='utf-8').read())) if os.path.exists(smap) else {}
    today = date.today().isoformat()
    lastmod, changed = {}, []
    for lang in ('it', 'en'):
        parts = render(lang, C, gigs, '/')
        for page in PAGES:
            path = page[lang]['path']
            out = os.path.join(ROOT, path.strip('/'), 'index.html')
            s = page_html(layout, page, lang, parts)
            prev = open(out, encoding='utf-8').read() if os.path.exists(out) else None
            if s != prev:
                os.makedirs(os.path.dirname(out), exist_ok=True)
                open(out, 'w', encoding='utf-8').write(s)
                changed.append(path)
            lastmod[path] = old.get(SITE + path, today) if s == prev else today
    open(os.path.join(ROOT, '404.html'), 'w', encoding='utf-8').write(not_found_html(layout))
    urls = []
    for page in PAGES:
        alts = ''.join(f'    <xhtml:link rel="alternate" hreflang="{h}" href="{SITE + page[l]["path"]}"/>\n'
                       for h, l in (('it', 'it'), ('en', 'en'), ('x-default', 'it')))
        for lang in ('it', 'en'):
            path = page[lang]['path']
            urls.append(f'  <url>\n    <loc>{SITE + path}</loc>\n    <lastmod>{lastmod[path]}</lastmod>\n{alts}  </url>\n')
    xml = ('<?xml version="1.0" encoding="UTF-8"?>\n'
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
           + ''.join(urls) + '</urlset>\n')
    open(smap, 'w', encoding='utf-8').write(xml)
    print(f'Built {len(lastmod)} pages, {len(changed)} changed' + (': ' + ', '.join(changed) if changed else ''))


if __name__ == '__main__':
    main()
