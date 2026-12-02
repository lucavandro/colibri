# Guida per gli agenti

## Prima di intervenire

- Per ogni istruzione, prima di procedere, conferma all'utente che cosa hai capito e offri idee o suggerimenti pertinenti. Se l'utente chiede un confronto prima dell'esecuzione, attendi il via libera.
- Leggi [PROJECT.md](PROJECT.md) per capire gli obiettivi didattici e [STATUS.md](STATUS.md) per riprendere il lavoro. Per i dettagli tecnici consulta il codice, il [README](README.it.md) e le guide dei componenti interessati.
- Controlla lo stato di Git e preserva le modifiche già presenti. Se una scelta reversibile permette di avanzare, esplicita l'assunzione. Chiedi chiarimenti quando la risposta può cambiare sensibilmente l'obiettivo, il perimetro o il risultato.

## Durante lo sviluppo

- Suddividi il lavoro in passi piccoli e verificabili. Riusa i punti di ingresso e le funzionalità esistenti, e mantieni funzionante il percorso CPU predefinito.
- Per una funzionalità didattica, indica che cosa deve poter osservare o fare lo studente. Usa esempi riproducibili, dati fittizi e spiegazioni in italiano destinate alla classe.
- Dai priorità al supporto, alle verifiche e alle ottimizzazioni su Windows nativo. Usa portatili Windows rappresentativi della dotazione scolastica per validare i percorsi d'uso e misurare le prestazioni.
- Considera la memoria condivisa fra CPU e grafica integrata quando progetti o misuri un percorso accelerato. Riporta il backend effettivamente usato e distingui stime, simulazioni e misure su hardware reale.
- Evita di includere pesi dei modelli, credenziali o dati degli studenti nel repository e nei materiali di esempio.

## Prima di consegnare

- Per ogni modifica richiesta, crea test ad hoc che consolidino i comportamenti introdotti o corretti e coprano le regressioni pertinenti. Per modifiche documentali, verifica i contenuti e i riferimenti interessati.
- Esegui i test nuovi e tutte le verifiche di regressione necessarie per le parti coinvolte. Segui [CONTRIBUTING.md](CONTRIBUTING.md) per build, test e misure. Per modifiche al motore, parti da `make check` e applica le verifiche pertinenti al backend o alla famiglia di modelli coinvolta.
- Per i confronti di prestazioni, registra modello e quantizzazione, backend, hardware, impostazioni, condizioni di prova e risultati. Specifica ogni verifica rimasta da eseguire.
- Aggiorna [STATUS.md](STATUS.md) quando cambiano le decisioni, le evidenze o il prossimo passo.
- Dopo le verifiche, controlla il contenuto da includere, esegui il commit delle modifiche relative alla richiesta e fai il push sul remoto del branch di lavoro senza attendere un'ulteriore conferma. Verifica l'esito e comunica all'utente il risultato, i test eseguiti, il commit e lo stato del push.
