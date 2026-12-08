from pathlib import Path

import streamlit as st

from config import DOCUMENT_DIR, SAMPLE_DOCUMENT_DIR
from integrations import database
from rag.vector_store import CampusVectorStore
from frontend.components import icon, page_header, status_chip


def render(api) -> None:
    st.warning("SAMPLE DOCUMENTS – FOR DEMONSTRATION ONLY. These AI-generated PDFs are not official college policies.")
    st.markdown(
        page_header("Knowledge Library", "Manage the documents behind every verified answer", "Document workspace"),
        unsafe_allow_html=True,
    )

    uploaded = st.file_uploader(
        "Upload campus PDF",
        type=["pdf"],
        accept_multiple_files=True,
        label_visibility="collapsed",
    )
    st.markdown(
        '<div class="upload-zone"><div><div class="upload-icon">' + icon("upload", 20) +
        '</div><h3>Upload campus documents</h3><p>PDF files · drag and drop or browse</p></div></div>',
        unsafe_allow_html=True,
    )
    if uploaded:
        for file in uploaded:
            target = DOCUMENT_DIR / file.name
            if target.exists():
                st.error(f"{file.name} already exists in the upload folder. Rename the file to avoid overwriting it.")
                continue
            target.write_bytes(file.getbuffer())
            try:
                result = CampusVectorStore().index_pdf(target)
                st.toast(f"Indexed {file.name}: {result['chunk_count']} chunks")
            except Exception as error:
                st.error(f"Could not index {file.name}: {error}")

    toolbar_left, toolbar_right = st.columns([4, 1])
    with toolbar_left:
        search = st.text_input("Search documents", placeholder="Search document name", label_visibility="collapsed")
    with toolbar_right:
        if st.button("Re-index library", use_container_width=True):
            try:
                store = CampusVectorStore()
                paths = sorted(DOCUMENT_DIR.glob("*.pdf")) + sorted(SAMPLE_DOCUMENT_DIR.rglob("*.pdf"))
                progress = st.progress(0)
                results = []
                for index, path in enumerate(paths, start=1):
                    is_sample = path.resolve().is_relative_to(SAMPLE_DOCUMENT_DIR.resolve())
                    category = path.parent.name
                    results.append(store.index_pdf(path, category=category, is_sample=is_sample))
                    progress.progress(index / max(1, len(paths)))
                st.toast(f"Re-indexed {len(results)} documents")
            except Exception as error:
                st.error(f"Re-index failed: {error}")

    documents = api.list_documents()
    if search:
        documents = [doc for doc in documents if search.lower() in doc["filename"].lower()]

    st.markdown(
        '<div class="document-table"><div class="document-head">'
        '<span>Document</span><span>Pages</span><span>Chunks</span><span>Status</span><span></span></div>',
        unsafe_allow_html=True,
    )
    if not documents:
        st.markdown(
            '<div class="empty-state" style="min-height:220px"><div><div class="empty-state-icon">' +
            icon("file", 21) + '</div><h3>No documents indexed</h3>'
            '<p>Upload a PDF to create the first knowledge source.</p></div></div>',
            unsafe_allow_html=True,
        )
    else:
        for doc in documents:
            path = Path(doc["stored_path"])
            is_sample = path.resolve().is_relative_to(SAMPLE_DOCUMENT_DIR.resolve())
            category = path.parent.name.replace("_", " ").title()
            st.markdown(
                '<div class="document-row">'
                '<div class="document-name-cell"><div class="doc-icon">' + icon("file", 16) +
                '</div><div class="doc-copy">' +
                f'<strong>{doc["filename"]}</strong><span>{category} · {doc["upload_timestamp"][:10]}'
                f'{" · SAMPLE" if is_sample else ""}</span></div></div>'
                f'<span>{doc.get("page_count") or "—"}</span>'
                f'<span>{doc.get("chunk_count") or "—"}</span>'
                '<span>' + status_chip("Indexed" if doc.get("chunk_count") else "Missing", "success" if doc.get("chunk_count") else "warning") + '</span>'
                '</div>',
                unsafe_allow_html=True,
            )
            c1, c2, c3 = st.columns([4, 1, 1])
            with c1:
                if path.exists():
                    st.download_button(
                        "View / download PDF",
                        data=path.read_bytes(),
                        file_name=path.name,
                        mime="application/pdf",
                        key=f"view-{doc['document_id']}",
                    )
                else:
                    st.caption("PDF file is missing from storage.")
            with c2:
                if st.button("Re-index", key=f"reindex-{doc['document_id']}", use_container_width=True):
                    try:
                        result = CampusVectorStore().index_pdf(
                            doc["stored_path"],
                            category=category.lower().replace(" ", "_"),
                            is_sample=is_sample,
                        )
                        st.toast(f"Re-indexed {result['filename']}")
                    except Exception as error:
                        st.error(f"Re-index failed: {error}")
            with c3:
                if st.button("Delete", key=f"delete-{doc['document_id']}", use_container_width=True):
                    st.session_state[f"confirm-delete-{doc['document_id']}"] = True
            if st.session_state.get(f"confirm-delete-{doc['document_id']}", False):
                st.warning(f"Delete {doc['filename']} from the knowledge library?")
                confirm_col, cancel_col = st.columns(2)
                with confirm_col:
                    if st.button("Confirm delete", key=f"confirm-{doc['document_id']}"):
                        CampusVectorStore().delete_document(doc["document_id"])
                        if is_sample and path.exists():
                            path.unlink()
                        st.session_state[f"confirm-delete-{doc['document_id']}"] = False
                        st.toast(f"Removed {doc['filename']}")
                        st.rerun()
                with cancel_col:
                    if st.button("Cancel", key=f"cancel-{doc['document_id']}"):
                        st.session_state[f"confirm-delete-{doc['document_id']}"] = False
                        st.rerun()
    st.markdown("</div>", unsafe_allow_html=True)
