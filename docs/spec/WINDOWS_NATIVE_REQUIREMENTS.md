# Project requirements: Windows development path

**Decision:** Develop the API, worker, frontend and research scripts in Windows PowerShell. Use Docker Desktop with its WSL2 backend for PostgreSQL and isolated Linux evaluation containers. No Ubuntu user distribution is planned.
**Recorded:** 7 October 2026. Installation and compatibility checks remain pending.

## What the machine already has

| Requirement | Current record | Why it is needed |
|---|---|---|
| Intel i5-14450HX, 10 cores / 16 logical processors | Available | Indexing, container builds and benchmark runs. |
| 24 GB system RAM | Available | Database, backend, frontend, containers and model offload. |
| NVIDIA RTX 3050, 6 GB dedicated VRAM | Available | Candidate local model inference; 6 GB is the practical dedicated GPU limit. |
| D: with 272 GB free | Available | Docker data, model files, repository snapshots and benchmark artifacts. |
| Git 2.54.0 | Installed | Version control and experiment commit IDs. |
| Node.js 24.16.0 / npm 11.13.0 | Installed | React/TypeScript frontend. |
| Python 3.14.5 | Installed | Existing Windows Python; project uses a separate 3.11 environment after compatibility validation. |

## Install or configure before the first working prototype

| Requirement | Why | Manual setup / verification |
|---|---|---|
| Confirm Windows edition/build and virtualization | Docker Desktop depends on compatible Windows and hardware virtualization. | Run `winver`; check Task Manager → Performance → CPU → Virtualization. Registry reported build 26200/25H2 but an older Windows 10 Home label, so use `winver` to settle the display. Compare with [Docker's current requirements](https://docs.docker.com/desktop/setup/install/windows-install/). |
| WSL2 feature, without a user Linux distribution | Supplies the Linux backend used by Docker Desktop. Ubuntu is not required for this path. | In elevated PowerShell, use the no-distribution WSL installation option described by [Microsoft](https://learn.microsoft.com/en-us/windows/wsl/basic-commands), restart, and check `wsl --version` and `wsl --status`. |
| Docker Desktop, Linux containers, WSL2 engine | Runs PostgreSQL and generated-code evaluation in Linux containers. | Install from [Docker](https://docs.docker.com/desktop/setup/install/windows-install/); select WSL2/Linux containers; check `docker version`, `docker compose version`, `docker run --rm hello-world`. Docker says Windows terminals can use this backend without a separate distro. |
| Docker data location on D: | C: has 49.2 GB free; SWE-bench suggests at least 120 GB free for its evaluation setup. | In Docker Desktop, use Settings → Resources → Advanced for the WSL data location, then verify where image data is stored. Keep repository/model/benchmark artifacts on D:. [Docker WSL guide](https://docs.docker.com/desktop/features/wsl/) |
| Python 3.11 for Windows and `.venv` | Isolates the backend and ML dependencies from Python 3.14. | Install from [Python.org](https://www.python.org/downloads/windows/), confirm `py -0p`, run `py -3.11 -m venv .venv`, activate `.\.venv\Scripts\Activate.ps1`. Pin tested dependencies. |
| PostgreSQL + pgvector Docker image | Stores run metadata and dense vectors. | Pin an image tag/digest in `compose.yaml`; start DB; apply migrations; verify `CREATE EXTENSION vector`. [pgvector](https://github.com/pgvector/pgvector) |
| Git repository and storage layout | Tracks implementation and exact experiment code revisions. | Put project under D:, add `.gitignore`, keep secrets/model weights/artifacts out of Git, record commit hashes. |
| `.env.example` and local `.env` | Supplies database URL, artifact paths and provider settings. | Commit only `.env.example`; keep `.env` private. |

## Application dependencies to add by phase

| Phase | Requirement | Why it is needed |
|---|---|---|
| 0 | FastAPI, Pydantic, Uvicorn | Typed REST API and health endpoint. |
| 0 | SQLAlchemy, Alembic, PostgreSQL driver | Persistent schema, migrations and immutable run/job records. |
| 0 | React, TypeScript, Vite | Research demo UI and typed API requests. |
| 0 | Deterministic mock model and test tools | Reproducible end-to-end smoke tests before real inference. |
| 1 | BM25 adapter | B1 lexical retrieval baseline. |
| 1 | Embedding model, pgvector adapter | B2 dense retrieval baseline; pin model revision and vector dimension. |
| 1 | Replaceable Code LLM provider | B0–B4 generation using a controlled model revision. Test memory/speed against 6 GB VRAM; allow an approved remote endpoint if policy permits. |
| 1 | Restricted final-evaluation container | Scores all modes identically without executing generated code on Windows. |
| 2 | Tree-sitter Python bindings and Python grammar | Parses functions, classes, methods, imports and source locations. [Python bindings](https://github.com/tree-sitter/py-tree-sitter) |
| 2 | Relational graph edge tables | Import, inferable call and inheritance links. |
| 3 | RRF fusion, graph expansion, context budgeter | B3 structural hybrid retrieval and measured context selection. |
| 4 | Structured patch validator and diff viewer | Safe, inspectable multi-file changes. |
| 5 | Containerized syntax, flake8, mypy, pytest checks | Diagnosis and bounded B4 repair cycles. |
| 6 | Benchmark adapters and analysis libraries | SWE-bench/RepoBench runs, metrics, paired comparisons and exports. |

## Manual experiment settings to freeze

Record the repository commit and content hash; benchmark version and task IDs; model and embedding revisions; prompts; chunking/tokenizer; top-k; fusion constant; AST/graph hop and node limits; context budget; decoding settings and random seed; sandbox image/check commands; repair cycle/time limits; evaluator version; inclusion/exclusion rules; and metric definitions. Save a canonical configuration hash with every run. These settings make B0–B4 and ablations comparable and reproducible.

## Windows-specific checks

- Normalize Windows host paths before mounting them into Linux containers; test spaces, case differences, symlinks and traversal attempts.
- Keep evaluation commands inside the container. A user task or model output must never become a direct PowerShell command.
- Verify that test scripts, line endings and file permissions work in the Linux container even when source files are created on Windows.
- Keep API/worker and frontend setup scripts in PowerShell. Put benchmark-specific Linux commands inside Dockerfiles or container scripts.
- Bind local development services to localhost until authentication and deployment are designed.

## Storage expectation

No additional drive is required for an initial pilot if Docker and large artifacts are placed on D:. Your D: drive has 272 GB free versus SWE-bench's 120 GB free-space guidance, leaving about 152 GB beyond that minimum. The total is not a guarantee for a full benchmark cache; the [SWE-bench guide](https://github.com/SWE-bench/SWE-bench/blob/main/docs/guides/docker_setup.md) describes cache settings that can consume much more. Monitor `docker system df` and begin with a small task subset.

## Installation order

1. Run `winver` and check virtualization and drive space.
2. Install/update WSL2 without a user distribution; restart and verify.
3. Install Docker Desktop, select Linux containers/WSL2, move its data location to D:, and run `hello-world`.
4. Install Windows Python 3.11; create `.venv`; verify `py -0p` and `python --version` inside the environment.
5. Create the D: project folder, Compose database, migration and API health check.
6. Bootstrap the frontend and a deterministic mock-model run.
7. Add retrieval/model/benchmark dependencies only when their phase starts; pin tested versions and run one benchmark pilot.
