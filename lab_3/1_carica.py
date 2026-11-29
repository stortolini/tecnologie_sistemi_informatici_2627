"""Lab 3 · Script 1: Carica i tuoi film su Pinecone.

Passi da seguire:
    1. Rinomina costanti.example.py → costanti.py e compila tutti i valori
    2. Copia gli _id in costanti.py dei film a te assegnati
    3. Completa le sezioni TODO o ??? qui sotto
    4. Esegui: uv run 1_carica.py

Dipendenze:
    uv add pinecone
    uv add pymongo
    uv add sentence-transformers
"""

from sentence_transformers import SentenceTransformer
from pinecone import Pinecone
from costanti import API_KEY, NOME, MIEI_ID
from repository_mongo import get_movies

INDEX_NAME = "laboratorio"
MODEL_NAME = "paraphrase-multilingual-MiniLM-L12-v2"

# =============================================================================
# 1. Recupera i film da MongoDB
# =============================================================================

print(f"Recupero {len(MIEI_ID)} film da MongoDB...")
film_list = get_movies(MIEI_ID)
print(f"  Trovati {len(film_list)} film con trama disponibile.\n")

for film in film_list:
    print(f"  · {film['title']} ({film['year']}) — generi: {', '.join(film['genres'])}")

print()

# =============================================================================
# 2. Costruisci i testi da embeddare
# =============================================================================

# Ogni film viene rappresentato come una stringa che combina titolo e trama.
# Questa stringa diventerà il vettore che Pinecone userà per la ricerca semantica.
#
# Formato suggerito:  "<title> - <fullplot>"
# Esempio:            "The Godfather - Don Vito Corleone, head of a powerful crime family..."
#
# TODO: per ogni film in film_list, costruisci la stringa da embeddare
#       e aggiungila alla lista testi_da_embeddare.
#       Usa le chiavi "title" e "fullplot" del dizionario film.

testi_da_embeddare = []
for film in film_list:
    testo = ???
    testi_da_embeddare.append(testo)

# =============================================================================
# 3. Converti i testi in vettori
# =============================================================================

print(f"Codifico {len(testi_da_embeddare)} testi con il modello {MODEL_NAME}...")

model = SentenceTransformer(MODEL_NAME)

# TODO: codifica testi_da_embeddare in vettori numerici, con normalizzazione
vettori = ??? 

print(f"  Dimensione di ogni vettore: {vettori.shape[1]}\n")

# =============================================================================
# 4. Costruisci i documenti per Pinecone
# =============================================================================

# Ogni documento Pinecone è un dizionario con:
#   "_id"       → identificatore univoco: _id di MongoDB
#   "embedding" → il vettore numerico (lista di float)
#   "titolo"    → il titolo del film (per mostrarlo nei risultati)
#   "anno"      → l'anno di uscita
#   "generi"    → la lista dei generi
#   "autore"    → il tuo nome (per capire chi ha caricato ogni film)
#
# TODO: riempi il dizionario documento con i campi giusti.
#       Attenzione: "embedding" vuole una lista Python, non un array numpy.
#       Attenzione: il vettore i-esimo corrisponde al film i-esimo in film_list.

documents = []
for i, (film, vettore) in enumerate(zip(film_list, vettori)):
    documento = {
        "_id":       film['_id'],
        "embedding": ???,              
        "titolo":    ???,              
        "anno":      ???,              
        "generi":    ???,              
        "autore":    ???,  # il tuo NOME
    }
    documents.append(documento)

# =============================================================================
# 5. Carica su Pinecone
# =============================================================================

pc = Pinecone(api_key=API_KEY)
index = pc.Index(INDEX_NAME)

# TODO: esegui l'upsert dei documenti
index.documents.upsert(
    namespace="__default__",
    documents=???     # la lista di documenti costruita sopra
)

print(f"✅Caricati {len(documents)}.")