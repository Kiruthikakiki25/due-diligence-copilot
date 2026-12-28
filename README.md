# AI Due Diligence Copilot

A retrieval-augmented generation (RAG) app that answers questions about a company's annual report with **page-level citations**, and generates a short due diligence report (financials, risks, growth opportunities, executive summary).

**Live demo:** https://huggingface.co/spaces/Kikikiruthika/due-diligence-copilot
**Test document:** Infosys Integrated Annual Report 2025-26 (383 pages)

> Answers are generated from the report and can be wrong. Every answer cites its pages so it can be verified. This is a research assistant, not a source of truth.

## Screenshots

**Home page**

<img src="images/home.jpeg" width="800" alt="Home page of the Due Diligence Copilot">

**Answer with page citation and source text**

<img src="images/answer.jpeg" width="800" alt="Answer with page citation and source text">

**Sample due diligence report**

<img src="images/report.jpeg" width="800" alt="Sample due diligence report">

## What it does

- Answers natural-language questions with `[Page N]` citations
- Says "Not found in the documents" instead of guessing
- Separates **standalone** and **consolidated** figures
- Flags numbers in an answer that do not appear in the retrieved text
- Generates a due diligence report from focused sub-questions
- Includes an evaluation script that tests retrieval and answers separately

## How it works

```mermaid
flowchart LR
    A["PDF"] --> B["Load pages"]
    B --> C["Chunk, table headers, basis label"]
    C --> D["Embed"]
    D --> E[("ChromaDB")]
    Q["Question"] --> R["Query rewrite"]
    R --> S["Semantic search"]
    R --> K["BM25 keyword search"]
    E --> S
    S --> F["Rank fusion"]
    K --> F
    F --> X["Cross-encoder rerank"]
    X --> G["LLM answer with citations"]
    G --> V["Number check"]
    V --> U["Answer and sources"]
```

**Indexing (once):** load PDF page by page, chunk the text (about 1,000 characters with overlap), re-attach table headers, label each chunk as standalone or consolidated, embed, and store in ChromaDB.

**Querying (every question):** rewrite the question into report-style wording, run semantic and BM25 search, merge with Reciprocal Rank Fusion, rerank with a cross-encoder, send the top 8 chunks to the LLM with strict grounding rules, then verify the numbers in the answer.

## Tech stack

| Component | Tool |
|---|---|
| PDF parsing | pypdf |
| Embeddings | BAAI/bge-small-en-v1.5 (sentence-transformers) |
| Vector database | ChromaDB (cosine distance) |
| Keyword search | rank-bm25 |
| Reranker | cross-encoder/ms-marco-MiniLM-L-6-v2 |
| LLM | openai/gpt-oss-20b via the Groq API |
| Interface | Gradio (hosted demo), Streamlit (local) |

## Engineering problems solved

These are the failures found while testing and how each was fixed.

| Problem | Cause | Fix |
|---|---|---|
| Table chunks lost their year columns | Chunking split tables and dropped the header | Copy the table header onto later number-heavy chunks |
| App answered "Not found" for existing data | The right chunk was never retrieved | Hybrid search, cross-encoder reranking, query rewriting, more chunks sent to the LLM |
| Wrong number with a correct-looking citation | The model read a total from the wrong table | Prompt rules on column headers and statement type |
| Standalone question answered with the consolidated figure | Chunks did not say which statement they came from | Label every chunk with its basis at indexing time |
| False warnings from the number checker | List numbering, dates and spaces inside numbers | Cleaned the text before comparing |
| Misleading citation from a legal disclaimer page | Boilerplate page was indexed | Skipped boilerplate pages while loading |

Lessons: "Not found" usually means "not retrieved"; a chunk must carry its own context; a citation shows where the model looked, not that it chose the right number.

## Project structure

| File | Purpose |
|---|---|
| `ingest.py` | Load the PDF into pages with metadata |
| `chunking.py` | Chunking, table headers, standalone/consolidated labels |
| `search.py` | Build the ChromaDB index and run semantic search |
| `hybrid.py` | BM25 keyword search and rank fusion |
| `rerank.py` | Cross-encoder reranking |
| `answer.py` | Query rewriting, grounded answers, number check, summary |
| `report.py` | Due diligence report builder |
| `eval.py` | Retrieval and answer tests |
| `app.py` | Streamlit interface (local) |
| `app_gradio.py` | Gradio interface (Hugging Face Space) |

## Run it locally

```bash
git clone https://github.com/Kiruthikakiki25/due-diligence-copilot.git
cd due-diligence-copilot
python -m venv venv
venv\Scripts\activate          # Mac/Linux: source venv/bin/activate
pip install -r requirements.txt
pip install streamlit gradio   # only for the interfaces
```

1. Put the annual report PDF in a `data/` folder.
2. Create a `.env` file containing `GROQ_API_KEY=your_key` (no quotes). Never commit this file.
3. Build the index once (several minutes on the first run, then press Ctrl+C at the prompt):
   ```bash
   python search.py
   ```
4. Ask a question in the terminal: `python answer.py`
5. Or launch an interface: `streamlit run app.py` or `python app_gradio.py`
6. Run the tests: `python eval.py`

To use a different PDF, replace the file in `data/`, delete the `db/` folder and run `python search.py` again. Scanned PDFs (images) are not supported, and the table-header and label rules were written for the layout of this report.

## Evaluation

`eval.py` checks two things separately for each test question: whether the expected value appears in the retrieved chunks (retrieval) and whether the answer contains it (generation). This shows which stage failed. The current test set is small, so passing it does not prove reliability.

## Limitations

- Retrieval can miss the right chunk, which gives "Not found" or a wrong answer.
- The model can pick the wrong column or year in a large table.
- Percentages and differences calculated by the model are flagged, not guaranteed.
- Table extraction is text-based, so rows and columns are inferred from text order.
- Header and label rules are tuned to this report's layout.
- The test set needs to grow to 25 or more questions.
- No login, audit log or access control.

## Ideas for improvement

- Larger evaluation set covering tables, text, vague and unanswerable questions
- Structured table extraction (for example with pdfplumber)
- Stricter number verification tied to row labels
- Comparison of answer models on the test set
- Support for multiple documents

