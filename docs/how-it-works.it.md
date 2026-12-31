# Come funziona sdd

[English](./how-it-works.md) · **Italiano**

Descrivi il lavoro a `/sdd:go`. go scrive la specifica con te, poi porta avanti ogni fase con un agente dedicato finché la feature non è chiusa. Questa pagina spiega cosa succede a ogni passo, quando ti viene chiesto qualcosa e cosa resta nel tuo repository.

- [Il flusso](#il-flusso)
- [Tipi di lavoro](#tipi-di-lavoro)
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
    review -->|approvata| close["go: proposte per il backlog"]
    close --> merge{{"Scegli<br/>pull request / merge / lascia"}}
    merge --> report["go: resoconto e come provarla"]
```

## Tipi di lavoro

go legge la richiesta e sceglie la strada. Quando non riesce a capirlo, te lo chiede una volta.

| Chiedi | Esempio | Cosa succede |
|---|---|---|
| **Una feature** | "i clienti possono salvare i prodotti in una lista dei desideri" | Intervista, specifica, poi piano, task e review, in un progetto o in [più d'uno](#più-progetti-insieme). |
| **Un bug** | "il totale dell'ordine ignora lo sconto" | go cerca prima la causa nel codice, poi scrive con te la specifica della correzione. |
| **Un problema in una feature chiusa** | "lista dei desideri: il contatore resta a zero dopo che aggiungo un prodotto" | Niente nuova specifica e niente nuovo piano. Il revisore controlla quello che hai segnalato; ciò che regge viene corretto su un ramo nuovo e rivisto, poi la feature si chiude come sempre. Una richiesta che cambia cosa la feature deve fare va invece alla sua specifica. |
| **Un controllo approfondito** | "verifica i permessi delle pagine di amministrazione" | L'auditor fissa le regole di quell'area e controlla ogni punto d'ingresso. Tu scegli quali problemi correggere; diventano la specifica. |
| **Un lavoro grande** | "un'area clienti: ordini, resi e fatture" | go lo pianifica come tre o più feature, ognuna utile da sola, in ordine. Approvi il piano; poi ogni feature fa la sua specifica e il suo ciclo. |
| **Manutenzione** | "sistema il backlog", "prepara la memoria del progetto", "controlla la memoria del progetto" | L'agente giusto fa il lavoro e riporta. Niente specifica, niente review. |

La documentazione tecnica del codice, per le persone, è un comando a parte: `/sdd:docs` la scrive nella sessione, fuori dal ciclo della feature.

## Quando go ti chiede qualcosa

go si ferma solo per:

- **la specifica**: leggi e approvi la bozza prima che venga scritto codice. Se sei sul ramo principale, o su un ramo che contiene una feature già chiusa, la bozza indica anche il ramo nuovo su cui si costruirà il lavoro, con i nomi che usa il progetto (`feat/…` per una feature e `fix/…` per un bug, se non ne ha); puoi rinominarlo o restare dove sei. Ogni commit segue lo stile del progetto, i Conventional Commits se non ne ha uno;
- **la scelta dopo un controllo approfondito**: quali problemi correggere e quali compromessi accettare; le correzioni vanno poi su un ramo nuovo (`fix/…` se il progetto non ha nomi suoi), indicato nel resoconto;
- **il piano di un lavoro grande**: le feature, il loro ordine e il ramo nuovo su cui si costruiscono;
- **un altro progetto**, quando il lavoro ne attraversa [più d'uno](#più-progetti-insieme): dov'è la sua cartella, chi lo segue e, prima di scriverci, cosa fare delle modifiche non salvate o del lavoro aperto che ci sono;
- **il merge**: pull request, merge in locale o ramo lasciato com'è, una volta per ogni progetto toccato dalla feature.

Oltre a questi, una domanda ti arriva solo quando un agente incontra una decisione che spetta a te (go verifica sul codice quello che l'agente afferma prima di chiedertelo), dopo tre review di fila senza approvazione (si continua o ci si ferma?), quando il progetto non ha una suite di test e la feature ha un comportamento che un test può controllare (introdurla come primo task, o pianificare senza? la risposta resta nella memoria del progetto e non viene richiesta), e alla chiusura, per scegliere quali idee rimaste mettere nel backlog.

Ogni domanda dice il fatto su cui si basa, fa un esempio concreto e consiglia un'opzione, con il motivo. Se qualcosa non è chiaro, dillo: go lo rispiega con parole semplici. Se chiedi come funziona un'opzione, go risponde con il meccanismo: cosa gira, dove, quando e con quali limiti.

## Gli agenti

Ogni fase gira in un agente suo: un contesto pulito, le sue regole (nessuna compattazione della chat principale può tagliarle) e il modello che serve a quel lavoro.

| Agente | Compito | Modello |
|---|---|---|
| **planner** | Divide la specifica approvata in task piccoli e ordinati, ognuno con cosa deve fare e come verificarlo; scrive una mappa tecnica e studia l'impatto dei task rischiosi. | Opus |
| **developer** | Un task, nel progetto a cui appartiene il suo codice: un comportamento alla volta, un test che fallisce per ogni criterio e caso limite che un test può osservare, poi il suo codice; un commit quando i controlli di quel progetto sono verdi. Dopo una review, corregge i problemi trovati, partendo per un bug da un test che lo riproduce. | Sonnet, che ragiona più a fondo sui task rischiosi e sulle correzioni obbligatorie |
| **reviewer** | Confronta le modifiche con la specifica e i task, lancia i controlli e tutti i test del progetto, avvia l'app e prova il comportamento finito in un browser senza interfaccia, confronta ogni pagina con il design quando l'hai dato, scrive il verdetto. Con più progetti li copre tutti, li avvia insieme e prova ogni scambio. | Opus; Sonnet per il controllo leggero dopo le correzioni dei problemi minori |
| **auditor** | Controllo approfondito di un'area del codice esistente, non di una modifica. | Opus |
| **backlog**, **memory** | Manutenzione: pulizia del backlog, preparazione e controllo della memoria del progetto. | Sonnet |
| **Explore** (di Claude Code) | Legge il codice per go durante l'intervista e la ricerca della causa di un bug, e risponde con le righe che ha trovato: la conversazione di go resta corta, così ogni passo successivo costa meno. | Sonnet |

Se nella conversazione indichi un altro modello, vale il tuo.

Se in Claude Code hai acceso l'advisor, gli agenti lo consultano solo dove c'è una decisione da prendere: il planner una volta, prima di scrivere il piano; il developer quando un test resta rosso dopo due correzioni; il reviewer su un problema che non riesce a decidere dal codice. L'advisor rilegge tutta la conversazione, quindi una chiamata alla fine di un lavoro lungo costa di più e ripete quello che la review controlla comunque.

Ogni problema trovato, anche minore, si corregge prima del task successivo e prima della review successiva. La feature si chiude solo quando la review approva e tutti i task sono fatti. Quando una review lascia solo problemi minori, le loro correzioni ricevono un controllo leggero invece di un'altra review completa: ogni correzione e ogni obiezione, poi lint, controllo dei tipi e i test dei file toccati e del codice che li usa, senza l'intera suite di test né l'app accesa. Un problema nuovo che trova, anche minore, riporta alle correzioni e a una review completa.

Anche una pagina HTML da aprire come file, per esempio un sito offline o un report, si prova nel browser, pure in un progetto senza app: il reviewer rende disponibile la cartella della pagina per la durata del controllo, raggiungibile solo dal tuo computer. Ciò che così funziona e con un doppio clic può non funzionare (una pagina che carica file vicini con uno script, o usa percorsi che iniziano con `/`) finisce tra le cose non verificate.

Quando un comportamento finito passa da una finestra di conferma ("Elimina" → "Sei sicuro?"), il reviewer risponde e controlla il risultato, purché gli effetti restino nei tuoi dati locali. In un progetto che ha già test nel browser (Pest, Dusk, Playwright, Cypress), il developer ne scrive anche uno per ogni flusso principale che solo un browser vero può provare, e il reviewer segnala quando manca: la prova dal vivo si fa una volta, il test continua a girare anche dopo. Questi test sono lenti, quindi ogni flusso ne ha uno, più un secondo solo per un caso che ti farebbe perdere dati o lavoro; i casi minori della pagina li prova dal vivo la review. sdd non aggiunge mai da solo uno strumento per i test nel browser. Se quei test hanno un comando a parte, scrivilo in `CLAUDE.md`, altrimenti la review non li lancia: quando manca, il developer li lancia tutti una volta prima del commit e sdd ti dice quale riga aggiungere. Se il browser di quei test non parte sul tuo computer, il test non viene scritto e la review mette quel flusso tra le cose non verificate.

I controlli del progetto sono quelli che le sue istruzioni indicavano all'inizio della feature, più quelli che la feature aggiunge: se una feature toglie un controllo da `CLAUDE.md`, o da un file che importa, la review lo lancia lo stesso.

Un task che scrive un documento per chi sta fuori dal team (un altro team, gli utenti, chi gestisce i servizi) lo apre con cosa fare e un esempio completo, senza nomi di file del codice. Il developer prova ogni esempio sul sistema vero prima del commit e la review li riprova: un esempio che non funziona blocca l'approvazione.

Il reviewer giudica il lavoro del developer, quindi non prende come prova niente di quello che il developer scrive sul proprio lavoro. Un requisito cambiato dal developer conta come concordato solo se la tua risposta alla domanda è registrata; un test nuovo conta solo se fallirebbe quando il comportamento che copre si rompe; un criterio, un caso limite o un bug corretto che un test potrebbe controllare e nessuno controlla è un problema da segnalare, tranne i casi minori di una pagina, che si provano dal vivo come detto sopra; dopo le correzioni, il reviewer controlla che ogni problema sia sparito, non che sia stata applicata la correzione che aveva suggerito. Una feature chiusa con una versione precedente del plugin non ha la registrazione delle tue risposte: se la riapri, le scelte concordate allora tornano come problemi trovati, che puoi confermare o far correggere.

## Mentre gli agenti lavorano

L'agente lavora in background. go scrive una riga per ogni tappa e puoi scrivergli in qualunque momento: ti risponde con chi sta lavorando, da quanto e cosa sta aspettando, così un comando bloccato si vede:

```text
▶ Task 03 — esportazione in csv · sonnet, medium
⏱ Task 03 · 20 min · in attesa da 4 min di: npm test
✓ Task 03 — commit 1a2b3c4
```

Per ricevere la riga `⏱` da sola ogni tanto, scrivi i minuti in `.ai/.pulse` (al massimo 30). Senza il file go resta in silenzio finché l'agente non finisce.

Quando una feature si chiude, o go si ferma per qualcosa che non è una domanda, scrive il resoconto qui sotto. Una domanda porta nel suo testo ciò che ti serve per rispondere:

```text
Esito                a che punto è la feature
Cosa cambia          per chi usa il prodotto
Verificato           cosa è passato: test, controlli, app accesa
Non verificato       cosa non è stato controllato, e perché
Decisioni            prese con te, poi quelle minori prese da go da solo
Aspettano te         numerato: cosa puoi fare solo tu (un deploy, la
                     produzione, un accesso che go non ha), poi cosa
                     devi valutare (una scelta presa da go da solo che
                     può farti cambiare idea, qualcosa di importante
                     mai provato sul vero)
```

Ogni parte è un elenco, un fatto per riga. Ciò che tocca a te fare o valutare sta sempre nell'ultimo blocco, mai in mezzo al testo.

I passi in locale non toccano mai a te: go e i suoi agenti avviano i servizi che servono, impostano le impostazioni e i segreti locali che mancano e preparano i dati di prova da soli. Un segreto che creano finisce solo in un file che git ignora, e lo nominano senza il valore. Ti arriva solo un servizio locale che non parte, con il comando per avviarlo.

## La chiusura

Quando la review approva, go:

1. chiede quali idee rimaste mettere nel backlog: non entra niente senza il tuo sì;
2. se la feature è su un ramo suo, fa l'ultima domanda, una volta per ogni progetto toccato: aprire una pull request, fare il merge nel ramo di partenza o lasciarlo così. La domanda si apre con ciò che non è mai stato provato sul vero (per esempio un servizio che i test sostituiscono con uno finto), poi dice le scelte che un agente ha preso da solo e che possono farti fermare il merge: al massimo cinque righe. Quelle minori lì sono solo contate, e le trovi nel resoconto. Se il ramo porta un'altra feature con la pull request ancora aperta e tutta contenuta nel ramo, la domanda nomina quella pull request e dice che la nuova la sostituisce: scelta la pull request, go chiude la vecchia con un commento che rimanda alla nuova;
3. fa il commit di chiusura ed esegue la tua scelta;
4. chiude con il resoconto, in un solo messaggio: cosa cambia con la feature in parole semplici, le righe che gli agenti hanno aggiunto o tolto dalla memoria del progetto, parola per parola, e come provarla: i comandi che avviano l'app, le pagine da aprire e cosa controllare in ognuna. Un push o una pull request che non riesce non ferma il resoconto: ci trovi l'errore.

## Cosa resta nel tuo repository

Tutto sta in `.ai/` dentro il progetto, in testo semplice che puoi leggere e modificare:

```text
.ai/
├── .language               la lingua di domande e documenti
├── .current-feature        la feature in corso, fuori da git
├── BACKLOG.md              le idee messe da parte, solo con il tuo sì
├── projects.yml            gli altri progetti del lavoro: nome, repository
├── projects.local.yml      le loro cartelle su questo computer, fuori da git
├── memory/                 memoria del progetto, nel repository
├── memory.local/           la tua memoria personale, fuori da git
└── features/{feature}/
    ├── SPEC.md             cosa costruire: requisiti, casi limite, cosa resta fuori
    ├── ARCHITECTURE.md     la mappa tecnica di ogni task
    ├── tasks/NN-name.md    un file per task
    ├── progress.txt        lo stato di ogni task
    ├── projects.txt        ramo e commit di partenza in ogni altro progetto
    ├── REQUEST-{project}.md  cosa deve fornire un progetto seguito da altri
    ├── ANSWERS.md          le tue risposte alle domande degli agenti, parola per parola
    └── REVIEW.md           i problemi trovati e il verdetto
```

Un progetto toccato da una feature specificata in un altro ne tiene un solo file, `.ai/features/{feature}/RECORD.md`: [la sua parte di quella feature](#più-progetti-insieme).

Finché una feature è aperta, `.ai/.runs/` tiene il messaggio finale di ogni agente, fuori da git; alla chiusura viene cancellata.

## La memoria del progetto

Quello che gli agenti imparano su un progetto (termini, decisioni con il loro motivo, trappole) sta nel repository in Markdown, un file per area del prodotto, con un indice. `.ai/memory/` va nel repository ed è condivisa con il team; `.ai/memory.local/` è personale e fuori da git.

Le regole per leggerla e scriverla finiscono nell'`AGENTS.md` del progetto, così ogni agente di programmazione usa la stessa memoria, non solo Claude Code. Chiedi a `/sdd:go` di prepararla una volta: porta dentro anche la memoria di Claude Code e spegne la memoria di Claude Code per il progetto (un valore già impostato dal progetto resta com'è):

```json
{ "autoMemoryEnabled": false }
```

Quando una feature si chiude, il reviewer registra le sue decisioni e trappole e corregge o toglie le voci che il nuovo codice ha reso sbagliate. Ogni agente controlla una voce sul codice prima di scriverla, e `/sdd:go controlla la memoria del progetto` controlla quelle esistenti. Le voci diventate troppo lunghe si accorciano solo quando chiedi a `/sdd:go` di compattare la memoria: niente di vero se ne va, a meno che il codice non lo dica già.

## Interruzioni e ripresa

Lo stato è su disco, mai solo nella chat. Se la sessione finisce, viene compattata o la chiudi apposta, `/sdd:go` senza argomenti legge `.ai/` e riparte dal passo successivo, compresa una domanda rimasta in sospeso o una chiusura interrotta a metà. Una feature su più progetti riparte anche su un altro computer: go prende il ramo della feature di ogni progetto dal suo remoto, aggiorna quello già presente (solo in avanti: quando i due sono divergenti lo dice e si ferma) e, quando nessuno lo ha pubblicato, lo dice e si ferma. `/sdd:status` mostra il punto in cui siamo senza cambiare niente.

C'è una feature attiva per progetto. Per lavorarne due in parallelo, usa due rami o due worktree.

## Più progetti insieme

Lancia `/sdd:go` nel progetto in cui vuoi tenere la specifica e nomina gli altri nella descrizione. Per esempio, dal sito:

```text
/sdd:go la pagina dell'ordine mostra il tracciamento che manda shop-api
```

go chiede dov'è la cartella di `shop-api` e chi lo segue (rispondi "Lo seguiamo noi"), ti intervista e mostra una sola specifica per i due progetti. Dopo la tua approvazione gli agenti la costruiscono, e le loro righe dicono dove lavorano:

```text
▶ Task 01 — tracciamento nella risposta dell'ordine · sonnet, medium · in shop-api
✓ Task 01 — commit 1a2b3c4
▶ Task 02 — tracciamento nella pagina dell'ordine · sonnet, medium
✓ Task 02 — commit 5d6e7f8
▶ Review 1 · opus, high
✓ Review 1 — APPROVED
```

Alla fine go chiede come integrare il ramo del sito e come integrare quello di `shop-api`.

È una sola feature: un'intervista, una specifica, un'approvazione, una review. La specifica ha una sezione **Exchanges** (chi chiama chi, quali dati passano, quando, cosa succede se fallisce) e ogni task appartiene a un solo progetto, quello che fornisce un dato prima di quello che lo usa. Un lavoro grande si divide in feature che attraversano ognuna i progetti che servono.

### Cosa ti viene chiesto

| Domanda | Quando | Cosa rispondere |
|---|---|---|
| Dov'è il progetto | La prima volta che serve a go e non l'hai detto | La sua cartella sul tuo computer |
| Chi lo segue | Una volta per progetto | **Lo seguiamo noi**: il suo codice si costruisce con la feature. **Lo seguono altri**: lì non si tocca niente e go scrive una richiesta da consegnare |
| Modifiche non salvate in quel progetto | Prima di creare il ramo | Fai commit o stash tu, oppure fermati. go non le sposta mai |
| Lavoro aperto sul suo ramo | Prima di creare il ramo | Un ramo nuovo dalla base (consigliato) o quello corrente |
| Il merge | Alla chiusura, per progetto | Pull request, merge o ramo lasciato com'è |

Un requisito che dipende da un progetto seguito da altri non ferma la feature: si chiude, e il resoconto nomina quel requisito tra le cose non verificate.

### Mentre si costruisce

go crea il ramo della feature in ogni progetto, con i nomi che quel progetto usa. I task di un altro progetto, e le loro correzioni, li costruisce una sessione di Claude Code avviata dentro quel progetto, con i suoi server MCP, le sue skill, impostazioni, hook e memoria, e con i suoi controlli. Per questo i suoi server e i suoi hook vengono eseguiti: la specifica che approvi nomina ogni progetto coinvolto, e la riga che annuncia i suoi agenti dice cosa gira lì.

- Nell'[app Herdr](https://herdr.dev), che fa girare ogni terminale in herdr-core, ognuna di queste sessioni si apre in un terminale suo sotto quello di go: la vedi lavorare e rispondi lì alle sue richieste di permesso, quindi va bene qualunque modalità dei permessi. go ti avvisa quando una ti aspetta (un permesso, o la fiducia in una cartella che Claude Code non ha mai aperto).
- In ogni altro caso, compreso Herdr TUI (la vecchia app da terminale), una sessione a sé ha bisogno che la tua modalità dei permessi sia automatica, o che i controlli dei permessi siano disattivati: non ha nessuno che risponda a una richiesta. In ogni altra modalità l'agente gira dentro la tua sessione, senza gli strumenti dell'altro progetto, e go lo dice. Se le scritture fuori dalla tua cartella vengono poi rifiutate, go ti chiede di aggiungere l'altra con `/add-dir`, o di ripartire con `--add-dir`.

L'unica review legge le modifiche di tutti i progetti e lancia i controlli di ciascuno. Avvia le app insieme, le collega con indirizzi e segreti locali (solo in file che git ignora, mai quelli di un ambiente condiviso) e prova ogni scambio; quello che non può provare lo legge nel codice dei due lati e lo elenca tra le cose non verificate. Ogni file locale che ha cambiato torna com'era.

### Cosa resta in ogni progetto

| Progetto | Tiene |
|---|---|
| Quello da cui sei partito | Specifica, piano, task, review e le tue risposte |
| Ogni altro | Il suo codice, la sua memoria e una **scheda** della sua parte (`RECORD.md`): il motivo, i suoi requisiti e scambi, le decisioni, dove vive la specifica |

Schede e memoria si scrivono alla chiusura, senza domande, e vanno in un commit sul ramo della feature di quel progetto prima della sua domanda sul merge. Il resoconto dice quali rami restano da integrare e in che ordine rilasciare.

Nessun file condiviso contiene una cartella del tuo computer: un progetto è il suo nome e il suo repository (`.ai/projects.yml`), e le cartelle restano in un file che git ignora (`.ai/projects.local.yml`). Il go di un collega cerca il repository tra le cartelle accanto al progetto e chiede solo quando non lo trova. La chiusura si ferma se un file della feature contiene una di quelle cartelle.

### Dopo

Lancia `/sdd:go` in un progetto che ha una scheda e nomina la feature, con cosa cambiare:

```text
/sdd:go order-tracking il tracciamento si mostra con il nome del corriere
```

go dice prima da quale progetto viene la feature. Poi:

- Una modifica che resta dentro questo progetto, bug compresi, è una nuova feature qui; alla sua chiusura la scheda riceve una riga che la cita.
- Una modifica a ciò che i progetti si scambiano riapre la specifica originale, dalla stessa sessione. Serve il progetto di partenza sul tuo computer; senza, si può fare solo una modifica interna a questo progetto.

`/sdd:status` mostra una feature su più progetti come una sola, con gli altri progetti e i loro rami.
