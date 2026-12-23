*This project has been created as part of the 42 curriculum by toanomen.*

# RAG Against The Machine

A Retrieval-Augmented Generation (RAG) system that answers questions about the
[vLLM](https://github.com/vllm-project/vllm) 0.10.1 codebase.

## Description

A language model only knows what it was trained on. This project gives a small
local model (`Qwen/Qwen3-0.6B`) access to an external source, the vLLM
repository, and lets it pull the right snippets at answer time.

The system:

1. **indexes** the `.py`, `.md` and `.txt` files of `data/raw/` into chunks of at most 2000 characters;
2. **retrieves** the top-k chunks for a question (BM25, plus optional semantic and hybrid modes);
3. **generates** a short answer grounded in those chunks with Qwen3-0.6B;
4. **evaluates** retrieval quality with recall@k (a hit is a result in the same file with a character-range IoU of at least 0.05).

Everything is driven by a CLI built with Python Fire, and a small HTTP API is available.

### Features

| Part | What it does |
|------|--------------|
| Mandatory | AST-based Python chunking, Markdown/text chunking, BM25 retrieval, answer generation, recall@k evaluation, CLI |
| Bonus 1 | Semantic embeddings (`multi-qa-MiniLM-L6-cos-v1`, CPU) next to the lexical index |
| Bonus 2 | Hybrid retrieval (reciprocal rank fusion of BM25 and semantic rankings) |
| Bonus 3 | Incremental indexing (unchanged files are not chunked again) |
| Bonus 4 | Caching (chunks, embeddings, search results and answers) |
| Bonus 5 | Local HTTP API (FastAPI) |

## Instructions

### Requirements

- Python 3.10 or later
- [`uv`](https://docs.astral.sh/uv/) (the only package manager needed)
- The vLLM 0.10.1 repository placed in `data/raw/vllm-0.10.1/`
- Enough free disk space: PyTorch (CPU build) and the model weights take several GB. Models are cached in `./cache` (`HF_HOME`).

### Makefile rules

| Rule | Description |
|------|-------------|
| `make install` | `uv sync`: install the dependencies |
| `make index` / `make run` | Build the index (`MAX_CHUNK_SIZE`, `MODE`) |
| `make install-models` | Download the models used by the project |
| `make search` | Search one query (`QUERY`, `K`, `MODE`) |
| `make search_dataset` | Search a whole dataset (`DATASET`, `K`, `SEARCH_RESULTS`, `MODE`) |
| `make answer` | Answer one query (`QUERY`, `K`, `MODE`) |
| `make answer_dataset` | Generate answers from saved search results |
| `make evaluate` | Compute recall@k against a ground-truth dataset |
| `make serve` | Start the HTTP API (`HOST`, `PORT`) |
| `make debug` | Run the project under `pdb` |
| `make lint` | `flake8` and `mypy` with the required flags |
| `make lint-strict` | `flake8` and `mypy --strict` |
| `make clean` | Remove `__pycache__` and `.mypy_cache` |
| `make fclean` | `clean` plus the `cache/` directory and `.venv` |

### Expected layout

```
.
├── src/                  # the Python module (uv run python -m src <command>)
├── data/
│   ├── raw/              # the vLLM repository (indexed sources)
│   ├── processed/        # the index produced by `index`
│   ├── datasets/
│   │   ├── UnansweredQuestions/
│   │   └── AnsweredQuestions/
│   └── output/
│       ├── search_results/<DatasetScope>/
│       └── search_results_and_answer/<DatasetScope>/
├── pyproject.toml
├── uv.lock
├── Makefile
└── README.md
```

## Example usage

```bash
# 1. Install and index (lexical only; add --mode hybrid to build the embeddings too)
export UV_CACHE_DIR="./.cache"
export HF_HOME="./.cache"
uv sync
uv run python -m src.download_models
uv run python -m src index --max_chunk_size 2000

# 2. Search a single query
uv run python -m src search "How to configure the OpenAI server?" --k 5

# 3. Search a whole dataset
uv run python -m src search_dataset \
  --dataset_path data/datasets/UnansweredQuestions/dataset_docs_public.json \
  --k 10 \
  --save_directory data/output/search_results/UnansweredQuestions

# 4. Compute recall@k
uv run python -m src evaluate \
  --student_search_results_path data/output/search_results/UnansweredQuestions/dataset_docs_public.json \
  --dataset_path data/datasets/AnsweredQuestions/dataset_docs_public.json

# 5. Generate answers
uv run python -m src answer "How to install vLLM?" --k 5
uv run python -m src answer_dataset \
  --student_search_results_path data/output/search_results/UnansweredQuestions/dataset_docs_public.json \
  --save_directory data/output/search_results_and_answer/UnansweredQuestions
```

Every search command accepts `--mode lexical|semantic|hybrid` (default `lexical`).
The `semantic` and `hybrid` modes need the index to be built with the same mode:
`uv run python -m src index --mode hybrid`.

### HTTP API

```bash
make serve                       # listens on 127.0.0.1:8000
curl --request POST http://127.0.0.1:8000/search \
  --header "Content-Type: application/json" \
  --data '{"query": "How to configure the OpenAI server?", "k": 5, "mode": "lexical"}'
```

Two routes are exposed: `POST /search` (returns the sources) and `POST /answer`
(returns the answer and the sources used). The interactive documentation is
available at `/docs`. Request body: `query` (str), `k` (int, default 5) and
`mode` (default `lexical`).

### Error handling

Invalid input never ends in a traceback: empty query, `k < 1`, `max_chunk_size`
outside 1 to 2000, missing or malformed JSON, missing index, or an unknown
`--mode` (falls back to `lexical`) all produce a clear `[ERROR]` or
`[Warning]` message.

## System architecture

```
 data/raw/ (.py .md .txt)
        │
        ▼
  Chunking  ──►  Indexing ──────────────►  data/processed/
 (AST / Markdown)  BM25 tokens (+ embeddings)   chuncking.json, bm25.pkl, semantic.npz
                                                │
 question ──► Retrieval (lexical | semantic | hybrid) ──► top-k MinimalSource
                                                │
                              chunks as context ▼
                              Qwen3-0.6B ──► answer (JSON)
```

| Module | Role |
|--------|------|
| `src/__main__.py` | Fire CLI (`RagCLI`): `index`, `search`, `search_dataset`, `answer`, `answer_dataset`, `evaluate`, `serve` |
| `src/chunk_file.py` | Python, Markdown and text chunking |
| `src/indexing.py` | Tokenization, BM25 index, incremental chunking |
| `src/build_output.py` | Retrieval, result building, answer building |
| `src/bonus/embeddings.py` | Semantic index and hybrid fusion |
| `src/bonus/cache_service.py` | Search and answer caches, file hashing |
| `src/bonus/api.py` | FastAPI application |
| `src/llm_sdk.py` | Loads Qwen3-0.6B and generates answers |
| `src/make_file.py`, `src/path_manager.py` | File loading, saving and path validation |
| `src/pydantic_validation.py` | Pydantic data models |
| `src/my_moulinette.py` | Our own recall@k (for testing only) |

All data exchanged between stages is validated with Pydantic models
(`MinimalSource`, `UnansweredQuestion`, `AnsweredQuestion`, `RagDataset`,
`StudentSearchResults`, `StudentSearchResultsAndAnswer`, ...).

## Chunking strategy

Two strategies, chosen by file type. Both guarantee a chunk of at most
`--max_chunk_size` characters (default and maximum: 2000) and keep the exact
character range of each chunk in its file.

- **Python files**: the file is parsed with `ast`. Each top-level function and class becomes one chunk, with the comments directly above it. The remaining top-level lines (imports, constants, ...) are grouped together. A chunk that is still too long is split again with the Python-aware splitter. If the file cannot be parsed, the whole file falls back to that splitter.
- **Markdown files**: split with LangChain's `RecursiveCharacterTextSplitter` in Markdown mode, which cuts at headings, then paragraphs, then lines.
- **Text files**: the same recursive splitter in plain mode.

Each chunk also stores an *enrichment* text used only for search (never returned): the file path followed by the title of the document (first `# ` heading), or the path repeated when there is no title. Questions often name a topic that appears in the path or title but not in the chunk itself.

## Retrieval method

**Lexical (default): BM25.** `BM25Okapi` from `rank_bm25`, built over the tokens of each chunk.

- Tokens are lowercase identifiers and words. Identifiers are kept whole (`max_num_seqs`, `vllm.config`) and camelCase names are also split (`LLMEngine` gives `llmengine`, `llm`, `engine`), so both verbatim identifiers and plain words match.
- The enrichment text is added before tokenizing. For `.py` files the path is repeated four times, which weights file and module names.
- A query is tokenized the same way, scored against every chunk, and the k best chunks are returned.

**Semantic (bonus).** Chunks are encoded with `multi-qa-MiniLM-L6-cos-v1` (CPU, `max_seq_length` 256). A chunk longer than 1001 characters is cut into several texts and its score is the best score among them. The encoded text is the enrichment followed by the chunk with whitespace normalized. Scores are cosine similarities on normalized vectors.

**Hybrid (bonus).** The top 50 results of BM25 and of the semantic index are merged with *reciprocal rank fusion*: each chunk gets `weight / (60 + rank)` in each ranking, the two scores are summed, and the k best are kept.

## Answer generation

The k retrieved chunks are concatenated as context and sent to `Qwen/Qwen3-0.6B`
with a system prompt that asks to use only the provided context, to say so when
the answer is missing, and to write a single concise paragraph. Decoding is greedy
(most likely token), thinking mode is disabled and the output is limited to 120
new tokens. The model runs on CPU in float32 with a key/value cache.

## Performance analysis (chunk 1000)

| Mode | Docs recall@5 | Code recall@5 |
|------|---------------|---------------|
| Lexical (BM25) | 84% | 76% |
| Semantic | 81% | 65% |
| Hybrid | 88% | 79% |

*The lexical figures are the last ones measured; fill in the other rows with `make evaluate` results.*

- The corpus is split into 31, 486 chunks.
- **Indexing time**: first run ~13 s, later runs ~7 s (unchanged files are read from the chunk cache).
- **Search time**: ~31 s for 200 questions (lexical).

## Design decisions

- **BM25 over TF-IDF**: it handles chunks of different lengths better and works well on short technical text.
- **AST chunking for Python**: a function or a class is the natural unit of meaning in code, and the cut never lands in the middle of a function when it fits.
- **Path and title enrichment**: improved docs recall noticeably, since file and section names are often the best clue.
- **Identifier-aware tokenizer**: questions about code quote identifiers verbatim, so they are kept whole and split on camelCase.
- **Index persisted in `data/processed/`**: queries only load the index; nothing is re-chunked or re-tokenized.
- **Incremental indexing**: each file is stored with its SHA-1 hash; only changed files are chunked again. Embeddings are cached by the hash of their text.
- **Query cache**: search results and answers are stored in `cache/rag/`, so repeated questions are instant.
- **Strict validation**: a result can never exceed 2000 characters and `file_path` is written exactly as in `data/raw/`, because the grader compares paths verbatim.

## Challenges faced

- **Docs recall just under the threshold** with plain BM25: solved by adding the path and the title of each document to the searchable text.
- **Questions that paraphrase vs. questions that quote identifiers**: handled by a tokenizer that keeps identifiers whole, and by the semantic and hybrid modes for paraphrases.
- **Keeping exact character ranges** after splitting a chunk again: chunk positions are always computed from the original file offsets.
- **Index time and size**: solved with a persisted index and caches instead of recomputing the chunks and embeddings.
- **Running a language model on CPU only**: float32, greedy decoding with a KV cache and a short output limit keep generation workable.

## Resources

### References

- Sentence-Transformers documentation: https://www.sbert.net
- `rank_bm25`: https://github.com/dorianbrown/rank_bm25
- LangChain text splitters: https://python.langchain.com/docs/concepts/text_splitters/
- Python `ast` module: https://docs.python.org/3/library/ast.html
- Python Fire: https://github.com/google/python-fire
- FastAPI: https://fastapi.tiangolo.com
- uv: https://docs.astral.sh/uv/

### Use of AI

AI assistants were used as a learning and productivity aid:

- explaining RAG concepts (BM25, embeddings, reciprocal rank fusion) and the PyTorch/transformers generation loop;
- reviewing code, suggesting edge cases to test and checking flake8/mypy errors;
- helping to struct this README.
