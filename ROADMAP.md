# Cold Email Generator engineering roadmap

[Setup and current behavior](README.md) · [Live application](https://ishank-brief-studio.vercel.app/) · [Health](https://ishank-brief-studio.vercel.app/api/health)

The hosted FastAPI endpoint ranks projects against a pasted brief and returns a template for review. The local Streamlit workflow fetches careers pages, queries Chroma and invokes Ollama. Neither workflow sends email.

The following work is planned. Complete each phase’s acceptance checks before promoting the next release.

## Phase 1 · Immediate hardening and technical debt

- [ ] In `app/portfolio.py`, read the resolved `self.file_path` so the default `Portfolio()` call in `app/main.py` loads the packaged CSV. Validate the Techstack and Links columns and handle an empty file explicitly.
- [ ] Replace the collection-count shortcut with a versioned import and stable project IDs. Test adding, editing and removing rows. Invalidate cached resources when the approved portfolio changes.
- [ ] Replace the fixed sender in `app/chains.py` with a reviewed profile. Validate extracted job fields before matching. Limit fetch time, redirects and response size to an approved set of public careers sites.

**Acceptance** A fresh local install initializes with the default CSV. Editing one row replaces its old link. Malformed extraction yields a recoverable message. Generated drafts contain only the selected identity and approved project links.

## Phase 2 · Production infrastructure and CI/CD

- [ ] Add a multi-stage Dockerfile with independent FastAPI and Streamlit targets. Use `docker-compose.yml` for API plus PostgreSQL, with a separate opt-in local profile for Ollama and a private Chroma volume.
- [ ] Create GitHub Actions jobs for Ruff, `node --test draft.test.mjs`, FastAPI validation tests, CSV refresh tests and image builds. Run extraction tests on permitted saved fixtures without outbound calls.
- [ ] Deploy only `hosted/` to Vercel. Check `POST /api/draft` and database health using isolated preview credentials. Keep an optional ingestion worker on restricted infrastructure with explicit outbound rules.

**Acceptance** The public API drafts from pasted text without access to Ollama or the vector store. Invalid links fail cleanly, the preview stores only daily counts, and reverting the API preserves those counts.

## Phase 3 · Observability and benchmarking

- [ ] Use structured request IDs and separate fetch, parse, retrieval and generation outcomes. Measure successful fetches per attempted page and valid job extractions per fetched page. Track empty pages, blocked hosts, timeouts and cache hits separately.
- [ ] Record model version, p50 and p95 latency, retries and provider-reported input and output tokens. Exclude URLs, contact details, job text, email content and prompts from logs.
- [ ] Benchmark extraction field accuracy, project precision at two and unsupported claims using labeled career pages with multiple listings, no openings and malformed layouts.

**Acceptance** Publish denominators and model versions with each run. Block any release that inserts a link outside the supplied portfolio or fabricates a project on the no-match cases.

## Phase 4 · Advanced feature expansion

- [ ] Add an evidence panel linking each suggested project to matched skills and a specific requirement. Preserve the editable template when generation is unavailable.
- [ ] Collect opt-in accept or reject reasons for suggestions. Evaluate new ranking weights on separate companies before changing defaults. Keep export and sending under explicit human control.

**Acceptance** A reviewer can remove a project, regenerate the draft and export it without reintroducing rejected evidence. Declining feedback leaves no stored draft or preference.
