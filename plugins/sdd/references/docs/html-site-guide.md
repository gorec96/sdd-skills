# HTML Site Guide

Il template `templates/index.html` contiene tutto: styling, dark mode, hash routing, markdown loader (marked.js + highlight.js, incorporate), feature grid sulla home. Si copia in `<target>/docs/index.html` e se ne sostituiscono i **21 placeholder** sul posto (procedura in fondo).

## I 21 placeholder (20 righe: i due temi di highlight stanno su una riga sola)

| Placeholder | Tipo | Cosa metti |
|---|---|---|
| `__LANG__` | string (ISO 639-1) | `it` / `en` / `es` / ... |
| `__PAGE_TITLE__` | string | Valore per `<title>`. Es: `Acme Shop — Documentazione Backend` |
| `__PROJECT_TITLE__` | string | Header sidebar + breadcrumb. Es: `Acme Shop` |
| `__PROJECT_SUBTITLE__` | string | Sottotitolo sidebar. Es: `Documentazione Backend` |
| `__HOME_LABEL__` | string | Label per la home in breadcrumb + JS. Es: `Panoramica` / `Overview` |
| `__NAV_GROUPS_HTML__` | HTML | Blocchi `<div class="nav-group">…</div>` per la sidebar. Vedi sotto. |
| `__DOC_TITLES_JS__` | JS object literal | Mappa `{ 'slug': 'Titolo display', ... }`. Vedi sotto. |
| `__FEATURE_GRID_ITEMS_JS__` | JS array literal | Array `[[num, name, slug, descr], ...]` per la grid sulla home. Vedi sotto. |
| `__FEATURE_GRID_HEADING__` | string | H2 sopra la grid. Es: `Naviga per feature` / `Browse by feature` |
| `__LOADING_MESSAGE__` | string | Loader iniziale. Es: `Caricamento documentazione…` |
| `__LOADING_SHORT__` | string | Loader durante navigazione. Es: `Caricamento…` |
| `__ERROR_LABEL__` | string | Prefisso messaggio errore. Es: `Errore` / `Error` |
| `__THEME_TOGGLE_LABEL__` | string | `aria-label` del bottone tema. Es: `Cambia tema` / `Toggle theme` |
| `__THEME_DARK_LABEL__` | string | Bottone tema quando il tema attivo è chiaro. Es: `Scuro` / `Dark` |
| `__THEME_LIGHT_LABEL__` | string | Bottone tema quando il tema attivo è scuro. Es: `Chiaro` / `Light` |
| `__GENERATED_DATE__` | string | Data di generazione, resa visibile sotto il sottotitolo. Es: `Generato il 2026-09-21` |
| `__DOCS_JSON__` | JSON object | `{ 'slug': 'testo markdown', ... }` di **tutte** le pagine. Vedi sotto. |
| `__MARKED_JS__` | JS | Contenuto di `templates/vendor/marked.min.js`. |
| `__HLJS_JS__` | JS | Contenuto di `templates/vendor/highlight.min.js`. |
| `__HLJS_LIGHT_CSS__` / `__HLJS_DARK_CSS__` | CSS | Contenuto di `templates/vendor/github.min.css` e `github-dark.min.css`. |

## `__NAV_GROUPS_HTML__` — esempio completo

Replica lo stesso raggruppamento usato nella sezione "Struttura della documentazione" del `README.md`. Per ogni gruppo, un `<div class="nav-group">` con titolo e una `<ul class="nav-list">`.

**Convenzione speciale**: il primo gruppo deve contenere:
- Link `data-doc="README"` (la home).
- Link a `00-architettura-generale`.

Esempio completo:

```html
<div class="nav-group">
  <p class="nav-group-title">Inizio</p>
  <ul class="nav-list">
    <li><a class="nav-link" href="#home" data-doc="README"><span class="num">★</span>Panoramica</a></li>
    <li><a class="nav-link" href="#00-architettura-generale" data-doc="00-architettura-generale"><span class="num">00</span>Architettura generale</a></li>
  </ul>
</div>

<div class="nav-group">
  <p class="nav-group-title">Auth e utenti</p>
  <ul class="nav-list">
    <li><a class="nav-link" href="#01-auth" data-doc="01-auth"><span class="num">01</span>Auth</a></li>
    <li><a class="nav-link" href="#02-users" data-doc="02-users"><span class="num">02</span>Users</a></li>
  </ul>
</div>

<div class="nav-group">
  <p class="nav-group-title">Riferimenti</p>
  <ul class="nav-list">
    <li><a class="nav-link" href="#15-infrastruttura-comune" data-doc="15-infrastruttura-comune"><span class="num">15</span>Infrastruttura comune</a></li>
  </ul>
</div>
```


Regole sintattiche:
- `href="#{slug}"` deve essere esattamente lo slug del file (senza `.md`).
- `data-doc="{slug}"` idem — è quello che il JS usa per fare fetch.
- `<span class="num">{NN}</span>` mostra il numero a sinistra del nome. Per la home usa `★`. Per architettura usa `00`.
- Il testo dopo `<span>` è il display name (titolo dell'h1, di solito).

## `__DOC_TITLES_JS__` — esempio

Object literal JS. Mappa lo slug al titolo display.

```js
{
  'README': 'Panoramica',
  '00-architettura-generale': '00 — Architettura generale',
  '01-auth': '01 — Auth',
  '02-users': '02 — Users',
  '15-infrastruttura-comune': '15 — Infrastruttura comune',
}
```

Regole:
- Slug `README` → label della home (es. `Panoramica` o `Overview`).
- Tutti gli altri slug devono essere presenti, esattamente come scritti negli href della sidebar.
- Il valore è il display name che appare nel breadcrumb. Tendenzialmente `NN — Nome Feature`.

## `__FEATURE_GRID_ITEMS_JS__` — esempio

Array di array. Ogni item: `[num, name, slug, descr]`.

```js
[
  ['00', 'Architettura', '00-architettura-generale', 'Flusso richiesta, layer, guards, errori'],
  ['01', 'Auth', '01-auth', 'Login, refresh token, password dimenticata'],
  ['02', 'Users', '02-users', 'CRUD utenti, profilo, invito operatori'],
  ['15', 'Infrastruttura', '15-infrastruttura-comune', 'Guards, decorators, errors, middleware'],
]
```

Regole:
- Includi tutte le pagine (inclusi `00-architettura-generale` e l'infrastruttura comune se l'hai generata). NON includere `README` — è la home.
- `num`: due cifre, padding zero.
- `name`: breve, da mostrare nella card (1–2 parole).
- `slug`: deve esistere come file `.md` nella stessa cartella.
- `descr`: una riga (massimo ~10 parole), descrive cosa fa la feature.

## `__DOCS_JSON__` e le librerie — l'inlining

Il sito non scarica più niente: le pagine e le due librerie vivono dentro `index.html`. Tre regole, tutte e tre necessarie.

1. **Le librerie si leggono da `templates/vendor/`**, mai dalla rete: `marked.min.js`, `highlight.min.js`, `github.min.css`, `github-dark.min.css` sono committate nel plugin.
2. **Solo `</script` va scappato**, in `<\/script`, sulle librerie e sul JSON. È l'unica sequenza che chiude un blocco `<script>`, ed è valida dentro una stringa JS, una regex e una stringa JSON. Scappare ogni `</` rompe una libreria minificata dove la sequenza non sta dentro un literal.
3. **L'ordine conta.** Prima i valori semplici, poi il checkpoint `grep`, poi librerie e `__DOCS_JSON__`. `highlight.min.js` contiene `__FILE__`, `__CLASS__`, `__DIR__` e altri token a forma di placeholder: inlinarlo prima del controllo lo fa fallire, e una pagina che cita `__LANG__` verrebbe sostituita insieme al template.

## Procedura

1. Copia con `cp` `{plugin}/references/docs/templates/index.html` in `<target>/docs/index.html` via Bash.
2. Costruisci i valori dei placeholder semplici — inventario completo nella tabella sopra. Quasi tutti sono stringhe (titoli, label della UI, `__GENERATED_DATE__`); quelli strutturati: `__NAV_GROUPS_HTML__` (blocchi `<div class="nav-group">…</div>` della sidebar, raggruppati esattamente come la sezione "Struttura della documentazione" del README), `__DOC_TITLES_JS__` (object literal slug → titolo visualizzato), `__FEATURE_GRID_ITEMS_JS__` (array `[num, name, slug, descr]` per la grid della home).
3. Sostituiscili con **un solo** heredoc `python3` via Bash — `content.replace('__NAME__', value)` per placeholder (`sed` non è sicuro sui valori multilinea).
4. **Checkpoint, prima di qualsiasi inlining**: `grep -c '__[A-Z_]*__' <target>/docs/index.html` deve contare solo i cinque grandi (`__MARKED_JS__`, `__HLJS_JS__`, `__HLJS_LIGHT_CSS__`, `__HLJS_DARK_CSS__`, `__DOCS_JSON__`). Qualsiasi altro è un valore dimenticato: sostituiscilo ora.
5. Inlina, nello stesso heredoc: i due temi da `templates/vendor/`, poi le due librerie, poi `__DOCS_JSON__` — `{slug: testo della pagina}` su ogni `.md` della cartella, con l'escape della regola 2 sopra.
6. Oltre ~2 MB di `index.html` finale, fermati con una domanda prima di scrivere il file: un sito che il browser fatica ad aprire non è una documentazione leggibile.

## Snippet di sostituzione (punti 1–6 della procedura)

Tutta la procedura in **un solo** script python via Bash (`sed` è fragile sui valori multilinea):

```bash
cp {plugin}/references/docs/templates/index.html <target>/docs/index.html
python3 - <<'EOF'
import json, re
from pathlib import Path
docs = Path('<target>/docs')
vendor = Path('{plugin}/references/docs/templates/vendor')
p = docs / 'index.html'
c = p.read_text(encoding='utf-8')

for k, v in {
    '__LANG__': 'it',
    '__PAGE_TITLE__': 'Acme Shop — Documentazione Backend',
    '__GENERATED_DATE__': 'Generato il 2026-09-21',
    # ... tutti i placeholder semplici della tabella sopra ...
    '__NAV_GROUPS_HTML__': '''<div class="nav-group">
  ...blocchi multiriga...
</div>''',
}.items():
    c = c.replace(k, v)

BIG = {'__MARKED_JS__', '__HLJS_JS__', '__HLJS_LIGHT_CSS__', '__HLJS_DARK_CSS__', '__DOCS_JSON__'}
left = set(re.findall(r'__[A-Z_]+__', c))
assert left <= BIG, f'placeholder non sostituiti: {left - BIG}'   # il checkpoint, PRIMA dell'inlining

esc = lambda t: re.sub(r'</(script)', r'<\\/\1', t, flags=re.I)
for ph, f in [('__HLJS_LIGHT_CSS__', 'github.min.css'), ('__HLJS_DARK_CSS__', 'github-dark.min.css')]:
    c = c.replace(ph, (vendor / f).read_text(encoding='utf-8'))
for ph, f in [('__MARKED_JS__', 'marked.min.js'), ('__HLJS_JS__', 'highlight.min.js')]:
    c = c.replace(ph, esc((vendor / f).read_text(encoding='utf-8')))

pages = {q.stem: q.read_text(encoding='utf-8') for q in sorted(docs.glob('*.md'))}
c = c.replace('__DOCS_JSON__', esc(json.dumps(pages, ensure_ascii=False)))

assert len(c) < 2_000_000, f"index.html {len(c)/1e6:.1f} MB — avvisa l'utente prima di scrivere"
p.write_text(c, encoding='utf-8')
EOF
```

## Comportamenti del template rilevanti per chi compila

- **Home** (slug `README`): renderizza `README.md` + appendice automatica con la grid di card (da `__FEATURE_GRID_ITEMS_JS__`).
- **Hash routing**: `#slug` → la pagina incorporata in `__DOCS_JSON__`; i link interni `.md` sono riscritti automaticamente (per questo gli anchor `#sezione` nei link cross-page si rompono — vedi § Conventions in `../../skills/docs/SKILL.md`).
- **Link al codice**: solo i path che iniziano con `../src/` si aprono in nuova tab; gli altri link relativi restano nella stessa tab.

- **Modifiche a mano ai `.md`** dopo la generazione: il sito resta alla versione incorporata. È la data in `__GENERATED_DATE__` a dirlo al lettore; per aggiornarlo si rigenera.
