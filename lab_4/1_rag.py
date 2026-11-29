"""Lab 4 · RAG sui film: recupera film rilevanti e genera una risposta.

Prerequisito: aver completato il lab_3 (i tuoi film devono essere su Pinecone).

    uv run 1_rag.py

Il flusso RAG in tre passi:
  1. Retrieval  — la domanda viene trasformata in vettore e usata per cercare
                  i film più rilevanti su Pinecone (come nel lab_3).
  2. Augmentation — le trame complete vengono recuperate da MongoDB e assemblate
                    in un "contesto" testuale da passare al modello.
  3. Generation  — un LLM (Groq) riceve domanda + contesto e genera la risposta.
"""

from sentence_transformers import SentenceTransformer
from pinecone import Pinecone
from pymongo import MongoClient
from bson import ObjectId
from groq import Groq
from costanti import API_KEY, MONGO_URI, GROQ_API_KEY

INDEX_NAME = "laboratorio"
MODEL_NAME = "paraphrase-multilingual-MiniLM-L12-v2"
GROQ_MODEL = "qwen/qwen3.8-27b"

# =============================================================================
# MODIFICA QUESTA SEZIONE
# =============================================================================

MIA_DOMANDA = ???   # TODO: es. "Quali film consigli su una storia di mafia e potere?"

QUANTI_RISULTATI = 5

# =============================================================================
# 1. RETRIEVAL — Embedding della domanda e ricerca in Pinecone
# =============================================================================

model = SentenceTransformer(MODEL_NAME)

# TODO: codifica MIA_DOMANDA con il modello (singola stringa, normalize_embeddings=True)
vettore_query = ???

pc    = Pinecone(api_key=API_KEY)
index = pc.Index(INDEX_NAME)

# TODO: esegui la ricerca su Pinecone — stessa struttura di lab_3/2_cerca.py
risultati = index.documents.search(
    namespace="__default__",
    top_k=???,
    score_by=[{
        "type":   "dense_vector",
        "fields": [???],    # il nome del campo vettoriale
        "values": ???       # il vettore query come lista Python
    }],
    include_fields=[???]    # i campi salvati nel lab_3: "titolo", "anno", "generi", "autore"
)

print(f"Film recuperati da Pinecone ({len(risultati.matches)}):")
for m in risultati.matches:
    print(f"  {m.score:.3f}  {m.titolo} ({m.anno})  [{m.autore}]")


# =============================================================================
# 2. AUGMENTATION — Recupera le trame complete da MongoDB
# =============================================================================

# Pinecone contiene solo titolo/anno/generi/autore — non la trama completa.
# La trama è rimasta su MongoDB: la recuperiamo usando gli _id restituiti da Pinecone.
# Questo è un pattern RAG realistico: il vettore DB trova i candidati,
# il DB primario fornisce il documento completo.

mongo_client = MongoClient(MONGO_URI)
collection   = mongo_client["sample_mflix"]["movies"]

ids_mongo = [ObjectId(m._id) for m in risultati.matches]

cursor = collection.find(
    {"_id": {"$in": ids_mongo}},
    {"title": 1, "fullplot": 1}   # proiezione: solo questi campi
)

trame = {
    str(doc["_id"]): {"title": doc["title"], "fullplot": doc.get("fullplot", "")}
    for doc in cursor
}

# Assembla le trame in un'unica stringa, mantenendo l'ordine Pinecone
# (dal più al meno rilevante per la domanda).
blocchi = []
for match in risultati.matches:
    info = trame.get(match._id)
    if info and info.get("fullplot"):
        blocchi.append(f"Titolo: {info['title']}\nTrama: {info['fullplot']}")

contesto = "\n\n---\n\n".join(blocchi)


# =============================================================================
# 3. GENERATION — Genera la risposta con Groq
# =============================================================================

groq_client = Groq(api_key=GROQ_API_KEY)

# TODO: definisci un prompt di sistema che istruisca il modello a:
#       - rispondere in italiano
#       - basarsi SOLO sui film presenti nel contesto
#       - ammettere esplicitamente se il contesto non è rilevante per la domanda
prompt_sistema = ???

prompt_utente = f"""Film disponibili come contesto:

{contesto}

Domanda: {MIA_DOMANDA}"""

# Chiama l'API Groq con i due messaggi (sistema + utente)
risposta = groq_client.chat.completions.create(
    model=GROQ_MODEL,
    messages=[
        {"role": "system",  "content": prompt_sistema},
        {"role": "user",    "content": prompt_utente},
    ]
)

print(f"\n{'=' * 60}")
print(f"Domanda: {MIA_DOMANDA}")
print(f"{'=' * 60}")
print(risposta.choices[0].message.content)
