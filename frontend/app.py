import streamlit as st
import httpx

import api_client as api


st.set_page_config(
    page_title="Scientific Document Intelligence",
    page_icon="📚",
    layout="wide"
)

st.title("Scientific Document Intelligence")

st.caption(
    "AI-powered document processing, semantic search "
    "and research assistant"
)


if "messages" not in st.session_state:
    st.session_state.messages = []


def show_error(error):

    if isinstance(error, httpx.HTTPStatusError):

        st.error(
            f"API error: {error.response.status_code}"
        )

        st.caption(error.response.text)

    elif isinstance(error, httpx.TimeoutException):

        st.error("The backend took too long to respond.")

    elif isinstance(error, httpx.RequestError):

        st.error("Could not connect to the backend.")

    else:

        st.error(str(error))


with st.sidebar:

    st.header("Document ingestion")

    try:
        api.check_health()
        st.success("Backend connected")

    except httpx.HTTPError:
        st.error("Backend unavailable")

    st.divider()

    uploaded_file = st.file_uploader(
        "Upload a scientific document",
        type=["pdf"]
    )

    if st.button(
        "Process document",
        disabled=uploaded_file is None,
        use_container_width=True
    ):

        try:

            with st.spinner("Processing document..."):

                result = api.upload_document(
                    filename=uploaded_file.name,
                    content=uploaded_file.getvalue()
                )

            st.success("Document processed successfully")

            st.metric("Document ID", result["document_id"])
            st.metric("Pages", result["pages"])
            st.metric("Chunks", result["chunks"])

        except Exception as error:

            show_error(error)

    st.divider()

    st.caption("Technology stack")

    st.markdown("""
    - FastAPI
    - PostgreSQL + pgvector
    - LangChain + LangGraph
    - Sentence Transformers
    - Streamlit
    """)

chat_tab, documents_tab, search_tab = st.tabs([
    "AI Assistant",
    "Documents",
    "Semantic Search"
])
with chat_tab:

    st.subheader("Scientific AI Assistant")

    st.caption(
        "Ask questions about your uploaded documents."
    )

    if st.button("Clear conversation"):
        st.session_state.messages = []

    for message in st.session_state.messages:

        with st.chat_message(message["role"]):

            st.markdown(message["content"])

            if message.get("tools_used"):

                st.caption(
                    "Tools: "
                    + ", ".join(message["tools_used"])
                )

    question = st.chat_input(
        "Ask about your documents...",
        max_chars=4000
    )

    if question:

        st.session_state.messages.append({
            "role": "user",
            "content": question
        })

        with st.chat_message("user"):
            st.markdown(question)

        with st.chat_message("assistant"):

            try:

                with st.spinner("Agent is working..."):

                    result = api.chat(question)

                answer = result["answer"]
                tools = result["tools_used"]

                st.markdown(answer)

                if tools:
                    st.caption(
                        "Tools: " + ", ".join(tools)
                    )

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer,
                    "tools_used": tools
                })

            except Exception as error:

                show_error(error)

with documents_tab:

    st.subheader("Document repository")

    try:

        documents = api.list_documents()

        st.metric(
            "Total documents",
            len(documents)
        )

        if documents:

            st.dataframe(
                documents,
                use_container_width=True,
                hide_index=True
            )

            st.divider()

            st.subheader("Delete document")

            document_options = {
                doc["id"]: doc["filename"]
                for doc in documents
            }

            selected_id = st.selectbox(
                "Select document",
                options=list(document_options),
                format_func=lambda doc_id: (
                    f"{doc_id} - {document_options[doc_id]}"
                )
            )

            confirm = st.checkbox(
                "Confirm document deletion"
            )

            if st.button(
                "Delete document",
                disabled=not confirm
            ):

                api.delete_document(selected_id)

                st.rerun()

        else:

            st.info("No documents uploaded yet.")

    except Exception as error:

        show_error(error)

with search_tab:

    st.subheader("Semantic Search")

    st.caption(
        "Retrieve relevant document fragments "
        "using vector similarity."
    )

    with st.form("search_form"):

        query = st.text_input("Search query")

        top_k = st.slider(
            "Number of results",
            min_value=1,
            max_value=20,
            value=5
        )

        submitted = st.form_submit_button("Search")

    if submitted and query.strip():

        try:

            with st.spinner("Searching documents..."):

                results = api.search_documents(
                    query=query,
                    top_k=top_k
                )

            st.write(f"{len(results)} results found")

            for i, result in enumerate(results, start=1):

                with st.container(border=True):

                    st.markdown(
                        f"**Result {i} — "
                        f"{result['filename']}**"
                    )

                    col1, col2 = st.columns(2)

                    col1.metric(
                        "Cosine similarity",
                        f"{result['similarity']:.4f}"
                    )

                    col2.metric(
                        "Page",
                        result["page_number"]
                    )

                    st.write(result["content"])

                    st.caption(
                        f"Chunk ID: {result['chunk_id']}"
                    )

        except Exception as error:

            show_error(error)
