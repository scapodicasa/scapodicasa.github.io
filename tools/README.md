# simonecapodicasa.music: istruzioni (solo in locale)

Questo file sta in `tools/`, che è su GitHub insieme agli script e ai sorgenti delle pagine (`tools/site/`).
Solo le tabelle CSV di `tools/` sono nel `.gitignore` e restano sul computer.

Sito personale di Simone Capodicasa. HTML, CSS e JavaScript senza framework:
GitHub Pages pubblica i file così come sono dal branch `main`. Le pagine HTML però non si scrivono a mano:
le genera `tools/build-html.py` a partire da `tools/site/` e `data/`, e il risultato si mette su GitHub.

## Struttura

```
index.html          home italiana (/), solo nome e foto
ascolta/, progetti/, concerti/, strumenti/, bio/, contatti/, privacy/        pagine italiane (index.html dentro ognuna)
en/, en/listen/, en/projects/, en/concerts/, en/gear/, en/about/, en/contact/, en/privacy/   pagine inglesi
sitemap.xml         elenco delle pagine per i motori di ricerca (generato)
404.html            pagina di errore (generata da tools/site/404.html)
style.css           stile
app.js              menu, video, progetti, date, mappa dei concerti
fonts.css, fonts/   caratteri ospitati sul sito (IM Fell Great Primer, Gentium Book Plus, IM Fell English SC)
data/content.json   progetti, Ascolta, strumenti
data/gigs.json      concerti (generato da tools/update-gigs.py)
tools/              script, sorgenti delle pagine e queste istruzioni (su GitHub); tabelle CSV solo in locale
data/europe.json    confini dei paesi per la mappa (Natural Earth)
img/                immagini WebP e anteprima di condivisione (og.jpg)
vendor/             Leaflet 1.9.4 per la mappa
CNAME               dominio simonecapodicasa.music
.nojekyll           dice a GitHub Pages di non elaborare i file
```

## Aggiornare i contenuti

**Testi fissi** (frase in apertura, bio, contatti, titoli): si cambiano nei file di `tools/site/`, poi si lancia
`python3 tools/build-html.py`. `layout.html` contiene la parte comune a tutte le pagine (intestazione, menu, piè di pagina);
`<pagina>.it.html` e `<pagina>.en.html` contengono il contenuto di ogni pagina. Titoli, descrizioni per Google, indirizzi
e voci di menu stanno nella lista `PAGES` all'inizio di `tools/build-html.py`.
La pagina privacy ha `menu=False`: non compare nel menu, ma è collegata dal piè di pagina e dalla nota vicino ai video.
Se aggiungi o togli un servizio esterno (video, mappe, statistiche), aggiorna anche `privacy.it.html` e `privacy.en.html`.
Per aggiungere una pagina: una voce in `PAGES` e i due file `tools/site/<id>.it.html` e `<id>.en.html`.
Le pagine HTML generate non si modificano a mano: verrebbero sovrascritte.

**Tutto il resto** sta in `data/content.json` ed è uguale per le due lingue. I testi tradotti hanno la forma
`{ "it": "...", "en": "..." }`.

- **Concerti** (mappa, contatori e prossime date) stanno in `data/gigs.json`, che **non si modifica a mano**:
  si rigenera dai CSV del foglio Google dei concerti con

  ```
  python3 tools/update-gigs.py ~/Desktop/sc_gigs
  ```

  Le tabelle CSV di `tools/` sono nel `.gitignore` e restano solo sul computer: il repository è pubblico,
  GitHub Pages pubblica ogni file, e `places.csv` contiene anche i luoghi degli eventi privati.
  Lo script legge dai CSV solo data, band e luogo (compensi e note non vengono mai letti).
  Ogni nome della colonna "Location" deve comparire in `tools/places.csv`, con città, locale e coordinate;
  quelli nuovi vengono segnalati e, finché non si aggiungono lì, contano solo nei numeri.
  I matrimoni e gli eventi privati (`type = private`) contano nei numeri ma non vanno sulla mappa.
  Le date dei Duilleoga precedenti al 2024 sono in `tools/duilleoga-before-2024.csv`;
  i concerti che non stanno nel foglio si aggiungono in `tools/extra-gigs.csv`.
  Le date future finiscono da sole nelle prossime date, quelle passate sulla mappa.
- **Sezioni scritte nelle pagine**: Ascolta, Progetti, Strumenti e prossime date sono anche già scritte dentro
  le pagine generate (tra `<!--gen-->` e `<!--/gen-->`), per chi non esegue JavaScript.
  Dopo aver cambiato `data/content.json` si rigenerano con `python3 tools/build-html.py`
  (lo script dei concerti lo fa da solo). Non modificare a mano il testo tra quei segni.
- **Ascolta**: in `listen` ci sono il video YouTube (`type: youtube`, `id` = la parte dopo `v=` nell'indirizzo) e il disco
  Spotify (`type: spotify`, `id` = la parte dopo `album/`). I player si caricano solo al click.
- **Un progetto o uno strumento**: aggiungi una voce in `projects` o `gear` copiando una di quelle esistenti.

## Provare il sito sul proprio computer

Dalla cartella del repository:

```
python3 tools/preview.py
```

poi apri http://localhost:8000 (versione inglese: http://localhost:8000/en/). Il sito usa indirizzi che partono
dalla radice (`/style.css`), quindi va provato sempre con questo server.
Questo piccolo server si comporta come GitHub Pages: per gli indirizzi che non esistono mostra `404.html`.
Va bene anche `python3 -m http.server 8000`, ma lì la pagina 404 del sito non compare.
Aprire `index.html` con un doppio clic non funziona.

## Lingua

Le pagine senza `/en/` sono in italiano, quelle sotto `/en/` in inglese. Alla prima visita chi non ha l'italiano
tra le lingue preferite del browser viene portato sulla pagina inglese corrispondente (da `/concerti/` a `/en/concerts/`); una scelta fatta a mano con IT/EN viene ricordata. I motori di ricerca non
vengono reindirizzati e trovano le due versioni grazie ai tag `hreflang`.

## Pubblicazione

GitHub → Settings → Pages → Build and deployment → Source: **Deploy from a branch**, branch `main`, cartella `/ (root)`.
Ogni push su `main` aggiorna il sito in un paio di minuti.
