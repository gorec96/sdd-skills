# Example: Feature Page (well-formed)

Questa è una pagina feature di esempio (il modulo Prodotti di un backend e-commerce multi-negozio), con la forma canonica riempita.

Quando scrivi una nuova feature page, usa questa come modello di riferimento — non come template letterale.

---

```markdown
<!-- @generated: 2026-09-21 -->
# 11 — Prodotti

Qui il negozio elenca i prodotti che vende e li segue fino al ritiro dal catalogo.

1. Chi gestisce il catalogo crea un prodotto e lo assegna a un magazzino o a un reparto.
2. Il prodotto nasce in bozza: esiste, ma non è ancora in vendita.
3. Quando viene pubblicato, il sistema registra il giorno di pubblicazione.
4. Gli ordini arrivano e restano collegati a quel prodotto.
5. Quando non si vende più il prodotto viene ritirato o archiviato, e il giorno viene registrato.
6. Chi lo ripubblica ritrova le date originali, così lo storico resta leggibile.

Chi lavora sul catalogo vede solo i prodotti dei magazzini a cui è assegnato. Gli ordini sono descritti in [Ordini](12-orders.md).

## Dettaglio tecnico

> Cartella: [`src/modules/products/`](../src/modules/products/)

### File e responsabilità

| File | Ruolo |
|---|---|
| `products.controller.ts` | Endpoint `/v1/products/*` per il tenant (il negozio cliente) |
| `platform-products.controller.ts` | Endpoint `/v1/platform/products/*` per l'admin |
| `products.service.ts` | Logica: list, findById, create, update, changeStatus, remove |
| `products.repository.ts` | Query su MongoDB (database a documenti) |
| `product.mapper.ts` | Documento → DTO pubblico (la forma dei dati in uscita) |
| `schemas/product.schema.ts` | Schema Mongoose (libreria che mappa i documenti) |
| `dto/` | Schemi Zod (libreria di validazione), ripresi da `@acme/shared` |
| … | Collegamento del modulo e validazione ID: [`src/modules/products/`](../src/modules/products/) |

### Endpoint (tenant)

Owner è il titolare del negozio (il tenant), staff l'operatore che gestisce prodotti e ordini.

| Metodo | Path | Chi | Cosa fa |
|---|---|---|---|
| GET | `/v1/products` | Owner + staff | Lista paginata. Filtri: `q`, `nodeId`, `status`, `tags` |
| GET | `/v1/products/:id` | Owner + staff | Singolo prodotto |
| POST | `/v1/products` | Owner + staff | Crea su un nodo accessibile (magazzino o reparto) |
| PATCH | `/v1/products/:id` | Owner + staff | Aggiorna campi (no `nodeId`, no `status`) |
| PATCH | `/v1/products/:id/status` | Owner + staff | Cambio stato con gestione `publishedAt`/`withdrawnAt` |
| DELETE | `/v1/products/:id` | Owner + staff | Cancellazione definitiva. 409 se ci sono ordini collegati |

### Endpoint platform admin

| Metodo | Path | Cosa fa |
|---|---|---|
| GET | `/v1/platform/products` | Lista di qualunque tenant, scelto con `X-Tenant-Id` |
| GET | `/v1/platform/products/:id` | Singolo prodotto di qualunque tenant |

### Modello dati

Collezione `products` (l'equivalente di una tabella). Campi:

- `_id`, `tenantId`, `createdBy`, `createdAt`, `updatedAt`
- `nodeId` — nodo a cui appartiene il prodotto (mai null)
- `title`, `description` — testo libero (`description` max ~10k char)
- `tags` — array di stringhe
- `status` — `'draft'` | `'active'` | `'discontinued'` | `'archived'`
- `publishedAt`, `withdrawnAt` — Date | null. Li scrive solo il server

### Stati e timestamp

| Da → A | Effetto su `publishedAt` | Effetto su `withdrawnAt` |
|---|---|---|
| qualsiasi → `active` (prima volta) | impostato a `now` (solo se vuoto) | invariato |
| `active` → `discontinued`/`archived` | invariato | impostato a `now` (ogni volta) |
| `discontinued`/`archived` → `active` (ripubblicazione) | invariato (preserva la data originale) | invariato (preservato per lo storico) |
| `draft` → `discontinued`/`archived` (skip active) | rimane null | impostato a `now` |

La PATCH "content" (`PATCH /:id`) non cambia mai status: serve `PATCH /:id/status`.

### Filtri di lista

`GET /v1/products` supporta questi filtri, con ordinamento `createdAt desc`:

- `q` — ricerca testuale su `title` + `description`
- `nodeId` — fuori dai nodi accessibili → 404
- `status` — singolo valore o lista separata da virgole
- `tags` — lista separata da virgole, basta un tag in comune
- `page`, `pageSize` — max 100

### Sicurezza: nodi accessibili

Il `:id` in path è il product ID, non il node ID, quindi `NodeScopeGuard` (il controllo d'accesso per nodo) non si applica. La difesa è nello strato di logica (service): ogni query carica `principal.accessibleNodeIds` e filtra `{ nodeId: { $in: accessibleNodeIds } }`. Un prodotto di un altro nodo risponde 404: così non si rivela che esiste.

In `POST /v1/products` il `nodeId` del body viene verificato prima dell'insert: fuori dai nodi accessibili → 404, indistinguibile da "nodo inesistente".

### Vincoli e admin cross-tenant

DELETE è bloccato se ci sono ordini → 409 `PRODUCT_HAS_ORDERS`; per archiviare usa `PATCH :id/status` → `archived`. I `GET` platform passano `accessibleNodeIds: undefined` al service, cioè nessun filtro di nodo.

### Interazioni con altri moduli

- [Orders](12-orders.md) ha un riferimento al prodotto. DELETE Product bloccato se ci sono ordini collegati.
- Lega con [Nodes](05-nodes.md) via `nodeId` e con il filtro `accessibleNodeIds`.
```
