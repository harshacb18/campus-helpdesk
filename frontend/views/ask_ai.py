from html import escape

import streamlit as st

from integrations.llm import create_langchain_groq_llm
from integrations.policy_conflict import review_conflict
from rag.retriever import CampusRetriever
from frontend.chat_state import take_pending_message
from frontend.components import icon, page_header


def _answer_with_context(question: str, evidence: list[dict]) -> str:
    if not evidence:
        return (
            "No verified campus documents are currently indexed for this enquiry. "
            "Please add a relevant PDF to the Knowledge Library or refine the question."
        )
    context = "\n\n".join(
        f"[Document: {item['document_name']} | Page {item['page_number']}]\n{item['text']}"
        for item in evidence
    )
    prompt = (
        "Answer the student's question using only the provided campus documents. "
        "State that the evidence is insufficient if the context does not support an answer. "
        "Keep the response clear and concise.\n\n"
        f"CAMPUS DOCUMENTS:\n{context}\n\nSTUDENT QUESTION:\n{question}"
    )
    try:
        llm = create_langchain_groq_llm(temperature=0)
        return str(llm.invoke(prompt).content)
    except Exception as error:
        return f"The retrieved evidence is shown, but response generation is unavailable: {error}"


def render(api) -> None:
    st.markdown(
        page_header("Ask Campus AI", "Verified answers grounded in institutional knowledge", "RAG workspace"),
        unsafe_allow_html=True,
    )

    chat_col, evidence_col = st.columns([3.1, 1.2])
    with chat_col:
        st.markdown('<div class="chat-workspace">', unsafe_allow_html=True)
        st.markdown(
            '<div class="chat-top"><div class="chat-title"><span class="chat-title-icon">' +
            icon("sparkles", 15) + '</span>Campus enquiry</div><span class="status-chip success">Verified mode</span></div>',
            unsafe_allow_html=True,
        )
        if st.session_state.messages and st.button("Clear conversation", key="clear-conversation"):
            st.session_state.messages = []
            st.session_state.latest_evidence = []
            st.rerun()
        st.markdown('<div class="chat-body">', unsafe_allow_html=True)

        if not st.session_state.messages:
            st.markdown(
                '<h3 style="font-family:Manrope,sans-serif;font-size:20px;margin:.25rem 0;color:#10182f">'
                'What can I help you understand?</h3>'
                '<p style="font-size:11.5px;color:#8d95a8">Ask a campus question. Answers are grounded in indexed documents.</p>',
                unsafe_allow_html=True,
            )
            prompts = [
                ("Policy clarification", "What is the official attendance policy?"),
                ("Academic deadline", "When does semester examination registration close?"),
                ("Campus services", "How do I access student support services?"),
                ("Document guidance", "Which documents are required for admission?"),
            ]
            cols = st.columns(2)
            for col, (title, prompt) in zip(cols * 2, prompts):
                with col:
                    if st.button(f"{title}\n{prompt}", key=f"prompt-{title}", use_container_width=True):
                        st.session_state.messages.append({"role": "user", "content": prompt, "category": ""})
                        st.rerun()
        else:
            for message in st.session_state.messages:
                if message["role"] == "user":
                    st.markdown(
                        f'<div style="display:flex;justify-content:flex-end;margin:.5rem 0">'
                        f'<div style="max-width:72%;background:#eef1ff;border-radius:12px 12px 3px 12px;padding:.72rem .85rem;font-size:12px">'
                        f'{escape(message["content"])}</div></div>',
                        unsafe_allow_html=True,
                    )
                else:
                    st.markdown(
                        f'<div style="display:flex;gap:.55rem;margin:.8rem 0">'
                        f'<div style="width:30px;height:30px;border-radius:9px;background:#10182f;color:white;display:grid;place-items:center">'
                        f'{icon("sparkles", 14)}</div>'
                        f'<div style="max-width:82%;font-size:12px;line-height:1.68;color:#535d73">{escape(message["content"])}</div></div>',
                        unsafe_allow_html=True,
                    )
        st.markdown("</div>", unsafe_allow_html=True)

        with st.form("chat_submit", clear_on_submit=True):
            c1, c2 = st.columns([5, 0.7])
            with c1:
                question = st.text_input(
                    "Message",
                    placeholder="Ask a follow-up...",
                    label_visibility="collapsed",
                )
            with c2:
                submitted = st.form_submit_button("Send", use_container_width=True)

        st.markdown("</div>", unsafe_allow_html=True)

    evidence = []
    with evidence_col:
        st.markdown(
            '<div class="chat-evidence"><div class="evidence-title">Verified from Campus Documents</div>',
            unsafe_allow_html=True,
        )
        evidence = st.session_state.get("latest_evidence", [])
        if evidence:
            for item in evidence:
                st.markdown(
                    '<div class="evidence-card">'
                    '<div class="evidence-card-top">'
                    f'<span class="document-name">{escape(item["document_name"])}</span>'
                    '<span class="verified">VERIFIED</span></div>'
                    f'<p>{escape(item["text"][:280])}{"..." if len(item["text"]) > 280 else ""}</p>'
                    f'<span class="page-ref">Page {item["page_number"]}</span>'
                    '</div>',
                    unsafe_allow_html=True,
                )
        else:
            st.markdown(
                '<div class="evidence-card"><span class="page-ref">No evidence retrieved yet</span>'
                '<p>Source passages will appear here after a question is processed.</p></div>',
                unsafe_allow_html=True,
            )
        st.markdown("</div>", unsafe_allow_html=True)

    pending_message = take_pending_message(
        st.session_state.messages,
        question if submitted else "",
    )

    if pending_message:
        pending = pending_message["content"]
        with st.status("Processing enquiry", expanded=False) as status:
            with st.spinner("Understanding enquiry"):
                category = "general"
            retriever = CampusRetriever()
            with st.spinner("Searching indexed campus documents"):
                evidence = retriever.retrieve(pending, category=category, top_k=5)
            sample_circulars = [
                item for item in evidence
                if item["document_name"] == "sample_conflicting_circulars.pdf"
            ]
            if sample_circulars:
                evidence = retriever.vector_store.search(
                    pending,
                    top_k=max(1, retriever.vector_store.collection.count()),
                )
                sample_circulars = [
                    item for item in evidence
                    if item["document_name"] == "sample_conflicting_circulars.pdf"
                ]
                with st.spinner("Policy specialist comparing retrieved circulars"):
                    conflict = review_conflict(pending, sample_circulars)
            else:
                conflict = {}
            if conflict.get("conflict_detected"):
                evidence = conflict["evidence"]
                answer = (
                    f"{conflict['specialist_findings']} "
                    "This conflict is unresolved and has been escalated to the Human Approval Center."
                )
            else:
                with st.spinner("Generating a response from retrieved evidence"):
                    answer = _answer_with_context(pending, evidence)
            status.update(label="Response prepared", state="complete")
        st.session_state.latest_evidence = evidence
        st.session_state.messages.append({"role": "assistant", "content": answer})
        st.rerun()
