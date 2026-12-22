from pathlib import Path

import streamlit as st

from supportlens.eval import evaluate
from supportlens.index import HOME, Index
from supportlens.rag import K, THRESHOLD, answer

st.set_page_config(page_title="SupportLens", page_icon="🔎", layout="centered")
st.markdown("""<style>
.block-container {max-width: 980px; padding-top: 3.5rem}
h1 {letter-spacing:-0.045em}
[data-testid="stMetric"] {border:1px solid #8492a640; border-radius:12px; padding:12px}
[data-baseweb="tab-list"] {gap: 2rem}
</style>""", unsafe_allow_html=True)


@st.cache_resource
def connect():
    return Index()


def show(result):
    if result.refused:
        st.warning(result.text)
    else:
        st.markdown(result.text)
    st.caption(f"Top cosine {result.confidence:.3f}  ·  {result.model}  ·  {result.latency_ms:.1f} ms")
    with st.expander(f"Evidence · {len(result.hits)} passages"):
        for hit in result.hits:
            st.write(hit.citation)
            st.caption(f"{hit.doc_id} · chunk {hit.chunk_index} · cosine {hit.similarity:.3f} · hybrid {hit.score:.3f}")
            st.text(hit.text)


st.title("SupportLens")
st.caption("Camera & cloud support   /   Knowledge desk")
index = connect()
docs = index.articles()
chat, kb, evaluation = st.tabs(["Chat", "Knowledge Base", "Evaluation"])
turns = st.session_state.setdefault("turns", [])
with chat:
    left, middle, right = st.columns([3, 3, 2])
    provider = left.selectbox("Answer mode", ["Extractive", "OpenAI", "Gemini"])
    category = middle.selectbox("Category", ["All"] + sorted({d["category"] for d in docs}))
    if right.button("Clear chat", width="stretch"):
        turns.clear()
    if provider != "Extractive":
        st.info("This mode sends your question, recent turns and selected evidence to the provider.")
    with st.expander("Retrieval settings"):
        k = st.slider("Candidate passages", 1, 20, K)
        threshold = st.slider("Minimum cosine similarity", 0., 1., THRESHOLD, .01)
    if not docs:
        st.info("Upload a document or run python -m supportlens.ingest to get started.")
    for question, result in turns:
        st.chat_message("user").write(question)
        with st.chat_message("assistant"):
            show(result)
    if question := st.chat_input("Ask about a camera, cloud feature or error code"):
        history = [(q, r.text[:800]) for q, r in turns[-2:] if not r.refused]
        result = answer(index, question, history, provider, k, threshold,
                        None if category == "All" else category)
        turns.append((question, result))
        st.rerun()

with kb:
    st.subheader(f"{len(docs)} indexed articles")
    st.dataframe([{key: d[key] for key in ("title", "category", "id", "chunks")}
                  for d in docs], hide_index=True, width="stretch")
    file = st.file_uploader("Add a document with a unique filename", type=["md", "txt", "pdf"])
    if st.button("Index document", disabled=file is None):
        path = HOME / "uploads" / Path(file.name).name
        path.parent.mkdir(exist_ok=True)
        with index.lock:
            if any(d["id"] == path.stem for d in index.articles()):
                st.error("That document ID is already indexed.")
            else:
                try:
                    path.write_bytes(file.getvalue())
                    index.ingest([path])
                except Exception as error:
                    st.error(f"Unable to index this file. {error}")
                else:
                    st.session_state.pop("metrics", None)
                    st.rerun()
    with st.expander("Remove a document from the index"):
        selected = st.selectbox("Document ID", [d["id"] for d in docs], index=None)
        st.caption("Deletes metadata and vectors. Original files remain on disk.")
        if st.button("Delete from index", disabled=not selected):
            index.delete(selected)
            turns.clear()
            st.session_state.pop("metrics", None)
            st.rerun()

with evaluation:
    st.subheader("Retrieval quality")
    st.caption(f"All categories · top {K} passages · minimum cosine {THRESHOLD} · current index")
    if st.button("Run evaluation", type="primary"):
        with st.spinner("Searching the index…"):
            st.session_state.metrics = evaluate(index, destination=None)[:2]
    if "metrics" in st.session_state:
        metrics, rows = st.session_state.metrics
        for col, (label, value) in zip(st.columns(4), metrics.items()):
            col.metric(label, f"{value:.4f}" if label == "MRR" else f"{value:.1%}")
        failures = [row for row in rows if row["Result"] == "FAIL"]
        st.subheader(f"Failed questions · {len(failures)}")
        for row in failures:
            st.write(row["Question"])
            st.caption(f"Expected {row['Expected']} · found {row['Top']} · cosine {row['Cosine']} · refused {row['Refused']}")
