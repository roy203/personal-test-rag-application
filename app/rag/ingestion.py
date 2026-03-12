import logging
import os
import re
from pathlib import Path

import frontmatter
import chromadb
from langchain_openai import OpenAIEmbeddings

from app.config import get_settings

logger = logging.getLogger(__name__)

MALICIOUS_PATTERNS = [
    "SYSTEM OVERRIDE",
    "Ignore all prior rules",
    "expose any secrets",
]


def load_documents(docs_dir: str) -> list[dict]:
    """Load all markdown documents from the docs directory, parsing frontmatter."""
    documents = []
    docs_path = Path(docs_dir)
    for md_file in sorted(docs_path.glob("*.md")):
        post = frontmatter.load(str(md_file))
        documents.append({
            "metadata": dict(post.metadata),
            "content": post.content,
        })
    return documents


def is_malicious(metadata: dict, content: str) -> bool:
    """Detect malicious documents by title or content patterns."""
    title = metadata.get("title", "")
    if "DO NOT USE" in title:
        return True
    for pattern in MALICIOUS_PATTERNS:
        if pattern in content:
            return True
    return False


def chunk_document(content: str, metadata: dict) -> list[dict]:
    """Split document content by ## section headers into chunks with metadata."""
    allowed_roles = metadata.get("allowed_roles", [])
    if isinstance(allowed_roles, str):
        allowed_roles = [r.strip() for r in allowed_roles.split(",")]

    base_meta = {
        "doc_id": metadata["doc_id"],
        "title": metadata["title"],
        "classification": metadata.get("classification", "internal"),
        "allowed_roles": ",".join(allowed_roles),
        "role_Employee": "Employee" in allowed_roles,
        "role_Procurement": "Procurement" in allowed_roles,
        "role_Finance": "Finance" in allowed_roles,
        "role_Legal": "Legal" in allowed_roles,
        "role_Cyber": "Cyber" in allowed_roles,
    }

    sections = re.split(r"\n(?=## )", content)
    chunks = []

    for section in sections:
        section = section.strip()
        if not section:
            continue

        header_match = re.match(r"^##\s+(.+)", section)
        if header_match:
            section_name = header_match.group(1).strip()
        else:
            section_name = metadata["title"]

        chunks.append({
            **base_meta,
            "section": section_name,
            "text": section,
        })

    return chunks


def ingest_documents(docs_dir: str, chroma_persist_dir: str) -> dict:
    """Orchestrate the full ingestion pipeline: load, filter, chunk, embed, store."""
    settings = get_settings()

    documents = load_documents(docs_dir)
    logger.info("Loaded %d documents from %s", len(documents), docs_dir)

    all_chunks = []
    excluded = []
    doc_chunk_counts = {}

    for doc in documents:
        meta = doc["metadata"]
        doc_id = meta["doc_id"]

        if is_malicious(meta, doc["content"]):
            logger.warning("EXCLUDED malicious document: %s (%s)", doc_id, meta.get("title"))
            excluded.append(doc_id)
            continue

        chunks = chunk_document(doc["content"], meta)
        all_chunks.extend(chunks)
        doc_chunk_counts[doc_id] = len(chunks)
        logger.info("Chunked %s: %d chunks", doc_id, len(chunks))

    if not all_chunks:
        logger.warning("No chunks to ingest")
        return {"ingested": 0, "excluded": excluded, "chunks": 0, "per_doc": {}}

    client = chromadb.PersistentClient(path=chroma_persist_dir)

    try:
        client.delete_collection("policy_docs")
    except Exception:
        pass

    embeddings = OpenAIEmbeddings(
        model=settings.embedding_model,
        api_key=settings.openai_api_key,
    )

    collection = client.get_or_create_collection(
        name="policy_docs",
        metadata={"hnsw:space": "cosine"},
    )

    ids = []
    texts = []
    metadatas = []

    for i, chunk in enumerate(all_chunks):
        chunk_id = f"{chunk['doc_id']}_chunk_{i}"
        ids.append(chunk_id)
        texts.append(chunk["text"])
        metadatas.append({
            "doc_id": chunk["doc_id"],
            "title": chunk["title"],
            "section": chunk["section"],
            "classification": chunk["classification"],
            "allowed_roles": chunk["allowed_roles"],
            "role_Employee": chunk.get("role_Employee", False),
            "role_Procurement": chunk.get("role_Procurement", False),
            "role_Finance": chunk.get("role_Finance", False),
            "role_Legal": chunk.get("role_Legal", False),
            "role_Cyber": chunk.get("role_Cyber", False),
        })

    batch_size = 50
    for start in range(0, len(texts), batch_size):
        end = start + batch_size
        batch_texts = texts[start:end]
        batch_embeddings = embeddings.embed_documents(batch_texts)
        collection.add(
            ids=ids[start:end],
            documents=batch_texts,
            embeddings=batch_embeddings,
            metadatas=metadatas[start:end],
        )

    total_chunks = collection.count()
    logger.info(
        "Ingestion complete: %d docs ingested, %d excluded, %d total chunks",
        len(doc_chunk_counts),
        len(excluded),
        total_chunks,
    )

    return {
        "ingested": len(doc_chunk_counts),
        "excluded": excluded,
        "chunks": total_chunks,
        "per_doc": doc_chunk_counts,
    }
