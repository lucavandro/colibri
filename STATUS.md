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

- La scelta del modello e della famiglia resta aperta. Qwen3 denso e LFM3-VL in modalità testuale sono esempi già esaminati. Il [registro delle famiglie](c/family_registry.py) identifica il motore associato a ogni architettura supportata, mentre il [catalogo di setup](c/setup_catalog.py) elenca le opzioni per la preparazione guidata.
- Il server permette di limitare contesto e generazione. Il [motore](c/qwen36.c) può restituire gli ID del prompt con `TOK_ONLY`. Il [monitor](ui/README.md) espone già le fasi di lettura e generazione. Su Windows nativo occorre completare la misura in diretta della memoria del processo e del sistema, che il [gateway](c/openai_server.py) legge da `/proc`.
- Per la chiavetta, il [launcher Windows](START-HERE.bat) cerca Python sul PC e l'importazione GGUF predefinita registra il percorso del file sorgente. La prova portatile dovrà verificare dipendenze locali, cambio della lettera di unità e avvio a rete disconnessa. Per i PC più vecchi verificare anche le istruzioni CPU richieste dal binario distribuito. [Importazione GGUF](docs/gguf.md) e [compatibilità CPU](docs/quickstart.md#old-processors-no-avx2).

## Margini di miglioramento del motore su Windows

La priorità è migliorare l'inferenza C su più classi di portatili Windows lasciando al docente la scelta di un modello compatibile. Per ogni proposta occorre indicare quali motori e formati attraversano il codice interessato.

- **Caricamento.** In [st_read_f32](c/st.h) OLMoE, Inkling, MiMo e il motore GLM usano un lettore che alloca un tensore temporaneo intero anche quando l'uscita ha già il formato del file. Valutare la lettura F32 direttamente nella destinazione e la conversione a blocchi per F16/BF16. Verificare risultati numerici, picco di memoria e tempo di caricamento sui percorsi che chiamano il lettore.
- **Calcolo CPU.** Il [dimensionamento OpenMP](c/omp_tune.h) è condiviso fra motori. Confrontare il parallelismo durante la lettura del prompt e la generazione. Per i pesi quantizzati identificare la routine di moltiplicazione effettivamente eseguita prima di ottimizzarla.
- **Accesso ai pesi.** Distinguere modelli interamente residenti, per cui il disco interessa soprattutto l'avvio, e carichi che devono leggere pesi durante la generazione. Per questi ultimi valutare letture evitate, attesa I/O, memoria disponibile e utilità delle anticipazioni, usando i [contatori dell'ExpertStore](c/expert_store.h) dove implementati.

### Opportunità specifiche già osservate

- Nel percorso CPU di attenzione di [qwen36.c](c/qwen36.c), ogni strato alloca buffer temporanei. Nei percorsi senza gate si copia la query e si copia il risultato dell'attenzione prima della proiezione finale. Il loro peso va misurato qualora si adotti un modello che attraversa quel ramo.
- La cache di chiavi e valori di qwen36 cresce già secondo necessità e riutilizza gli anelli degli strati a finestra. Durante l'espansione delle cache lineari le vecchie allocazioni restano vive fino al termine del ciclo sugli strati. Valutare la sostituzione strato per strato per contenere il picco di memoria impegnata. Nel servizio [OLMoE](c/olmoe.c) la cache float32 è invece allocata per l'intero contesto e per ogni slot configurato. Qui la prima ipotesi è l'allocazione su richiesta.
- Le proiezioni Q, K e V ricevono la stessa attivazione in tre chiamate. Per i kernel quantizzati compatibili confrontare una sola preparazione dell'ingresso con le tre preparazioni correnti. Il [dimensionamento OpenMP](c/omp_tune.h) considera già core fisici e ibridi. Verificare separatamente l'effetto del numero di thread su lettura del prompt e generazione.
- Il percorso Windows ha già letture sovrapposte e [prefetch limitato](c/compat_prefetch_win.h). Per i carichi che leggono pesi durante l'inferenza, misurare attese I/O e byte letti da SSD e USB. Per la grafica integrata contare copie e sincronizzazioni e riportare il budget di RAM condivisa.

## Profilo scolastico da 8 GiB

- Il lettore C condiviso scrive F32 direttamente nella destinazione e converte F16 e BF16 in blocchi da al massimo 1 MiB di memoria temporanea. La stessa routine gestisce i tensori interi e le letture parziali.
- Microbenchmark del lettore su Ubuntu in WSL, CPU i7-13620H, GCC `-O3 -march=native`, file sintetico F32 da 256 MiB in /tmp. In tre coppie alternate, il picco RSS è passato da 526.084 a 263.940 KiB, con gli stessi valori ai due estremi del tensore. La prova misura un singolo caricamento, senza svuotare la cache del sistema operativo.
- Il percorso guidato Windows offre Qwen3-0.6B Q8_0 e LFM3-VL-2B Q4_K_M per testo. L'avvio usa CPU, un solo slot, al massimo 1024 token di contesto e 128 di generazione. Il catalogo scolastico esclude le varianti pesanti. I motori e gli strumenti upstream restano disponibili per manutenzione e confronti.
- Il budget è il minore fra la memoria rilevata, limitata a 8 GiB, meno 3 GiB e la memoria disponibile al momento meno 1 GiB. La disponibilità su Windows considera anche il margine di commit. I 2 GiB e 3 GiB richiesti dal catalogo sono soglie prudenziali, in attesa di misure su hardware scolastico.
- Entrambe le varianti hanno generato testo su Windows 11, Core i7-13620H, 32 GiB installati, usando il binario precompilato 2.2.0 su CPU. La prova in loopback ha verificato preparazione e generazione. Su una domanda sul galleggiamento del ghiaccio entrambe hanno prodotto spiegazioni imprecise. Servono prove didattiche e di memoria sui portatili da 8 GiB.
- La suite Python del setup Windows ha superato 263 test, con 6 saltati. In WSL `make check` ha superato i test C. La suite Python ha contato 11 fallimenti e 9 errori, tutti riprodotti sulla revisione precedente nello stesso ambiente.

## Prossimo passo

Provare i modelli consigliati delle due classi su un portatile scolastico Windows da 8 GiB, a rete disconnessa dopo la preparazione. Registrare il picco di memoria impegnata e residente, tempo di avvio, tempo al primo token e millisecondi per token con il [benchmark comune](c/tools/datapoint.py). La verifica da USB resta da svolgere.

## Selezione Tiny e Small del 3 dicembre 2026

- Dalle classifiche [Tiny](https://artificialanalysis.ai/models/open-source/tiny) e [Small](https://artificialanalysis.ai/models/open-source/small) sono state selezionate varianti testuali di LFM3-1.7B, Qwen3.5-2B, Qwen3.5-4B e Qwen3-4B Instruct 2507. La soglia Tiny è strettamente inferiore a 4B. Il punteggio della classifica riguarda il modello valutato dal sito. Il rendimento delle varianti GGUF quantizzate va misurato a parte.
- K2 Horizon 3.7B, Granite 4.2 3B, G9v3-3B e Nanbeige4.1-3B richiedono architetture fuori dal supporto del motore corrente. I file Q4_K_M di Qwen3.5-9B occupano già 5,68 GB prima di cache e memoria di servizio. Quantizzazioni più aggressive del 9B restano da valutare. I due Small proposti richiedono almeno 5 GiB disponibili all'avvio, incluso il margine di 1 GiB lasciato a Windows.
- Restano disponibili i due Tiny già provati. Il setup raccomanda il Tiny meglio classificato tra quelli compatibili con la RAM disponibile. La pagina Modelli e il setup leggono lo stesso catalogo e applicano la stessa soglia.
- Prova funzionale su Windows 11, Core i7-13620H, 32 GiB installati, Colibrì 2.2.0 su CPU. Contesto 1024, limite server 128 token, richiesta a temperatura zero con limite 48 e prompt «Quanto fa 7 + 5? Scrivi solo il numero.». Tutti e quattro i nuovi modelli hanno risposto «12». Picco del working set del solo motore in una prova per variante, dalla partenza alla risposta: LFM3-1.7B QAD-Q4_0 **1.294 MiB**, Qwen3.5-2B Q4_K_M **1.779 MiB**, Qwen3-4B Instruct 2507 Q4_K_M **2.809 MiB**, Qwen3.5-4B Q4_K_M **3.371 MiB**. Il test copre la preparazione e l'avvio locale. Il profilo da 8 GiB è stato verificato anche con disponibilità simulata di 3, 4 e 5 GiB. La prova scolastica a rete scollegata, la memoria complessiva e la qualità su più prompt restano da verificare.

## MiniCPM5-2B

- Il GGUF ufficiale OpenBMB Q4_K_M (1,56 GB) è nel catalogo Tiny, dopo LFM3-1.7B secondo il [Progress Index v1](https://artificialanalysis.ai/models/open-source/tiny). Il percorso CPU riusa i kernel densi di `qwen36` e tratta separatamente formato RoPE, tokenizer e chat MiniCPM5. Il setup richiede 4 GiB disponibili, di cui 1 GiB riservato a Windows. Serve un binario compilato dal branch scolastico.
- Su Windows 11 (Core i7-13620H, 32 GiB installati), il motore CPU ha verificato i 381 tensori del GGUF ufficiale. Rispetto a llama.cpp b12969, coincidono i token di quattro prompt, sia da GGUF diretto sia dalla cartella importata, e i due token generati per «Quanto fa 7 + 5? Scrivi solo il numero, senza spiegazione.». In quella prova diretta il motore ha registrato 1,55 GB di picco residente, cache da 1024 posizioni e quattro thread. Resta la prova su un portatile scolastico con 8 GiB installati.
- Sullo stesso PC il setup scolastico ha preparato i pesi e avviato il modello in CPU con un solo slot e un contesto di 1024 token. L'API OpenAI in loopback ha risposto «12» allo stesso prompt a temperatura zero, con limite di generazione richiesto di 12 token. Il solo motore ha raggiunto 1.585 MiB di picco residente e 1.622 MiB di memoria privata al termine della richiesta. L'avvio ha applicato la soglia anche quando la RAM disponibile è scesa durante la compilazione dei test.
