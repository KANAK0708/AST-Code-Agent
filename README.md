# AST-aware repository code generation

Research prototype for controlled comparisons of repository-level code generation. Phase 0 currently has a deterministic mock provider, durable jobs and a minimal UI. It does **not** yet perform retrieval, generate real code, apply patches or execute generated code.

## Local setup (Windows PowerShell)

1. Start Docker Desktop and verify `docker info` reports a Linux server.
2. Confirm Docker data is on D:. Run `docker compose up -d db`.
3. Use the existing Python 3.11 `.venv`: `.\.venv\Scripts\Activate.ps1`.
4. Install package: `python -m pip install -e '.[dev]'`.
5. Create database schema: `python -m alembic upgrade head`.
6. Install frontend packages: `npm install --prefix frontend`.
7. Start API: `powershell -File scripts/start-api.ps1`.
8. Start worker in a second terminal: `powershell -File scripts/start-worker.ps1`.
9. Start frontend in a third terminal: `powershell -File scripts/start-frontend.ps1`.
10. Open `http://127.0.0.1:5173`, submit a task, and inspect the mock patch.

Check `http://127.0.0.1:8000/api/v1/health` for the API and `/api/v1/ready` for database readiness. Run tests with `python -m pytest -q`; build the frontend with `npm run build --prefix frontend`.

Environment variables are listed in `.env.example`; the local `.env` is ignored by Git. Do not commit generated artifacts or benchmark images. `docs/spec` has the project requirements. `research/protocols` contains the draft experiment contract.

## Current scope

B0 mock is implemented only to validate API → durable job → worker → saved patch → UI. Real B0/B1/B2 baselines, AST/graph retrieval, sandbox evaluation and repair are later phases. No benchmark result should be inferred from the mock run.
