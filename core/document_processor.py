import json
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

from config.settings import CHUNK_OVERLAP, CHUNK_SIZE, METADATA_DIR, UPLOADS_DIR
from core.activity_log import ActivityLogger
from core.chunking import chunk_pages
from core.document_loader import (
    DocumentLoadError,
    compute_file_hash,
    load_document,
    validate_file,
)
from core.embeddings import EmbeddingService
from core.keyword_retriever import BM25KeywordRetriever
from core.vector_store import FaissVectorStore


class DocumentProcessor:
    """Manages document ingestion, deduplication, persistence, deletion, and index rebuilding."""

    def __init__(
        self,
        vector_store: FaissVectorStore,
        embedding_service: EmbeddingService,
        keyword_retriever: BM25KeywordRetriever,
        uploads_dir: Path = UPLOADS_DIR,
        metadata_dir: Path = METADATA_DIR,
    ):
        self.vector_store = vector_store
        self.embedding_service = embedding_service
        self.keyword_retriever = keyword_retriever
        self.uploads_dir = Path(uploads_dir)
        self.metadata_dir = Path(metadata_dir)
        self.uploads_dir.mkdir(parents=True, exist_ok=True)
        self.metadata_dir.mkdir(parents=True, exist_ok=True)
        self.registry_path = self.metadata_dir / "documents.json"
        self.activity_logger = ActivityLogger(metadata_dir=self.metadata_dir)
        self.documents: Dict[str, Dict[str, Any]] = self._load_registry()

        # Ensure BM25 is synchronized with loaded chunks on startup
        if self.vector_store.chunks:
            self.keyword_retriever.build_index(self.vector_store.chunks)

    def _load_registry(self) -> Dict[str, Dict[str, Any]]:
        if self.registry_path.exists():
            with open(self.registry_path, "r", encoding="utf-8") as f:
                return json.load(f)
        return {}

    def _save_registry(self) -> None:
        with open(self.registry_path, "w", encoding="utf-8") as f:
            json.dump(self.documents, f, ensure_ascii=False, indent=2)

    def is_duplicate(self, content_hash: str) -> Optional[str]:
        """Return existing doc_name if content_hash is already indexed."""
        for doc in self.documents.values():
            if doc.get("content_hash") == content_hash:
                return doc.get("doc_name")
        return None

    def ingest_file(
        self,
        filename: str,
        file_bytes: bytes,
        chunk_size: int = CHUNK_SIZE,
        chunk_overlap: int = CHUNK_OVERLAP,
        progress_callback: Optional[Callable[[str, float], None]] = None,
    ) -> Dict[str, Any]:
        """Validate, extract, chunk, embed, and index a single uploaded document."""
        if progress_callback:
            progress_callback(f"Validating {filename}...", 0.1)

        safe_name, ext = validate_file(filename, file_bytes)
        content_hash = compute_file_hash(file_bytes)

        existing_name = self.is_duplicate(content_hash)
        if existing_name:
            raise DocumentLoadError(
                f"Duplicate file detected: '{safe_name}' has identical content to already indexed '{existing_name}'."
            )

        doc_id = uuid.uuid4().hex[:12]
        stored_path = self.uploads_dir / f"{doc_id}_{safe_name}"

        try:
            with open(stored_path, "wb") as f:
                f.write(file_bytes)

            if progress_callback:
                progress_callback(f"Extracting text from {safe_name}...", 0.35)

            pages, total_pages = load_document(stored_path, doc_id, safe_name, ext)

            if progress_callback:
                progress_callback(f"Chunking {safe_name}...", 0.6)

            chunks = chunk_pages(pages, chunk_size=chunk_size, chunk_overlap=chunk_overlap)
            if not chunks:
                raise DocumentLoadError(f"No text chunks could be created from '{safe_name}'.")

            if progress_callback:
                progress_callback(f"Generating embeddings for {len(chunks)} chunks...", 0.8)

            embeddings = self.embedding_service.embed_texts([c.text for c in chunks])
            self.vector_store.add_chunks(chunks, embeddings)
            self.keyword_retriever.build_index(self.vector_store.chunks)

            record = {
                "doc_id": doc_id,
                "doc_name": safe_name,
                "file_type": ext.lstrip("."),
                "size_bytes": len(file_bytes),
                "total_pages": total_pages,
                "chunk_count": len(chunks),
                "content_hash": content_hash,
                "stored_path": str(stored_path),
                "uploaded_at": datetime.now(timezone.utc).isoformat(),
                "status": "Indexed",
                "access_count": 0,
            }
            self.documents[doc_id] = record
            self._save_registry()

            self.activity_logger.log_event(
                event_type="indexed",
                title=f"Indexed {safe_name}",
                detail=f"{len(chunks)} chunks created",
                doc_name=safe_name,
                file_type=ext.lstrip("."),
            )

            if progress_callback:
                progress_callback(f"Completed {safe_name}", 1.0)

            return record

        except Exception as exc:
            self.activity_logger.log_event(
                event_type="error",
                title=f"Failed {filename}",
                detail=str(exc),
                doc_name=filename,
                file_type=Path(filename).suffix.lstrip(".").lower() or "file",
            )
            if stored_path.exists():
                try:
                    stored_path.unlink(missing_ok=True)
                except OSError:
                    pass
            raise

    def delete_document(self, doc_id: str) -> bool:
        """Delete a document from storage, registry, FAISS, and BM25."""
        if doc_id not in self.documents:
            return False

        record = self.documents.pop(doc_id)
        stored_path = Path(record.get("stored_path", ""))
        if stored_path.exists():
            stored_path.unlink(missing_ok=True)

        self.vector_store.delete_document(doc_id, embedding_service=self.embedding_service)
        self.keyword_retriever.build_index(self.vector_store.chunks)
        self._save_registry()
        self.activity_logger.log_event(
            event_type="deleted",
            title=f"Deleted {record.get('doc_name', doc_id)}",
            detail="Removed from vector store and registry",
            doc_name=record.get("doc_name"),
            file_type=record.get("file_type"),
        )
        return True

    def rebuild_index(
        self,
        chunk_size: int = CHUNK_SIZE,
        chunk_overlap: int = CHUNK_OVERLAP,
    ) -> int:
        """Re-extract and re-index all currently registered documents."""
        self.vector_store.clear()
        all_chunks = []

        for doc_id, record in list(self.documents.items()):
            stored_path = Path(record["stored_path"])
            if not stored_path.exists():
                continue
            ext = f".{record['file_type']}"
            pages, total_pages = load_document(stored_path, doc_id, record["doc_name"], ext)
            chunks = chunk_pages(pages, chunk_size=chunk_size, chunk_overlap=chunk_overlap)
            all_chunks.extend(chunks)
            record["chunk_count"] = len(chunks)
            record["total_pages"] = total_pages

        if all_chunks:
            embeddings = self.embedding_service.embed_texts([c.text for c in all_chunks])
            self.vector_store.add_chunks(all_chunks, embeddings)
        self.keyword_retriever.build_index(self.vector_store.chunks)
        self._save_registry()
        return len(all_chunks)

    def list_documents(self) -> List[Dict[str, Any]]:
        return list(self.documents.values())

    def record_document_access(self, doc_names: List[str]) -> None:
        """Increment real access_count for documents cited in RAG answers or opened by users."""
        changed = False
        names_set = set(doc_names)
        for doc in self.documents.values():
            if doc.get("doc_name") in names_set:
                doc["access_count"] = int(doc.get("access_count", 0)) + 1
                changed = True
        if changed:
            self._save_registry()

    def get_document_chunks(self, doc_id: str, limit: int = 10) -> List[Dict[str, Any]]:
        """Return stored chunks for a document for detail preview."""
        out: List[Dict[str, Any]] = []
        for chunk in self.vector_store.chunks:
            if chunk.doc_id == doc_id:
                out.append(chunk.to_dict())
                if len(out) >= limit:
                    break
        return out
