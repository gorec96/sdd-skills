# Infrastructure Page

Si applica quando `../../skills/docs/SKILL.md` §6 genera `NN-infrastruttura-comune.md`. I numeri di sezione (§4, …) sono quelli di `../../skills/docs/SKILL.md`.

Stessa forma di una pagina feature (§4): frase di apertura, passi numerati quando c'è un flusso di avvio, poi `## Dettaglio tecnico`.

Sezioni sotto il separatore:

1. Mappa rapida (albero annotato di `common/` o `shared/`).
2. Guards / Middleware (tabella: nome → cosa fa → come si disattiva, se si può).
3. Decorators (tabella: nome → cosa restituisce).
4. Request context / CLS (se presente).
5. Modello d'errore (`DomainError`, catalogo dei codici d'errore).
6. Bootstrap / avvio (passi annotati).
7. Qualunque altro pezzo trasversale usato da almeno 2 moduli.
