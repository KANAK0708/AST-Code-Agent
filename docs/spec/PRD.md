PRODUCT REQUIREMENTS DOCUMENT (PRD)
Master’s Thesis Project Specification • AST-Aware Agentic RAG for Repository-Level Code Generation

# 1. Product Definition
Product: A research-grade web prototype for repository-level code generation that retrieves structurally relevant code and iteratively verifies generated patches.
Primary user: researcher/student evaluating repository-level code generation. Secondary user: developer/reviewer exploring retrieval evidence and generated patches.

# 2. Product Goals
- Provide repository ingestion and structural indexing.
- Generate repository-aware multi-file code changes from natural-language tasks.
- Expose retrieval evidence so the researcher can inspect why context was selected.
- Verify generated code in an isolated environment and support bounded self-repair.
- Run controlled baseline/ablation experiments and export reproducible results.
- Separate the research evaluation layer from the interactive demo layer.

# 3. Non-Goals
- Production IDE replacement
- Unbounded autonomous coding
- Running generated code directly on the host
- Claiming research novelty or performance without experiments
- Supporting every programming language in the first thesis implementation

# 4. Users & Core Journeys
1. Index repository → inspect indexing status → view symbols/dependencies.
1. Enter task → choose experiment configuration → retrieve context → generate patch → verify → inspect repair cycles.
1. Select benchmark/task set → run experiment → inspect metrics → compare configurations → export results.
1. Open a run → inspect prompt/context, retrieved evidence, patch, diagnostics and final status.

# 5. Functional Requirements
FR-01 — Repository ingestion: Upload/select a repository and create a versioned index.
FR-02 — Structural parsing: Parse supported Python files with Tree-sitter and create semantic code units.
FR-03 — Dependency analysis: Extract imports and statically infer call/inheritance relationships where supported.
FR-04 — Lexical retrieval: Retrieve candidates using BM25.
FR-05 — Dense retrieval: Retrieve candidates using dense code embeddings.
FR-06 — Hybrid retrieval: Fuse lexical and dense candidates and optionally rerank.
FR-07 — AST/graph expansion: Expand selected candidates through structural relationships within configurable budgets.
FR-08 — Context assembly: Build a bounded, deduplicated prompt context.
FR-09 — Code generation: Generate structured multi-file patches through a replaceable Code LLM provider.
FR-10 — Verification: Run syntax, lint, type and test checks inside a sandbox.
FR-11 — Self-repair: Perform bounded repair cycles using diagnostics and targeted re-retrieval.
FR-12 — Experiment runner: Run B0–B4 configurations with immutable run metadata.
FR-13 — Evaluation: Calculate retrieval and generation/verification metrics.
FR-14 — Observability: Persist retrieval, generation and verification events.
FR-15 — Export: Export run-level and aggregate results as CSV/JSON.

# 6. Frontend Requirements
- Repository dashboard
- Indexing progress
- Task/generation workspace
- Retrieval evidence explorer
- Diff viewer
- Verification timeline
- Experiment/evaluation dashboard
- Run detail/audit page
- Global error/loading/empty states
- Responsive layout for desktop research use

# 7. Backend Requirements
- REST API via FastAPI
- Background job mechanism for indexing and long-running runs
- Provider interfaces for LLM, embeddings, vector store and sandbox
- Structured logging and run IDs
- Input validation and repository path isolation
- No direct arbitrary shell execution from API requests
- Versioned API contracts

# 8. Data & Storage Requirements
- PostgreSQL for metadata/provenance
- pgvector or replaceable vector-store adapter for embeddings
- BM25 index through a replaceable adapter
- Relational graph edge tables initially
- Filesystem/object storage for repository snapshots and generated artifacts
- Database migrations and seed/sample data

# 9. Success Criteria
- A clean end-to-end demo works on a small Python repository.
- Every retrieval mode produces inspectable evidence.
- Generated patches can be verified safely.
- B0–B4 can be executed under controlled settings.
- Results are reproducible from saved configurations.
- The system can produce evidence suitable for thesis analysis.

# 10. Research Acceptance Criteria
- Research questions and hypotheses are finalized before final experiments.
- Literature gap is supported by a documented evidence matrix.
- Baseline and ablation configurations are fixed before comparison.
- No metric is reported without task population and configuration.
- Failure cases are logged and analyzed, not hidden.
- Limitations and threats to validity are documented.

# 11. Phase Plan
Phase 0 — Research foundation: Literature review, gap matrix, RQs, hypotheses, benchmark/protocol selection, architecture freeze criteria.
Phase 1 — Baseline system: Repository ingestion + basic UI/API + vanilla/BM25/dense baselines.
Phase 2 — AST & graph: Tree-sitter semantic indexing, dependency/call graph, structural retrieval.
Phase 3 — Hybrid retrieval: Fusion, reranking, context budgeting, retrieval metrics.
Phase 4 — Generation: Multi-file patch generation and structured diffs.
Phase 5 — Verification agent: Sandbox, diagnostics, bounded self-repair.
Phase 6 — Evaluation: Benchmarks, ablations, statistics, failure taxonomy.
Phase 7 — Thesis output: Writing, figures, reproducibility package, paper manuscript.

# 12. Risks
- Model hardware limitations
- Benchmark environment complexity
- Static call-graph incompleteness
- Context-budget explosion
- Sandbox security
- Non-deterministic LLM outputs
- Confounding variables in ablations
- Novelty overlap with existing literature

# 13. Product acceptance and experiment-mode clarification

The initial release is local, single-user and Python-only. The complete research demo must support the documented repository, task, retrieval-evidence, patch/diff, verification-timeline, experiment-dashboard and run-detail views. Each view needs loading, empty and error states. Task submission returns a durable job ID; the browser polls job state and never runs generated code itself.

| Mode | User-visible behavior |
|---|---|
| B0 | Model receives task and fixed repository metadata only; no retrieved code. |
| B1 | BM25 context from fixed text chunks. |
| B2 | Dense context from those same fixed text chunks. |
| B3 | Frozen AST-aware, graph-bounded hybrid retrieval; no repair loop. |
| B4 | Same retrieval as B3, with bounded verification-driven repair. |

The final evaluator scores every mode under the same task-specific checks. A minimal isolated evaluator appears with Phase 1 baselines; Phase 5 adds the agent repair behavior. Every displayed metric identifies its benchmark/task population, model revision, experiment configuration and evaluation date. RepoBench completion and SWE-bench issue resolution appear in separate result groups. The interface must label incomplete/failed runs and environment failures rather than silently dropping them.

Acceptance checks: one Python repository can be indexed by version; a submitted task returns a saved structured patch or a classified failure; retrieval evidence explains each selected item; a run displays its complete prompt/context and diagnostics subject to secret redaction; B0–B4 can be replayed from stored configuration; per-task and aggregate CSV/JSON exports reconcile with dashboard totals.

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
