<div align="center">

# sdd

**Sviluppo guidato dalla specifica per Claude Code.**<br>
Descrivi la feature una volta. La ricevi specificata, pianificata, scritta partendo dai test, revisionata e chiusa.

[English](./README.md) · **Italiano**

[![Claude Code plugin](https://img.shields.io/badge/Claude%20Code-plugin-d97757)](#installazione)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue)](./LICENSE)

</div>

---

## Perché

Chiedere un'intera feature a un agente in una sola chat funziona finché non smette di funzionare: il contesto si riempie, le regole concordate all'inizio si perdono in una compattazione, i test arrivano per ultimi, se arrivano, e "finito" vuol dire "l'agente dice che ha finito".

sdd trasforma quella chat in un processo breve e ripetibile. Parli con un solo comando, `/sdd:go`. Concorda con te **cosa** costruire in una specifica scritta, poi affida ogni fase a un agente dedicato, che parte da zero, segue le sue regole e lascia il suo lavoro su disco. Ti chiede solo le decisioni che spettano a te.

## Cosa ottieni

- **Un solo punto d'ingresso.** Una feature, un bug, il controllo approfondito di un'area, un lavoro grande, un lavoro su più progetti o la manutenzione: `/sdd:go` riconosce di cosa si tratta e prende la strada giusta.
- **Una specifica che approvi prima del codice.** Requisiti, casi limite e cosa resta fuori, scritti con te una domanda alla volta.
- **Prima i test, un task alla volta.** Il lavoro è diviso in task piccoli; per ognuno prima un test che fallisce, poi il codice, poi un commit quando i controlli del progetto sono verdi.
- **Una review vera.** La feature finita viene confrontata con la sua specifica, tutti i test e i controlli del progetto girano di nuovo e l'app viene avviata e provata in un browser senza interfaccia. I problemi trovati si correggono prima che la feature possa chiudersi.
- **Il modello giusto per ogni lavoro.** Opus per il piano, le review, i task rischiosi e le correzioni obbligatorie; Sonnet per il resto.
- **Niente da ricordare.** Lo stato di ogni passo sta in file dentro `.ai/`: chiudi la sessione, torna domani, scrivi `/sdd:go` e riparte da dove si era fermato.
- **Una memoria del progetto che ogni agente legge.** Termini, decisioni e trappole stanno in Markdown semplice dentro il repository, condivisi con il team.
- **La tua lingua.** Domande, resoconti e documenti sono scritti nella lingua che scegli.

## Installazione

In Claude Code:

```shell
/plugin marketplace add gorec96/sdd-skills
/plugin install sdd@sdd-skills
```

Perché Claude Code lo proponga a chiunque apra un progetto, aggiungi questo al `.claude/settings.json` di quel progetto:

```json
{
  "extraKnownMarketplaces": {
    "sdd-skills": { "source": { "source": "github", "repo": "gorec96/sdd-skills" } }
  },
  "enabledPlugins": { "sdd@sdd-skills": true }
}
```

### Requisiti

| Cosa | Perché |
|---|---|
| [Claude Code](https://code.claude.com) | sdd è un plugin di Claude Code. |
| Un repository git | Ogni task finisce in un commit; la review legge le modifiche da quando la feature è partita. |
| Python 3 | Gli script che tengono traccia di dove si trova ogni feature. |
| Node.js (`npx`) | Il browser senza interfaccia con cui la review prova l'app accesa. |
| [GitHub CLI](https://cli.github.com) (facoltativa) | Permette a go di aprire una pull request quando la feature si chiude. |

## La tua prima feature

```text
/sdd:go i clienti possono applicare un codice sconto al checkout
```

1. **L'intervista.** go legge il progetto, poi chiede quello che lì non trova, una domanda alla volta, ognuna con una risposta consigliata.
2. **La specifica.** Leggi la bozza (requisiti, casi limite, cosa resta fuori) e la approvi. È la prima fermata. Sul ramo principale, la bozza indica anche il ramo su cui va la feature, con i nomi del progetto; rami e commit seguono le convenzioni del progetto, i Conventional Commits se non ne ha.
3. **Il lavoro.** go fa girare gli agenti in background e scrive una riga per ogni tappa:

   ```text
   ▶ Task 02 — codice sconto al checkout · sonnet, medium
   ✓ Task 02 — commit 1a2b3c4
   ▶ Review 2 · opus, high
   ✓ Review 2 — NEEDS-CHANGES: 2 da correggere, 1 nit
   ▶ Correzioni dopo la review 2 · opus, high
   ✓ Correzioni — commit 5d6e7f8
   ```

4. **La chiusura.** Quando la review approva, go riporta cosa cambia, cosa è stato verificato e cosa no, cosa devi fare a mano e quali decisioni sono state prese, e chiude con come provare la feature nell'app accesa. Se la feature è su un ramo suo, fa l'ultima domanda: aprire una pull request, fare il merge o lasciare il ramo com'è.

Vuoi che vada avanti senza fermarsi? `/sdd:go --auto …` prende la risposta consigliata a ogni domanda ed elenca cosa ha deciso. Il merge viene chiesto comunque.

## Comandi

| Comando | Cosa fa |
|---|---|
| `/sdd:go [--auto] [cosa vuoi]` | Il punto d'ingresso. Avvia un lavoro nuovo dalla tua descrizione, oppure riprende la feature attiva se lo lanci senza argomenti. In uno spazio di lavoro che raggruppa più progetti, pianifica una feature che li attraversa. |
| `/sdd:status` | Solo lettura: la feature attiva, la sua fase, l'avanzamento dei task, lo stato della review e cosa farà `/sdd:go` dopo. |
| `/sdd:docs [cartella] [istruzioni]` | Scrive la documentazione tecnica del codice per le persone: una pagina per feature più un sito HTML in un solo file. Fuori dal ciclo della feature. |

## Come funziona

```mermaid
flowchart LR
    you(["Tu: /sdd:go"]) --> spec{{"Specifica<br/>la approvi tu"}}
    spec --> plan["Planner<br/>task + mappa tecnica"]
    plan --> dev["Developer<br/>prima il test → codice → commit"]
    dev --> review["Reviewer<br/>specifica, test, app accesa"]
    review -->|problemi trovati| dev
    review -->|approvata| close{{"Chiusura<br/>scegli tu: PR / merge / lascia"}}
```

Il quadro completo (i tipi di lavoro, dove go si ferma, il compito di ogni agente, i file che lascia nel repository, la memoria e la ripresa) è in **[Come funziona sdd](./docs/how-it-works.it.md)**.

## Aggiornamenti

I plugin installati si aggiornano quando esce una nuova versione. Per restare su una versione, aggiungi `"ref": "vX.Y.Z"` (un [tag di rilascio](https://github.com/gorec96/sdd-skills/releases)) al `source` nelle impostazioni qui sopra.

## Licenza

[MIT](./LICENSE)
