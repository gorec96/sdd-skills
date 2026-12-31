<div align="center">

# sdd

**Sviluppo guidato dalla specifica per Claude Code.**<br>
Descrivi una feature una volta. sdd scrive la specifica con te, poi la pianifica, la sviluppa partendo dai test, la revisiona e la chiude.

[English](./README.md) · **Italiano**

[![Claude Code plugin](https://img.shields.io/badge/Claude%20Code-plugin-d97757)](#installazione)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue)](./LICENSE)

</div>

---

## In 30 secondi

```shell
/plugin marketplace add gorec96/sdd-skills
/plugin install sdd@sdd-skills
```

```text
/sdd:go i clienti possono applicare un codice sconto al checkout
```

Fine. go ti fa delle domande, ti mostra la specifica e, una volta approvata, lavora da solo finché la feature non è revisionata e pronta per il merge.

## Installazione

| Ti serve | Perché |
|---|---|
| [Claude Code](https://code.claude.com) | sdd è un plugin di Claude Code. |
| Un repository git | Ogni task finisce in un commit; la review legge le modifiche dall'inizio della feature. |
| Python 3 | Gli script che tengono traccia di dove si trova ogni feature. |
| Node.js (`npx`) | Il browser senza interfaccia con cui la review prova l'app avviata e le pagine HTML da aprire come file. |
| [GitHub CLI](https://cli.github.com) (facoltativa) | Permette a go di aprire una pull request quando la feature si chiude. |

Si installa con i due comandi sopra. Perché Claude Code lo proponga a chiunque apra un progetto, aggiungi questo al `.claude/settings.json` di quel progetto:

```json
{
  "extraKnownMarketplaces": {
    "sdd-skills": { "source": { "source": "github", "repo": "gorec96/sdd-skills" } }
  },
  "enabledPlugins": { "sdd@sdd-skills": true }
}
```

## Primo avvio in un progetto

sdd impara come controllare il tuo codice dal `CLAUDE.md` del progetto e dai file che importa (per esempio `@AGENTS.md`): developer e reviewer lanciano i comandi che vi trova (lint, controllo dei tipi, test). **Nessun comando lì vuol dire che non gira niente**: i task vengono committati senza controlli e la review segnala `Gates skipped`.

### Progetto esistente

1. **Working tree pulito.** Fai commit o stash di quello che hai: la review legge tutto ciò che è cambiato dall'inizio della feature.
2. **Un `CLAUDE.md` con i comandi.** Se non c'è ancora un `CLAUDE.md`, lancia `/init`. Poi controlla che elenchi, uno per riga, i comandi che devono passare, per esempio:

   ```markdown
   ## Checks
   - `npm run lint`
   - `npm run typecheck`
   - `npm test` (prima serve `docker compose up -d db`)
   ```

   Se un comando ha bisogno prima di un servizio, scrivilo accanto al comando, come sopra. Gli agenti lo avviano e poi lo fermano.
3. **Facoltativo: porta con te la memoria di Claude Code.** `/sdd:go imposta la memoria del progetto`, una volta. Sposta in `.ai/memory/` quello che Claude Code ricordava del progetto e spegne la memoria privata di Claude Code per questo progetto. Vedi [Memoria del progetto](#memoria-del-progetto).
4. **Prima feature.** `/sdd:go {cosa vuoi}`. La prima volta go chiede in che lingua lavorare e la salva in `.ai/.language`.

### Progetto nuovo

sdd costruisce feature su una base di codice; non sceglie lo stack al posto tuo.

1. `git init`, poi crea lo scheletro: framework, test runner, lint. Fai commit.
2. Scrivi un `CLAUDE.md` con lo stack e i comandi di controllo, come sopra.
3. `/sdd:go {la prima feature}`.

### Cosa scrive sdd da solo

| File | Quando | Da controllare |
|---|---|---|
| `.ai/.language` | al primo `/sdd:go` | una riga, es. `it` |
| `.ai/features/{feature}/` | per ogni feature: specifica, task, review | niente da fare |
| `.claude/skills/verify/SKILL.md` | alla prima review di un'app: come avviarla, raggiungerla e fermarla | sì, una volta: porta, comando di avvio, utenti di prova dai dati di seed |
| `.ai/memory/`, più un blocco in `AGENTS.md`, una riga `@AGENTS.md` in `CLAUDE.md`, una riga in `.gitignore` | alla prima chiusura (o all'impostazione della memoria) | la memoria del progetto e le sue regole, per qualsiasi agente |
| `.ai/BACKLOG.md` | a una chiusura, solo ciò a cui dici sì | niente da fare |
| `.ai/projects.yml`, e `.ai/projects.local.yml` (fuori da git) | una feature su più repository: i loro nomi, e dove stanno sul tuo computer | niente da fare |
| `.ai/features/{feature}/RECORD.md` nell'altro repository | alla chiusura di una feature così: la parte di quel progetto | niente da fare |

## Uso quotidiano

| Vuoi | Scrivi |
|---|---|
| Una nuova feature | `/sdd:go i clienti possono salvare articoli in una lista desideri` |
| Correggere un bug | `/sdd:go il totale dell'ordine ignora lo sconto` |
| Controllare a fondo un'area | `/sdd:go verifica i permessi delle pagine di amministrazione` |
| Un lavoro grande | `/sdd:go un'area clienti: ordini, resi e fatture` |
| Una feature su due repository | `/sdd:go la pagina dell'ordine mostra il tracciamento che manda shop-api`: una specifica e una review qui, ogni task costruito nel progetto a cui appartiene; go chiede dov'è `shop-api` e chi lo segue ([come funziona](./docs/how-it-works.it.md#più-progetti-insieme)) |
| Cambiare una feature chiusa | `/sdd:go {feature} {la modifica}` |
| Un problema trovato in una feature chiusa | `/sdd:go {feature} {il problema}`: niente nuova specifica, la review controlla ciò che hai segnalato |
| Riprendere dopo una pausa | `/sdd:go` |
| Vedere a che punto sei | `/sdd:status` |
| Documentazione del codice, per persone | `/sdd:docs [cartella di destinazione] [istruzioni]` |

go riconosce il tipo di lavoro dalle tue parole; quando non ci riesce, chiede una volta. Una sola feature è attiva per progetto: per lavorarne due in parallelo usa due branch o due worktree.

Lavori nell'[app Herdr](https://herdr.dev)? Gli agenti che costruiscono in un altro repository si aprono in terminali loro sotto la tua sessione: li vedi lavorare e rispondi lì alle loro richieste di permesso, qualunque sia la tua modalità dei permessi.

## Cosa succede dopo `/sdd:go`

```mermaid
flowchart LR
    you(["Tu: /sdd:go"]) --> spec{{"Specifica<br/>che approvi"}}
    spec --> plan["Planner<br/>task + mappa tecnica"]
    plan --> dev["Developer<br/>prima il test → codice → commit"]
    dev --> review["Reviewer<br/>specifica, test, app avviata"]
    review -->|problemi| dev
    review -->|approvata| close{{"Chiusura<br/>scegli tu: PR / merge / lascia"}}
```

**Ti viene chiesto solo:**

1. **L'intervista**: una domanda alla volta, ognuna con una risposta consigliata.
2. **La specifica**: requisiti, casi limite, cosa resta fuori e, quando sei sul branch principale, il nuovo branch su cui verrà costruita. Nessuna riga di codice prima che tu la approvi.
3. **Il merge**: aprire una pull request, fare il merge o lasciare il branch com'è, una volta per ogni progetto toccato dalla feature.

Più una domanda che un agente non può risolvere da solo, ciò che serve a go su un altro repository (dov'è, chi lo segue, il lavoro aperto che contiene), e quali idee rimaste entrano nel backlog.

**Nel frattempo** go scrive una riga per ogni tappa:

```text
▶ Task 02 — codice sconto al checkout · sonnet, medium
✓ Task 02 — commit 1a2b3c4
▶ Review 2 · opus, high
✓ Review 2 — NEEDS-CHANGES: 2 da correggere, 1 nit
▶ Correzioni dopo la review 2 · sonnet, high
✓ Correzioni — commit 5d6e7f8
```

**Alla fine** ricevi: cosa è cambiato, cosa è stato verificato e cosa no, le decisioni prese e come provare la feature nell'app avviata. Il resoconto è fatto di elenchi brevi e si chiude con un blocco numerato di ciò che aspetta te: cosa fare a mano (migrazioni, variabili), poi cosa valutare.

Chiudi la sessione quando vuoi: lo stato sta in `.ai/` e `/sdd:go` riparte dal passo successivo.

Dettagli su ogni agente, sui file e sulla memoria: **[Come funziona sdd](./docs/how-it-works.it.md)**.

## Memoria del progetto

Quello che gli agenti imparano sul progetto resta nel repository, in Markdown semplice: i termini che usa il progetto, le decisioni con il loro perché, le trappole, le tue preferenze. Ogni sessione riparte da lì, e così ogni collega.

```text
.ai/memory/            nel repository, condivisa con il team
├── MEMORY.md          l'indice: una riga per area
└── checkout.md        un file per area del prodotto
.ai/memory.local/      personale, ignorata da git, stessa struttura
```

Un file di area:

```markdown
# Checkout

Carrello, codici sconto e pagamento.

## Terms

### Codice sconto
Un codice che il cliente scrive al checkout per abbassare il totale. Uno per ordine.
_Avoid_: coupon (il marketing lo usa per i buoni stampati)

## Decisions

- **Totale arrotondato una volta**: il totale si arrotonda solo alla fine, mai riga per riga. Why: l'arrotondamento per riga sbagliava di un centesimo sugli ordini grandi.

## Gotchas

- **Sandbox dei pagamenti**: la sandbox rifiuta importi sotto 0,50; i test usano 1,00 o più.
```

### Come funziona

| Quando | Cosa succede |
|---|---|
| All'inizio di ogni sessione | L'`AGENTS.md` del progetto importa i due indici, così Claude Code li carica; l'agente apre il file di un'area prima di lavorarci. |
| Quando parte un agente | Riceve gli stessi indici. Specifica e piano usano i termini fissati, mai i loro sinonimi. |
| In qualsiasi sessione, quando le regole sono in `AGENTS.md` | Quando correggi l'agente, esprimi una preferenza o chiarisci un termine, lo annota senza che tu lo chieda: in `.ai/memory/` se serve a un collega, altrimenti in `.ai/memory.local/`. |
| Una review approva una feature | Il reviewer aggiunge le decisioni e le trappole che la feature ha insegnato, ognuna controllata prima sul codice, e corregge o cancella le voci che il nuovo codice ha reso false. |
| La chiusura | Vedi ogni riga aggiunta o tolta, parola per parola, nel resoconto finale. La memoria entra nel commit di chiusura. |
| Un altro agente di programmazione lavora sul progetto | Segue le stesse regole, scritte nell'`AGENTS.md` del progetto. |

Non contiene mai segreti, credenziali o dati dei clienti, né ciò che il repository dice già (struttura del codice, storia git, specifiche).

### Come si configura

| Vuoi | Fai così |
|---|---|
| Impostarla subito e portarci la memoria di Claude Code | `/sdd:go imposta la memoria del progetto`. Scrive le regole in `AGENTS.md`, aggiunge `@AGENTS.md` al `CLAUDE.md` e `.ai/memory.local/` al `.gitignore`, sposta i ricordi di Claude Code nei file di area correggendo ciò che il codice smentisce, spegne la memoria propria di Claude Code (`"autoMemoryEnabled": false` in `.claude/settings.json`) e chiede prima di fare commit. Senza questo passo la memoria nasce alla prima chiusura che ha qualcosa da registrare, senza importare nulla. |
| Un progetto con la memoria impostata da una versione precedente | go lo dice nel primo messaggio. `/sdd:go aggiorna il blocco memoria` riscrive le regole sulla memoria in `AGENTS.md` e chiede prima di fare commit; nient'altro cambia. Fino ad allora le sessioni fuori da go seguono le regole vecchie e, con quelle più vecchie, gli agenti partono senza gli indici e possono perdere ciò che la memoria dice di un'area. |
| Tenere accesa anche la memoria di Claude Code | Metti `"autoMemoryEnabled": true` in `.claude/settings.json` prima dell'impostazione: un valore già presente viene mantenuto. |
| La memoria solo sulla tua macchina | Aggiungi `.ai/memory/` al `.gitignore`. |
| Correggere o cancellare una voce | Modifica a mano il file di area, oppure dillo all'agente ("dimentica che…", "d'ora in poi…"). Aggiorna anche l'indice. |
| Accorciare le voci diventate troppo lunghe | `/sdd:go compatta la memoria del progetto`. Riscrive solo le voci che il controllo segnala (quelle lunghe): il significato resta nel termine, una regola diventa una decisione a sé, la storia se ne va, una frase esce perché già nel codice solo dopo averla trovata lì, e una che il codice smentisce viene corretta. Chiede prima del commit. |
| Controllare le voci sul codice | `/sdd:go controlla la memoria del progetto`, o solo alcune aree (`controlla la memoria sui pagamenti`). Legge il codice dietro ogni voce, corregge ciò che è falso e toglie le voci su codice che non esiste più. Una regola che il codice non segue può essere un bug: resta, con una nota che lo dice, e il resoconto la elenca. Chiede prima del commit. Su una memoria grande consuma molti token, quindi oltre le 60 voci chiede prima se controllarle tutte o solo alcune aree. |
| L'indice caricato per intero a ogni avvio | Tieni poche aree e l'indice corto: ogni sessione e ogni agente lo legge tutto. |

## Regole per il codice in ogni sessione

Anche quando scrivi a Claude senza `/sdd:go`, in qualsiasi progetto, sdd gli dà poche regole per scrivere solo il codice che serve:

- non costruire ciò che nessuno ha chiesto;
- usare prima ciò che il progetto ha già, poi la libreria standard, e solo dopo codice nuovo;
- correggere un bug alla causa, non dove si vede;
- mai tagliare controlli sui dati, gestione degli errori, sicurezza, accessibilità o test per fare più corto.

Le tue istruzioni e quelle del progetto vengono prima. Con una richiesta vaga ottieni una versione più piccola: «fammi un'app per le spese» arriva senza modifica delle voci né esportazione, e Claude ti dice cosa ha lasciato fuori.

Per spegnerle, apri `/config` e disattiva **Code rules in every session**, oppure aggiungi questo al tuo `~/.claude/settings.json`:

```json
{
  "pluginConfigs": { "sdd@sdd-skills": { "options": { "code_rules": false } } }
}
```

Vale dalla sessione successiva. Gli agenti di `/sdd:go` hanno regole proprie e non cambiano.

## Aggiornamenti

I plugin installati si aggiornano quando esce una nuova versione. Per restare su una versione, aggiungi `"ref": "vX.Y.Z"` (un [tag di release](https://github.com/gorec96/sdd-skills/releases)) alla `source` nelle impostazioni sopra.

## Licenza

[MIT](./LICENSE)
