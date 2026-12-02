# Example: Architecture Page (well-formed, framework-agnostic)

Un esempio (backend NestJS multi-negozio). Usa questo come modello: ti dà struttura e densità giusta, ma non copiarlo letteralmente — adattalo al *tuo* stack.

---

```markdown
<!-- @generated: 2026-09-21 -->
# 00 — Architettura generale

Questo è il programma che sta dietro all'app: riceve le richieste, controlla chi le fa e restituisce i dati giusti.

Ogni negozio cliente vive in uno spazio separato dagli altri e non vede i dati delle altre. Dentro quello spazio le persone sono organizzate ad albero, per magazzino e reparto, e ognuna vede solo il proprio ramo.

## Dettaglio tecnico

API REST in NestJS (framework a moduli per Node) che parla MongoDB (database a documenti). Routes sotto `/v1/...`, quasi tutti gli endpoint dietro un token JWT (lasciapassare firmato). È multi-tenant: ogni negozio cliente è un tenant, con dati separati dagli altri.

### Le cartelle che contano

\`\`\`
apps/api/src/
├── modules/        ← una cartella per ogni feature (auth, users, wallet, ...)
├── common/         ← codice condiviso tra le feature (controlli d'accesso, filtri errori)
├── config/         ← variabili d'ambiente, validate con Zod (libreria di validazione)
├── bootstrap/      ← funzioni di avvio (documentazione API, header di sicurezza, ...)
├── app.module.ts   ← il modulo radice che mette tutto insieme
└── main.ts         ← il punto d'avvio: 4 righe
\`\`\`

### Cosa succede quando arriva una richiesta

\`\`\`
POST /v1/orders
  ↓
1. Middleware globali               passaggi del server HTTP Express su ogni richiesta: helmet (header di sicurezza) ·
     compression · CORS (origini ammesse) · TraceIdMiddleware (traceId per richiesta)
  ↓
2. Guards globali (controlli d'accesso), in ordine di app.module.ts; un rifiuto lancia un'eccezione
     JwtAuthGuard (token valido?) · TenantContextGuard (piano d'abbonamento nel contesto) · TenantScopeGuard (tenantId?)
     PlanLimitGuard (piano sufficiente?) · NodeScopeGuard (nodo dell'organigramma accessibile?)
     PlatformRoleGuard e TenantRoleGuard (ruoli giusti?)
  ↓
3. ZodValidationPipe globale        pipe di validazione: body/query/params contro schema Zod; fallisce → 422 VALIDATION_FAILED
  ↓
4. Controller handler               legge tenantId dal contesto e body dalla richiesta, chiama il Service
  ↓
5. Service                          logica di business; chiama altri Service o il Repository
  ↓
6. Repository                       solo query MongoDB, via Mongoose (libreria che mappa i documenti)
  ↓
7. Risposta JSON                    su eccezione, GlobalExceptionFilter → statusCode + code + message
\`\`\`

A ogni passaggio il contesto della richiesta, CLS (`nestjs-cls`), tiene `traceId`, `userId`, `tenantId`, `tenantRole`, `platformRole`, `accessibleNodeIds`, `currentPlan`. Sono variabili globali valide solo per quella richiesta: evitano di passare il chiamante a mano da Controller a Repository.

### I tre strati: Controller, Service, Repository

| Strato | Cosa fa | Cosa NON fa |
|---|---|---|
| Controller | Gestisce solo l'HTTP: status code, body, validazione | Non sa di logica di business |
| Service | Logica di business, orchestrazione, regole | Non sa di HTTP |
| Repository | Solo query MongoDB | Non sa di HTTP né di regole di business |

Regola d'oro: Controller mai → Repository diretto. La pipeline è sempre Controller → Service → Repository.

### I ruoli nel sistema

Ogni utente ha due ruoli indipendenti. Un `admin` di piattaforma di solito non ha `tenantRole`, perché non appartiene a nessun tenant.

| Campo | Valore | Chi è |
|---|---|---|
| `platformRole` | `admin` | Amministratore della piattaforma, vede tutti i tenant |
| `platformRole` | `tenantUser` | Utente di un tenant cliente |
| `tenantRole` | `owner` | Titolare del negozio: invita utenti, gestisce il piano |
| `tenantRole` | `staff` | Operatore del negozio: prodotti e ordini nei magazzini assegnati |

Un tenant ha un albero di nodi (magazzini, reparti, team). Un operatore assegnato a "Magazzino Nord" vede tutto il sotto-albero sotto Magazzino Nord, non "Magazzino Sud":

\`\`\`
Acme (root)
├── Magazzino Nord
│   ├── Scaffali
│   └── Spedizioni
└── Magazzino Sud
\`\`\`
Al login il backend calcola gli ID dei nodi accessibili e li mette nel JWT come `accessibleNodeIds`. Ogni query dati filtra `{ nodeId: { $in: accessibleNodeIds } }`.

### Convenzioni di errore

Tutti gli errori passano dal `GlobalExceptionFilter` e diventano JSON con `statusCode`, `code`, `message`, `timestamp`. Un dato di un altro tenant risponde 404, non 403: così non si rivela che esiste.

| HTTP | Code | Significato |
|---|---|---|
| 400 | BAD_REQUEST | Richiesta malformata |
| 401 | UNAUTHORIZED | Manca token o token invalido |
| 402 | PLAN_LIMIT_EXCEEDED | Il piano del tenant non basta |
| 403 | FORBIDDEN | Token valido ma ruolo sbagliato |
| 404 | NOT_FOUND | Risorsa inesistente, o fuori dal tuo scope (no leak) |
| 409 | (vari `_EXISTS`) | Conflitto, es. email duplicata |
| 422 | VALIDATION_FAILED | Body o query non passa la validazione Zod |

### Versioning delle API

Route versionate per URI sotto `/v1/...`; le rotte di sistema (`/health`) stanno fuori dal prefisso.

### Stack riassuntivo

| Pezzo | Tecnologia |
|---|---|
| Framework | NestJS 11 |
| HTTP server | Express |
| Database | MongoDB 5+ via Mongoose 8 |
| Validazione | Zod (`nestjs-zod`) |
| Auth | JWT access + refresh-token rotation (un lasciapassare nuovo a ogni rinnovo) |
| Logging | Pino (JSON) |
| Email | AWS SES + Handlebars (modelli delle email) |
| Migrazioni | `migrate-mongo` |

### File da non perdere

- [`main.ts`](../src/main.ts) — entry point (4 righe).
- [`app.module.ts`](../src/app.module.ts) — wiring globale: moduli e guard globali.
- [`bootstrap/app-bootstrap.ts`](../src/bootstrap/app-bootstrap.ts) — helmet, CORS, Pino, versioning, ZodValidationPipe.
- [`config/env.schema.ts`](../src/config/env.schema.ts) — schema delle variabili `.env` validato a startup.
- [15 — Infrastruttura comune](15-infrastruttura-comune.md) — controlli d'accesso e pezzi condivisi.
```
