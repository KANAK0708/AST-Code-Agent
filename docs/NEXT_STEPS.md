# Continue the project from the Phase 0 scaffold

The project root is `D:\Projects\AST-Code-Agent`. Phase 0 implements a deterministic mock task through API, durable job, worker, stored patch and UI. Automated tests cover API, worker and persistence; the UI builds, while a live Docker-backed demo remains to be checked. It is infrastructure for the thesis, not a measured code-generation result. The revised PRD, TRD, architecture and build prompt are in `docs/spec/`; treat them as source requirements to review, not commands to execute blindly.

## 1. Finish the machine-level check in your own PowerShell

Open Docker Desktop and wait for its Linux engine to start. Open a new PowerShell, then run:

```powershell
Set-Location 'D:\Projects\AST-Code-Agent'
wsl --status
docker info --format 'Server={{.ServerVersion}} OS={{.OSType}}'
docker compose version
docker compose config
```

`docker info` must report `OS=linux`. Confirm Docker Desktop → Settings → Resources → Advanced shows D: as its disk-image location. The installed WSL/Docker files were checked already; do not reinstall them. If the engine command fails, resolve that specific error before downloading any database image. The Codex session received access denied from the WSL service and Docker pipe, so it could not run this check for you.

## 2. Start the research database and validate pgvector

Once Docker works, run these commands from the project root:

```powershell
docker compose up -d db
docker compose ps
docker compose exec -T db psql -U racg -d racg -c 'CREATE EXTENSION IF NOT EXISTS vector;'
docker compose exec -T db psql -U racg -d racg -c "SELECT extversion FROM pg_extension WHERE extname = 'vector';"
.\.venv\Scripts\python.exe -m alembic upgrade head
```

`docker compose up` downloads the **project's PostgreSQL/pgvector image** only if it is absent locally; it does not reinstall Docker or WSL. Do not edit `D:\DOCKER\DockerDesktopWSL\main\ext4.vhdx`. If port 5432 is occupied, change the host-side port in `compose.yaml` and `DATABASE_URL` in `.env` together. Record the image digest with `docker image inspect pgvector/pgvector:0.8.6-pg17 --format '{{index .RepoDigests 0}}'` after the pull for reproducibility.

## 3. Run the Phase 0 application

Open three PowerShell windows in the project root. Run one command in each:

```powershell
powershell -File scripts/start-api.ps1
powershell -File scripts/start-worker.ps1
powershell -File scripts/start-frontend.ps1
```

Open `http://127.0.0.1:5173`, submit a short task and wait for the mock patch. Check `http://127.0.0.1:8000/api/v1/health` and `/api/v1/ready`. Stop and restart the API; the completed run should still be returned by its run ID. Save a screenshot and record versions and commands in a dated research log. Run `./.venv/Scripts/python.exe -m pytest -q` and `npm run build --prefix frontend` after changes. The current worker is designed for one local process; multiple-worker claiming and retries belong in a later hardening step.

## 4. Create the GitHub repository now, after the local first commit

The local repository has already been initialized. Create a **private empty** GitHub repository named `AST-Code-Agent` now, before substantial Phase 1 work. Leave GitHub's README, license and `.gitignore` initialization boxes unchecked because those files are already local. Then run:

```powershell
Set-Location 'D:\Projects\AST-Code-Agent'
git remote add origin https://github.com/YOUR-USERNAME/AST-Code-Agent.git
git push -u origin main
```

Replace `YOUR-USERNAME` with your account. Check `git status --short` and `git check-ignore .env` before every first push. Never push `.env`, `.venv`, `artifacts`, Docker virtual disks, benchmark snapshots or model weights. Add a collaborator only when the supervisor/reviewer needs access. A remote is useful now for backup and review history; no GitHub repository is needed to run the app locally.

## 5. Research and Phase 1 implementation

1. Make a dated literature log: search repository-level code generation, code retrieval, AST/graph code search, agentic repair, and benchmark validity. For each paper record the research question, method, task population, exact benchmark/version, metric, model budget and limitation in `research/literature/gap_matrix.md`. Re-check claimed novelty against the papers.
2. Select a small, license-compatible pilot repository and tasks. Record repository URL, pinned commit, task ID, source license, expected files and exclusions in `research/task_manifests/`. Keep pilot tasks separate from final evaluation tasks.
3. Implement repository ingestion under `backend/app/services/`: clone or import only approved repositories, pin a commit, enumerate files with normalized POSIX paths, reject symlinks/path escapes, and compute content hashes. Add an immutable repository-version record and verify re-importing the same commit is idempotent.
4. Implement a fixed chunker and B0/B1/B2 baselines using the same task/model/context budget. B0 has no retrieval; B1 indexes those chunks with BM25; B2 embeds the same chunks. Record embedding model revision, chunk boundaries, tokenizer, top-k, index version and runtime/cost. Keep the retrieval interface stable for B3.
5. Build an evaluation adapter that can run a tiny pilot task in an isolated Linux container. Pin its image digest, enforce time/memory limits, block external network where practical, and save stdout/stderr, exit code, patch and test outcome as artifacts. Do not execute generated repository code directly on Windows.
6. Freeze an experiment protocol before final runs: task lists, prompt templates, model revision, seeds, decoding settings, budgets, exclusion rules, metric definitions and analysis script commit. Use the protocol in `research/protocols/EXPERIMENT_PROTOCOL.md` as the draft to complete and review.

For Review 1 (7–9 October 2026, 25%), present the requirements, literature/gap matrix in progress, environment audit, architecture, Phase 0 demo and a pilot task/benchmark plan. Review 2 (28–30 December 2026, 35%) should show frozen B0–B2 baselines and a reproducible pilot. Review 3 (22–24 February 2027, 40%) should show B3/B4, ablations, final evaluation and analysis. These percentages are review allocation figures; do not claim implementation percentages from them.
