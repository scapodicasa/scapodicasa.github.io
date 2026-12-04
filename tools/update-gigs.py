#!/usr/bin/env python3
import csv, json, os, re, sys
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HERE = os.path.join(ROOT, 'tools')
BANDS = {'Duilleoga': 'duilleoga', 'TCR': 'tcr', 'BFY': 'bfy'}
SHEET_NAMES = {'BFY/Folkamiseria': '', 'Treise': ''}
DATE = re.compile(r'(\d{1,2})/(\d{1,2})/(\d{4})')

PROVINCE_CAPITALS = set(['Agrigento', 'Alessandria', 'Ancona', 'Andria', 'Aosta', 'Arezzo', 'Ascoli Piceno', 'Asti', 'Avellino', 'Bari', 'Barletta', 'Belluno', 'Benevento', 'Bergamo', 'Biella', 'Bologna', 'Bolzano', 'Brescia', 'Brindisi', 'Cagliari', 'Caltanissetta', 'Campobasso', 'Carbonia', 'Carrara', 'Caserta', 'Catania', 'Catanzaro', 'Cesena', 'Chieti', 'Como', 'Cosenza', 'Cremona', 'Crotone', 'Cuneo', 'Enna', 'Fermo', 'Ferrara', 'Firenze', 'Foggia', 'Forlì', 'Frosinone', 'Genova', 'Gorizia', 'Grosseto', 'Iglesias', 'Imperia', 'Isernia', "L'Aquila", 'La Spezia', 'Lanusei', 'Latina', 'Lecce', 'Lecco', 'Livorno', 'Lodi', 'Lucca', 'Macerata', 'Mantova', 'Massa', 'Matera', 'Messina', 'Milano', 'Modena', 'Monza', 'Napoli', 'Novara', 'Nuoro', 'Olbia', 'Oristano', 'Padova', 'Palermo', 'Parma', 'Pavia', 'Perugia', 'Pesaro', 'Pescara', 'Piacenza', 'Pisa', 'Pistoia', 'Pordenone', 'Potenza', 'Prato', 'Ragusa', 'Ravenna', 'Reggio di Calabria', "Reggio nell'Emilia", 'Rieti', 'Rimini', 'Roma', 'Rovigo', 'Salerno', 'Sanluri', 'Sassari', 'Savona', 'Siena', 'Siracusa', 'Sondrio', 'Taranto', 'Tempio Pausania', 'Teramo', 'Terni', 'Torino', 'Tortolì', 'Trani', 'Trapani', 'Trento', 'Treviso', 'Trieste', 'Udine', 'Urbino', 'Varese', 'Venezia', 'Verbania', 'Vercelli', 'Verona', 'Vibo Valentia', 'Vicenza', 'Villacidro', 'Viterbo'])


def province_code(city, prov, country):
    return prov if country == 'IT' and prov and city not in PROVINCE_CAPITALS else ''


def set_city(r, out):
    out.update(city=r['city'], country=r['country'])
    if r.get('city_en'):
        out['cityEn'] = r['city_en']
    p = province_code(r['city'], r['province'], r['country'])
    if p:
        out['prov'] = p


def iso(d, y=None):
    g, m, a = DATE.fullmatch(d).groups()
    return f'{y or a}-{int(m):02d}-{int(g):02d}'


def place(row, out):
    if row['type'] == 'private':
        out['private'] = True
        return out
    if row['type'] == 'unknown':
        out['unplaced'] = True
        return out
    set_city(row, out)
    if row['venue']:
        out['venue'] = row['venue']
    if row.get('venue_en'):
        out['venueEn'] = row['venue_en']
    if row.get('link'):
        out['link'] = row['link']
    if row['country'] and row['city'] != 'Francia':
        out.update(lat=float(row['lat']), lng=float(row['lng']))
    return out


def main(src):
    places = {}
    for r in csv.DictReader(open(os.path.join(HERE, 'places.csv'), encoding='utf-8')):
        places[(r['sheet_location'], r.get('date') or r['year'])] = r
    gigs, warn = [], []

    for f in sorted(os.listdir(src)):
        if not f.lower().endswith('.csv'):
            continue
        file_year = re.search(r'(\d{4})', f)
        file_year = file_year.group(1) if file_year else None
        rows = list(csv.reader(open(os.path.join(src, f), encoding='utf-8-sig')))
        head = rows[0]
        ib, il = head.index('Band'), head.index('Location')
        for r in rows[1:]:
            if len(r) <= il or not DATE.fullmatch(r[0].strip()):
                continue
            d, band, loc = r[0].strip(), r[ib].strip(), r[il].strip()
            y = None
            if file_year and d[-4:] != file_year:
                warn.append(f'{f}: date {d} has a different year than the file, using {file_year}')
                y = file_year
            g = {'date': iso(d, y), 'project': BANDS.get(band, 'other')}
            if g['project'] == 'other' and band not in ('Vari', '') and SHEET_NAMES.get(band, band):
                g['name'] = SHEET_NAMES.get(band, band)
            dmy = d if not y else d[:-4] + y
            row = places.get((loc, dmy)) or places.get((loc, g['date'][:4])) or places.get((loc, ''))
            if row is None:
                warn.append(f'place not in places.csv: "{loc}" ({d}) -> counted in the totals only')
                g['unplaced'] = True
            else:
                place(row, g)
                if row.get('project'):
                    g['project'] = row['project']
                    g.pop('name', None)
            gigs.append(g)

    for r in csv.DictReader(open(os.path.join(HERE, 'duilleoga-before-2024.csv'), encoding='utf-8')):
        g = {'date': iso(r['date']), 'project': 'duilleoga'}
        if r['type'] == 'private':
            g['private'] = True
        else:
            set_city(r, g)
            g.update(venue=r['venue'], lat=float(r['lat']), lng=float(r['lng']))
        gigs.append(g)

    for r in csv.DictReader(open(os.path.join(HERE, 'extra-gigs.csv'), encoding='utf-8')):
        g = {'date': iso(r['date']), 'project': r['project']}
        if r['name']:
            g['name'] = r['name']
        if r['type'] == 'private':
            g['private'] = True
        else:
            set_city(r, g)
            if r['venue']:
                g['venue'] = r['venue']
            if r.get('venue_en'):
                g['venueEn'] = r['venue_en']
            if r.get('link'):
                g['link'] = r['link']
            g.update(lat=float(r['lat']), lng=float(r['lng']))
        gigs.append(g)

    gigs.sort(key=lambda g: g['date'])
    today = date.today().isoformat()
    for g in gigs:
        if g['date'] >= today:
            g.pop('lat', None)
            g.pop('lng', None)
        else:
            g.pop('link', None)
    out = {'updated': date.today().isoformat(), 'gigs': gigs}
    dest = os.path.join(ROOT, 'data', 'gigs.json')
    with open(dest, 'w', encoding='utf-8') as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    mapped = sum(1 for g in gigs if 'lat' in g)
    print(f'{len(gigs)} gigs written to data/gigs.json ({mapped} on the map, '
          f'{sum(1 for g in gigs if g.get("private"))} private, {sum(1 for g in gigs if g.get("unplaced"))} without a place)')
    for w in warn:
        print('  warning:', w)
    import runpy
    runpy.run_path(os.path.join(HERE, 'build-html.py'), run_name='__main__')


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit('Usage: python3 tools/update-gigs.py ~/Desktop/sc_gigs')
    main(os.path.expanduser(sys.argv[1]))
