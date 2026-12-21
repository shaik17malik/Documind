import sys
from pathlib import Path
from unittest.mock import MagicMock

import fitz
import pytest
from docx import Document as DocxDocument

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from core.chunking import chunk_pages
from core.document_loader import DocumentLoadError, load_document, validate_file
from core.document_processor import DocumentProcessor
from core.embeddings import EmbeddingService
from core.hybrid_retriever import HybridRetriever
from core.keyword_retriever import BM25KeywordRetriever
from core.llm_provider import LLMProvider
from core.memory import ConversationMemory
from core.rag_pipeline import INSUFFICIENT_EVIDENCE_MSG, RAGPipeline
from core.vector_store import FaissVectorStore


def _make_pdf_bytes(pages_text: list[str]) -> bytes:
    doc = fitz.open()
    for txt in pages_text:
        page = doc.new_page()
        page.insert_text((50, 72), txt)
    data = doc.tobytes()
    doc.close()
    return data


def _make_docx_bytes(paragraphs: list[str]) -> bytes:
    import io

    doc = DocxDocument()
    for p in paragraphs:
        doc.add_paragraph(p)
    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue()


@pytest.fixture(scope="module")
def embedding_service():
    return EmbeddingService("all-MiniLM-L6-v2")


@pytest.fixture
def isolated_processor(tmp_path, embedding_service):
    vs = FaissVectorStore(index_dir=tmp_path / "idx", metadata_dir=tmp_path / "meta")
    kw = BM25KeywordRetriever()
    proc = DocumentProcessor(
        vector_store=vs,
        embedding_service=embedding_service,
        keyword_retriever=kw,
        uploads_dir=tmp_path / "uploads",
        metadata_dir=tmp_path / "meta",
    )
    return proc, vs, kw, tmp_path


def test_upload_single_and_multiple_pdfs_and_100_plus_pages(isolated_processor):
    proc, vs, _, _ = isolated_processor
    pdf1 = _make_pdf_bytes(["Annual leave is 22 days per year.", "Remote work is 3 days per week."])
    r1 = proc.ingest_file("policy.pdf", pdf1)
    assert r1["total_pages"] == 2
    assert r1["chunk_count"] >= 2

    # 105-page PDF
    large_pages = [f"Page {i} content about enterprise compliance and audit." for i in range(1, 106)]
    large_pdf = _make_pdf_bytes(large_pages)
    r2 = proc.ingest_file("large_manual.pdf", large_pdf)
    assert r2["total_pages"] == 105
    assert vs.total_chunks >= 107


def test_upload_docx_preserves_none_page(isolated_processor):
    proc, vs, _, _ = isolated_processor
    docx_bytes = _make_docx_bytes(["Multi-factor authentication is mandatory for VPN access."])
    rec = proc.ingest_file("security.docx", docx_bytes)
    assert rec["total_pages"] is None
    assert any(c.page_number is None and c.doc_name == "security.docx" for c in vs.chunks)


def test_duplicate_and_invalid_files(isolated_processor):
    proc, _, _, _ = isolated_processor
    pdf_bytes = _make_pdf_bytes(["Unique contract clause."])
    proc.ingest_file("contract.pdf", pdf_bytes)

    with pytest.raises(DocumentLoadError, match="Duplicate"):
        proc.ingest_file("contract_copy.pdf", pdf_bytes)

    with pytest.raises(DocumentLoadError, match="Unsupported"):
        validate_file("malware.exe", b"1234")

    with pytest.raises(DocumentLoadError, match="empty"):
        validate_file("empty.pdf", b"")

    with pytest.raises(DocumentLoadError, match="Could not open PDF"):
        proc.ingest_file("corrupt.pdf", b"not-a-real-pdf")


def test_hybrid_retrieval_rag_citations_and_followup(isolated_processor, embedding_service):
    proc, vs, kw, tmp_path = isolated_processor
    pdf_bytes = _make_pdf_bytes([
        "Employees receive 22 days of paid annual leave.",
        "Invoices are payable within Net 30 days.",
    ])
    proc.ingest_file("hr_policy.pdf", pdf_bytes)

    retriever = HybridRetriever(vs, embedding_service, kw)
    results = retriever.retrieve("annual leave days", top_k=3, threshold=0.1)
    assert len(results) >= 1
    assert results[0].chunk.doc_name == "hr_policy.pdf"
    assert results[0].chunk.page_number == 1

    mock_llm = MagicMock(spec=LLMProvider)
    mock_llm.generate.return_value = "Employees receive 22 days of paid annual leave [Source: hr_policy.pdf, Page: 1]."

    pipeline = RAGPipeline(retriever, mock_llm)
    memory = ConversationMemory()
    resp = pipeline.answer_question("How many days of annual leave?", memory=memory, threshold=0.1)
    assert "[Source: hr_policy.pdf, Page: 1]" in resp.answer
    assert len(resp.citations) >= 1

    # Out-of-scope question with high threshold
    oos_resp = pipeline.answer_question("What is the recipe for chocolate cake?", threshold=0.95)
    assert oos_resp.answer == INSUFFICIENT_EVIDENCE_MSG


def test_delete_document_and_persistence(isolated_processor, embedding_service):
    proc, vs, kw, tmp_path = isolated_processor
    pdf_bytes = _make_pdf_bytes(["Confidential project alpha details."])
    rec = proc.ingest_file("alpha.pdf", pdf_bytes)
    assert vs.total_chunks >= 1

    # Verify persistence across restart
    vs_reloaded = FaissVectorStore(index_dir=tmp_path / "idx", metadata_dir=tmp_path / "meta")
    assert vs_reloaded.total_chunks == vs.total_chunks

    # Delete and verify removal
    deleted = proc.delete_document(rec["doc_id"])
    assert deleted is True
    assert vs.total_chunks == 0


def test_activity_logging_and_access_tracking(isolated_processor):
    proc, _, _, _ = isolated_processor
    pdf_bytes = _make_pdf_bytes(["Enterprise knowledge base telemetry test."])
    rec = proc.ingest_file("telemetry.pdf", pdf_bytes)
    assert rec["access_count"] == 0

    proc.record_document_access(["telemetry.pdf"])
    docs = proc.list_documents()
    assert docs[0]["access_count"] == 1

    chunks = proc.get_document_chunks(rec["doc_id"], limit=5)
    assert len(chunks) >= 1

    proc.activity_logger.log_event("question", "Asked: telemetry", "1 citation", doc_name="telemetry.pdf")
    assert proc.activity_logger.get_total_questions() == 1
    events = proc.activity_logger.get_events(limit=5)
    assert any(e["event_type"] == "indexed" for e in events)
    assert any(e["event_type"] == "question" for e in events)
