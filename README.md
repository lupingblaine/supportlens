# SupportLens

A local retrieval-augmented assistant for a fictional connected-camera support desk. It searches 32 Markdown articles and shows the passages, scores and citations behind each response. The default mode quotes the index directly and requires no API key.

## Run locally

Use Python 3.11+ with a virtual environment. Python 3.12 on Apple Silicon was used for the recorded runs. The PyTorch pin for Python 3.11–3.13 avoids an import crash observed with 2.16 on this Mac. Python 3.14 uses the dependency resolver's compatible build and was not verified.

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m supportlens.ingest --path data/kb
python -m streamlit run app.py --server.address 127.0.0.1
```

Open [localhost:8501](http://127.0.0.1:8501). First use needs internet for the public sentence-transformers/all-MiniLM-L6-v2 model unless a complete local copy is present at `.supportlens/model/`. For offline use after caching, set `HF_HUB_OFFLINE=1`. This checkout was tested with the model files in that local directory. Weights, uploads, API keys and databases are excluded from Git.

- **Chat** — Try “Which outbound firewall ports are required for cloud connectivity?” and “How do I bake banana bread?” Expand Evidence for scores and passage text. Use Clear chat when switching topics.
- **Knowledge Base** — Add a UTF-8 Markdown or text file, or a PDF with selectable text. Use unique filename stems across all folders. Delete removes the catalog entry and all associated vectors. Files stay on disk, so a later ingestion can restore them.
- **Evaluation** — Run the labeled set against the current index. This tab uses the default search settings independently of chat controls and leaves the saved report intact.

For optional generation, copy `.env.example` to `.env`, set the desired API key and model name, restart Streamlit and select OpenAI or Gemini. These modes transmit the question, up to two recent turns and selected evidence to the provider and may incur charges. Missing keys, failed calls and missing or unrecognized section citations trigger a labeled extractive fallback. Provider calls were mocked in testing. Live paid generation was not verified.

## Architecture

```mermaid
flowchart LR
    F[Markdown / PDF / TXT] --> L[Load and split by heading]
    L --> S[(SQLite catalog)]
    L --> M[Local MiniLM]
    M --> C[(Persistent Chroma)]
    Q[Question and optional context] --> M
    C --> R[Cosine top k with category filter]
    R --> H[Keyword rerank]
    H --> G{Enough similarity?}
    G -->|No| N[Request missing details]
    G -->|Yes| E[Winning article passages and resolution]
    E --> A[Extractive / Gemini / OpenAI]
    A --> U[Streamlit chat and evidence]
    N --> U
    S --> K[Knowledge Base]
    H --> V[Evaluation]
```

### Retrieval decisions

- SQLite makes article listing and management independent of search. Chroma persists embeddings and supports metadata filtering without a separate service. Keep CLI writers and the app in separate runs to avoid concurrent writes to local stores.
- The loader reads an optional Markdown title, Category and Tags lines. A heading starts a new section. Long sections use 600-character windows with 80 characters of overlap by default. Short sections stay intact. Override with `--size` and `--overlap`. Stems and zero-based chunk positions form stable IDs. Upsert replaces existing chunks and removes stale trailing positions. Missing files are not automatically pruned.
- MiniLM embeds the title, tags, section and passage together on CPU. Replace the normalized `Embedder.encode` implementation in `Index` to change providers. Use a fresh index and re-embed the corpus when changing models.
- Search retrieves three passages by cosine similarity, optionally restricted by category. The reranker weights cosine at 80% and the fraction of distinct query terms found in the title, tags and passage at 20%. This gives error codes and exact terms a vote alongside semantic similarity.
- The winning passage must reach 0.35 cosine. The score is a similarity, not a probability. Below the cutoff, chat requests a feature, symptom or code and skips generation. Otherwise it collects the winning document's retrieved passages and fetches any missing Resolution chunks, which can increase the displayed evidence count beyond k. Extractive mode quotes those passages with section labels. Generation receives only that article as evidence. Follow-ups with pronouns or continuation phrases reuse the last question for retrieval.
- The seed set deliberately separates expired APNs credentials, blocked phone permissions, stale tokens and scheduled quiet hours. These operational details are invented for the exercise.

## Verification and evaluation

Run from the repository root. Tests use temporary stores and deterministic embeddings, with no model downloads or API access. The smoke test runs the real Streamlit script against the previously ingested seed index.

```sh
pytest -q
python -m scripts.demo
python -m supportlens.eval --k 3 --threshold 0.60
python -m supportlens.eval
```

Two successive seed ingestions each reported `Docs: 32 | Chunks: 96 | Avg chunk length: 89.9 characters`. The CLI prints a table and replaces [eval/results.md](eval/results.md) on every evaluation. [Baseline report](eval/baseline.md) preserves the first configuration.

[questions.jsonl](data/eval/questions.jsonl) contains 34 in-scope questions with acceptable document IDs and expected-answer notes, plus three out-of-scope questions with empty ID lists. Hit@k counts in-scope questions with an expected document among the first k reranked **passages**. MRR averages the reciprocal of the first matching rank within the candidate pool, assigning zero to misses. These metrics are computed before refusal and before supplementing resolution text. Out-of-scope accuracy counts correct refusals among the three unrelated questions. A row passes if an expected document is in the top three and the query is accepted, or if an unrelated query is refused.

| Seed run | k | Cutoff | Hit@1 | Hit@3 | MRR | OOS refused | In-scope refused | Passed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Baseline | 3 | 0.60 | 94.12% | 100% | 0.9657 | 3/3 | 22/34 | 15/37 |
| Tuned | 3 | 0.35 | 94.12% | 100% | 0.9657 | 3/3 | 2/34 | 35/37 |

At 0.60, the guard rejected even correct first matches such as the phone-permission case (0.505). The largest unrelated cosine was 0.127. Lowering the cutoff to 0.35 recovered 20 useful matches without accepting the two incorrect first results, for secondhand ownership (0.139) and visitor access (0.303). Changing only the guard leaves ranking metrics unchanged.

## Scope & limitations

This is a single-user local demo with fictional content. It has no authentication, tenant isolation, production deployment, fine-tuning or pgvector integration. SQLite and Chroma updates are separate operations. Re-ingest after an interrupted write. PDFs have no OCR, and character windows can split words. Long inputs can exceed the encoder's token limit.

The evaluation set was used for tuning and is small, particularly the three easy unrelated questions. It provides no held-out estimate of generalization. Expected-answer notes support manual review. Retrieval metrics do not grade answer correctness, and citation labels cannot prove every generated claim. The history heuristic may carry context across topics. Use trusted files and avoid sensitive data.

## Screenshots

Reserved for a cited chat response with expanded evidence, the indexed article list and the evaluation failure view.
