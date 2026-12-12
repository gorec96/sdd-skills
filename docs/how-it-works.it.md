# Come funziona sdd

[English](./how-it-works.md) · **Italiano**

Descrivi il lavoro a `/sdd:go`. go scrive la specifica con te, poi porta avanti ogni fase con un agente dedicato finché la feature non è chiusa. Questa pagina spiega cosa succede a ogni passo, quando ti viene chiesto qualcosa e cosa resta nel tuo repository.

- [Il flusso](#il-flusso)
- [Cinque tipi di lavoro](#cinque-tipi-di-lavoro)
- [Quando go ti chiede qualcosa](#quando-go-ti-chiede-qualcosa)
- [Gli agenti](#gli-agenti)
- [Mentre gli agenti lavorano](#mentre-gli-agenti-lavorano)
- [La chiusura](#la-chiusura)
- [Cosa resta nel tuo repository](#cosa-resta-nel-tuo-repository)
- [La memoria del progetto](#la-memoria-del-progetto)
- [Interruzioni e ripresa](#interruzioni-e-ripresa)
- [Più progetti insieme](#più-progetti-insieme)

## Il flusso

Gli esagoni sono i punti in cui go aspetta te.

```mermaid
flowchart TD
    start(["/sdd:go"]) -->|feature o bug| spec["go: intervista → SPEC.md<br/>(bug: prima trova la causa)"]
    spec --> approve{{"Approvi la specifica"}}
    approve --> plan["planner<br/>divide il lavoro in task"]
    start -->|"controllo di un'area"| audit["auditor<br/>verifica le regole dell'area<br/>su ogni punto d'ingresso"]
    audit --> choose{{"Scegli quali<br/>problemi correggere"}}
    choose -->|SPEC.md dalla selezione| plan
    plan --> dev["developer, uno per task<br/>prima il test → codice → commit"]
    dev -->|task successivo| dev
    dev -->|tutti i task fatti| review["reviewer<br/>codice vs specifica, test, prova dell'app accesa"]
    review -->|problemi trovati| fix["developer<br/>correzioni → commit"]
    fix --> review
    review -->|approvata| close["go: resoconto + proposte per il backlog"]
    close --> merge{{"Scegli<br/>pull request / merge / lascia"}}
```

## Cinque tipi di lavoro

go legge la richiesta e sceglie la strada. Quando non riesce a capirlo, te lo chiede una volta.

| Chiedi | Esempio | Cosa succede |
|---|---|---|
| **Una feature** | "i clienti possono salvare i prodotti in una lista dei desideri" | Intervista, specifica, poi piano, task e review. |
| **Un bug** | "il totale dell'ordine ignora lo sconto" | go cerca prima la causa nel codice, poi scrive con te la specifica della correzione. |
| **Un problema in una feature chiusa** | "lista dei desideri: il contatore resta a zero dopo che aggiungo un prodotto" | Niente nuova specifica e niente nuovo piano. Il revisore controlla quello che hai segnalato; ciò che regge viene corretto su un ramo nuovo e rivisto, poi la feature si chiude come sempre. Una richiesta che cambia cosa la feature deve fare va invece alla sua specifica. |
| **Un controllo approfondito** | "verifica i permessi delle pagine di amministrazione" | L'auditor fissa le regole di quell'area e controlla ogni punto d'ingresso. Tu scegli quali problemi correggere; diventano la specifica. |
| **Un lavoro grande** | "un'area clienti: ordini, resi e fatture" | go lo pianifica come tre o più feature, ognuna utile da sola, in ordine. Approvi il piano; poi ogni feature fa la sua specifica e il suo ciclo. |
| **Manutenzione** | "sistema il backlog", "prepara la memoria del progetto" | L'agente giusto fa il lavoro e riporta. Niente specifica, niente review. |

La documentazione tecnica del codice, per le persone, è un comando a parte: `/sdd:docs` la scrive nella sessione, fuori dal ciclo della feature.

## Quando go ti chiede qualcosa

go si ferma solo per:

- **la specifica**: leggi e approvi la bozza prima che venga scritto codice. Se sei sul ramo principale, o su un ramo che contiene una feature già chiusa, la bozza indica anche il ramo nuovo su cui si costruirà il lavoro, con i nomi che usa il progetto (`feat/…` per una feature e `fix/…` per un bug, se non ne ha); puoi rinominarlo o restare dove sei. Ogni commit segue lo stile del progetto, i Conventional Commits se non ne ha uno;
- **la scelta dopo un controllo approfondito**: quali problemi correggere e quali compromessi accettare; le correzioni vanno poi su un ramo nuovo (`fix/…` se il progetto non ha nomi suoi), indicato nel resoconto;
- **il piano di un lavoro grande**: le feature, il loro ordine e il ramo nuovo su cui si costruiscono;
- **il piano di una feature su più progetti**: il contratto tra loro e la parte di ogni progetto;
- **il merge**: pull request, merge in locale o ramo lasciato com'è.

Oltre a questi, una domanda ti arriva solo quando un agente incontra una decisione che spetta a te (go verifica sul codice quello che l'agente afferma prima di chiedertelo), dopo tre review di fila senza approvazione (si continua o ci si ferma?), quando indichi una feature chiusa il cui contratto con altri progetti nel frattempo è cambiato (riaprirla o lasciarla?) e alla chiusura, per scegliere quali idee rimaste mettere nel backlog.

Ogni domanda dice il fatto su cui si basa, fa un esempio concreto e consiglia un'opzione, con il motivo. Se qualcosa non è chiaro, dillo: go lo rispiega con parole semplici.

**`--auto`.** `/sdd:go --auto …` prende l'opzione consigliata a ogni domanda ed elenca ogni scelta nel resoconto, segnata come presa da solo, perché tu la controlli. Un'azione distruttiva e il merge vengono chiesti comunque.

## Gli agenti

Ogni fase gira in un agente suo: un contesto pulito, le sue regole (nessuna compattazione della chat principale può tagliarle) e il modello che serve a quel lavoro.

| Agente | Compito | Modello |
|---|---|---|
| **planner** | Divide la specifica approvata in task piccoli e ordinati, ognuno con cosa deve fare e come verificarlo; scrive una mappa tecnica e studia l'impatto dei task rischiosi. | Opus |
| **developer** | Un task: un test che fallisce per ogni criterio che un test può osservare, poi il codice, poi un commit quando i controlli del progetto sono verdi. Dopo una review, corregge i problemi trovati. | Sonnet; Opus per i task rischiosi e le correzioni obbligatorie |
| **reviewer** | Confronta le modifiche con la specifica e i task, lancia i controlli e tutti i test del progetto, avvia l'app e prova il comportamento finito in un browser senza interfaccia, confronta ogni pagina con il design quando l'hai dato, scrive il verdetto. | Opus |
| **auditor** | Controllo approfondito di un'area del codice esistente, non di una modifica. | Opus |
| **backlog**, **memory** | Manutenzione: pulizia del backlog, preparazione della memoria del progetto. | Sonnet |

Se nella conversazione indichi un altro modello, vale il tuo.

Se in Claude Code hai acceso l'advisor, gli agenti lo consultano solo dove c'è una decisione da prendere: il planner una volta, prima di scrivere il piano; il developer quando un test resta rosso dopo due correzioni; il reviewer su un problema che non riesce a decidere dal codice. L'advisor rilegge tutta la conversazione, quindi una chiamata alla fine di un lavoro lungo costa di più e ripete quello che la review controlla comunque.

Ogni problema trovato, anche minore, si corregge prima del task successivo e prima della review successiva. La feature si chiude solo quando la review approva e tutti i task sono fatti.

Il reviewer giudica il lavoro del developer, quindi non prende come prova niente di quello che il developer scrive sul proprio lavoro. Un requisito cambiato dal developer conta come concordato solo se la tua risposta alla domanda è registrata; un test nuovo conta solo se fallirebbe quando il comportamento che copre si rompe; dopo le correzioni, il reviewer controlla che ogni problema sia sparito, non che sia stata applicata la correzione che aveva suggerito. Una feature chiusa con una versione precedente del plugin non ha la registrazione delle tue risposte: se la riapri, le scelte concordate allora tornano come problemi trovati, che puoi confermare o far correggere.

## Mentre gli agenti lavorano

L'agente lavora in background. go scrive una riga per ogni tappa e, ogni 10 minuti, una riga su chi sta lavorando e cosa sta aspettando, così un comando bloccato si vede:

```text
▶ Task 03 — esportazione in csv · sonnet, medium
⏱ Task 03 · 20 min · in attesa da 4 min di: npm test
✓ Task 03 — commit 1a2b3c4
```

Puoi scrivere a go in qualunque momento: ti risponde con il punto in cui siamo. L'intervallo è il numero di minuti in `.ai/.pulse` (al massimo 30, `0` lo spegne).

A ogni fermata go riporta:

```text
Esito                a che punto è la feature
Cosa cambia          per chi usa il prodotto
Verificato           cosa è passato: test, controlli, app accesa
Non verificato       cosa non è stato controllato, e perché
Decisioni            prese con te
Aspettano te         numerato: cosa devi fare a mano, poi cosa devi
                     valutare (una scelta presa da go da solo, qualcosa
                     mai provato sul vero)
```

Ogni parte è un elenco, un fatto per riga. Ciò che tocca a te fare o valutare sta sempre nell'ultimo blocco, mai in mezzo al testo.

## La chiusura

Quando la review approva, go:

1. riassume cosa cambia con la feature, in parole semplici;
2. mostra, parola per parola, le righe che gli agenti hanno aggiunto o tolto dalla memoria del progetto;
3. chiede quali idee rimaste mettere nel backlog: non entra niente senza il tuo sì;
4. se la feature è su un ramo suo, fa l'ultima domanda: aprire una pull request, fare il merge nel ramo di partenza o lasciarlo così. La domanda si apre con ciò che non è mai stato provato sul vero, per esempio un servizio che i test sostituiscono con uno finto;
5. fa il commit di chiusura ed esegue la tua scelta;
6. chiude con come provare la feature: i comandi che avviano l'app, le pagine da aprire e cosa controllare in ognuna.

## Cosa resta nel tuo repository

Tutto sta in `.ai/` dentro il progetto, in testo semplice che puoi leggere e modificare:

```text
.ai/
├── .language               la lingua di domande e documenti
├── .current-feature        la feature in corso, fuori da git
├── BACKLOG.md              le idee messe da parte, solo con il tuo sì
├── memory/                 memoria del progetto, nel repository
├── memory.local/           la tua memoria personale, fuori da git
└── features/{feature}/
    ├── SPEC.md             cosa costruire: requisiti, casi limite, cosa resta fuori
    ├── ARCHITECTURE.md     la mappa tecnica di ogni task
    ├── tasks/NN-name.md    un file per task
    ├── progress.txt        lo stato di ogni task
    ├── ANSWERS.md          le tue risposte alle domande degli agenti, parola per parola
    └── REVIEW.md           i problemi trovati e il verdetto
```

Finché una feature è aperta, `.ai/.runs/` tiene il messaggio finale di ogni agente, fuori da git; alla chiusura viene cancellata.

## La memoria del progetto

Quello che gli agenti imparano su un progetto (termini, decisioni con il loro motivo, trappole) sta nel repository in Markdown, un file per area del prodotto, con un indice. `.ai/memory/` va nel repository ed è condivisa con il team; `.ai/memory.local/` è personale e fuori da git.

Le regole per leggerla e scriverla finiscono nell'`AGENTS.md` del progetto, così ogni agente di programmazione usa la stessa memoria, non solo Claude Code. Chiedi a `/sdd:go` di prepararla una volta: porta dentro anche la memoria di Claude Code e spegne la memoria di Claude Code per il progetto (un valore già impostato dal progetto resta com'è):

```json
{ "autoMemoryEnabled": false }
```

Quando una feature si chiude, il reviewer registra le sue decisioni e trappole e toglie le voci che il nuovo codice ha reso sbagliate.

## Interruzioni e ripresa

Lo stato è su disco, mai solo nella chat. Se la sessione finisce, viene compattata o la chiudi apposta, `/sdd:go` senza argomenti legge `.ai/` e riparte dal passo successivo, compresa una domanda rimasta in sospeso o una chiusura interrotta a metà. `/sdd:status` mostra il punto in cui siamo senza cambiare niente.

C'è una feature attiva per progetto. Per lavorarne due in parallelo, usa due rami o due worktree.

## Più progetti insieme

Quando una feature attraversa più progetti (per esempio un backend e un'app), lancia `/sdd:go` da quello in cui sei. Ti chiede una volta dov'è l'altro repository, e se riceve solo codice (una spec sola, qui) o se gli serve una parte propria, con la sua spec e la sua review là. Per le parti proprie go ti intervista sulla feature intera e sul contratto tra i progetti (cosa manda, riceve e possiede ciascuno, e cosa succede quando uno scambio fallisce). Approvi il piano; go lascia un punto di partenza in ogni progetto e poi costruisce ogni parte dalla stessa sessione, prima chi produce i dati, ognuna con spec, review e chiusura nel suo repository. Il contratto resta nel progetto da cui sei partito, che ricorda i suoi vicini in `.ai/projects.yml`.

Planner, developer e reviewer della parte di un altro progetto girano come una sessione di Claude Code a sé dentro quel progetto, quindi hanno i suoi server MCP, le sue skill, impostazioni, hook e memoria, come se l'avessi aperto lì. Per questo i suoi server e i suoi hook vengono eseguiti: il piano che approvi nomina ogni progetto che ne ha, e la riga che annuncia ciascuno dei suoi agenti lo dice (anche con `--auto`, dove go prosegue senza chiedere). Serve che la sessione sia in modalità dei permessi automatica, o con i controlli dei permessi disattivati (una sessione a sé non ha nessuno che risponda a una richiesta di permesso); in ogni altra modalità gli agenti girano dentro la tua sessione, senza gli strumenti dell'altro progetto, e go lo dice. Se allora la tua modalità dei permessi ferma le scritture fuori dalla cartella di partenza, go ti chiede di aggiungere l'altra con `/add-dir`, o di ripartire con `--add-dir`. I passi di go nell'altro progetto, l'intervista e la chiusura, girano sempre nella tua sessione.

Quando il contratto viene rivisto dopo che un progetto ci ha costruito sopra, `/sdd:status` lo dice dove vive il contratto e dentro quel progetto, su ogni feature costruita sulla versione precedente, comprese quelle chiuse. `/sdd:go` su una di queste feature chiuse ti dice cosa è cambiato e ti chiede se riaprirla. Se la parte del progetto era stata pianificata come lavoro grande, go rivede prima quel piano: parte dalle modifiche al contratto, indica le feature che toccano e, dopo la tua conferma, le rimanda alla loro specifica, così il prossimo `/sdd:go` le riprende senza che tu debba ricordartele.