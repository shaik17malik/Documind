# DocuMind — Enterprise Retrieval-Augmented Document Intelligence Assistant

## 🌐 Live Demo
**Live Application:** [Open DocuMind](https://documind-assistant.onrender.com)

**Source Code:** [GitHub Repository](https://github.com/shaik17malik/Documind)

> The live application is hosted on Render. If the free-tier service is sleeping, allow a short time for it to wake up. Demo sign-in, when enabled: username `admin`, password `documind-demo`. Deployment environment variables may override these defaults. Never use real or confidential documents in a public demo.


**DocuMind** is an enterprise-grade Retrieval-Augmented Generation (RAG) document intelligence assistant built with Python and Streamlit. Users can upload multiple PDF (`.pdf`) and Word (`.docx`) documents, ask natural-language questions, and receive **evidence-grounded answers with explicit document names and page citations**.

---

## Business Problem

Organizations across legal, healthcare, finance, HR, and engineering domains store critical policies, contracts, and technical procedures across hundreds of PDFs and Word documents. Manual searching across multi-page documents is slow, error-prone, and difficult to audit. Generic LLM chatbots without document grounding risk hallucinating facts or lacking verifiable references.

DocuMind solves this by combining **hybrid semantic + keyword retrieval** with **strictly grounded LLM generation**, ensuring every answer cites its exact source document and page number—or explicitly reports when supporting evidence is absent.

---

## Project Objectives

- Enable fast multi-document ingestion for both `.pdf` (including 100+ page files) and `.docx` documents.
- Preserve page-level provenance during text extraction and chunking.
- Combine dense vector similarity (**FAISS**) and lexical keyword matching (**BM25**) to maximize retrieval precision and recall.
- Enforce grounded answering with inline citations and inspectable source snippets.
- Support flexible LLM backends (**Google Gemini** cloud API or local **Ollama** inference).
- Provide real-time document management, index rebuilding, conversational memory, and system resource monitoring.

---

## Main Features

- **Multi-Format Document Ingestion**: Extracts text from `.pdf` files page-by-page using PyMuPDF (`fitz`) and from `.docx` paragraphs and tables using `python-docx`. Includes filename sanitization, file-size validation (100 MB limit), encrypted/corrupt PDF detection, and SHA-256 content-hash duplicate prevention.
- **Page-Aware Chunking**: Splits extracted text using `RecursiveCharacterTextSplitter` while tagging each `DocumentChunk` with `doc_id`, `doc_name`, `file_type`, `page_number` (or `None` for `.docx`), and `chunk_index`.
- **Hybrid Retrieval (FAISS + BM25)**: Merges L2-normalized semantic search via `faiss.IndexFlatIP` with `BM25Okapi` keyword scores using configurable weights (`SEMANTIC_WEIGHT=0.6`, `BM25_WEIGHT=0.4`), deduplicates by `chunk_id`, and filters by `SIMILARITY_THRESHOLD`.
- **Grounded Q&A & Source Citations**: Formats inline citations (`[Source: filename.pdf, Page: X]` or `[Source: filename.docx, Page: N/A (Word Document)]`), displays expandable evidence snippets in chat, and provides a dedicated **Source References** inspector showing hybrid, semantic, and keyword scores.
- **Honest Out-of-Scope Handling**: Returns a clear insufficient-evidence message when no retrieved chunks pass the relevance threshold.
- **Conversational Memory**: Maintains multi-turn `ConversationMemory` and augments short follow-up queries (10 words or fewer) with the prior user turn for context-aware retrieval.
- **Document Library & Index Management**: Supports document filtering during chat, per-document deletion (with automatic FAISS and BM25 index rebuilds), and full index rebuilding when chunking parameters change.
- **System Monitoring & Optional Auth**: Displays live CPU/RAM utilization (`psutil`), document/chunk counts, and retrieval/generation latency, with optional login gating (`AUTH_ENABLED=true`).

---

## Technology Stack

| Layer | Technology |
| :--- | :--- |
| **Frontend UI** | Streamlit |
| **Document Extraction** | PyMuPDF (`fitz`), `python-docx` |
| **Text Splitting** | `langchain-text-splitters` (`RecursiveCharacterTextSplitter`) |
| **Embeddings** | `sentence-transformers` (`all-MiniLM-L6-v2`, `BAAI/bge-small-en-v1.5`) |
| **Vector Database** | FAISS (`faiss-cpu`, `IndexFlatIP`) |
| **Keyword Retrieval** | `rank-bm25` (`BM25Okapi`) |
| **LLM Providers** | Google Gemini (`google-genai`), Local Ollama (`requests`) |
| **Telemetry & Config** | `psutil`, `python-dotenv` |
| **Testing & Containers** | `pytest`, Docker, Docker Compose |

---

## System Architecture

```text
+-------------------------------------------------------------------+
|                     Streamlit UI (app.py)                         |
|  Dashboard | Upload | Library | AI Chat | Sources | Monitoring    |
+---------------------------------+---------------------------------+
                                  |
         +------------------------+------------------------+
         v                                                 v
+-------------------------+                     +--------------------+
|   DocumentProcessor     |                     |    RAGPipeline     |
|  - validate & SHA-256   |                     |  - memory query    |
|  - load_document()      |                     |  - HybridRetriever |
|  - chunk_pages()        |                     |  - format_context  |
|  - rebuild / delete     |                     |  - LLMProvider     |
+------------+------------+                     |  - build_citations |
             |                                  +---------+----------+
             v                                            |
+---------------------------------------------------------v----------+
|                 Persistence & Retrieval Layer                      |
|  - FaissVectorStore (storage/indexes/documind.faiss, chunks.json)  |
|  - BM25KeywordRetriever (in-memory BM25Okapi synced with chunks)   |
|  - Document Registry (storage/metadata/documents.json)             |
|  - Uploaded Files (storage/uploads/)                               |
+--------------------------------------------------------------------+
```

See [docs/architecture.md](docs/architecture.md) for a module-by-module breakdown.

---

## Document Ingestion Workflow

1. **Validation & Deduplication**: `validate_file` sanitizes the filename, checks extension (`.pdf` or `.docx`), verifies non-empty content under `MAX_FILE_SIZE_MB`, and `compute_file_hash` detects identical SHA-256 uploads.
2. **Text Extraction**:
   - PDFs are read page-by-page via PyMuPDF (`extract_pdf`), rejecting encrypted or image-only PDFs with no extractable text.
   - Word documents are extracted from paragraphs and tables via `python-docx` (`extract_docx`).
3. **Text Cleaning & Page-Aware Chunking**: `clean_text` removes control characters and normalizes whitespace; `chunk_pages` splits each page into overlapping chunks (`CHUNK_SIZE=800`, `CHUNK_OVERLAP=150`).
4. **Embedding & Indexing**: `EmbeddingService` encodes chunks into L2-normalized `float32` vectors, `FaissVectorStore` stores them in `IndexFlatIP` and persists `documind.faiss` and `chunks.json`, `BM25KeywordRetriever` rebuilds its tokenized index, and `documents.json` records document metadata.

---

## RAG Workflow

1. **Query Contextualization**: `ConversationMemory.build_retrieval_query` combines short follow-up questions with the previous user question.
2. **Hybrid Retrieval**: `HybridRetriever.retrieve` queries both FAISS and BM25 (optionally filtered by selected `doc_ids`).
3. **Threshold Check**: If no chunks meet `SIMILARITY_THRESHOLD`, `RAGPipeline` immediately returns the insufficient-evidence response without invoking the LLM.
4. **Grounded Generation**: Retrieved chunks are formatted with explicit document and page headers (`format_context_for_prompt`) alongside recent conversation history and passed to `LLMProvider` (Gemini or Ollama) with a strict grounding system prompt.
5. **Citation Extraction**: `build_citations` returns deduplicated `Citation` objects with hybrid, semantic, and keyword scores.

---

## FAISS and BM25 Hybrid Retrieval Explanation

- **Semantic Search (`FaissVectorStore`)**: Uses `SentenceTransformer` embeddings normalized to unit length (`normalize_embeddings=True`) with `faiss.IndexFlatIP`, making inner-product scores equivalent to cosine similarity. For `BAAI/bge*` models, query texts automatically receive the recommended BGE search prefix.
- **Keyword Search (`BM25KeywordRetriever`)**: Tokenizes chunk text (`\b\w+\b`, lowercased) and scores queries with `BM25Okapi`, normalized by the query's maximum raw BM25 score into `[0, 1]`.
- **Fusion & Filtering (`HybridRetriever`)**: Candidate results (`max(top_k * 2, 10)` from each retriever) are merged by `chunk_id` and scored as:
  $$\text{hybrid\_score} = w_{\text{semantic}} \cdot s_{\text{semantic}} + w_{\text{bm25}} \cdot s_{\text{bm25}}$$
  Chunks passing `hybrid_score >= threshold` or `semantic_score >= threshold` are sorted descending and truncated to `top_k`.

---

## Source Citation Functionality

- Every chunk carries `doc_name` and `page_number` (`int` for PDFs, `None` for `.docx`).
- `Citation.format_label()` produces `[Source: <doc_name>, Page: <page_number>]` for PDFs and `[Source: <doc_name>, Page: N/A (Word Document)]` for Word documents.
- In **AI Chat Assistant**, each assistant message includes an expandable **View Source Citation(s)** panel showing the formatted citation label, hybrid score, and extracted snippet.
- The **Source References** page displays detailed **Hybrid**, **Semantic (FAISS)**, and **Keyword (BM25)** metrics alongside the full snippet for the most recent answer.

---

## Installation Instructions

### Prerequisites
- Python 3.12+
- `uv` (recommended) or `pip`
- A Google Gemini API key **or** a running local [Ollama](https://ollama.com/) instance

### Local Setup

```bash
git clone https://github.com/shaik17malik/Documind.git
cd Documind

# Create and activate a virtual environment
uv venv .venv --python 3.12
# Windows:
.venv\Scripts\activate
# Linux/macOS:
# source .venv/bin/activate

# Install dependencies
uv pip install -r requirements.txt
```

*(Alternatively, with standard `pip`: `python -m venv .venv`, activate it, and run `pip install -r requirements.txt`.)*

---

## Environment Variable Setup

Copy `.env.example` to `.env` and fill in your configuration:

```bash
# Windows:
copy .env.example .env
# Linux/macOS:
# cp .env.example .env
```

| Variable | Default | Description |
| :--- | :--- | :--- |
| `LLM_PROVIDER` | `gemini` | Active LLM backend (`gemini` or `ollama`) |
| `GEMINI_API_KEY` | `your_gemini_api_key_here` | Google Gemini API key (required when `LLM_PROVIDER=gemini`) |
| `GEMINI_MODEL` | `gemini-2.5-flash` | Gemini model identifier |
| `OLLAMA_BASE_URL` | `http://localhost:11434` | Ollama server base URL |
| `OLLAMA_MODEL` | `llama3.2` | Ollama model tag |
| `EMBEDDING_MODEL` | `all-MiniLM-L6-v2` | Sentence-Transformer model (`all-MiniLM-L6-v2` or `BAAI/bge-small-en-v1.5`) |
| `CHUNK_SIZE` | `800` | Character length per chunk |
| `CHUNK_OVERLAP` | `150` | Character overlap between adjacent chunks |
| `TOP_K` | `5` | Maximum retrieved chunks per query |
| `SIMILARITY_THRESHOLD` | `0.25` | Minimum relevance threshold |
| `SEMANTIC_WEIGHT` | `0.6` | Weight for FAISS semantic score |
| `BM25_WEIGHT` | `0.4` | Weight for BM25 keyword score |
| `AUTH_ENABLED` | `false` | Enable demo login gate (`true` / `false`) |
| `DEMO_USERNAME` | `admin` | Username when `AUTH_ENABLED=true` |
| `DEMO_PASSWORD` | `documind-demo` | Password when `AUTH_ENABLED=true` (change in `.env`) |

> **Security Note:** Never commit `.env` or real API keys. Only `.env.example` belongs in version control.

---

## How to Run the Application

1. *(Optional)* Generate synthetic demo documents in `sample_docs/`:
   ```bash
   python scripts/create_sample_docs.py
   ```
2. Start the Streamlit server:
   ```bash
   streamlit run app.py
   ```
3. Open `http://localhost:8501` in your browser.

---

## How to Upload Documents

1. Navigate to **Upload Documents** from the sidebar or Dashboard quick actions.
2. Select one or more `.pdf` or `.docx` files (up to 100 MB each; synthetic demo files are available in `sample_docs/`).
3. Click **Process & Index Uploaded Files** to extract text, generate embeddings, and persist the FAISS and BM25 indexes.
4. Manage indexed files or rebuild the full index anytime from **Document Library**.

---

## Example Questions

Using the bundled synthetic documents in `sample_docs/` (`sample_employee_policy.pdf`, `sample_vendor_contract.pdf`, `sample_it_security.docx`):

- *"How many days of paid annual leave do employees receive, and how many days can be carried over?"*
- *"What are the hybrid remote work eligibility rules and core collaboration hours?"*
- *"What are the invoice payment terms and confidentiality duration in the vendor contract?"*
- *"What security controls are mandatory for corporate laptops and cloud/VPN accounts?"*
- *"What is the recipe for chocolate cake?"* *(Demonstrates honest out-of-scope rejection when no document evidence matches.)*

---

## Screenshots

*Screenshot placeholders — capture screenshots from a live session and place them under `docs/images/` if desired:*

- `[Placeholder: Dashboard Overview]` — Metrics cards, processing status, and quick-action navigation.
- `[Placeholder: Upload & Document Library]` — Multi-file ingestion progress and document management controls.
- `[Placeholder: AI Chat Assistant with Citations]` — Grounded response with expandable source evidence snippets.
- `[Placeholder: Source References & System Monitoring]` — Hybrid/FAISS/BM25 score breakdown and CPU/RAM telemetry.

---

## Testing

The automated test suite in `tests/test_documind.py` covers:
- Single, multi-file, and 105-page PDF ingestion
- `.docx` extraction preserving `page_number=None`
- Duplicate content rejection, unsupported file rejection, empty files, and corrupt PDFs
- Hybrid retrieval, grounded citation generation (with mocked `LLMProvider`), and out-of-scope rejection
- Index persistence across reload and document deletion

Run tests with:

```bash
pytest tests/ -v
```

---

## Docker Instructions

Build and run with Docker:

```bash
docker build -t documind .
docker run -p 8501:8501 --env-file .env -v ${PWD}/storage:/app/storage documind
```

Or run with Docker Compose:

```bash
docker compose up --build -d
```

To stop the Compose stack:

```bash
docker compose down
```

---

## Deployment Instructions

1. Provision a Linux host (for example, an Ubuntu VM with at least 2 vCPU / 4 GB RAM for `sentence-transformers` and `faiss-cpu`) with Docker and Docker Compose installed.
2. Clone the repository:
   ```bash
   git clone https://github.com/shaik17malik/Documind.git
   cd Documind
   ```
3. Create `.env` from `.env.example` and configure `GEMINI_API_KEY` (or point `OLLAMA_BASE_URL` to an accessible Ollama service) and set `AUTH_ENABLED=true` with a strong `DEMO_PASSWORD` if exposing publicly.
4. Launch the container:
   ```bash
   docker compose up --build -d
   ```
5. Place a reverse proxy (such as Nginx or Caddy with TLS) in front of port `8501`, and back up the mounted `storage/` directory (`storage/uploads`, `storage/indexes`, `storage/metadata`) as needed.

---

## Limitations

- **Scanned / Image-Only PDFs**: OCR (such as Tesseract) is not integrated; PDFs without an embedded text layer raise an extraction error.
- **Word Document Pagination**: `.docx` XML does not encode fixed rendered page numbers, so Word citations report `Page: N/A (Word Document)`.
- **Single-Node Local Storage**: Indexes (`documind.faiss`, `chunks.json`) and metadata (`documents.json`) are stored locally on disk rather than in a distributed database.
- **First-Run Model Download**: The configured `sentence-transformers` embedding model must be downloaded (or pre-cached) on first execution.

---

## Future Enhancements

- OCR fallback pipeline (e.g., Tesseract / vision extraction) for scanned PDFs.
- Cross-encoder reranking stage after hybrid FAISS + BM25 retrieval.
- Multi-user workspace isolation backed by a relational/vector database.
- Streaming LLM token output in the Streamlit chat interface.
- Automated CI workflow (GitHub Actions) running compilation and unit tests on push.
