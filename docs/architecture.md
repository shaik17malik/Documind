# DocuMind Architecture Overview

## Directory Layout

| Path | Purpose |
| :--- | :--- |
| `app.py` | Streamlit application entry point, page routing, session state, and optional login gate |
| `config/settings.py` | Environment-backed configuration (`dotenv`), storage path creation, chunking/retrieval defaults |
| `core/document_loader.py` | Filename sanitization, file validation, SHA-256 hashing, text cleaning, PDF (`PyMuPDF`) and DOCX (`python-docx`) extraction |
| `core/chunking.py` | `DocumentChunk` dataclass and page-aware `RecursiveCharacterTextSplitter` wrapper |
| `core/embeddings.py` | Cached `SentenceTransformer` loader and L2-normalized batch/query embedding generation |
| `core/vector_store.py` | Persistent `FaissVectorStore` (`IndexFlatIP`) storing `documind.faiss` and `chunks.json` |
| `core/keyword_retriever.py` | `BM25KeywordRetriever` (`BM25Okapi`) with normalized scoring and document ID filtering |
| `core/hybrid_retriever.py` | `HybridRetriever` fusing semantic and keyword scores with deduplication and thresholding |
| `core/citations.py` | `Citation` formatting (`[Source: ..., Page: ...]`) and prompt evidence block builder |
| `core/llm_provider.py` | Unified `LLMProvider` client for Google Gemini (`google-genai`) and local Ollama (`requests`) |
| `core/memory.py` | `ConversationMemory` storing chat turns and contextualizing short follow-up queries |
| `core/rag_pipeline.py` | End-to-end `RAGPipeline` orchestrating retrieval, grounding prompt construction, LLM call, and timing |
| `core/document_processor.py` | `DocumentProcessor` managing ingestion, deduplication, deletion, registry persistence, and full index rebuilds |
| `components/` | Modular Streamlit UI pages (`sidebar.py`, `dashboard.py`, `upload_section.py`, `document_library.py`, `chat_interface.py`, `source_viewer.py`, `monitoring.py`) |
| `scripts/create_sample_docs.py` | Generates synthetic demo PDFs and a `.docx` file under `sample_docs/` |
| `storage/` | Runtime directories (`uploads/`, `indexes/`, `metadata/`) tracked via `.gitkeep` only |
| `tests/test_documind.py` | `pytest` integration tests for ingestion, validation, hybrid retrieval, citations, persistence, and deletion |

## Runtime Data & Persistence

All user-uploaded documents and generated indexes remain local inside `storage/`:
- `storage/uploads/<doc_id>_<filename>` — uploaded source files
- `storage/indexes/documind.faiss` — serialized FAISS `IndexFlatIP` binary
- `storage/metadata/chunks.json` — serialized `DocumentChunk` records aligned with FAISS vector IDs
- `storage/metadata/documents.json` — document registry with hashes, page counts, chunk counts, and timestamps

These generated artifacts are excluded from Git via `.gitignore` while preserving empty directory structure with `.gitkeep`.
