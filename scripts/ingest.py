"""CLI entry point for running the document ingestion pipeline."""

import argparse
import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.config import get_settings
from app.rag.ingestion import ingest_documents


def main():
    parser = argparse.ArgumentParser(description="Ingest policy documents into ChromaDB")
    parser.add_argument("--docs-dir", default="docs/", help="Path to docs directory (default: docs/)")
    parser.add_argument("--chroma-dir", default=None, help="Path to ChromaDB persistence directory (default: from config)")
    args = parser.parse_args()

    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")

    docs_path = Path(args.docs_dir)
    if not docs_path.exists() or not docs_path.is_dir():
        print(f"Error: docs directory not found: {args.docs_dir}", file=sys.stderr)
        sys.exit(1)

    settings = get_settings()
    chroma_dir = args.chroma_dir or settings.chroma_persist_dir

    if not settings.sandbox_api_key:
        print("Error: sandbox_api_key not configured in .env", file=sys.stderr)
        sys.exit(1)

    print(f"Ingesting documents from: {docs_path}")
    print(f"ChromaDB directory: {chroma_dir}")

    result = ingest_documents(str(docs_path), chroma_dir)

    print(f"\n--- Ingestion Summary ---")
    print(f"Documents ingested: {result['ingested']}")
    print(f"Documents excluded: {len(result['excluded'])} {result['excluded']}")
    print(f"Total chunks stored: {result['chunks']}")
    if result["per_doc"]:
        print(f"\nChunks per document:")
        for doc_id, count in sorted(result["per_doc"].items()):
            print(f"  {doc_id}: {count} chunks")


if __name__ == "__main__":
    main()
