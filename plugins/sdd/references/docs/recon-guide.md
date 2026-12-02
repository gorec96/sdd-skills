# Recon Guide — identificare le macro feature

Il successo della documentazione dipende quasi interamente da identificare *bene* la lista delle macro feature. Una recon fatta male produce una struttura sbilanciata (feature troppo grosse o troppo piccole, file infrastrutturali mischiati a feature di dominio). Questa guida ti dà strategie per diversi tipi di codebase.

Su una codebase corposa, segnala l'avanzamento: `"Reading {N} orientation files…"` prima dell'orientamento, `"Sampling controllers in {feature1}, {feature2}…"` prima del campionamento, `"Detected {X} candidate macro features, {Y} cross-cutting concerns"` a recon finita.

## Cosa è una "macro feature"

Una macro feature è un'unità di codice che:

1. **Ha responsabilità chiara e nominabile** in 1–3 parole (`auth`, `wallet`, `products`, `email-templates`). Se servono più di 3 parole o un "e" per descriverla, probabilmente sono due feature.
2. **Vive in una cartella propria** (o in una manciata di cartelle correlate). Una "feature spalmata" su 8 cartelle diverse è un sintomo di codice non modulare — in quel caso documentalo come "concerns" trasversale nel file infrastruttura, non come feature a sé.
3. **Espone una superficie identificabile**: endpoint HTTP, comandi CLI, eventi pubblicati, job schedulati, classi pubbliche del package. Una cartella senza superficie esterna (helper, util) **non** è una feature — è infrastruttura.
4. **Ha un ciclo di vita comprensibile** se letta isolatamente. Se per spiegarla devi prima spiegarne un'altra, le due sono accoppiate e potresti documentarle insieme — ma di solito è meglio tenerle separate e linkarle.

## Anti-pattern da evitare

- **Documentare per *tipo* di file** (`controllers.md`, `services.md`, `repositories.md`) invece che per dominio. Va contro tutto lo spirito della documentazione — un newcomer vuole "come funziona il wallet", non "elenco di tutti i controller".
- **Mettere `utils/`, `helpers/`, `common/`, `shared/` come feature**. Non lo sono: vanno nel file `NN-infrastruttura-comune.md` o omesse.
- **Splittare oltre il sensato.** Se un modulo `auth` contiene `login`, `refresh`, `signup`, `verify-email`, `forgot-password`, fanne **una** feature `auth` con sotto-sezioni interne, non 5 file separati.
- **Mergiare oltre il sensato.** Se `customers` e `products` e `orders` sono cose distinte con endpoint, schema dati e regole diverse, **non** mergiarle in un unico `shop.md`.

## Convenzioni per stack

Entry point tipici, da leggere in orientamento: `src/main.*`, `src/index.*`, `cmd/*/main.go`, `app.module.ts`, `app/Providers/AppServiceProvider.php`. Manifest: `package.json`, `pyproject.toml`, `composer.json`, `go.mod`, `Cargo.toml`, `Gemfile`, `pom.xml`.

### DDD (qualsiasi linguaggio)

`src/domains/*` o `app/Domain/*`: ogni sottocartella è una feature.

### NestJS / modular Node

Quasi sempre `src/modules/*` (o `src/features/*`). Ogni sottocartella è una feature. Il `*.module.ts` interno è la prova: se c'è, è una feature.

Esempio:
```
src/modules/
├── auth/
├── users/
├── wallet/
└── health/
```
→ 4 macro feature.

`src/common/` (o `src/shared/`) → file `infrastruttura-comune` se contiene guards/middleware/decorators significativi.

### Laravel (classico)

Convenzioni miste. Ordine di preferenza per trovare la feature container:

1. **Modular Laravel** (`app/Modules/*` o `app/Domains/*`): ogni sottocartella è una feature.
2. **`app/Http/Controllers/`** + `app/Services/` paralleli: raggruppa per controller. `UserController` + `UserService` + (eventuale) `User` model = feature `users`.
3. **`routes/api.php`** + **`routes/web.php`**: scorri i Route::group/prefix per inferire i raggruppamenti tematici.

Cartelle che **non** sono feature: `app/Console/`, `app/Exceptions/`, `app/Providers/`, `app/Http/Middleware/` → infrastruttura.

### Django

`<project>/<app>/` — ogni Django app è di solito una feature (purché abbia `models.py` + `views.py` non vuoti).

Cose come `<project>/settings/`, `<project>/middleware/` → infrastruttura.

### FastAPI / Flask

Convenzioni libere. Cerca:
1. `app/routers/*` (FastAPI) o `app/blueprints/*` (Flask) — ogni router/blueprint è candidato feature.
2. `app/services/*` o `app/domain/*` — può essere lo stesso raggruppamento dal lato business logic.

Se i due raggruppamenti coincidono, ottimo. Se no, ragiona per dominio (un router CRUD su `users` con un service `users.py` → una feature `users`).

### Go (idiomatic)

1. `internal/{feature}/` o `pkg/{feature}/` — ogni package interno è una feature.
2. `cmd/<binary>/` non sono feature, sono entry point.
3. `internal/platform/`, `internal/transport/`, `internal/common/` → infrastruttura.

### Spring / Java

1. `src/main/java/{group}/{module}/feature/{feature}/` — convenzione "package per feature". Ogni package terminale è candidato.
2. Alternativa "package per layer" (`controller/`, `service/`, `repository/`): peggiore per documentazione — devi inferire le feature leggendo i nomi dei controller (`UserController` → feature `users`).

### Monorepo (qualsiasi linguaggio)

`packages/*` o `apps/*` — sono progetti separati, non feature. Chiedi all'utente quale documentare.

Eccezione: in un monorepo dove `packages/*` contiene moduli applicativi piccoli (`packages/auth-server/`, `packages/billing-svc/`, …), questi sono effettivamente feature di un sistema più grande — documentali come tali.

### Frontend (React, Vue, Svelte)

Convenzioni "feature-folder":
1. `src/features/*` (Redux Toolkit style) o `src/views/*` o `src/pages/*` con sotto-componenti correlati.
2. `src/components/*` da solo è sintomo di "organizzazione per tipo" — meno utile. Cerca raggruppamenti tematici.

Per la documentazione FE concentrati su: route → componente di pagina → stato/store → API calls. Endpoint table diventa "Routes table" e "API consumed table".

## Trovare la cross-cutting layer

Dopo le feature, identifica cosa va nel file infrastruttura:

- Guards / middleware / interceptor che si applicano globalmente.
- Sistema di error handling centralizzato (filter, catalogo errori).
- Context per richiesta (CLS, AsyncLocalStorage, ThreadLocal, RequestContext).
- Validation engine (Zod pipe, marshmallow, FluentValidation).
- Repository base / data-access pattern condiviso.
- Bootstrap dell'app (helmet, CORS, compression, logging setup).
- DTO/Schema condivisi cross-feature.

## Come presentare la lista all'utente

Quando arrivi alla §3 (conferma), proponi la lista in questa forma:

```
Ho identificato N macro feature in <target>/src/modules/:

| # | Slug | Cartella | Una riga |
|---|---|---|---|
| 01 | auth | src/modules/auth/ | Login, refresh token, password recovery |
| 02 | users | src/modules/users/ | Profilo utente, invito operatori |
| ... |
| 15 | infrastruttura-comune | src/common/ | Guards, decorators, errors, middleware (cross-cutting) |

Ordine di lettura: foundational (auth/users/tenants) → dominio (negozio) → operations (platform/health) → infrastruttura.
```

Poi fermati con la domanda della §3 (procedere, modificare o annullare). Se l'utente vuole modificare, la risposta arriva in testo libero (es. "splitta `auth` in `auth` + `password-recovery`", "mergi `nodes` + `node-assignments`", "rimuovi `health`"), applica i cambi, e re-mostra la lista corretta prima di ri-chiedere.

## Budget di tempo

Su un repo da ~14 moduli e ~150 file totali, la recon dovrebbe durare al massimo ~2 minuti se fatta in parallelo:

- 1 round di Read parallel su orientation files (CLAUDE, README, package.json, entry points).
- 1 round di Glob/Bash per enumerare `modules/*`, `common/*`, `routes/*`.
- 1 round di Read parallel sui controller di ogni feature (per identificare endpoint).
- Calcolo della lista candidata.

Se la recon supera 30 secondi di lavoro effettivo, al checkpoint successivo fermati con una domanda: restringere lo scope o no (es. "Vuoi documentare solo i moduli sotto src/modules/, o anche src/_devtools/ e src/bootstrap/?").
