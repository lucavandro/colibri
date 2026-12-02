# Colibri per la didattica dell'IA

## Obiettivo

Sviluppare a partire dal motore Colibri un ambiente di inferenza locale per le scuole, destinato a portatili consumer con poca RAM e grafica integrata, con VRAM dedicata ridotta o assente. Gli studenti devono poter eseguire un modello, osservare come elabora un input e collegare le proprie scelte alla qualità del risultato, alla latenza e al consumo di risorse. Il percorso parte dagli LLM e potrà estendersi ad altri strumenti di IA attraverso attività didattiche dedicate.

Gli studenti sono i destinatari principali. I docenti devono poter preparare e ripetere una dimostrazione con un modello, un prompt di esempio e impostazioni documentate.

## Vincoli di progetto

- La scuola dispone esclusivamente di portatili Windows. Dare priorità a Windows nativo per il supporto, le verifiche di compatibilità e le ottimizzazioni. Misurare l'effetto delle ottimizzazioni su portatili Windows rappresentativi della dotazione scolastica.
- L'inferenza deve poter funzionare su CPU. La grafica integrata è una possibilità da verificare sui dispositivi effettivi. La memoria condivisa con la GPU concorre al budget di RAM del sistema.
- Il profilo scolastico prende come riferimento 8 GiB di RAM installata, inclusa la memoria occupata da Windows. Il catalogo comprende solo varianti testuali valutate per questo budget. L'avvio tiene conto della memoria disponibile sul momento.
- Una volta preparati motore e modello, l'attività deve poter essere eseguita localmente senza connessione. Documentare spazio su disco, download iniziale e tempi di preparazione.
- Scegliere i modelli in base al valore didattico e alle risorse necessarie. Stabilire requisiti minimi e prestazioni attese sulla base delle prove su dispositivi scolastici rappresentativi.

## Modalità portatile opzionale

Prevedere una modalità portatile che permetta di avviare Colibri direttamente da una chiavetta USB, senza installarlo sul portatile. La chiavetta deve poter contenere il motore e il modello necessario per svolgere l'attività offline. Verificare su un portatile Windows della scuola lo spazio richiesto e i tempi di avvio e inferenza dalla chiavetta.

## Primo percorso didattico proposto

1. Avviare un LLM dal flusso di Colibri più adatto all'attività e usare un prompt breve in italiano.
2. Mostrare come il prompt viene suddiviso in token, come inizia la generazione e come la risposta cresce un token alla volta. Se una vista raggruppa più token per la visualizzazione, indicarlo nella spiegazione.
3. Far ripetere l'esperimento cambiando un parametro per volta, per esempio il limite di generazione o la temperatura. Usare un seed fisso se supportato e registrare le impostazioni.
4. Mostrare il modello, la quantizzazione, il backend effettivo, i conteggi dei token, il tempo al primo token e la velocità di generazione. Affiancare le misure di memoria disponibili indicando se riguardano il processo o l'intero sistema.

## Criteri per il primo risultato

- Il docente può ripetere il percorso su un portatile Windows della scuola, dopo la preparazione iniziale, con la CPU e a rete disconnessa.
- Lo studente può distinguere token da parole, spiegare che il modello costruisce la risposta un token alla volta e descrivere l'effetto osservato dopo aver cambiato un'impostazione.
- La prova riporta sistema operativo, CPU, RAM, grafica, spazio su disco, modello, quantizzazione, impostazioni e misure. Se le risorse sono insufficienti, l'avvio deve indicare la causa e un'azione praticabile.

La scelta del modello, del dispositivo di riferimento e dell'interfaccia didattica resta aperta fino alla ricognizione del motore e alla prima prova locale. Per avvio e misurazioni del motore esistente, consultare [Quickstart](docs/quickstart.md) e [Benchmarking](docs/benchmarking.md).
