import html
from datetime import datetime
import streamlit as st


def _open_page(page: str) -> None:
    st.session_state["current_page"] = page
    st.rerun()


def _format_size(size_bytes: int) -> str:
    size = float(size_bytes or 0)
    if size <= 0: return "0 B"
    if size >= 1024 ** 3: return f"{size / (1024 ** 3):.1f} GB"
    if size >= 1024 ** 2: return f"{size / (1024 ** 2):.1f} MB"
    return f"{max(1, round(size / 1024))} KB"


def _format_date(value: str) -> str:
    if not value: return "—"
    try: return datetime.fromisoformat(str(value).replace("Z", "+00:00")).strftime("%b %d, %Y")
    except (TypeError, ValueError): return "—"


def _doc_icon(file_type: str) -> str:
    return {"pdf": "📕", "docx": "📘", "doc": "📘"}.get(str(file_type).lower(), "📄")


def _render_document_rows(rows: list[dict]) -> None:
    if not rows:
        st.markdown("""<div style="padding:1.8rem .8rem;text-align:center">
        <div style="font-size:1.8rem;margin-bottom:.5rem">📁</div>
        <div class="dm-doc-title">Your document library is empty</div>
        <div class="dm-muted">Upload a PDF or Word file to make it searchable with DocuMind.</div></div>""", unsafe_allow_html=True)
        return
    heads=st.columns([4.2,.8,1.15,.9,1.35])
    for col,label in zip(heads,["DOCUMENT","TYPE","STATUS","SIZE","UPDATED"]):
        col.markdown(f"<div class='dm-muted' style='font-weight:800;letter-spacing:.06em'>{label}</div>",unsafe_allow_html=True)
    st.markdown("<div class='dm-table-rule'></div>",unsafe_allow_html=True)
    for i,doc in enumerate(rows):
        name=html.escape(str(doc.get("doc_name","Untitled document")))
        typ=str(doc.get("file_type","file")).lower()
        status=str(doc.get("status","Added")).lower()
        cols=st.columns([4.2,.8,1.15,.9,1.35])
        with cols[0]:
            st.markdown(f"""<div style="display:flex;align-items:center;gap:10px;padding:.38rem 0">
            <div class="dm-file-icon">{_doc_icon(typ)}</div><div style="min-width:0">
            <div class="dm-doc-title">{name}</div><div class="dm-muted">{int(doc.get('chunk_count',0) or 0)} searchable chunks</div></div></div>""",unsafe_allow_html=True)
        cols[1].markdown(f"<div class='dm-table-cell'><span class='dm-type-pill'>{html.escape(typ.upper())}</span></div>",unsafe_allow_html=True)
        cls="dm-status-good" if status=="indexed" else "dm-status-pending"
        label="Indexed" if status=="indexed" else "Processing"
        cols[2].markdown(f"<div class='dm-table-cell'><span class='{cls}'>● {label}</span></div>",unsafe_allow_html=True)
        cols[3].markdown(f"<div class='dm-table-cell'>{_format_size(doc.get('size_bytes',0))}</div>",unsafe_allow_html=True)
        cols[4].markdown(f"<div class='dm-table-cell'>{_format_date(doc.get('uploaded_at',''))}</div>",unsafe_allow_html=True)
        if i<len(rows)-1: st.markdown("<div class='dm-table-rule'></div>",unsafe_allow_html=True)


def render_dashboard(documents: list, total_chunks: int, total_questions: int, last_status: str) -> None:
    indexed=[x for x in documents if str(x.get("status","")).lower()=="indexed"]
    pending=[x for x in documents if str(x.get("status","")).lower()!="indexed"]
    formats=len({str(x.get("file_type","")).lower() for x in documents if x.get("file_type")})
    health=round(len(indexed)*100/len(documents)) if documents else 0
    st.markdown("""<div class="dm-page-header"><div class="dm-eyebrow">DOCUMIND WORKSPACE</div>
    <h1>Overview</h1><p>Manage your documents, explore your knowledge base, and get answers grounded in your files.</p></div>""",unsafe_allow_html=True)

    cards=st.columns(4,gap="medium")
    cards[0].metric("Total documents",f"{len(documents):,}","Files in your workspace")
    cards[1].metric("Indexed documents",f"{len(indexed):,}","Ready for AI search")
    cards[2].metric("Knowledge chunks",f"{int(total_chunks):,}","Searchable text segments")
    cards[3].metric("Questions asked",f"{int(total_questions):,}","This session")

    left,right=st.columns([2.05,1],gap="medium")
    with left:
        with st.container(border=True):
            c1,c2=st.columns([3,1],vertical_alignment="center")
            with c1:
                st.markdown('<div class="dm-section-title">Recent documents</div><div class="dm-muted">Your latest uploads and indexing status</div>',unsafe_allow_html=True)
            with c2:
                st.button("View all  →",key="dm_view_all_docs",use_container_width=True,on_click=lambda:_open_page("Document Library"))
            query=str(st.session_state.get("global_search","")).strip().lower()
            recent=sorted(documents,key=lambda x:str(x.get("uploaded_at","")),reverse=True)
            if query: recent=[x for x in recent if query in str(x.get("doc_name","")).lower() or query in str(x.get("file_type","")).lower()]
            st.markdown(f"<div class='dm-muted' style='margin:.55rem 0 .4rem'>{len(recent)} document(s) found</div>",unsafe_allow_html=True)
            _render_document_rows(recent[:8])
            if not documents:
                st.button("＋  Upload your first document",key="dm_empty_upload",type="primary",use_container_width=True,on_click=lambda:_open_page("Upload Documents"))
    with right:
        with st.container(border=True):
            st.markdown('<div class="dm-section-title">Knowledge health</div>',unsafe_allow_html=True)
            if documents:
                st.markdown(f"""<div class="dm-health-ring-wrap"><div class="dm-health-ring" style="--health:{health*3.6}deg"><div><strong>{health}%</strong><span>Indexed</span></div></div>
                <div class="dm-health-legend"><div><i class="dm-dot-green"></i><span>Indexed</span><b>{len(indexed)}</b></div>
                <div><i class="dm-dot-amber"></i><span>Needs review</span><b>{len(pending)}</b></div></div></div>""",unsafe_allow_html=True)
                st.caption(f"{len(indexed)} of {len(documents)} documents are ready for AI retrieval.")
            else:
                st.markdown('<div class="dm-muted" style="padding:.7rem 0">Your knowledge health appears here after your first upload.</div>',unsafe_allow_html=True)
        with st.container(border=True):
            st.markdown('<div class="dm-section-title">Quick actions</div><div class="dm-muted">Jump straight into your workspace.</div>',unsafe_allow_html=True)
            st.button("＋  Upload documents",key="dm_quick_upload",type="primary",use_container_width=True,on_click=lambda:_open_page("Upload Documents"))
            st.button("✦  Ask your documents",key="dm_quick_chat",use_container_width=True,on_click=lambda:_open_page("AI Chat Assistant"))
            st.button("▤  Browse document vault",key="dm_quick_library",use_container_width=True,on_click=lambda:_open_page("Document Library"))
        with st.container(border=True):
            st.markdown('<div class="dm-section-title">Workspace activity</div>',unsafe_allow_html=True)
            st.markdown(f"""<div class="dm-activity-item"><div class="dm-activity-dot"></div><div><div class="dm-doc-title">Latest status</div><div class="dm-muted">{html.escape(str(last_status))}</div></div></div>
            <div class="dm-activity-item"><div class="dm-activity-dot dm-activity-blue"></div><div><div class="dm-doc-title">AI questions</div><div class="dm-muted">{int(total_questions)} questions asked this session</div></div></div>
            <div class="dm-activity-item"><div class="dm-activity-dot dm-activity-violet"></div><div><div class="dm-doc-title">File formats</div><div class="dm-muted">{formats} document format(s) in your workspace</div></div></div>""",unsafe_allow_html=True)
