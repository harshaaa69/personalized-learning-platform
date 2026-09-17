from pathlib import Path

import chromadb
from sentence_transformers import SentenceTransformer


PROJECT_ROOT = Path(__file__).resolve().parents[2]

VECTOR_STORE_DIR = PROJECT_ROOT / "vector_store"

VECTOR_STORE_DIR.mkdir(
    parents=True,
    exist_ok=True
)


embedding_model = SentenceTransformer(
    "sentence-transformers/all-MiniLM-L6-v2"
)


client = chromadb.PersistentClient(
    path=str(VECTOR_STORE_DIR)
)


collection = client.get_or_create_collection(
    name="learning_materials"
)


def generate_embeddings(
    texts: list[str]
) -> list[list[float]]:
    embeddings = embedding_model.encode(
        texts,
        normalize_embeddings=True
    )

    return embeddings.tolist()


def store_document_chunks(
    document_id: str,
    filename: str,
    chunks: list[str]
) -> int:
    if not chunks:
        return 0

    embeddings = generate_embeddings(
        chunks
    )

    ids = [
        f"{document_id}_chunk_{index}"
        for index in range(len(chunks))
    ]

    metadatas = [
        {
            "document_id": document_id,
            "filename": filename,
            "chunk_index": index
        }
        for index in range(len(chunks))
    ]

    collection.add(
        ids=ids,
        documents=chunks,
        embeddings=embeddings,
        metadatas=metadatas
    )

    return len(chunks)


def search_knowledge_base(
    query: str,
    limit: int = 3
) -> list[dict]:
    query_embedding = generate_embeddings(
        [query]
    )[0]

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=limit
    )

    retrieved_documents = []

    documents = (
        results.get("documents", [[]])[0]
        if results.get("documents")
        else []
    )

    metadatas = (
        results.get("metadatas", [[]])[0]
        if results.get("metadatas")
        else []
    )

    distances = (
        results.get("distances", [[]])[0]
        if results.get("distances")
        else []
    )

    for index, document in enumerate(documents):
        metadata = (
            metadatas[index]
            if index < len(metadatas)
            else {}
        )

        distance = (
            distances[index]
            if index < len(distances)
            else None
        )

        retrieved_documents.append(
            {
                "content": document,
                "filename": metadata.get(
                    "filename"
                ),
                "chunk_index": metadata.get(
                    "chunk_index"
                ),
                "distance": distance
            }
        )

    return retrieved_documents