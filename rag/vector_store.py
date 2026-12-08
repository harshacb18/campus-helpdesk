import uuid
from pathlib import Path
import chromadb
from chromadb.config import Settings
from rag.embeddings import embed_text, embed_texts
from rag.document_loader import load_pdf
from rag.text_splitter import split_text
from config import CHROMA_DIR
import integrations.database as database


class CampusVectorStore:
    def __init__(self):
        self.client = chromadb.PersistentClient(
            path=str(CHROMA_DIR),
            settings=Settings(anonymized_telemetry=False),
        )
        self.collection = self.client.get_or_create_collection(
            "campus_policies_minilm_l6_v2",
            metadata={"hnsw:space": "cosine"},
        )

    def index_pdf(
        self,
        source_path: str | Path,
        category: str | None = None,
        is_sample: bool = False,
    ) -> dict:
        source_path = Path(source_path)
        pages, page_count = load_pdf(source_path)
        document_category = category or source_path.parent.name
        document_id = (
            f"sample-{document_category}-{source_path.stem}"
            if is_sample
            else source_path.stem
        )
        chunks = []
        for page in pages:
            for chunk_index, chunk in enumerate(split_text(page["text"])):
                chunks.append({
                    "text": chunk,
                    "metadata": {
                        "document_id": document_id,
                        "filename": page["filename"],
                        "page_number": page["page_number"],
                        "category": document_category,
                        "is_sample": is_sample,
                    },
                    "id": str(uuid.uuid5(
                        uuid.NAMESPACE_URL,
                        f"{document_id}:{page['page_number']}:{chunk_index}",
                    )),
                })
        if not chunks:
            raise ValueError("The PDF contains no extractable text.")

        embeddings = embed_texts([chunk["text"] for chunk in chunks])
        previous = self.collection.get(
            where={"document_id": document_id},
            include=["metadatas"],
        )
        current_ids = [chunk["id"] for chunk in chunks]
        self.collection.upsert(
            ids=current_ids,
            embeddings=embeddings,
            documents=[chunk["text"] for chunk in chunks],
            metadatas=[chunk["metadata"] for chunk in chunks],
        )
        stale_ids = set(previous["ids"]) - set(current_ids)
        if stale_ids:
            self.collection.delete(ids=list(stale_ids))
        database.document_record(document_id, source_path.name, source_path, page_count, len(chunks))
        database.audit(document_id, "document_indexed", {
            "filename": source_path.name,
            "page_count": page_count,
            "chunk_count": len(chunks),
            "category": document_category,
            "is_sample": is_sample,
        })
        return {"document_id": document_id, "filename": source_path.name,
                "page_count": page_count, "chunk_count": len(chunks),
                "category": document_category, "is_sample": is_sample}

    def reindex_all(self, document_dir: Path) -> list[dict]:
        results = []
        for path in sorted(document_dir.glob("*.pdf")):
            results.append(self.index_pdf(path))
        return results

    def search(self, query: str, top_k: int = 5) -> list[dict]:
        if self.collection.count() == 0:
            return []
        if top_k < 1:
            raise ValueError("top_k must be at least 1.")
        result = self.collection.query(
            query_embeddings=[embed_text(query)],
            n_results=min(top_k, self.collection.count()),
            include=["documents", "metadatas", "distances"],
        )
        matches = []
        for document, metadata, distance in zip(
            result["documents"][0],
            result["metadatas"][0],
            result["distances"][0],
        ):
            matches.append({
                "text": document,
                "document_name": metadata["filename"],
                "page_number": metadata["page_number"],
                "document_id": metadata["document_id"],
                "category": metadata.get("category", ""),
                "is_sample": bool(metadata.get("is_sample", False)),
                "distance": float(distance),
            })
        return matches

    def delete_document(self, document_id: str) -> None:
        existing = self.collection.get(
            where={"document_id": document_id},
            include=["metadatas"],
        )
        if existing["ids"]:
            self.collection.delete(ids=existing["ids"])
        database.remove_document(document_id)
