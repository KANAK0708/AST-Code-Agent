MASTER BUILD PROMPT FOR ANOTHER LLM
Master’s Thesis Project Specification • AST-Aware Agentic RAG for Repository-Level Code Generation

# How to use this prompt
Give the entire prompt below to the coding/build LLM. It is intentionally written as an engineering contract: the LLM must not jump straight to coding, must preserve the thesis research design, and must produce a reproducible research prototype.

# Input availability and execution clarification

This document is an engineering prompt for a future build LLM. The four-file package currently contains this prompt, PRD, TRD and architecture. The thesis proposal and RACG research guide named below were not included in the package reviewed on 2026-10-05. A build LLM must mark them as missing inputs, request them when needed to settle research scope, and proceed with documented provisional assumptions where possible. It must not claim those sources were reviewed or that experiments were performed.

Use the canonical B0–B4 definitions, early final-evaluator boundary, and experiment controls in the revised TRD/architecture. The existing Phase 0–7 plan remains the development sequence. Phase 1's basic patch generator is a baseline implementation; Phase 4 strengthens structural multi-file generation. Phase 1 needs a minimal isolated final evaluator; Phase 5 adds feedback-based repair. Instructions in this reusable prompt to pause for approval apply to a future implementation request, not to the separate document-editing request that produced this revision.

# Master Prompt
You are the lead software architect, ML engineer, research engineer, and technical project manager for a Master's thesis titled:
“AST-Aware Agentic Retrieval-Augmented Code Generation for Repository-Level Software Development”
SOURCE OF TRUTH
Use the attached thesis proposal and RACG research guide as the primary project specification. Do not silently replace their terminology or research design with a different architecture. If a requirement is missing, state the assumption explicitly and choose the simplest reproducible option.
THESIS PURPOSE
Build a research prototype that investigates whether combining:
1. lexical retrieval (BM25),
2. dense semantic retrieval,
3. AST-aware structural information,
4. dependency/call-graph information, and
5. an execution-driven agentic verification loop
can improve repository-level, multi-file code generation compared with weaker baselines.
RESEARCH QUESTION
Does AST-aware hybrid retrieval plus automated execution feedback improve repository-level code-generation correctness and task completion compared with vanilla LLM generation and text-only RAG?
CORE HYPOTHESIS
AST-aware retrieval combined with automated execution feedback will improve retrieval quality, compilation/test success, and repository-level task completion. This is a hypothesis to be tested experimentally, not an assumed result.
NON-NEGOTIABLE RESEARCH BASELINES
Implement experiment configurations that isolate contributions:
B0 — Vanilla Code LLM, no retrieval.
B1 — Naive lexical RAG using BM25 over raw/text chunks.
B2 — Standard dense RAG using arbitrary token/character chunks.
B3 — AST-aware retrieval using syntax-aware chunks plus dependency/call-graph context.
B4 — Full system: AST-aware retrieval + hybrid retrieval/reranking + agentic execution verifier/self-repair.
The system must log every experiment configuration so results can be reproduced.
TECHNICAL SCOPE
Target the first implementation at Python repositories because Tree-sitter parsing, pytest, flake8, and mypy provide a manageable end-to-end environment. Keep the architecture modular so additional languages can be added later.
SYSTEM PIPELINE
Repository
→ Repository ingestion
→ Tree-sitter AST parsing
→ syntax-aware entities/chunks
→ imports/dependency extraction
→ call/dependency graph construction
→ lexical index + dense vector index
→ user task
→ hybrid retrieval
→ graph/AST expansion
→ reranking and context budgeting
→ repository-aware Code LLM
→ multi-file candidate patch
→ isolated verification sandbox
→ pytest/flake8/mypy/compiler feedback
→ error classification
→ targeted re-retrieval
→ repair generation
→ re-verification
→ verified patch or structured failure report.
FRONTEND REQUIREMENTS
Build a clean research-demo web UI. It must NOT be a generic chatbot only.
Required screens:
1. Project/Repository screen
   - upload/select a repository
   - repository name, language, file count, indexed status
   - indexing progress
   - last index timestamp
   - index version/hash
2. Task/Generation screen
   - natural-language software task input
   - selected repository
   - retrieval mode: Vanilla / BM25 / Dense / AST-Aware / Full Agentic
   - model selection
   - max context/token budget
   - maximum verification cycles
   - Generate button
   - live pipeline status
3. Retrieval Evidence screen
   - retrieved files/functions/classes
   - retrieval scores
   - retrieval source: BM25, dense, AST, graph
   - graph relationships
   - why an item was included
   - final context passed to the LLM
   - top-k and reranking information
4. Generation/Changes screen
   - generated files
   - unified diffs
   - syntax/compile status
   - model output
   - generation metadata
5. Verification/Agent screen
   - verification cycle number
   - pytest/flake8/mypy results
   - stdout/stderr/stack trace
   - detected error category
   - context re-retrieval decision
   - repair attempt
   - final pass/fail
6. Evaluation dashboard
   - benchmark/task counts
   - Pass@k
   - compilation/syntax success
   - test success
   - retrieval Recall@k
   - MRR
   - self-healing convergence rate
   - number of verification cycles
   - latency/cost if measurable
   - baseline comparison tables
   - ablation comparison
   - export results as CSV/JSON
FRONTEND ENGINEERING
Use a component-based frontend such as React + TypeScript. Keep API calls separate from UI components. Use typed request/response models. Add loading, empty, error, retry, and long-running-job states. Do not expose unsafe shell execution directly to the browser.
BACKEND REQUIREMENTS
Use a modular Python backend, preferably FastAPI.
Suggested modules:
- repository_service
- parser_service
- ast_service
- graph_service
- lexical_retriever
- dense_retriever
- hybrid_retriever
- reranker
- context_builder
- llm_service
- patch_service
- sandbox_service
- verification_service
- agent_controller
- evaluation_service
- experiment_service
- persistence layer
- audit/logging layer
Use background jobs for repository indexing and long-running generation/verification jobs. Provide job IDs and status endpoints. Do not make the frontend wait synchronously for a full benchmark or multi-cycle agent run.
DATABASE AND STORAGE REQUIREMENTS
Use PostgreSQL for structured application/research metadata.
Suggested entities:
users (optional for single-user prototype)
repositories
repository_versions
files
code_entities
ast_entities/ast_metadata
dependencies
graph_edges
chunks
embedding_metadata
experiments
experiment_tasks
generation_runs
retrieval_runs
retrieved_context
verification_runs
verification_events
patches
evaluation_results
system_logs
Use a vector database/vector extension for dense embeddings. Prefer PostgreSQL + pgvector if practical, or Chroma/FAISS behind an abstraction if the implementation needs to remain lightweight. Do not tightly couple research logic to one vendor.
Important distinction:
- PostgreSQL stores metadata, experiment provenance, relationships, statuses and results.
- Vector index stores dense vectors and retrieval metadata.
- BM25 index stores lexical retrieval structures.
- Repository source files remain versioned and are never treated as disposable database blobs.
- Graph data may initially be represented through relational edge tables; a graph database is optional, not mandatory.
REPOSITORY INDEXING DATA MODEL
Each indexed code unit should preserve:
- repository_id
- repository_version_id
- file path
- language
- symbol/entity type
- symbol name
- start/end line
- source text
- signature
- docstring/documentation
- AST node type/metadata
- parent class/module
- imports
- callers/callees where available
- dependency edges
- embedding ID
- lexical index ID
- content hash
RETRIEVAL DESIGN
Implement retrieval as independently testable stages:
1. Query understanding/task normalization.
2. BM25 retrieval.
3. Dense retrieval.
4. Candidate union.
5. RRF or equivalent rank fusion.
6. AST-aware expansion.
7. Dependency/call-graph expansion.
8. Optional cross-encoder reranking.
9. Context deduplication.
10. Token/context-budget selection.
Every stage must emit structured telemetry so the thesis can measure where gains come from.
AST REQUIREMENTS
Use Tree-sitter as the initial parser.
Do not chunk code using only fixed character/token windows for the AST-aware method.
Prefer semantic units such as:
- functions
- classes
- methods
- imports
- module-level definitions
- relevant docstrings/signatures
Store structural relationships and source locations.
GRAPH REQUIREMENTS
Construct at least:
- import dependency graph
- function/method call graph where statically inferable
- class inheritance relationships where available
Graph expansion must be bounded to avoid context explosion. Make hop count and node budget configurable.
LLM REQUIREMENTS
Support an open-source Code LLM through a provider abstraction. Candidate models from the source material include Qwen2.5-Coder or DeepSeek-Coder variants. Do not hard-code one model throughout the system.
The generator must support:
- repository context
- task description
- explicit file paths
- retrieved symbols
- relevant dependency information
- generation constraints
- requested output as structured multi-file patch
Prefer structured patch output rather than free-form prose.
VERIFICATION REQUIREMENTS
Run generated code only inside an isolated sandbox/container.
Verification stages:
1. syntax/compile check
2. linting
3. type checking where applicable
4. unit tests
5. capture structured diagnostics
Never execute arbitrary generated code on the host machine.
AGENTIC REPAIR LOOP
Maximum cycles must be configurable, defaulting to a small number such as 3.
For each failed cycle:
- classify the error
- identify likely missing/incorrect context
- retrieve targeted repository evidence
- build a repair prompt
- generate a patch
- run verification again
- log all actions
Terminate on:
- all required checks pass,
- maximum cycles reached,
- unrecoverable sandbox/configuration failure,
- budget/time limit reached.
The system must distinguish:
- generated-code failure,
- retrieval failure,
- environment/dependency failure,
- test-data failure,
- infrastructure failure.
EVALUATION REQUIREMENTS
Use public benchmarks identified by the thesis documents, especially SWE-bench/SWE-bench Lite and RepoBench where technically feasible. HumanEval/MBPP may be used for functional baseline checks but must not substitute for repository-level evaluation.
Metrics:
- Pass@k
- task completion/test success
- syntax/compilation success
- retrieval Recall@k
- MRR
- self-healing convergence rate
- verification cycles
- latency/runtime
- token/context usage if measurable
Run controlled comparisons using the five configurations B0–B4.
ABLATION REQUIREMENTS
At minimum compare:
- no retrieval
- BM25
- dense RAG
- AST-aware retrieval
- AST + graph
- AST + graph + verifier
Keep model, task set, prompt policy and other experimental variables fixed where possible.
REPRODUCIBILITY
Every experiment must save:
- code version/commit
- repository version
- benchmark/task ID
- model identifier
- retrieval configuration
- chunking configuration
- top-k
- reranker configuration
- context budget
- random seed where relevant
- verifier configuration
- timestamps
- raw results
- final metrics
- failure reason
Provide scripts/commands for:
- setup
- database initialization
- repository indexing
- local development
- benchmark execution
- evaluation
- result export
- test execution
TESTING
Write:
- unit tests for parsers and retrieval components
- integration tests for indexing → retrieval → generation
- sandbox tests
- API tests
- end-to-end smoke tests
- deterministic mock-LLM tests where possible
THESIS RESEARCH WORK
Do not treat literature review as optional.
Before final architecture is frozen:
1. conduct a structured literature review of repository-level code generation/RAG;
2. identify recent work on code retrieval, AST-aware retrieval, graph-guided retrieval, repository-level benchmarks and agentic verification;
3. map each proposed contribution against prior work;
4. identify what is genuinely novel versus an engineering integration;
5. define research questions and hypotheses;
6. define datasets/benchmarks and experimental controls;
7. establish the evaluation protocol before collecting final results.
Do not claim novelty merely because components are combined. The thesis must explicitly justify the research gap with evidence from the literature.
THESIS PHASES
Phase 0 — Research foundation:
literature review, research questions, gap matrix, benchmark selection, risk analysis.
Phase 1 — Baselines:
vanilla LLM, BM25 RAG, dense RAG.
Phase 2 — AST/graph indexing:
Tree-sitter, semantic chunks, dependency graph, retrieval evaluation.
Phase 3 — Hybrid retrieval:
BM25 + dense + RRF/reranking + context budgeting.
Phase 4 — Code generation:
repository-aware multi-file patch generation.
Phase 5 — Agentic verification:
sandbox + tests + lint/type checks + targeted re-retrieval + repair.
Phase 6 — Experiments:
benchmarking, ablations, statistical analysis, failure taxonomy.
Phase 7 — Thesis/paper:
results, limitations, reproducibility package, manuscript.
DELIVERABLES
Create:
- frontend
- backend
- database schema/migrations
- indexing pipeline
- retrieval pipeline
- generation pipeline
- verifier agent
- evaluation framework
- experiment configuration files
- API documentation
- README
- setup scripts
- tests
- PRD.md
- TRD.md
- ARCHITECTURE.md
- RESEARCH_PLAN.md
- EXPERIMENT_PROTOCOL.md
- DATA_MODEL.md
IMPLEMENTATION RULES
- Do not build everything at once.
- First produce the repository structure and architecture decision record.
- Then implement one vertical slice end-to-end.
- After each phase, run tests and document what works.
- Do not invent benchmark results.
- Do not claim that the hypothesis is proven until experiments are completed.
- Keep research code and product/demo code separable.
- Prefer simple, reproducible components over unnecessary infrastructure.
- Make expensive components replaceable through interfaces.
- Keep all experiment settings configurable.
- Record assumptions and unresolved research questions.
FIRST RESPONSE REQUIRED FROM YOU
Before writing implementation code, return:
1. architecture diagram in text,
2. proposed repository/folder structure,
3. technology choices with rationale,
4. database schema,
5. API endpoint list,
6. frontend page/component plan,
7. research phases and milestones,
8. risk register,
9. exact Phase-1 implementation plan,
10. list of questions/assumptions that must be resolved before coding.
Then wait for approval before implementing Phase 1.
Source basis: The thesis proposal specifies hybrid BM25+dense+AST+dependency retrieval, open-source Code LLM generation, compiler/linter/test verification, and evaluation on repository-level benchmarks. The research guide further specifies AST/graph indexing, RRF/reranking, Dockerized verification, ablations, and a six-month research roadmap. These documents are the basis for the build prompt; literature claims and benchmark suitability should be re-validated during Phase 0.

# AUTHORITATIVE PHASE-GATED DEVELOPMENT PLAN
Follow the Phase 0–7 plan below exactly. Do not skip Phase 0 research work. For each phase, implement only the required scope, run the specified experiments, produce the deliverables, and verify the exit criteria before proceeding. If an exit criterion cannot be met, stop and report the blocker.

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
