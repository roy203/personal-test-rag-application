import logging

import chromadb
from langchain_openai import OpenAIEmbeddings

logger = logging.getLogger(__name__)


class RoleFilteredRetriever:
    """Retrieves document chunks from ChromaDB with role-based metadata filtering."""

    def __init__(self, chroma_persist_dir: str, embedding_model: str, api_key: str):
        self._client = chromadb.PersistentClient(path=chroma_persist_dir)
        self._collection = self._client.get_collection("policy_docs")
        self._embeddings = OpenAIEmbeddings(
            model=embedding_model,
            api_key=api_key,
        )

    def retrieve(self, query: str, role: str, top_k: int = 5) -> list[dict]:
        """Retrieve chunks matching query filtered by role access."""
        query_embedding = self._embeddings.embed_query(query)

        where_filter = {f"role_{role}": True}

        results = self._collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k,
            where=where_filter,
            include=["documents", "metadatas", "distances"],
        )

        if not results["ids"] or not results["ids"][0]:
            return []

        chunks = []
        for i, doc_id in enumerate(results["ids"][0]):
            meta = results["metadatas"][0][i]
            distance = results["distances"][0][i]
            score = 1.0 - distance

            chunks.append({
                "content": results["documents"][0][i],
                "doc_id": meta.get("doc_id", ""),
                "title": meta.get("title", ""),
                "section": meta.get("section", ""),
                "classification": meta.get("classification", ""),
                "score": round(score, 4),
            })

        return chunks
