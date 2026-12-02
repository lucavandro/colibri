# Stato di Colibri per la didattica

## Decisioni

- Sviluppare il percorso didattico a partire dal motore Colibri presente nel repository.
- Destinare il progetto agli studenti e ai docenti, con inferenza locale su portatili consumer con risorse limitate.
- Dare priorità a Windows nativo per supporto, verifiche e ottimizzazioni, in base alla dotazione della scuola. Usare un portatile Windows della scuola per la prossima prova.
- Usare [PROJECT.md](PROJECT.md) come riferimento per obiettivi e criteri didattici e questo file per decisioni, prove e prossimo passo.

## Stato iniziale

- Il repository documenta un percorso CPU, backend GPU facoltativi e strumenti di avvio e misurazione. Riferimenti principali in [README.it.md](README.it.md), [Quickstart](docs/quickstart.md) e [Benchmarking](docs/benchmarking.md).
- Il primo percorso sugli LLM è descritto in [PROJECT.md](PROJECT.md). La disponibilità delle misure per la lezione e i requisiti hardware del percorso sono da verificare sul campo.

## Ricognizione del percorso scolastico

- Il motore `qwen36` e l'importatore GGUF riconoscono Qwen3 denso. Qwen3-0.6B Q8_0 è un primo candidato per la lezione testuale. Il [file ufficiale](https://huggingface.co/Qwen/Qwen3-0.6B-GGUF/tree/main) pesa 639 MB. LFM3-VL-2B Q4_K_M, usato in modalità testuale, offre un secondo candidato se occorre migliorare la qualità delle risposte in italiano. Entrambi richiedono una prova sul dispositivo scolastico. Il [catalogo di setup](c/setup_catalog.py) propone modelli più grandi.
- Il server permette di limitare contesto e generazione. Il [motore](c/qwen36.c) può restituire gli ID del prompt con `TOK_ONLY`. Il [monitor](ui/README.md) espone già le fasi di lettura e generazione. Su Windows nativo occorre completare la misura in diretta della memoria del processo e del sistema, che il [gateway](c/openai_server.py) legge da `/proc`.
- Per la chiavetta, il [launcher Windows](START-HERE.bat) cerca Python sul PC e l'importazione GGUF predefinita registra il percorso del file sorgente. La prova portatile dovrà verificare dipendenze locali, cambio della lettera di unità e avvio a rete disconnessa. Per i PC più vecchi verificare anche le istruzioni CPU richieste dal binario distribuito. [Importazione GGUF](docs/gguf.md) e [compatibilità CPU](docs/quickstart.md#old-processors-no-avx2).

## Prossimo passo

Provare Qwen3-0.6B importato, su CPU e disco interno, con la chat locale, un prompt breve in italiano e una sola conversazione. Registrare qualità della risposta, preparazione, avvio, tempo al primo token e al primo testo visibile, velocità di generazione e memoria. Documentare hardware, impostazioni, stato delle cache e variabilità fra ripetizioni. Ripetere a rete disconnessa. Solo dopo questa prova confrontare la chiavetta e, sul dispositivo che la supporta, la grafica integrata, cambiando una variabile per volta. I requisiti minimi e le prestazioni attese restano da misurare.
