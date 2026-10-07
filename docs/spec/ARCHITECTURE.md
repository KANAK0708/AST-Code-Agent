SYSTEM ARCHITECTURE & RESEARCH ARCHITECTURE
Master’s Thesis Project Specification • AST-Aware Agentic RAG for Repository-Level Code Generation

# 1. Architectural Objective
The architecture must simultaneously function as a usable research prototype and as an experimental framework in which retrieval and verification components can be independently enabled/disabled.

# 2. High-Level Architecture
USER
  │
  ▼
WEB FRONTEND
  │
  ▼
FASTAPI APPLICATION / API GATEWAY
  │
  ├── Repository & Indexing Orchestrator
  │      ├── Tree-sitter Parser
  │      ├── Semantic Code Chunker
  │      ├── Dependency / Call Graph Builder
  │      ├── BM25 Index
  │      └── Dense Embedding + Vector Index
  │
  ├── Retrieval Orchestrator
  │      ├── BM25 Retriever
  │      ├── Dense Retriever
  │      ├── RRF Fusion
  │      ├── AST/Graph Expansion
  │      ├── Reranker
  │      └── Context Budgeter
  │
  ├── Generation Service
  │      └── Code LLM Provider
  │
  ├── Verification Agent
  │      ├── Sandbox
  │      ├── Syntax/Compile Check
  │      ├── flake8
  │      ├── mypy
  │      └── pytest
  │
  └── Evaluation / Experiment Service

PERSISTENCE
  ├── PostgreSQL + metadata
  ├── Vector index / pgvector
  ├── BM25 index
  ├── Repository snapshots
  └── Experiment artifacts

# 3. Research Control Plane
A configuration-driven experiment controller selects the active pipeline. This is essential for fair comparisons. B0–B4 must use the same task set, model where possible, output protocol, verification policy and evaluation scripts unless a research question explicitly requires otherwise.

# 4. Retrieval Architecture
- Candidate retrieval is parallel where practical: BM25 + dense.
- RRF merges rankings without requiring scores to be directly comparable.
- AST/graph expansion adds structurally connected entities within hop/node budgets.
- Reranking optionally reorders the merged candidates.
- Context budgeting removes duplicates and prioritizes task-relevant structural evidence.

# 5. Agentic Verification Architecture
The verifier is a bounded state machine rather than an unconstrained autonomous loop.
- GENERATED → VERIFYING
- VERIFYING → SUCCESS if required checks pass
- VERIFYING → DIAGNOSED if checks fail
- DIAGNOSED → RETRIEVING if missing/incorrect context is suspected
- RETRIEVING → REPAIRING
- REPAIRING → VERIFYING
- Any state → FAILED when cycle/budget limit is reached or infrastructure failure occurs

# 6. Security Architecture
- Run generated code only in isolated containers.
- Mount only a disposable working copy of the repository.
- Apply CPU, memory, process, network and wall-clock limits.
- Disable unnecessary host access and credentials.
- Sanitize repository paths and artifact names.
- Treat model output as untrusted input.
- Persist stdout/stderr for research but avoid secrets.

# 7. Data Flow
1. Repository is versioned and hashed.
1. Parser produces syntax-aware entities.
1. Entities and edges are persisted; embeddings and lexical entries are generated.
1. User task produces a retrieval query.
1. Retrieval produces ranked evidence with provenance.
1. Context builder creates the model prompt.
1. LLM produces a structured patch.
1. Sandbox applies patch to disposable copy and runs checks.
1. Diagnostics are classified and optionally trigger targeted re-retrieval.
1. Final run stores patch, evidence, diagnostics, metrics and status.

# 8. Architecture Decision Records to Create
- ADR-001 Python-first scope
- ADR-002 Tree-sitter semantic chunking
- ADR-003 PostgreSQL + vector storage
- ADR-004 RRF hybrid retrieval
- ADR-005 Provider abstraction for Code LLM
- ADR-006 Docker sandbox boundary
- ADR-007 Experiment configuration/provenance
- ADR-008 Benchmark/task protocol
- ADR-009 Statistical analysis plan

# 9. Thesis Research Architecture
The software architecture supports the research architecture: each component corresponds to an experimental factor. The thesis should report not only end-to-end performance but also retrieval quality, verification behavior, failure modes and ablation results.

# 10. Architecture Evolution
- MVP: monolithic FastAPI + modular Python services + React UI.
- Research scale: background workers and separate model/sandbox services.
- Optional later scale: queue, object storage, dedicated vector DB or graph DB. Avoid adding these until experiments require them.

# 11. Concrete boundaries and reproducibility decisions

The API validates input and writes durable jobs; a separate worker performs indexing, inference orchestration and experiments. The worker controls sandbox containers but generated code only runs inside a disposable repository copy in those containers. The browser reads status and evidence through the API. A run state machine moves `queued → indexing/retrieving → generating → verifying → repairing (B4 only) → succeeded/failed/cancelled`; each transition is persisted with a timestamp and failure category.

The storage boundary is: PostgreSQL for metadata/configuration/events, pgvector for dense vectors behind an adapter, a replaceable BM25 index for lexical retrieval, immutable filesystem repository snapshots, and hashed artifact files for prompts, outputs, diffs and raw logs. Relational edge tables implement import, inferable call and inheritance relationships. Stable entity IDs incorporate repository version, path, source range, parser/chunking versions and content hash. The index manifest records parser, embedding and lexical-index versions so stale indexes can be rebuilt.

For all modes, the same external final evaluator executes submitted patches. B0–B3 cannot use its feedback to revise a candidate. B4 can make bounded repair attempts inside the generation process, but its final patch is scored by that same external evaluator. A basic isolated evaluator is needed in Phase 1; Phase 5 adds diagnosis and repair. This prevents verifier access from being mistaken for a retrieval gain.

The research control plane freezes task set, model revision, prompt template, generation settings, context budget, top-k, graph limits, sandbox image and evaluator revision in a canonical configuration with a hash. Separate RepoBench and SWE-bench adapters preserve their distinct task types and outcome metrics. Pilot tasks are tagged and excluded from final results. Gold patches and held-out evaluator tests never enter indexing or repair prompts.

For sandbox execution, use read-only images, a disposable writable worktree, no host credentials, disabled network where task setup permits, CPU/memory/process/time limits, and no privileged mode or host Docker socket inside the sandbox. If benchmark dependencies need a networked build stage, prepare the image first, then run candidate code under the restricted runtime policy. Record any exceptions per task.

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
