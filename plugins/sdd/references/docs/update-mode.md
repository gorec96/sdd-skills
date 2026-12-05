# Update Mode

Si applica quando `<target>/docs/` esiste già e l'impronta è presente (`../../skills/docs/SKILL.md` § Update mode). I numeri di sezione (§1, §3, …) sono quelli di `../../skills/docs/SKILL.md`.

1. Leggi **solo** `<target>/docs/README.md`: la sua tabella delle feature contiene la lista precedente e le descrizioni. Leggi un singolo `NN-*.md` solo quando il passo 2 lo segna da rigenerare (serve a preservare le modifiche umane alla parte leggibile sopra il separatore `## Dettaglio tecnico`).
2. Finita la recon del §1 sul codice attuale, calcola il delta:
   - **Feature nuove** (la cartella esiste, nessun `NN-*.md` corrispondente) → proponi di aggiungerle.
   - **Feature rimosse** (`NN-*.md` esiste, la cartella no) → proponi di eliminarle o di segnarle come deprecate.
   - **Pagine stale** — rilevate *dal lato del codice*, senza leggere le pagine: una pagina mantenuta è candidata stale quando `git -C {root} log -1 --format=%cs -- <mapped-folder>` è più recente della data `<!-- @generated: -->` della pagina (le pagine precedenti a questo marker contano come stale). Per `00-architettura-generale.md` la cartella è `<target>`; `README.md` non passa da qui, lo aggiorna il passo 4. Solo le candidate stale vengono lette, e se ne rigenerano le sezioni derivate dal codice (tabella endpoint, tabella file, modello dati); le modifiche umane alla parte leggibile sopra il separatore restano.
3. Presenta il delta all'utente nel §3 insieme alla lista delle feature (la stessa domanda di conferma, arricchita). Una pagina il cui primo `##` non è il separatore precede la forma del §4: dillo lì — viene rigenerata per intero e le sue modifiche manuali vanno perse.
4. Quando il delta aggiunge, rimuove o rinomina pagine, o cambia descrizioni, rigenera la tabella delle feature di `README.md` e la sezione "Struttura della documentazione" (rilancia il §7, preservando la tagline e la prosa introduttiva scritta a mano). README è la fonte della lista precedente per il *prossimo* update: lasciarlo stale corrompe ogni delta futuro.
5. Il quality pass del §8 copre solo le pagine scritte o rigenerate in questo run.

Facoltativo: racchiudi le sezioni meccaniche tra i marker `<!-- @generated:endpoints -->` … `<!-- @end:endpoints -->`, così i run futuri le sostituiscono chirurgicamente senza toccare la prosa.
