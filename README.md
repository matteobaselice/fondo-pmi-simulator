# Oltre l'accesso al credito: efficacia economica e sostenibilità delle garanzie pubbliche alle PMI.

Versione base 1.0 – materiale supplementare del paper *Oltre l'accesso al credito: efficacia economica e sostenibilità delle garanzie pubbliche alle PMI* (Matteo Baselice, Luigi Tiziano Credendino, Vito Pensiero; Università degli Studi di Napoli Federico II), §§ 7.2–7.3.

## Avvio locale (facoltativo)

Con Python 3.11 o 3.12, da Terminale nella cartella estratta:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Su Windows, attivare con `.venv\Scripts\activate`. L'applicazione si apre nel browser. Nessuna chiave API o database richiesti.


## Risultati di riferimento

| Grandezza | Caso base |
|---|---:|
| Credito iniziale aggiuntivo | 600 mln € |
| Perdita attesa nominale | 14,400 mln € |
| Costo fiscale attualizzato | 16,262 mln € |
| Costo fiscale per euro aggiuntivo | 2,710 cent. |
| Costo sociale K | 7,019 mln € |
| Soglia annua di pareggio sociale | 0,341% |

## Replicabilità e test

`model.py` contiene esclusivamente il motore matematico. `app.py` contiene l'interfaccia. Il modello usa milioni di euro e percentuali rappresentate come frazioni. Gli slider sono in percentuale e la conversione è effettuata dall'interfaccia.

Per eseguire i test, anche senza Streamlit, dalla radice del repository:

```bash
python3 -m unittest -v
```

I sei test verificano il caso base, la Tabella 12, la Figura 1, gli estremi delle due griglie fattoriali (729 e 11.664 combinazioni), il confronto delle coperture e il dominio dei parametri. Per replicare gli estremi indipendentemente:

```python
from model import grid
for extended in (False, True):
    values = [100*m['threshold'] for p,m in grid(extended)]
    print(len(values), min(values), max(values))
```

Le griglie complete sono riprodotte dal motore, ma non hanno una pagina dedicata in questa versione base. È possibile esportare il singolo scenario corrente dalla dashboard.

## Interpretazione e limiti

- Le equazioni (2)–(5) del paper sono applicate al portafoglio omogeneo, con escussioni all'anno 3, recuperi all'anno 5, costi amministrativi negli anni 1–5, commissioni all'anno 0 e nessun rimborso esterno. I tempi dei costi restano fissi anche se cambia la durata dei benefici.
- Gli scenari non sono previsioni, stime causali o parametri calibrati empiricamente. L'app non determina una copertura ottimale né il fair value delle garanzie.
- I controlli dell'app ammettono scenari personalizzati oltre le griglie del paper; i limiti grafici non sono intervalli statistici. Se CF o K sono negativi, la relazione lineare è applicata algebricamente e viene mostrata una cautela interpretativa.
- La soglia v* è un beneficio reale annuo prima dello spiazzamento, normalizzato per euro di credito iniziale aggiuntivo. Può includere benefici reali di migliori condizioni finanziarie anche a credito invariato. Il valore v scelto dall'utente è ipotetico.
- I costi e benefici non devono essere duplicati. Gli ulteriori costi H sono già attualizzati. La formula non include una valutazione esplicita del rischio sistematico.
- Il CSV usa la virgola come separatore, il punto come separatore decimale; gli importi sono in milioni di euro e i tassi in frazioni (0.8 = 80%).

## Stato della verifica
Il motore numerico è stato sottoposto a sei test di validazione con esito positivo. L'applicazione è pubblicata su Streamlit Community Cloud e i risultati del caso base coincidono con quelli riportati nel paper.

Accesso al simulatore: https://fondo-pmi-simulator.streamlit.app
