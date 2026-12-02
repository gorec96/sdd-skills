# Asking users questions — worked example

Companion to `./asking-questions-guide.md`. Read only when unsure how to phrase a technical product choice.

## A technical product decision

The failure mode on technical choices (deletion semantics, data-model, failure behavior) is naming the options the way the code does — `Cascade` / `Soft-delete` / `Restrict` — and assuming the user knows why the question exists. The same decision, done right (localized to `it` per `.ai/.language`):

```
question: "Oggi un utente può cancellare il proprio account, ma la spec non dice che fine
           fanno i suoi ordini: va deciso ora, perché cambia come i dati vengono salvati.
           Anna ha fatto 3 ordini e cancella l'account: cosa resta dei suoi ordini?"
header:   "Ordini"
options:
  - label: "Restano, senza il suo nome (Recommended)"
    description: "I 3 ordini restano in contabilità e nelle statistiche, ma nome, email e
                  indirizzo di Anna vengono rimossi: nessuno può più risalire a chi li ha
                  fatti, nemmeno per un reso. Consigliata perché hai detto che i totali di
                  vendita devono restare giusti."
  - label: "Spariscono con l'account"
    description: "I 3 ordini vengono eliminati insieme ad Anna e di lei non resta nulla.
                  Il fatturato del mese scende di quei 3 ordini e la contabilità non torna."
  - label: "Non può cancellarsi"
    description: "Finché ha ordini, Anna non può cancellare l'account: prima li chiude.
                  Storico e resi restano intatti, ma Anna resta registrata anche se non vuole."
```

What makes it decidable from the dialog alone:

- the question opens with what is true today and why it needs a decision;
- one case (Anna, 3 ordini) runs through every option, so only the outcome changes;
- every option says what is lost, the recommended one included ("nemmeno per un reso");
- the reason for the recommendation is a sentence of its own, and it is something the user said.

## A finding that contradicts the request

Not a dialog: a plain message first, the choice — if one is left — after the reply.

> *"Hai chiesto che il cliente possa annullare un ordine dalla sua pagina. Oggi però l'ordine parte verso il magazzino appena viene pagato, e da quel momento nessuno può più fermarlo. Esempio: Anna paga alle 10:00, alle 10:05 il pacco è già in lavorazione e il pulsante «Annulla» non farebbe nulla. Te l'aspettavi, oppure per te l'annullamento deve valere anche con il pacco in lavorazione?"*
