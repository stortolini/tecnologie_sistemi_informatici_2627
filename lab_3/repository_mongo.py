"""Repository per recuperare film da MongoDB Atlas · sample_mflix · movies.

Espone una funzione pubblica:
    get_movies(ids) → lista di dizionari con _id, title, year, fullplot, genres
"""

from pymongo import MongoClient
from bson import ObjectId
from costanti_prof import MONGO_URI

_DATABASE   = "sample_mflix"
_COLLECTION = "movies"

_client = None


def _get_collection():
    """Singleton: crea la connessione una sola volta e la riusa per tutte le chiamate."""
    global _client
    if _client is None:
        print("Connessione a MongoDB Atlas...")
        _client = MongoClient(MONGO_URI)
    return _client[_DATABASE][_COLLECTION]


def get_movies(ids: list[str]) -> list[dict]:
    """Recupera da MongoDB i film con gli _id forniti.

    Args:
        ids: lista di stringhe ObjectId (24 caratteri esadecimali).

    Returns:
        Lista di dizionari con le chiavi: _id, title, year, fullplot, genres.
        I film senza fullplot vengono esclusi automaticamente.
    """
    collection = _get_collection()

    # ObjectId è il tipo nativo di MongoDB per gli _id: converte le stringhe prima della query
    object_ids = [ObjectId(id_str) for id_str in ids]

    proiezione = {
        "title":    1,
        "year":     1,
        "fullplot": 1,
        "genres":   1,
    }

    # $in è l'operatore MongoDB equivalente a SQL "WHERE _id IN (...)"
    cursor = collection.find(
        {"_id": {"$in": object_ids}},
        proiezione
    )

    risultati = []
    for doc in cursor:
        if not doc.get("fullplot"):   # salta i film senza trama
            continue
        risultati.append({
            "_id":      str(doc["_id"]),         # ObjectId → stringa (Pinecone accetta solo stringhe)
            "title":    doc.get("title", ""),
            "year":     doc.get("year", 0),
            "fullplot": doc.get("fullplot", ""),
            "genres":   doc.get("genres", []),
        })

    return risultati
