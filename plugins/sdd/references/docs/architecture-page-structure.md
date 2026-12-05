# Architecture Page Structure

Il file `00-architettura-generale.md` è la prima pagina che il lettore aprirà dopo l'indice. Deve dare il *modello mentale* del progetto in 5 minuti di lettura. Ogni feature page assume che il lettore l'abbia già letto. Le sezioni e il loro ordine sono la §5 di `../../skills/docs/SKILL.md`; qui ci sono esempi, dettagli in più e divieti.

## §1 — Frase di apertura

**Esempio di apertura:**

> Questo è il programma che sta dietro all'app: riceve le richieste, controlla chi le fa e restituisce i dati giusti.

## §2 — In due righe (sotto il separatore)

Oltre a stack, datastore, protocollo e tenant model, la riga d'ascensore dice il versioning e l'autenticazione di base, quando esistono.

**Esempio:**

> Il backend è una API REST in NestJS che parla MongoDB. Espone routes sotto `/v1/...`. È multi-tenant: ogni richiesta autenticata "vive" dentro un tenant, e ogni tenant ha un proprio albero di nodi organizzativi (magazzini, reparti). Quasi tutti gli endpoint richiedono un token JWT.

## §3 — Le cartelle che contano

Solo il primo livello: non scendere oltre.

```markdown
\`\`\`
apps/api/src/
├── modules/        ← una cartella per ogni feature (auth, users, wallet, ...)
├── common/         ← codice condiviso (guards, decorators, filtri errori, middleware)
├── config/         ← configurazione env validata con Zod
├── bootstrap/      ← funzioni di avvio (Swagger, helmet, CORS, ...)
├── app.module.ts   ← il "kernel" che mette tutto insieme
└── main.ts         ← l'entry point: 4 righe
\`\`\`
```

Linee guida:
- Usa box-drawing characters (`├──`, `└──`, `│`). Sono universali e fanno bene la propria figura.
- Le frecce annotative (`←`) tengono il commento allineato a destra. Più leggibile di un commento Markdown.
- Includi i file singoli importanti (`app.module.ts`, `main.ts`) se sono al top level.

## §4 — Cosa succede quando arriva una richiesta

Il cuore della pagina. Oltre a middleware, guard e pipe globali, il flusso include:
- Routing al controller
- Service → Repository → datastore
- Filter di eccezione
- Logging / observability cross-cutting

Snippet lavorato completo (middleware → guards → pipe → controller → service → repository → filter): `example-architecture.md` §"Cosa succede quando arriva una richiesta" — non replicato qui.

Linee guida:
- Box-drawing ASCII. Il sito HTML lo renderizza in `<pre>`. Non usare Mermaid qui — questa pagina deve essere leggibile anche aprendo il `.md` raw.
- Numera gli step.
- L'errore di un guard che rifiuta va sotto la sua box.
- Termina con una nota sul "filo conduttore" (es. CLS, AsyncLocalStorage, request-context) che attraversa l'intero flusso e permette ai layer di sapere chi è il chiamante senza passare tutto a mano.

## §5 — I tre strati (Controller, Service, Repository)

Adatta i nomi al progetto. Se NestJS, è Controller/Service/Repository. Se è clean architecture, può essere Adapter/UseCase/Gateway. Se è Go idiomatic, è Handler/UseCase/Repo o solo Handler/Store. Se è frontend, è Page/Store/API client. Leggi il codice per capire come *loro* lo chiamano.

```markdown
| Strato | Cosa fa | Cosa NON fa |
|---|---|---|
| Controller | Gestisce solo l'HTTP: status code, body, validazione. | Non sa di logica di business. |
| Service | Logica di business, orchestrazione, regole. | Non sa di HTTP. |
| Repository | Solo query MongoDB. | Non sa di HTTP né di regole di business. |
```

Regola d'oro espressa subito sotto la tabella: "Controller mai → Repository diretto. Sempre Controller → Service → Repository."

Se il progetto **non rispetta** questa separazione (es. ha logica in controller, o salta il service layer), descrivilo onestamente: il lettore noterà la cosa e ti chiederà come mai la doc dice un'altra cosa.

## §6 — Ruoli e permessi

Per ogni ruolo: il nome nel codice, cosa significa, dove è definito.

Snippet lavorato (doppio ruolo piattaforma/tenant): `example-architecture.md` §"I ruoli nel sistema".

Se c'è uno scope più fine (nodi, dipartimenti, projects, organisation units), descrivilo qui — è il "chi vede cosa" e i lettori delle feature page hanno bisogno di questo modello.

## §7 — Convenzioni di errore

L'envelope JSON si copia da un test o da un esempio reale.

Snippet lavorato (envelope JSON + tabella codici→significato): `example-architecture.md` §"Convenzioni di errore".

Se c'è una convenzione anti-leak (404 al posto di 403 per cross-tenant access), menzionala — è una scelta di design non ovvia.

## §8 — Versioning

Una frase su come il progetto versiona le API (URI versioning, header versioning).

## §9 — Stack riassuntivo

Snippet lavorato: `example-architecture.md` §"Stack riassuntivo".

## §10 — File da non perdere

I file che un nuovo dev dovrebbe aprire per primi.

```markdown
- [`main.ts`](../src/main.ts) — entry point (4 righe).
- [`app.module.ts`](../src/app.module.ts) — wiring globale.
- [`bootstrap/app-bootstrap.ts`](../src/bootstrap/app-bootstrap.ts) — helmet, CORS, Pino, ZodValidationPipe globale.
- [`config/env.schema.ts`](../src/config/env.schema.ts) — schema delle variabili `.env` validato a startup.
```

Link a file effettivi (path relativo dalla docs folder), non a directory generiche.

## Cosa NON mettere

Stesse esclusioni delle feature page (`feature-page-structure.md` § Cosa NON mettere), più la roadmap futura. In più, specifico di questa pagina: del framework (NestJS / Django / Spring) basta la mezza riga della regola 3 di `../../skills/docs/SKILL.md` — il lettore sa cosa è un framework, ha solo bisogno di sapere come è cablato *questo* progetto.
