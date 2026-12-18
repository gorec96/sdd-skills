# Feature Page Structure

Ordine e forma delle sezioni di `NN-{slug}.md` sono la §4 di `../../skills/docs/SKILL.md`; qui ci sono i casi buoni e cattivi, i dettagli in più e i divieti. L'ordine è fisso perché un lettore che ha già letto due pagine trovi le stesse cose nelle stesse posizioni.

Pagina completa lavorata (modulo Prodotti): `example-feature.md` — consultala quando serve vedere le sezioni riempite, non replicata qui.

## Header (sempre)

```markdown
# NN — Nome Feature
```

Il titolo è la prima cosa che il lettore vede. Nei link alla cartella e ai file controlla i path relativi — la doc vive in `<target>/docs/`, quindi `../path/`.

## §1 — Frase di apertura e passi

Cosa distingue una frase d'apertura e dei passi buoni da quelli cattivi.

**Buono:**

> L'area di accesso decide chi sei e ti tiene riconosciuto finché usi il prodotto.
>
> 1. Inserisci le tue credenziali e il sistema verifica che corrispondano.
> 2. Ricevi un lasciapassare temporaneo che accompagna ogni richiesta successiva.
> 3. Quando il lasciapassare scade, viene rinnovato senza chiederti di rientrare.
> 4. Se dimentichi la password, ricevi un messaggio per sceglierne una nuova.

**Cattivo (troppo astratto):**

> Il modulo Auth fornisce funzionalità di autenticazione e gestione delle sessioni utente attraverso un sistema di token JWT con refresh rotation in conformità con le best practice del settore.

**Cattivo (parla di codice sopra il separatore):**

> Il service controlla la password contro l'hash Argon2id, poi genera un access token JWT con TTL 15 minuti che `JwtAuthGuard` valida su ogni `GET /v1/*`.

Il secondo è filler: dice di essere autenticazione senza dire cosa ottiene chi lo usa. Il terzo viola la parte leggibile (`../../skills/docs/SKILL.md` §4) — nomi di classe, metodi HTTP e campi vivono sotto `## Dettaglio tecnico`.

## §2 — File e responsabilità

Una frase secca per file.

```markdown
| File | Ruolo |
|---|---|
| `auth.controller.ts` | Endpoint `/v1/auth/*` |
| `auth.service.ts` | Logica: login, logout, refresh, forgot/reset password |
| `auth.repository.ts` | Query MongoDB su `refresh_tokens` |
| `auth.module.ts` | Wiring + DI |
| `strategies/jwt.strategy.ts` | Validazione del Bearer token, popolamento CLS |
| `guards/jwt-auth.guard.ts` | Registrato come `APP_GUARD` in `app.module.ts` |
| `dto/` | Schemi Zod riesportati da `@acme/shared` |
```

Linee guida:
- Se hai sottocartelle, usa il nome con `/` (`dto/`, `strategies/`) e indica brevemente cosa contiene.
- Se un file ha un ruolo speciale (registrato globalmente, esposto come barrel, factory), notalo nella seconda colonna.

## §3 — Endpoint (quando applicabile)

```markdown
## Endpoint (tenant)

| Metodo | Path | Chi | Cosa fa |
|---|---|---|---|
| POST | `/v1/auth/login` | Pubblico | Login con email + password. Ritorna access + refresh token |
| POST | `/v1/auth/refresh` | Pubblico (con refresh token) | Ruota il refresh token, ritorna un nuovo access |
| POST | `/v1/auth/logout` | Loggato | Invalida il refresh token corrente |

## Endpoint platform admin

| Metodo | Path | Cosa fa |
|---|---|---|
| GET | `/v1/platform/auth/sessions/:userId` | Lista sessioni attive di un utente arbitrario |
```

Linee guida:
- Colonna "Chi" è critica — riempila con il ruolo richiesto (`Pubblico`, `Loggato`, `Owner`, `Staff`, `Owner + staff`, `Platform admin`, `Pubblico con refresh token`).
- "Cosa fa" è una frase, non un paragrafo. Massimo 12 parole.
- Se la lista degli endpoint supera ~15 righe, è probabile che la feature andrebbe splittata.

## §4 — Modello dati

Mongo/Mongoose, Postgres/Prisma, qualunque sia il datastore — la forma è la stessa.

```markdown
Collezione `refresh_tokens`. Campi:

- `_id`
- `userId` — a chi appartiene il token
- `token` — UUID4, indicizzato univoco
- `expiresAt` — Date, TTL index automatico
- `revokedAt` — Date | null. Se valorizzato, il token è invalido
- `createdAt`, `updatedAt`
```

Linee guida:
- I campi server-managed sono `createdAt`, `updatedAt`, contatori, hash, timestamp di transizione.
- Indica gli enum quando li conosci (`status: 'draft' | 'active' | 'discontinued'`).
- Non mettere tipi pignoli (`ObjectIdString | undefined`) — il lettore non li vuole. Tipo concettuale.
- Se ci sono **più entità** nella feature (es. Order + OrderEvent), una sottosezione per ciascuna.

## §5 — State / transizioni / regole al bordo

```markdown
## Stati e timestamp

| Da → A | Effetto su `publishedAt` | Effetto su `withdrawnAt` |
|---|---|---|
| qualsiasi → `active` (prima volta) | impostato a `now` (set-if-null) | invariato |
| `active` → `discontinued`/`archived` | invariato | impostato a `now` |
| `discontinued`/`archived` → `active` | invariato (preserva storico) | invariato |
```

## §6 — Sicurezza / scope / permessi

Qui va ciò che la feature controlla oltre ai guard globali.

```markdown
Il `:id` in path è il product ID, non il node ID, quindi `NodeScopeGuard` non si applica direttamente. La difesa è nel service/repository: ogni query carica `principal.accessibleNodeIds` e filtra `{ nodeId: { $in: accessibleNodeIds } }`. Cross-node access → 404 (no leak).
```

## §7 — Interazioni con altri moduli

```markdown
- [Orders](12-orders.md) ha foreign reference. DELETE Product bloccato se ci sono ordini linked.
- Lega con [Nodes](05-nodes.md) via `nodeId` e con i guard `accessibleNodeIds`.
- L'invio email passa da [Email Templates](09-email-templates.md) via `sendTemplated('product_published', ...)`.
```

Linki gli altri moduli con `[Nome](NN-slug.md)` (almeno la prima menzione per pagina).

## Cosa NON mettere

- **Signature di funzioni**. Niente `login(email: string, password: string): Promise<LoginResult>`. Il lettore non sta scrivendo client code.
- **Codice di esempio di consumo dei service**. La doc è per capire la struttura, non per copiare codice.
- **Commenti su quanto è ben/mal scritto il codice**. La doc descrive *cosa* c'è, non *quanto vale*.
- **Frasi tipo "questa feature è importante per…"** o "una buona pratica è…". Niente filler.

## Lunghezza target

- Feature semplice (1 modello, 3 endpoint): 50–80 righe.
- Feature media (1 modello + 1 secondario, 5–10 endpoint): 80–120 righe.
- Feature complessa (più entità, state machine, sicurezza articolata): fino al tetto della regola 5 di `../../skills/docs/SKILL.md` § Writing rules, oltre il quale si divide la pagina, non si riapre la lista delle feature.

## Checklist pre-write

Prima di scrivere una feature page, deve essere vero che:

- [ ] Hai letto il `.module.ts` (o equivalente di wiring).
- [ ] Hai letto **tutti** i controller della cartella.
- [ ] Hai letto lo schema (Mongoose/Prisma/SQLAlchemy/...).
- [ ] Hai letto il service (almeno scrolling, non riga per riga).
- [ ] Hai identificato a quali guard/middleware è soggetta la rotta.
- [ ] Sai a quali altre feature la feature fa riferimento (grep per import / nomi entità).

La stessa checklist vale a pagina scritta, nella passata di qualità (`../../skills/docs/SKILL.md` §8).

Se manca anche solo una di queste, fai una passata di Read aggiuntiva prima di scrivere. È più veloce leggere ora che riscrivere dopo il feedback del review.
