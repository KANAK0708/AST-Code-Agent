TECHNICAL REQUIREMENTS DOCUMENT (TRD)
Master’s Thesis Project Specification • AST-Aware Agentic RAG for Repository-Level Code Generation

# 1. Technical Principles
- Modular research architecture
- Reproducibility first
- Provider abstraction for models/stores
- Asynchronous long-running jobs
- Strict sandboxing
- Traceability from task → retrieval → prompt → patch → verification → metric

# 2. Recommended Stack

These are Phase 0 implementation defaults, not claims that compatibility or available hardware has already been validated. Pin exact versions and container image digests in lockfiles after the environment pilot; record changes in an architecture decision record (ADR).

| Layer | Initial choice | Rationale / validation |
|---|---|---|
| Host development | Windows PowerShell with Python 3.11 and Node.js; Docker Desktop WSL2 backend for Linux containers, without an Ubuntu user distribution | Selected development path. Verify Windows/Docker compatibility, path handling, Docker storage on D:, and benchmark execution before finalizing it. |
| Backend | Python 3.11 or another supported version selected in Phase 0; FastAPI and Pydantic | Python-first research implementation and typed HTTP contracts. |
| Frontend | React, TypeScript, Vite, a supported Node.js LTS release | Component-based UI with typed API clients. |
| Persistence | PostgreSQL, SQLAlchemy, Alembic | Relational provenance, migrations, and transactional run state. |
| Dense index | pgvector behind `VectorStore` interface | Keeps metadata and vectors close for the first prototype; record embedding model and dimensionality. |
| Lexical index | BM25 through a replaceable adapter with persisted index manifest | Preserves a true lexical baseline independent of the dense index. |
| Parser and graph | Tree-sitter with Python grammar; relational edge tables | Semantic source units and bounded graph traversal without a graph database. |
| Generation | `LLMProvider` interface to an open-weight code model served locally or remotely | One pinned model/revision across controlled configurations; mock provider for deterministic tests. |
| Jobs | Dedicated worker process with durable PostgreSQL job records | Indexing and benchmark runs survive API requests; do not rely on in-process FastAPI background tasks for long jobs. |
| Verification | Disposable Docker containers with CPU, memory, process, network and wall-clock limits | Generated code is never executed directly on the host. |
| Analysis | pandas and SciPy; versioned analysis scripts | Per-task results, paired comparisons and figures. |

Secrets belong in local environment variables or a secret manager. Commit `.env.example`, never credentials. Keep repositories and large experiment artifacts on disk with hashes/paths in PostgreSQL. A hosted inference endpoint may be used only if thesis policy and repository data permissions allow it.

# 3. Service Boundaries
- Repository Service: source snapshot/version metadata and file discovery.
- Parser Service: Tree-sitter parsing and semantic entity extraction.
- Graph Service: dependency edges and bounded graph traversal.
- Retrieval Service: BM25, dense, hybrid fusion, reranking and expansion.
- Context Service: deduplication, ordering and token budgeting.
- LLM Service: provider abstraction, structured patch generation.
- Sandbox Service: isolated execution and resource limits.
- Verification Agent: error classification, targeted retrieval and repair control.
- Evaluation Service: benchmark adapters, metrics and aggregation.
- Experiment Service: immutable run configurations and provenance.

# 4. Core API

Use `/api/v1` and publish an OpenAPI schema. All write requests are validated. Long operations return `202 Accepted` with a job ID; GET endpoints expose durable job state (`queued`, `running`, `succeeded`, `failed`, `cancelled`) and a structured error. Pagination applies to large evidence/event lists.

| Endpoint | Purpose / main response |
|---|---|
| `GET /api/v1/health` | API/database readiness; no model call. |
| `POST /api/v1/repositories` | Register an allowlisted local repository or upload an archive; return repository ID. |
| `GET /api/v1/repositories` and `GET /api/v1/repositories/{id}` | List/detail with version, file count, language, index status and timestamp. |
| `POST /api/v1/repositories/{id}/versions` | Snapshot a source revision and return version ID. |
| `POST /api/v1/repository-versions/{id}/index-jobs` | Queue indexing; return job ID. |
| `GET /api/v1/jobs/{id}` | Status, progress, timestamps, failure category and artifact links. |
| `POST /api/v1/runs` | Submit repository version, task, model, retrieval mode, context budget and verifier limits; return run/job IDs. |
| `GET /api/v1/runs/{id}` | Status, frozen configuration and summary. |
| `GET /api/v1/runs/{id}/evidence` | Ranked items, source, scores, graph relationships, inclusion reason and final context. |
| `GET /api/v1/runs/{id}/patches` | Structured changed paths, unified diffs and validation status. |
| `GET /api/v1/runs/{id}/verification` | Ordered cycles, checks, diagnostics and repair decisions. |
| `POST /api/v1/experiments` | Create immutable experiment configuration/task manifest; return ID. |
| `POST /api/v1/experiments/{id}/jobs` | Queue the configured benchmark run. |
| `GET /api/v1/experiments/{id}/results` | Per-task/aggregate metrics and population metadata. |
| `GET /api/v1/experiments/{id}/exports?format=csv|json` | Download traceable result records. |

The API never accepts a shell command or arbitrary host path for execution. Archive uploads reject traversal, absolute paths, links escaping the snapshot, excessive size and unsupported file types. Auth can be omitted for a single-user local prototype, but the API must bind to localhost until an authenticated deployment is designed.

# 5. Database Schema
repositories: id, name, source_uri, language_set, created_at
repository_versions: id, repository_id, commit_hash, content_hash, indexed_at
files: id, repository_version_id, path, language, content_hash
code_entities: id, file_id, type, name, signature, start_line, end_line, source
dependencies: id, repository_version_id, source_entity_id, target_entity_id, edge_type
chunks: id, entity_id, text, embedding_id, lexical_id
experiments: id, name, config_json, created_at
experiment_tasks: id, experiment_id, benchmark, task_id
runs: id, experiment_id, task_id, model_id, status, seed, timestamps
retrieval_runs: id, run_id, method, top_k, fusion_config, context_budget
retrieved_context: id, retrieval_run_id, chunk_id, rank, score, reason
generation_runs: id, run_id, prompt_hash, output_artifact, model_metadata
verification_runs: id, run_id, cycle, status, duration
verification_events: id, verification_run_id, tool, exit_code, stdout, stderr, error_type
patches: id, generation_run_id, file_path, diff, syntax_status
evaluation_results: id, run_id, metric, value, population, aggregation

## 5.1 Schema constraints and artifact policy

Use UUID primary keys; foreign keys and unique constraints include `(repository_id, commit_hash/content_hash)` for versions, `(repository_version_id, path)` for files, and `(run_id, cycle)` for verification runs. Store immutable configuration JSON plus a canonical hash on experiments/runs. Store repository snapshots, raw prompts, model outputs, diffs and logs as hashed, versioned artifacts; database rows reference their relative paths and checksums. Keep the index key bound to repository content hash, chunking configuration, parser version and embedding model revision. Store retrieval stage events so candidate generation, fusion, expansion, reranking and budgeting can be analyzed separately. Add `jobs` and `artifacts` tables to the initial schema.

# 6. Non-Functional Requirements
- Security: isolated sandbox, path traversal protection, resource/time limits.
- Performance: asynchronous indexing and verification; cache reusable indexes.
- Reliability: idempotent indexing jobs and explicit run states.
- Observability: structured logs and correlation/run IDs.
- Reproducibility: immutable configuration snapshots.
- Maintainability: provider interfaces and modular services.
- Usability: retrieval evidence and verification results must be human-readable.

# 7. Testing Strategy
- Unit: parser, chunker, graph extractor, rank fusion, context budgeter, metric calculators.
- Integration: repository → index → retrieve; retrieve → generate; generate → sandbox.
- Security: malicious path, resource exhaustion, command injection and container isolation tests.
- E2E: sample repository with deterministic mock model.
- Research validation: benchmark protocol and metric sanity checks.

# 8. Deployment
Local-first: Docker Compose for PostgreSQL/vector storage/backend/frontend. GPU model inference may run on the host or a separate model service. The thesis prototype should remain usable with hosted/local model adapters so hardware limitations do not invalidate the architecture.

Selected local setup: run the API, worker, analysis and frontend on Windows; use Docker Desktop's WSL2 backend for PostgreSQL and sandboxed Linux evaluation. A user Ubuntu distribution is not required. Keep PowerShell setup commands and Windows paths in the README, and test host-to-container path translation explicitly. Store Docker data and large benchmark/model artifacts on D: after verifying the actual configured locations.

# 9. Technical Decisions to Validate During Phase 0
- Exact embedding model
- Exact Code LLM and quantization
- SWE-bench subset/environment
- RepoBench version/configuration
- Cross-encoder availability
- pgvector vs FAISS/Chroma
- Call-graph extraction accuracy
- Statistical test plan

# 10. Experiment contract and phase ownership clarification

Canonical modes: B0 = no retrieval; B1 = BM25 on fixed text chunks; B2 = dense retrieval on the same fixed text chunks; B3 = syntax-aware chunks plus bounded graph evidence using a frozen hybrid policy; B4 = the identical B3 retrieval policy with bounded verification-driven repair. To isolate individual contributions, additionally run named ablations for AST off, graph off, fusion off, reranker off and repair off. Record exact prompt/context differences; use the same model revision, task manifest, output contract, final evaluator and budget where the comparison permits.

Phase 1 implements minimal structured patch generation and a disposable final-evaluation sandbox because B0–B2 need comparable outputs and execution-based scoring. Phase 4 improves repository-aware multi-file generation using structural evidence. Phase 5 adds iterative diagnosis, targeted retrieval and repair. The final evaluator applies equally to all modes; only B4 may use verifier feedback during generation. Phase 0 pilot runs check infrastructure and are excluded from final estimates.

Before final experiments, freeze the task manifest, inclusion/exclusion rules, relevance-label policy, model/embedding revisions, prompts, decoding settings, top-k, token budgets, graph limits, verifier limits, success metrics and analysis script commit. `Pass@k` requires multiple generated candidates; repair iterations are not independent candidates. Report RepoBench completion and SWE-bench issue-resolution results separately. Keep gold patches and hidden final tests out of retrieval and repair context.

# Detailed Phase-Wise Development Plan
This plan is the authoritative development sequence for the thesis. Each phase combines research work, engineering work, experiments, deliverables, and exit criteria. A phase should be considered complete only when its exit criteria are satisfied; later phases must not be used to silently change the experimental protocol.

## Phase 0 — Research Foundation & Experimental Design
Objective: Establish the research problem, defensible gap, hypotheses, benchmarks, and controlled experimental methodology before freezing the implementation.
Research work:
- Conduct a structured literature review on repository-level code generation, Retrieval-Augmented Code Generation, code retrieval, AST-aware retrieval, graph-guided retrieval, repository-level benchmarks, and agentic verification.
- Build a literature/gap matrix mapping existing methods, limitations, datasets, metrics, and the proposed investigation.
- Finalize research questions and hypotheses.
- Identify which parts of the proposed architecture are established techniques and which combination/behavior is being experimentally investigated.
- Select benchmark/task populations and define inclusion/exclusion criteria.
- Define the experimental protocol, metrics, statistical analysis plan, and threats to validity.
Coding work:
- Create the repository skeleton.
- Create configuration management and experiment configuration schemas.
- Create initial database schema/migrations.
- Create provider interfaces for LLM, embeddings, retrieval, and sandbox components.
- Create a minimal frontend/backend health-check vertical slice.
Experiments:
- Validate benchmark/task availability and execution environment.
- Run small pilot retrieval/generation tests only to validate infrastructure, not as final evidence.
Deliverables:
- Literature review matrix.
- Research-gap matrix.
- Research questions and hypotheses.
- Benchmark/evaluation protocol.
- Initial PRD, TRD and architecture.
- Repository skeleton and development environment.
Exit criteria:
- Research questions and hypotheses are documented.
- Benchmark/task population is fixed or explicitly justified.
- Baseline/ablation configurations are defined.
- Evaluation metrics and statistical analysis plan are defined.
- Architecture decisions are documented sufficiently to begin implementation.

## Phase 1 — Baseline Repository Pipeline
Objective: Establish a reproducible baseline against which the proposed structural system can be compared.
Research work:
- Define the baseline retrieval assumptions and ensure they are consistent across experiments.
- Document exactly what context each baseline receives.
Coding work:
- Implement repository ingestion and versioning.
- Implement source-file discovery and metadata extraction.
- Implement BM25 retrieval.
- Implement dense retrieval.
- Integrate the selected Code LLM through a provider abstraction.
- Implement basic repository-aware prompt construction.
- Implement structured multi-file patch output.
- Implement initial frontend for repository selection, task submission and run status.
- Implement experiment/run provenance storage.
Experiments:
- B0 — Vanilla Code LLM with no retrieval.
- B1 — BM25/lexical RAG.
- B2 — Dense RAG.
- Verify that all baselines use controlled task sets and reproducible configurations.
Deliverables:
- Working baseline pipeline.
- B0/B1/B2 experiment runners.
- Initial evaluation scripts.
- Baseline result storage.
Exit criteria:
- A sample repository can be indexed.
- A task can run end-to-end from UI/API to model output.
- B0, B1 and B2 execute reproducibly.
- Retrieval evidence and generation outputs are stored.
- Automated tests cover the baseline pipeline.

## Phase 2 — AST & Dependency/Graph Indexing
Objective: Introduce structural code understanding and make AST/graph information independently measurable.
Research work:
- Study and document how AST-aware chunking differs from arbitrary text/token chunking.
- Define the structural entities used for retrieval.
- Define graph edge semantics and limitations of static analysis.
Coding work:
- Integrate Tree-sitter for the Python-first implementation.
- Extract functions, methods, classes, imports, signatures, docstrings and source locations.
- Build semantic AST-aware chunks.
- Extract import dependencies.
- Build statically inferable call relationships.
- Build class inheritance relationships where supported.
- Persist graph edges and structural metadata.
- Expose structural evidence in the frontend.
Experiments:
- Compare arbitrary text chunks with AST-aware semantic units.
- Measure structural retrieval quality.
- Evaluate dependency/call-graph expansion with bounded hop/node budgets.
Deliverables:
- AST parser/indexer.
- Structural chunker.
- Dependency/call graph.
- Structural metadata schema.
- AST/graph inspection UI.
- Retrieval experiment scripts.
Exit criteria:
- Representative repositories are parsed successfully.
- Semantic entities have stable source locations and identifiers.
- Graph construction is reproducible.
- Structural retrieval can be measured independently of generation.

## Phase 3 — Hybrid Retrieval, Reranking & Context Budgeting
Objective: Build the proposed hybrid retrieval layer and quantify retrieval improvements before adding the full agentic verifier.
Research work:
- Define the hybrid retrieval algorithm and candidate-selection policy.
- Establish RRF/reranking configuration and context-budget policy.
- Define retrieval metrics and ground-truth/required-context methodology where possible.
Coding work:
- Run BM25 and dense retrieval as independent candidate generators.
- Implement Reciprocal Rank Fusion (RRF).
- Implement AST-aware expansion.
- Implement dependency/call-graph expansion.
- Add optional cross-encoder reranking behind an adapter.
- Implement deduplication and context budgeting.
- Record provenance explaining why each context item was selected.
- Add retrieval-evidence visualization.
Experiments:
- B1 vs B2 vs hybrid retrieval.
- Fixed text chunks vs AST-aware chunks.
- Retrieval with/without graph expansion.
- Retrieval with/without reranking where feasible.
- Measure Recall@K, MRR and retrieval latency.
Deliverables:
- Hybrid retriever.
- RRF/reranking module.
- Context-budget module.
- Retrieval evaluation framework.
- Retrieval evidence dashboard.
Exit criteria:
- Retrieval configurations are reproducible.
- Retrieval metrics can be generated automatically.
- Context budgets are enforced.
- The selected retrieval pipeline can supply structured repository context to the generator.

## Phase 4 — Repository-Aware Multi-File Code Generation
Objective: Connect the structural retrieval system to controlled multi-file code generation.
Research work:
- Define what constitutes a repository-level task and a valid multi-file patch.
- Document prompt/context construction so generation comparisons remain controlled.
- Define patch correctness and task-completion criteria.
Coding work:
- Integrate the selected open-source Code LLM through the provider interface.
- Build context-enriched prompts containing task, file paths, symbols, signatures, dependencies and documentation.
- Implement structured multi-file patch generation.
- Implement patch validation and diff visualization.
- Add model/run metadata capture.
Experiments:
- Compare B0–B3 under controlled generation settings.
- Measure syntax/compile success and task/test success where execution is available.
- Analyze cases where structural retrieval changes the generated patch.
Deliverables:
- Repository-aware generation service.
- Multi-file patch representation.
- Diff viewer.
- Generation metadata/provenance.
- Initial end-to-end AST-aware generation experiment.
Exit criteria:
- A repository task can produce a structured multi-file patch.
- Generated patches can be applied to a disposable repository copy.
- Generation runs are reproducible from saved configurations.
- Initial comparison results are available.

## Phase 5 — Agentic Verification & Self-Repair
Objective: Add the execution-driven verification loop and measure whether feedback-guided repair improves outcomes.
Research work:
- Define verifier state transitions and stopping conditions.
- Define error taxonomy: generated-code, retrieval/context, environment/dependency, test-data, and infrastructure failures.
- Define self-healing convergence criteria.
Coding work:
- Implement isolated Docker/container sandbox.
- Add syntax/compile checks.
- Add flake8.
- Add mypy where applicable.
- Add pytest.
- Capture stdout, stderr, exit codes, stack traces and timing.
- Implement error classification.
- Implement targeted re-retrieval.
- Implement bounded repair generation.
- Implement configurable maximum cycles, time and resource budgets.
- Build verification timeline UI.
Experiments:
- Compare AST-aware generation with and without verification.
- Measure initial success vs post-repair success.
- Measure self-healing convergence rate.
- Measure number of verification cycles and latency.
- Categorize unrepaired failures.
Deliverables:
- Verification sandbox.
- Verification orchestrator.
- Agentic repair loop.
- Error taxonomy.
- Verification dashboard.
- Self-healing evaluation scripts.
Exit criteria:
- Generated code is never executed directly on the host.
- Verification runs are isolated and resource-limited.
- Failed runs produce structured diagnostics.
- Repair cycles are bounded and reproducible.
- End-to-end B4 pipeline is operational.

## Phase 6 — Benchmarking, Ablation, Statistical Analysis & Failure Study
Objective: Produce the evidence needed to answer the thesis research questions.
Research work:
- Freeze the final experimental protocol before final data collection.
- Run the complete benchmark/task population.
- Perform planned ablation studies.
- Analyze effect sizes and appropriate statistical tests.
- Build a failure taxonomy and qualitative case studies.
- Document threats to validity, limitations, reproducibility and compute constraints.
Coding/experiment work:
- Automate full benchmark execution.
- Store raw per-task results.
- Calculate aggregate metrics.
- Generate experiment tables and plots.
- Add experiment comparison dashboard/export.
- Implement result integrity checks.
Core configurations:
- B0 — Vanilla Code LLM.
- B1 — BM25/lexical RAG.
- B2 — Dense RAG.
- B3 — AST/graph-aware retrieval.
- B4 — AST/graph-aware retrieval + agentic verifier.
Recommended ablations:
- fixed text chunks vs AST-aware chunks;
- lexical vs dense vs hybrid retrieval;
- AST expansion on/off;
- graph expansion on/off;
- reranking on/off;
- verifier on/off;
- different verification-cycle limits where justified.
Deliverables:
- Final benchmark dataset/task manifest.
- Complete experiment logs.
- Metrics tables.
- Ablation tables.
- Statistical analysis.
- Failure analysis.
- Reproducibility package.
Exit criteria:
- All final experiments have immutable configurations.
- Every reported result can be traced to raw task-level records.
- Ablation results answer the contribution of individual components.
- Failure cases and limitations are documented.
- Research questions can be answered from collected evidence without inventing or selectively hiding results.

## Phase 7 — Thesis Writing, Reproducibility & Publication Package
Objective: Convert the research evidence and system into a defensible Master's thesis and reproducible research artifact.
Research work:
- Write methodology based on the final implemented system.
- Present research questions, hypotheses, datasets, experimental controls and metrics.
- Report results without changing the protocol after observing outcomes unless explicitly documented.
- Discuss findings, failure modes, limitations and threats to validity.
- Compare findings with the literature reviewed in Phase 0.
- Formulate future work from observed limitations rather than unsupported claims.
Coding/documentation work:
- Freeze the final code release.
- Clean repository and remove secrets/artifacts.
- Finalize README and setup scripts.
- Finalize PRD, TRD, architecture and experiment protocol.
- Package benchmark configuration and evaluation scripts.
- Export final result tables and figures.
Deliverables:
- Master's thesis manuscript.
- Research paper/manuscript draft.
- Final source repository.
- Reproducibility package.
- Architecture documentation.
- Experiment protocol.
- Final results and figures.
- Demonstration-ready web application.
Exit criteria:
- Thesis chapters are supported by traceable experimental evidence.
- Code and configuration required to reproduce key results are available.
- Limitations and threats to validity are explicit.
- Final system demonstration works from a clean setup.
