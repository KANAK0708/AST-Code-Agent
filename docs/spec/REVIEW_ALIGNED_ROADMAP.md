# Review-aligned roadmap and working instructions

**Project:** AST-aware agentic retrieval-augmented code generation for Python repositories
**Plan date:** 5 October 2026 (India time)
**Source:** review-date screenshot plus the revised PRD, TRD, architecture and implementation guide in this folder.

## How to read the review percentages

The screenshot shows 25%, 35% and 40%, which sum to 100%. This plan treats them as **increments of total project work** allocated to each review. Thus the cumulative targets are 25%, 60% and 100%. If your department instead means a cumulative 25%, then 35%, then 40%, use the deliverable gates below but confirm the university's interpretation before placing percentages on slides. A percentage is earned by demonstrated, reviewed outputs, not by the calendar alone.

| Review | Official window | Increment | Cumulative | Phase allocation and presentation target |
|---|---|---:|---:|---|
| Review 1 | **7–9 Oct 2026** | 25% | 25% | Phase 0: research foundation, protocol draft, architecture decisions, environment inventory, and a minimal health/mock demonstration if working. |
| Review 2 | **28–30 Dec 2026** | 35% | 60% | Phase 1: baselines 15%; Phase 2: AST/graph 10%; Phase 3: hybrid retrieval 10%. Demonstrate B0–B3 retrieval/generation on pilot tasks with stored evidence. |
| Review 3 | **22–24 Feb 2027** | 40% | 100% | Phase 4: structural multi-file generation 10%; Phase 5: verifier/repair 15%; Phase 6: experiments 10%; Phase 7: thesis/reproducibility package 5%. Demonstrate B0–B4 and traceable final results. |

The weights above are a presentation/work allocation, not a prediction of how many hours each phase will take. Phase 0 normally needs more than four days for a thorough literature review; Review 1 should clearly label a literature matrix/protocol as **draft** where its search is incomplete. Do not claim 25% actual implementation if only planning is complete.

## Milestone calendar

| Internal deadline | Work and evidence gate |
|---|---|
| 5 Oct | Inventory hardware and installed tools; create research log, gap matrix template, question/hypothesis draft. |
| 6 Oct | Compare initial papers; choose preliminary benchmarks and baselines; record architecture/API/data-model decisions; attempt environment smoke checks. |
| 7–9 Oct, Review 1 | Show source-backed motivation, RQs, measurable hypotheses, B0–B4 design, pipeline, risk register, phase schedule, repository skeleton and any honestly working setup/mock demo. |
| 10 Oct–7 Nov | Complete Phase 0 research gaps and Phase 1 baselines. Internal gate: B0–B2 replay on one pilot task with immutable configurations. |
| 8–30 Nov | Phase 2 Tree-sitter entities and bounded graph edges. Internal gate: stable entity IDs, graph inspection and retrieval labels. |
| 1–24 Dec | Phase 3 hybrid retrieval, RRF, context budget and retrieval analysis. Freeze Review 2 demo by 24 Dec; use 25–27 Dec for fixes and slides. |
| 28–30 Dec, Review 2 | Show working B0–B3, retrieval evidence, retrieval metrics, sample patches, tests and remaining risk. |
| 31 Dec–20 Jan | Phase 4 structural multi-file generation and patch validation. |
| 21 Jan–5 Feb | Phase 5 restricted sandbox, diagnostics and bounded repair. |
| 6–18 Feb | Phase 6 frozen benchmark runs, ablations, paired analysis and failure study. Allow extra time for failed environments. |
| 19–21 Feb | Phase 7 manuscript/reproducibility packaging and clean demo rehearsal. |
| 22–24 Feb, Review 3 | Show B0–B4 controlled results, uncertainty/cost, failure cases, thesis chapters and clean reproduction. |

The December and February windows are deadlines, so aim to finish the demonstrable state several days before each window. If a phase exit gate fails, report the blocker and present the verified subset rather than fabricating completion.

## Step A — Prepare a work area and record what you have

1. Create the Windows project folder on D:, for example `D:\projects\ast-agentic-rag`, and keep Docker data and large experiment artifacts on D:.
2. Make a `docs/environment.md` file. Write down Windows version, CPU, installed RAM, free disk, GPU and VRAM, Docker status, Python version, Node version and date checked. This determines model size and benchmark feasibility.
3. Obtain the thesis proposal and RACG research guide named by the master prompt. The four supplied files do not include them. Put the authoritative references in `docs/source_inventory.md` and note any contradictions before changing scope.
4. Create `docs/decisions.md` for decisions still open: exact task subset, model, embedding model, inference location, compute budget, repository licenses, and whether the department expects the review percentages to be incremental or cumulative.
5. Create a Git repository and make the first commit containing only the specification, folder skeleton and decision log. Commit at each meaningful gate and write its commit hash on review slides.

## Step B — Install and check the development tools

In PowerShell, check the Windows edition/build, virtualization, WSL and installed tools:

```powershell
winver
wsl --status
git --version
py -0p
node --version
npm --version
Get-PSDrive -Name C,D
```

Install or update WSL2 as the backend feature using [Microsoft's instructions](https://learn.microsoft.com/en-us/windows/wsl/install); use its no-distribution option where supported so that no Ubuntu user distribution is installed. Restart when prompted. Check Docker Desktop's [current Windows requirements](https://docs.docker.com/desktop/setup/install/windows-install/) against `winver`, install Docker Desktop if compatible, choose the WSL2 engine and Linux containers, and configure its data location on D: in Settings → Resources → Advanced. Docker documents that its CLI works from a Windows terminal without a user Linux distribution. Verify in PowerShell:

```powershell
wsl --version
wsl --status
docker version
docker compose version
docker run --rm hello-world
```

Install Python 3.11 for Windows alongside the existing Python 3.14, then verify `py -0p`. Node.js and npm are already visible on Windows; keep their tested versions. Create the project and virtual environment in PowerShell:

```powershell
New-Item -ItemType Directory -Path 'D:\projects\ast-agentic-rag' -Force
Set-Location 'D:\projects\ast-agentic-rag'
git init
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
```

Use `.env.example` for names of environment variables, `.env` for local values, and add `.env`, `.venv`, model weights, benchmark images and `artifacts/` to `.gitignore`. No secrets belong in Git or screenshots.

Create a `compose.yaml` for PostgreSQL with pgvector. Start with `docker compose up -d db`; verify the health check and execute `CREATE EXTENSION vector` through a migration. Then run one Alembic migration and an API health check. Do not install a full SWE-bench image set yet: its [Docker guide](https://github.com/SWE-bench/SWE-bench/blob/main/docs/guides/docker_setup.md) documents substantial disk and RAM requirements. Validate one instance first.

**Environment gate:** all version checks work, Docker runs `hello-world`, PostgreSQL accepts a connection, the vector extension exists, and the API returns a healthy response. Save the commands and actual output in `docs/environment.md`.

For a first backend bootstrap, activate `.venv` and install only the Phase 0 API/database/test tools. Run these commands in the project root after creating `backend/`:

```powershell
python -m pip install fastapi 'uvicorn[standard]' pydantic sqlalchemy 'psycopg[binary]' alembic pgvector pytest httpx
python -m pip check
```

Move the selected versions into the project's `pyproject.toml` and a reproducible lockfile before anyone else sets up the project. Add Tree-sitter and the Python grammar in Phase 2; add a documented BM25 package in Phase 1; add embeddings and model-serving packages after hardware and model selection. Keep `pytest`, `flake8` and `mypy` available in the evaluator container as each check is introduced.

Create the initial frontend inside the project root after Node is working:

```powershell
npm create vite@latest frontend -- --template react-ts
cd frontend
npm install
npm run dev
```

The Vite setup creates `frontend/package.json` and a lockfile. Commit the lockfile. The backend will need a package entry point such as `backend/app/main.py`; once created, start it from the project root with `uvicorn backend.app.main:app --reload`. Confirm the generated OpenAPI page at `http://127.0.0.1:8000/docs` and the frontend address printed by Vite. These run commands only work after the corresponding files and imports have been implemented.

## Step C — Do the research work, with traceable evidence

1. **Define the question.** Draft one primary RQ: whether structural retrieval plus verification feedback improves repository task success against simpler baselines under a fixed model and budget. Draft secondary RQs for retrieval quality, repair gains, runtime/token cost and failure modes. Write null and alternative hypotheses; gains are not assumed.
2. **Search systematically.** Search ACL Anthology, ACM/IEEE or your library portal, arXiv and official benchmark repositories for repository-level code generation, code RAG, syntax-aware chunks, dependency graph retrieval, and repair agents. Log every query, date, database, screening rule and paper chosen. Start with [RepoCoder](https://aclanthology.org/2023.emnlp-main.151/), [RepoHyper](https://arxiv.org/abs/2403.06095), [SWE-agent](https://arxiv.org/abs/2405.15793), [RepoBench](https://github.com/Leolty/repobench) and [SWE-bench](https://github.com/SWE-bench/SWE-bench), then expand to later work.
3. **Extract comparable facts.** For each paper, record year, task, retrieval unit, AST/graph usage, verification feedback, dataset, metrics, code availability, limitations and what it implies for your thesis. One row per study in `research/literature/literature_matrix.csv`.
4. **Write the gap claim carefully.** State which ideas already exist. Identify the narrow question your controlled experiment can answer. Classify any contribution as a new method, measurement, or integration according to evidence. Have your supervisor review this wording before final experiments.
5. **Select benchmarks.** Keep repository completion (RepoBench) and real issue resolution (SWE-bench) in separate populations with separate adapters and result tables. Fix task IDs, language filter, repositories, difficulty/exclusion rules and exact benchmark revisions in `research/task_manifests/`.
6. **Define relevance labels.** Decide how retrieved functions/files are marked relevant, who annotates them, and how ambiguous cases are handled. Gold edited files are a useful proxy but may omit required read-only context.
7. **Write the protocol before results.** Specify B0–B4, ablations, model revision, embedding revision, decoding settings, prompt templates, chunking, top-k, context budget, graph hop/node budget, evaluator, failure policy, metrics and statistics. Decide in advance how missing results and infrastructure failures appear in denominators.
8. **Pilot once.** Run a tiny infrastructure pilot to establish that a task can be prepared and evaluated. Tag all pilot task IDs and exclude them from final estimates. Record the issue and fix in a lab log.

**Research gate:** the RQs, hypotheses, literature/gap matrix, task manifest and protocol exist in reviewable files. A claim of novelty or improvement needs actual paper comparison or experiments, respectively.

## Step D — Build the Phase 0 vertical slice

Create these folders and initial contracts:

```text
backend/app/api/            HTTP routes and request/response models
backend/app/db/             SQLAlchemy models and Alembic migration
backend/app/providers/      model, embedding, index and sandbox interfaces
backend/app/services/       orchestration, repository and experiment logic
backend/app/workers/        durable job execution
frontend/src/api/           typed HTTP client
frontend/src/pages/         repository, task, run and evidence pages
evaluation/adapters/        benchmark-specific task preparation and scoring
research/                   protocol, manifests, analysis
tests/                      unit, integration and end-to-end tests
```

Implement these steps in sequence:

1. Define typed request/response models for repository, task, run, job, patch and failure. Patch paths must be relative paths inside the snapshot.
2. Add initial tables for repositories, versions, files, jobs, experiments, runs and artifacts. Use migrations, not manual production edits. Store a canonical configuration hash and source commit hash.
3. Implement `GET /api/v1/health` and database readiness. Start API and database via documented commands.
4. Implement a deterministic `MockLLMProvider` returning a fixed structured patch. Add `POST /api/v1/runs` and `GET /api/v1/jobs/{id}`; a separate worker reads the queued job and saves a result.
5. Add a minimal React page: task field, submit button, job status, result or failure. Test that the page calls the backend and shows stored state after refresh.
6. Add one end-to-end test: submit a mock run, process the job, retrieve the saved patch. Add path-traversal rejection test for patch validation.

**Review 1 demo:** show the actual commands and endpoint response only if this slice passes. If it is unfinished by 7–9 October, show the committed specification, research matrix, environment proof and a precise next-step schedule instead of a mocked success screen.

## Step E — Implement Phase 1 through Phase 3 for Review 2

### Phase 1 — Baselines (10 October–7 November; 15% allocation)

1. Add safe repository registration: allowlisted local folders or validated uploaded archives. Copy source to an immutable snapshot; calculate commit/content hashes and a file manifest.
2. Discover Python files and apply a documented fixed text chunk policy: tokenizer, chunk size, overlap, exclusions and stable chunk IDs. Save an index manifest keyed to repository version and settings.
3. Build B0: task + fixed repository metadata → one pinned model provider → a structured patch. Persist prompt, model revision, output, timing and failure reason. B0 receives no retrieved code.
4. Build B1: index the same chunks with BM25; retrieve top-k, enforce a context budget and save ranks/scores/chunk paths. Generate through the same model and patch contract.
5. Build B2: embed those same chunks with one pinned embedding model; store vectors in pgvector; retrieve top-k and save evidence. Keep B1/B2 prompt, model and evaluator policies equal apart from retrieved context.
6. Implement a minimal restricted final evaluator. Apply each patch to a disposable worktree inside a container; run task checks and save exit codes, logs, duration and failure category. The same evaluator scores B0–B2. No baseline can use these diagnostics for a repair attempt.
7. Add repository/task/status/evidence/diff views and unit/integration tests. Run a small tagged pilot manifest and export task-level results.

**Exit gate:** B0–B2 run from saved configurations, produce inspectable patches/evidence, and can be scored identically on a pilot task.

### Phase 2 — AST and graph (8–30 November; 10%)

1. Add Tree-sitter Python parsing and tests using small representative repositories.
2. Extract functions, methods, classes, imports, signatures, docstrings, source ranges and parent relationships. Give each entity a stable ID.
3. Build syntax-aware chunks; retain the fixed chunks from Phase 1 as experimental controls.
4. Build import, inheritance and statically inferable call edges in relational tables. Mark unresolved/ambiguous calls; do not invent targets.
5. Expose a simple structural inspector: path → entities → source lines → edges.
6. Compare text-chunk and syntax-aware retrieval against the same relevance labels. Add bounded graph hop/node settings.

**Exit gate:** parsing and graph output are reproducible; structural retrieval can be evaluated without generation.

### Phase 3 — Hybrid retrieval (1–24 December; 10%)

1. Run BM25 and dense candidate retrieval independently; save each result list.
2. Fuse ranks with reciprocal rank fusion (RRF); record inputs and fused rank.
3. Expand through AST/graph edges within a configured hop and node budget. Deduplicate by entity/path/range.
4. Add an optional reranker behind an interface; keep it off unless available for every controlled comparison.
5. Select context within a measured token budget; persist the exact final context passed to the model and why each item was included.
6. Compute Recall@k, MRR and latency from documented relevance labels. Run AST-off, graph-off and fusion-off pilot ablations.
7. Plug the frozen B3 retrieval policy into generation and produce a Review 2 demonstration. B3 uses the same external evaluator and has no repair loop.

**Review 2 package:** live B0–B3 pilot; pipeline diagram; indexed repository counts; one evidence trace; one patch/diff; parser/graph examples; configuration hashes; retrieval table; tests and documented limitations. The result table must say *pilot* until the final task population is frozen.

## Step F — Implement Phase 4 through Phase 7 for Review 3

### Phase 4 — Structural multi-file generation (31 December–20 January; 10%)

1. Create a structured multi-file patch schema with operation, relative path, content/diff and precondition hash.
2. Add prompt templates containing task, exact file paths, retrieved symbols/signatures, dependency edges and generation constraints.
3. Validate patch paths, file operations, syntax, size and application against a disposable copy; show a unified diff and metadata.
4. Run B0–B3 through identical output and final-evaluation interfaces; analyze where structural context changes patch content.

### Phase 5 — Verification and bounded repair (21 January–5 February; 15%)

1. Harden the container runner: no privileged mode; no host credentials; disposable worktree; CPU/memory/process/time limits; network disabled during generated-code execution where dependencies permit. Build dependencies beforehand if needed.
2. Add syntax/compile, flake8, mypy (where appropriate) and pytest stages; store stdout, stderr, exit code and duration per check.
3. Classify generated-code, retrieval/context, environment/dependency, test-data and infrastructure failures. Give each category a reproducible rule and an `unknown` fallback.
4. Implement bounded state transitions: generate → verify → diagnose → targeted retrieval → repair → verify. Default to a small cycle limit, e.g. three; terminate on pass, limit, timeout or unrecoverable infrastructure error.
5. Save every decision, retrieved item, prompt, patch and check result. Show the cycle timeline in the UI.
6. Define B4 as B3 retrieval plus repair. Score the final B4 patch with the same external evaluator used for B0–B3.

### Phase 6 — Frozen experiments and analysis (6–18 February; 10%)

1. Freeze the final task manifest and all configuration/model revisions before collecting final results. Keep pilot tasks tagged and excluded.
2. Run B0–B4 over the same eligible tasks; retry only according to a prewritten infrastructure policy. Save raw per-task records, including failures/timeouts.
3. Run ablations: fixed versus AST chunks, lexical versus dense versus hybrid, graph on/off, reranker on/off when feasible, repair on/off and selected cycle limits.
4. Calculate benchmark-specific task success, syntax success, retrieval Recall@k/MRR, repair convergence, cycles, latency and token/cost measures. Calculate Pass@k only from multiple independent samples per task.
5. Use paired per-task differences and uncertainty intervals; identify failed tasks and inspect a reproducible sample qualitatively. Report environment failures and missing runs visibly.

### Phase 7 — Thesis and reproducibility (19–21 February; 5%)

1. Write methods from the frozen configuration and actual code; report results with task population, denominator, model and evaluator revision.
2. Include literature comparison, threats to validity, negative outcomes, compute limitations and failure cases.
3. Export raw results, tables and figures; finish README, setup commands, migrations, API docs and sample run.
4. Recreate one representative experiment from a clean checkout; save the command transcript and outcome.

**Review 3 package:** working B0–B4 demo, evaluation dashboard, frozen manifests/configurations, raw task records, ablations, plots, failure taxonomy, thesis chapters and clean setup transcript. Label any incomplete benchmark or manuscript section honestly.

## A repeatable daily workflow

1. Open the latest `EXPERIMENT_PROTOCOL.md`, phase checklist and issue board. Choose one small task with a concrete acceptance check.
2. Record the task, assumption and planned verification in a lab notebook or issue.
3. Make one change in a branch, with tests that exercise the actual behavior or failure boundary.
4. Run the relevant test, migration or pilot; save its command, output path, configuration hash and code commit.
5. Update documentation and the decision log when behavior or assumptions change.
6. Commit the verified slice. Keep generated artifacts and secrets out of Git.
7. At the end of each week, update a phase scorecard: planned, working, tested, blocked and next gate.
8. One week before a review, stop adding optional features, rehearse the demo and build slides from reproducible evidence.

The resulting data flow should be:

```text
versioned repository → index (text + AST + graph) → task/configuration
→ candidate retrieval → fusion/expansion/budget → pinned Code LLM
→ validated patch → isolated verifier → optional bounded repair
→ external final evaluator → per-task records → analysis/dashboard/thesis
```

## Review slide outline

Use the same outline for each review, updating only evidence: (1) problem and research gap; (2) research questions and baselines; (3) phase/percentage scorecard; (4) architecture; (5) live demo or recorded command transcript; (6) tests and task-level results with denominators; (7) limitations and failed cases; (8) next phase, dates and risks. Keep a backup of slides, code commit, environment record and sample run logs.

## Immediate priorities for 5–9 October

Because Review 1 starts in two days, prioritize a defensible package: hardware/environment inventory; literature matrix with traceable sources; explicit RQs/hypotheses; benchmark and experiment protocol draft; architecture diagram and folder structure; detailed December/February schedule; and, only if it passes, a mock API/UI health demonstration. Ask the supervisor or coordinator what the percentage labels mean. Record the answer in the protocol or review notes.
