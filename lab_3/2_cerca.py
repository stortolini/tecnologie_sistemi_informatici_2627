"""Lab 3 · Script 2: Cerca film simili alla tua query in Pinecone.

Prima di eseguire questo script assicurati di aver completato 1_carica.py.

    uv run 2_cerca.py

Dipendenze:
    uv add pinecone
    uv add sentence-transformers
"""

from sentence_transformers import SentenceTransformer
from pinecone import Pinecone
from costanti import API_KEY, NOME

INDEX_NAME = "laboratorio"
MODEL_NAME = "paraphrase-multilingual-MiniLM-L12-v2"

# =============================================================================
# MODIFICA QUESTA SEZIONE
# =============================================================================

MIA_QUERY = ???   # TODO: "scrivi qui la tua query"

QUANTI_RISULTATI = 5   # quanti film simili restituire

# =============================================================================

pc = Pinecone(api_key=API_KEY)
index = pc.Index(INDEX_NAME)

model = SentenceTransformer(MODEL_NAME)

# =============================================================================
# 1. Converti la query in vettore
# =============================================================================

# TODO: codifica MIA_QUERY con il modello (stessa chiamata usata in 1_carica.py,
#       ma su una singola stringa anziché su una lista)
vettore_query = ??? 

# =============================================================================
# 2. Cerca i film più simili
# =============================================================================

# TODO: esegui la ricerca sull'indice Pinecone.
#       Attenzione ai parametri:
#         - top_k: quanti risultati vuoi
#         - score_by: stessa struttura di lab_2
#         - include_fields: i campi che vuoi ricevere nei risultati ("titolo", "anno", "generi", "autore" — quelli che hai salvato in 1_carica.py)
risultati = index.documents.search(
    namespace="__default__",
    top_k=???,          
    score_by=[{
        "type":   "dense_vector",
        "fields": [???],           # TODO: il nome del campo vettoriale
        "values": ???              # TODO: il vettore query come lista Python
    }],
    include_fields=[???]  # TODO: lista dei campi da restituire
)

# =============================================================================
# 3. Risultati
# =============================================================================

print(f"\nQuery: {MIA_QUERY!r}")
print(f"Trovati {len(risultati.matches)} risultati:\n")

for match in risultati.matches:
    generi = ", ".join(match.generi) if match.generi else "—"
    print(f"  {match.score:.3f}  [{match.autore}]  {match.titolo} ({match.anno})  · {generi}")