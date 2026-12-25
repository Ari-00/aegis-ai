# AegisAI

A tool for comparing vendor contracts with internal policies. It shows the clauses behind each finding so a reviewer can check the wording before recording a decision.

[![Live App](https://img.shields.io/badge/Live%20App-Visit%20Website-22C55E?style=for-the-badge&logo=googlechrome&logoColor=white)](https://aegis-ai-ruby.vercel.app/)

**Use fictional documents only.** The live app stores uploaded files in Supabase and sends passages and questions to Cloudflare Workers AI. To explore without uploading files, choose **Explore a private demo** on the sign-in page.

[Run locally](#run-locally) · [Cloud setup](CLOUD.md) · [Local setup](DEPLOYMENT.md) · [Test evidence](#verification)

**Example.** The internal policy requires a backup every 24 hours. Northstar allows 48 hours between backups. Meridian specifies 24 hours. AegisAI flags Northstar and links each interval to its source section.

The separate static example in [docs](docs/) contains 190 precomputed comparisons from one fictional policy and 19 vendor documents. Choose **Backup recovery** and switch between Northstar and Meridian. For a missing clause, try **Subcontractor terms** with Northstar.

![AegisAI comparison of the internal policy and Northstar backup clause](benchmarks/preview.png)

## How it works

- **Documents.** FastAPI accepts PDF, DOCX, Markdown and text. PyMuPDF uses English OCR for scanned pages. Passages keep document and section IDs, plus page numbers for PDFs.
- **Search.** BM25 and vector rankings are combined using reciprocal rank fusion. Optional ONNX models provide BGE embeddings and MiniLM reranking. Without model files the app uses hashed text features and lexical overlap.
- **Questions.** A LangGraph workflow searches, retries selected empty results and checks citations against the selected passages. Optional local generation can draft an answer. A failed check can return excerpts instead.
- **Review.** Rules compare ten policy topics. They flag missing, ambiguous or conflicting clauses. Reviewers can inspect sources, add notes and track decisions. The rules can miss exceptions or paraphrases.
- **Storage.** SQLite is the default. An optional PostgreSQL profile supports background workers. The Next.js frontend proxies API calls to FastAPI.

## Hosted portfolio version

[Deploy the full app](CLOUD.md) with Vercel, Render, Supabase and Cloudflare Workers AI. The cloud profile uses a private Supabase bucket and PostgreSQL with pgvector. The [static example](docs/) uses precomputed results and runs independently of these services.

## Run locally

Use fictional data and keep both services on loopback. See [security notes](SECURITY.md).

### Docker Compose

With Docker Compose installed and running, use the repository root.

```sh
docker compose up --build
```

Open [the workspace](http://127.0.0.1:3000) and enter demo mode. The first build downloads dependencies. The default profile works without an API key or downloaded language model. Stop with Ctrl+C and run `docker compose down` to remove the containers. The named volume retains local data.

### Windows

With Python 3.12, the Python launcher and a current Node.js 22 LTS patch installed, run `Start-Light.bat`. It installs dependencies and attempts to fetch the search models. For optional local generation, install Ollama and run `Enable-AI.bat` after stopping the first session.

### Manual setup

Use Python 3.12 in a fresh virtual environment and Node.js 22.22.2 or later in the 22.x series. From the repository root, run these commands in the first terminal.

```sh
python -m pip install -r requirements.lock
python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 --no-access-log
```

In a second terminal from the same directory, start the UI.

```sh
npm --prefix frontend ci
npm --prefix frontend run build
npm --prefix frontend run start -- -H 127.0.0.1
```

For neural retrieval, run `python scripts/models.py` before indexing. Reindex existing documents if you change encoders.

## Try a review

1. Open AI Workspace, choose Agentic retrieval, Extractive answers and Top 4.
2. Ask “Compare the backup requirements of Northstar and Meridian against the internal security standard. Calculate the difference in hours.”
3. Check the three sources. The expected differences are 24 and 0 hours. Ask again to check the exact cache.
4. Upload [Reference.txt](tests/fixtures/Reference.txt) and [Vendor.txt](tests/fixtures/Vendor.txt). Compare their retention clauses, then save a review note and reopen the finding.

## Verification

A Windows run with SQLite and no downloaded search models passed 87 Python tests with 89.31% statement coverage of `backend/app`. The two frontend tests and production build passed. The synthetic API check verified interval calculations, source references, cache reuse and abstention. Coverage measures exercised code, not answer accuracy.

```sh
python -m pytest -q --cov=backend/app
python scripts/check_install.py
npm --prefix frontend test
npm --prefix frontend run build
```

Use a fresh checkout for testing and leave database overrides unset. The [earlier Linux test artifacts](benchmarks/p0/) come from the original 4.1 build. In the [CPU trial](benchmarks/p0/cpu.json), only one of two fresh answerable prompts produced an accepted draft. The other returned evidence. This small sample cannot establish general accuracy.

## Repository guide

| Path | Contents |
| --- | --- |
| [backend/app](backend/app/) | Ingestion, retrieval, interval comparison, review rules and storage |
| [frontend/app](frontend/app/) | Next.js workspace and UI tests |
| [scripts](scripts/) | Setup, demo export, evaluation and database checks |
| [tests](tests/) | API, retrieval, launcher and browser tests |
| [datasets](datasets/) | Synthetic documents and evaluation labels |
| [docs](docs/) | Static GitHub Pages demo |

The comparison rules support human review. They do not establish legal compliance. The bundled English OCR data includes its [license](backend/tessdata/LICENSE) and [notice](backend/tessdata/NOTICE).
