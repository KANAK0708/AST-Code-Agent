# Implementation next steps

Project: AST-aware agentic RAG for repository-level code generation
Prepared: 2026-10-05
Status: plan and document revision; no application code or benchmark results have been produced.

## 1. Decisions to record before coding

The revised `PRD.md`, `TRD.md`, `ARCHITECTURE.md` and `MASTER_LLM_BUILD_PROMPT.md` are the working specification. Obtain the separately referenced thesis proposal and RACG research guide; they were not among the four files reviewed. Reconcile any conflicting research questions in an ADR instead of silently changing scope.

Create `docs/decisions.md` with these decisions and owners: thesis deadline; hardware (CPU, RAM, disk, GPU/VRAM); local versus remotely served open-weight model; repository data/privacy restrictions; Python-only scope; initial benchmark subset; task selection rules; and compute budget. Leave unresolved choices marked *provisional*, with a date for the Phase 0 pilot.

## 2. Set up the environment

Selected path: develop in Windows PowerShell with Windows Python 3.11, Node.js and Git. Docker Desktop uses WSL2 internally for Linux containers; no Ubuntu user distribution is planned. Confirm the Windows edition/build with `winver` and Docker Desktop's current compatibility requirements. Plan Docker's data location on D: because C: has only about 49 GB free.

In administrator PowerShell, install or update the WSL2 feature without a user distribution using Microsoft's documented option (where supported), then restart if prompted. Install Docker Desktop, select its WSL2 engine and Linux containers, and set its data location through Settings → Resources → Advanced. Verify from PowerShell:

```powershell
wsl --version
wsl --status
git --version
py -0p
node --version
npm --version
docker version
docker compose version
docker run --rm hello-world
Get-PSDrive -Name C,D
```

Install Windows Python 3.11 alongside existing Python 3.14. Record output in `docs/environment.md`. Create a repository and virtual environment on D: in PowerShell:

```powershell
New-Item -ItemType Directory -Path 'D:\projects\ast-agentic-rag' -Force
Set-Location 'D:\projects\ast-agentic-rag'
git init
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
```

Choose and pin tested package versions in project files. Check the disk/memory budget before attempting SWE-bench images; begin with one small pilot task. Keep Windows host paths and Linux container paths distinct in code and tests.

## 3. Create the repository skeleton

```text
frontend/src/{api,components,pages,types}/
backend/app/{api,core,db,models,services,providers,workers}/
backend/migrations/
research/{literature,protocols,task_manifests,analysis}/
evaluation/{adapters,metrics}/
configs/{baselines,ablations}/
sandbox/
tests/{unit,integration,e2e}/
scripts/
docs/adr/
artifacts/              # ignored by Git
```

Add `README.md`, `.gitignore`, `.env.example`, `compose.yaml`, Python packaging/lockfile, frontend package/lockfile, formatting and test configuration. The Docker Compose file should start PostgreSQL with pgvector and the API/worker. Keep the model provider optional for health checks. Add a one-command setup script and a one-command test script once dependencies are pinned.

## 4. Phase 0 research tasks, in order

1. **Formulate questions.** Write one primary research question about correctness/task completion and secondary questions about retrieval relevance, repair gains and cost. State falsifiable hypotheses; never assume the full system wins.
2. **Search and screen literature.** Search scholarly indexes and primary paper pages for repository-level generation/RAG, code retrieval, syntax-aware retrieval, graph context, and execution-feedback agents. Record query, search date, inclusion/exclusion rule, venue, DOI/URL and screening reason. Start with RepoCoder, RepoHyper, Repoformer, SWE-agent, original RepoBench and SWE-bench; extend to recent work before asserting a gap.
3. **Make a gap matrix.** For each paper, record task, retrieved unit, structure/graph use, verifier feedback, benchmark, controls, metric and limitation. State whether the thesis contribution is an algorithmic method, a controlled comparison, or an engineering integration supported by evidence.
4. **Choose benchmarks.** Keep completion tasks (RepoBench) and issue-resolution tasks (SWE-bench) as separate populations. Record benchmark revision, license, language filtering, exact task IDs, excluded tasks and reasons. Never mix their success rates into one unqualified number.
5. **Freeze the protocol draft.** Define B0–B4 and ablations; retrieval relevance labels; metric formulas; prompt/context policy; model/embedding versions; token and compute budgets; independent candidate sampling for Pass@k; paired statistical comparisons; planned confidence intervals; failure taxonomy; and treatment of timeouts/environment failures.
6. **Run a pilot.** Verify one repository can be cloned/snapshotted and one task's evaluation image can run. Tag pilot IDs so they cannot enter final estimates.

Deliverables: `RESEARCH_PLAN.md`, `EXPERIMENT_PROTOCOL.md`, `literature_matrix.csv` or Markdown table, `gap_matrix.md`, `task_manifest.json`, `docs/environment.md`, and architecture decisions. Phase 0 exits when the research questions, population, baselines, metrics and analysis are written down and a pilot evaluation works.

## 5. Phase 0 engineering vertical slice

Implement the smallest path that proves the architecture:

1. Define Pydantic `ExperimentConfig`, `RepositoryRef`, `GenerationRequest`, `PatchFile`, `Patch`, `JobStatus` and `FailureReport` models. Validate relative patch paths and allowed operations.
2. Add SQLAlchemy models/migrations for repositories, versions, files, jobs, experiments, runs and artifacts. Store immutable configuration JSON plus its canonical hash.
3. Implement `LLMProvider`, `EmbeddingProvider`, `LexicalIndex`, `VectorStore` and `SandboxRunner` interfaces. Create a deterministic mock model and fake embeddings for tests.
4. Implement `GET /api/v1/health`, `POST /api/v1/runs`, `GET /api/v1/jobs/{id}` and `GET /api/v1/runs/{id}`. Run jobs in a separate worker process; persist state before and after each step.
5. Build a one-page React UI that submits a fixed mock task, polls the job and displays a structured patch or classified failure.
6. Add an end-to-end test using the mock model: request → job → stored run → UI/API result. Restart the API between submission and status read to prove job state is durable.

Do not start benchmark scoring from this mock path. It validates infrastructure only.

## 6. Phase 1 baseline implementation backlog

Complete the following slices sequentially; finish each with a test and saved example run.

| Slice | Implementation | Evidence required |
|---|---|---|
| Repository snapshot | Allowlisted local path or safe archive upload; copy to immutable version; hash files/commit; discover Python sources. | Same input gives same version/content hash; traversal/link escape rejected. |
| Fixed chunk index | Specify tokenizer, chunk size, overlap, file exclusions, chunk IDs and index manifest. | Re-indexing an unchanged version is idempotent. |
| B0 | Task plus fixed repository metadata → model provider → validated structured patch. | No retrieved source code in saved prompt/evidence. |
| B1 | BM25 on fixed chunks; top-k and context budget; evidence with rank/score. | Relevant pilot symbols can be inspected in saved evidence. |
| B2 | Embed those same fixed chunks and query with pinned embedding model; pgvector adapter. | Same chunks and model lead to reproducible index metadata. |
| Final evaluator | Apply patch to disposable copy; run benchmark/task checks inside restricted container; store diagnostics. | B0–B2 scored by identical external evaluator; generated code never runs on host. |
| UI and provenance | Repository list, index status, task form, modes, job progress, patch and evidence. | Every displayed run maps to stored model, repository, config, prompt and output. |

At this stage, use a small pilot task manifest, one model revision, the same generation prompt policy and output schema, fixed decoding settings, and the same final evaluator. The initial patch contract can be a JSON object of changed relative paths and full file contents or unified diffs; choose one, validate it strictly and record the decision. `Pass@k` is deferred until multiple independent samples are generated.

## 7. Later phase handoffs

- **Phase 2:** Tree-sitter extraction of functions/classes/methods/imports; stable source locations; import, call and inheritance edges; unresolved static edges explicitly marked.
- **Phase 3:** independent lexical/dense candidates, RRF, bounded AST/graph expansion, optional reranking, deduplication, token budgeting and per-stage telemetry. Measure Recall@k and MRR only against documented labels.
- **Phase 4:** connect structural context to the same patch contract, implement reliable multi-file application and diff inspection, then compare B0–B3.
- **Phase 5:** add the bounded verifier state machine, error classification, targeted retrieval and repair. B4 uses the same retrieval configuration as its B3 comparison; final scoring remains external.
- **Phase 6:** freeze config and task manifest, run complete controlled comparisons and ablations, report per-task records, paired effects, uncertainty, costs and failure cases.
- **Phase 7:** write thesis from recorded evidence, export figures/tables and prove a clean-machine representative reproduction.

## 8. First two weeks checklist

| Day / window | Concrete output |
|---|---|
| Day 1 | Hardware inventory, missing-source request, decision log, research question draft. |
| Days 2–3 | WSL/Docker/Python/Node checks; source repository and lockfiles; health endpoint. |
| Days 4–5 | PostgreSQL migration, durable job record, mock model run and UI display. |
| Week 2 first half | Literature search log, evidence/gap matrix, benchmark task candidates. |
| Week 2 second half | One isolated evaluation pilot, protocol draft, B0–B4 config schemas, Phase 0 review. |

Do not interpret this calendar as evidence that Phase 0 is complete. Its exit gate depends on the research protocol and infrastructure pilot.

## 9. Open decisions requiring your input

The exact thesis deadline and weekly hours, compute budget, available GPU/VRAM, whether remote inference is permitted, and access to the missing proposal/research guide affect the benchmark size and model choice. Until those are known, keep model and benchmark subset provisional while completing the environment and mock vertical slice.

## Primary references checked

- [SWE-bench repository and Docker setup](https://github.com/SWE-bench/SWE-bench/blob/main/docs/guides/docker_setup.md)
- [Original RepoBench repository](https://github.com/Leolty/repobench)
- [RepoCoder paper](https://aclanthology.org/2023.emnlp-main.151/)
- [RepoHyper paper](https://arxiv.org/abs/2403.06095)
- [SWE-agent paper](https://arxiv.org/abs/2405.15793)
- [FastAPI background task caveat](https://fastapi.tiangolo.com/tutorial/background-tasks/)
- [pgvector documentation](https://github.com/pgvector/pgvector)
- [Docker resource limits](https://docs.docker.com/engine/containers/resource_constraints/)
- [Microsoft WSL installation](https://learn.microsoft.com/en-us/windows/wsl/install)
