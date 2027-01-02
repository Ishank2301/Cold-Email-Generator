# 📧 Cold Mail Generator for Service Companies

**[Live Demo](https://ishank-brief-studio.vercel.app/) · [API health](https://ishank-brief-studio.vercel.app/api/health)**

The API ranks project skills against a pasted job description and prepares an editable template. URL ingestion and Ollama generation require the separate local installation. No email is sent. The hosted service saves only daily usage counts in PostgreSQL. Use non-sensitive inputs. From `hosted/`, run `python -m pip install -r requirements.txt`, set a dedicated server-side `DATABASE_URL` with TLS and run `python -m uvicorn main:app`. Deploy this directory to Vercel as FastAPI with an isolated database per environment.

## Next-stage engineering plan

[Engineering roadmap](ROADMAP.md) · Planned work and release criteria

1. **Hardening.** The packaged CSV loads by default. Its content selects a versioned Chroma collection. Add a unique ProjectID column for duplicate stacks.
2. **Infrastructure and CI/CD.** Separate public drafting from the local ingestion worker and test both release paths.
3. **Observability and benchmarks.** Measure retrieval accuracy, extraction success, latency and model usage with redacted events.
4. **Feature expansion.** Add evidence-linked drafts and reviewed feedback with no automatic sending.

## Offline edition and local stack

The previous Pages URL redirects to the hosted service. The local browser build below runs separately.

The browser edition matches skills in pasted job descriptions against your project list using JavaScript and creates an editable template. Copy or download the draft after review. It runs locally in the browser and sends no emails. The Python app below adds web scraping and LLM generation.


An AI-powered cold email generation platform built using [Ollama](https://ollama.com?utm_source=chatgpt.com), [LangChain](https://www.langchain.com?utm_source=chatgpt.com), and [Streamlit](https://streamlit.io?utm_source=chatgpt.com).

This application allows service-based companies to generate highly personalized cold emails by simply providing the URL of a company’s careers page.

The system automatically:

* Extracts job listings from the careers page
* Understands hiring requirements using LLMs
* Searches a vector database for relevant portfolio projects
* Generates tailored outreach emails for business development teams

---

# 🚀 Use Case

Imagine the following scenario:

* Nike is hiring a **Principal Software Engineer**
* The hiring process involves:

  * sourcing candidates
  * onboarding
  * training
  * operational overhead

Meanwhile:

* Atliq provides dedicated software engineering talent and development services.

A business development executive from Atliq wants to reach out to Nike with a personalized cold email offering engineering services aligned with Nike’s hiring needs.

Instead of manually writing emails, this platform automates the entire workflow.

---

# ✨ Features

* Paste a company careers page URL
* Automatically scrape and extract job listings
* AI-powered understanding of job requirements
* Semantic portfolio matching using vector databases
* Personalized cold email generation
* Local LLM support using Ollama
* Interactive UI with Streamlit
* Retrieval-Augmented Generation (RAG) pipeline

---

# 🏗️ System Architecture

## Workflow

```text
User Inputs Careers Page URL
            ↓
Web Scraper Extracts Job Listings
            ↓
Job Descriptions Processed by LLM
            ↓
Relevant Portfolio Links Retrieved from Vector DB
            ↓
Personalized Cold Email Generated
            ↓
Displayed in Streamlit UI
```

---

# 🧠 Tech Stack

## Frontend

* [Streamlit](https://streamlit.io?utm_source=chatgpt.com)

## LLM Framework

* [LangChain](https://www.langchain.com?utm_source=chatgpt.com)

## Local LLM Runtime

* [Ollama](https://ollama.com?utm_source=chatgpt.com)

## Embeddings & Retrieval

* Persistent ChromaDB collection
* Semantic Search
* Retrieval-Augmented Generation (RAG)

## Backend Utilities

* Python
* BeautifulSoup / Web Scraping
* Environment Variable Management

---

## Local AI setup

**Local input policy.** Use direct HTTPS HTML pages on jobs.nike.com, careers.microsoft.com, jobs.lever.co or boards.greenhouse.io. Redirects are disabled. Responses are capped at 1 MB. Ollama extracts job details. Drafts use validated fields and the reviewed signature. Run python -m unittest test_review to check these rules.

Use Python 3.11 with a virtual environment and a running Ollama server. No API key is required. Use the optional shell variable `OLLAMA_MODEL` to change the default `llama3` model.

```bash
git clone https://github.com/Ishank2301/Cold-Email-Generator.git
cd Cold-Email-Generator
python -m pip install -r requirements.txt
ollama pull llama3
python -m streamlit run app/main.py
```

Replace the example entries in `app/resource/my_portfolio.csv` with verified projects before first use. The local app retrieves career pages, stores portfolio embeddings in Chroma and uses Ollama for generation. First use may download an embedding model. Enter your sender identity and confirm your project list before drafting. Old collections stay local until retired by the operator. Run the URL scraper only on a trusted local machine.

## Browser demo

Run `python -m http.server 8080 --directory demo` from this repository and open [localhost:8080](http://localhost:8080). Test matching and validation with `node --test draft.test.mjs`. No build or environment variables are required.

## Container and delivery

Set `DB_PASSWORD` to a disposable random hex string. The API uses a temporary PostgreSQL instance on an isolated network. The hosted draft route accepts pasted text only. The isolated Streamlit profile cannot fetch public careers pages. Run `python package_api.py ../release` to prepare an empty Vercel directory. For private use, run `docker compose --profile private up --build streamlit`. The separate internal model network cannot reach the internet. Provision approved offline model weights first. Do not enable remote ingestion without a dedicated outbound allowlist. Never share private model or Chroma volumes with the public API.

Run `docker compose up --build --wait api` then `python check_release.py http://127.0.0.1:8000`. Set `APP_PORT` to change the loopback port. The API runs as UID 10001 with a read-only filesystem. `docker compose down` keeps named volumes.

The Verified delivery workflow runs checks on pull requests and the default branch. Only the allowlisted release is archived. To enable the gated deployment job, configure repository variables `VERCEL_PROJECT_ID` and `VERCEL_ORG_ID` and the production environment secret `VERCEL_TOKEN`. Leave them unset for CLI releases. Never put provider credentials in the image or build artifact.

Use the workflow's downloaded release directory for CLI deployment. Run `vercel deploy` there, verify the preview and deploy the same files with `vercel deploy --prod` to use production settings. For rollback, select the previous verified production deployment in Vercel and restore the entire release. Do not mix assets across versions.
