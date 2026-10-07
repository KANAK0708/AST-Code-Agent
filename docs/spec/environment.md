# Development environment

**Project:** AST-aware agentic RAG for repository-level code generation
**Recorded:** 7 October 2026 (Asia/Calcutta)
**Status:** Windows-native path selected. Installation files for WSL, Docker Desktop and Python 3.11 are present; Docker engine operation is not yet verified from this shell.

## Hardware

| Item | Recorded value |
|---|---|
| CPU | Intel Core i5-14450HX |
| Physical CPU cores | 10 |
| Logical processors | 16 |
| CPU base speed | 2.40 GHz |
| System RAM | 24 GB |
| GPU | NVIDIA GeForce RTX 3050 6GB Laptop GPU |
| Dedicated GPU VRAM | 6 GB |
| Shared GPU memory reported by Windows | 11.8 GB |
| Total GPU memory reported by Windows | 17.8 GB |

For local model selection, use **6 GB dedicated VRAM** as the practical GPU budget. The 11.8 GB shared memory is system RAM that Windows may make available to the GPU; it is not an additional 11.8 GB of dedicated VRAM. A model exceeding dedicated VRAM may need CPU/RAM offloading and can run much more slowly. Measure an actual candidate model before freezing the experiment setup.

## Storage

| Drive | Free space | Total capacity |
|---|---:|---:|
| C: | 49.2 GB | 196 GB |
| D: | 272 GB | 279 GB |
| Combined free space | Approximately 321 GB | — |

The free space is split across drives and cannot be treated as one 321 GB volume. Plan Docker data, repository snapshots, model files and benchmark images before installing them. C: alone is 70.8 GB below the [SWE-bench Docker guide's suggested 120 GB of free storage](https://github.com/SWE-bench/SWE-bench/blob/main/docs/guides/docker_setup.md). D: has 272 GB free, so no additional physical drive is needed for a small or moderate benchmark subset if large data is placed there. Keep capacity for temporary build files and logs; a full instance-image cache can exceed this drive.

## Software inventory

| Tool | Current status | Next check/action |
|---|---|---|
| Git | Installed, 2.54.0 | Verify Git inside the final development environment. |
| Python | Python 3.14.5 registered with `py`; Python 3.11.9 installed separately | `D:\Projects\AST-Code-Agent\.venv` uses Python 3.11.9; the launcher does not currently list 3.11, so use the existing venv interpreter. |
| Node.js | Installed on Windows, v24.16.0 | Use for the React frontend and pin the version used for builds. |
| npm | Installed on Windows, 11.13.0 | Commit the frontend lockfile. |
| WSL package | WSL version 3.0.1.0 reports as installed | This shell receives `Wsl/E_ACCESSDENIED` for status/list; confirm backend operation in your own PowerShell. No Ubuntu user distribution is planned. |
| Ubuntu distribution | **Not installed** | Not required for the selected Windows-native path. |
| Docker Desktop / `docker` CLI | Installed; Docker CLI 29.8.2 at the per-user Docker Desktop path | CLI is not on this shell's PATH. `desktop-linux` context exists, but engine connection here returns named-pipe permission denied; verify from your own PowerShell with Docker Desktop running. |
| PostgreSQL + pgvector | Not checked or installed for this project | Start through a pinned Docker Compose image, apply migrations and verify `CREATE EXTENSION vector`. |
| Project Python virtual environment | Created at `D:\Projects\AST-Code-Agent\.venv` using Python 3.11.9 | `pip check` passes; only pip and setuptools are installed so far. |
| Model runtime and weights | Not selected or installed | Choose after a hardware pilot; record exact model revision, quantization and device use. |

The project root `D:\Projects\AST-Code-Agent` currently contains only `.venv` in this audit. The Docker data file `D:\DOCKER\DockerDesktopWSL\main\ext4.vhdx` exists on D:. It is an internal virtual disk, not a file to edit or extract. No project packages, database service or application code were installed by this audit.

## Planned project environment

- **Host:** Windows laptop.
- **Development shell:** Windows PowerShell; use Windows paths and PowerShell setup scripts.
- **WSL2:** backend feature for Docker Desktop, without an Ubuntu user distribution.
- **Python:** Windows Python 3.11 side by side with existing Python 3.14; use `py -3.11 -m venv .venv` and pin dependencies.
- **Frontend:** React + TypeScript with the installed Windows Node.js LTS line.
- **Database:** PostgreSQL with pgvector in Docker Compose.
- **API and worker:** Python FastAPI application plus a separate durable job worker.
- **Verification:** isolated Linux containers with CPU, RAM, process, network and time limits.
- **Model:** replaceable open-weight Code LLM provider; start with a deterministic mock provider, then benchmark a real model against the 6 GB dedicated-VRAM budget.

## Selected Windows-native path

The API, worker, research scripts and frontend run in Windows. Docker Desktop uses WSL2 internally to run Linux containers for PostgreSQL/pgvector and isolated benchmark evaluation. Docker documents that its CLI works in Windows terminals without a separate user Linux distribution. [Docker's WSL2 guide](https://docs.docker.com/desktop/features/wsl/)

The project must test Windows path handling, file permissions and generated shell scripts against the Linux containers. Keep container-internal paths separate from host paths. Use PowerShell setup commands in the README. A Linux distribution can be added later if benchmark tooling proves difficult on Windows, but it is not part of the selected setup.

## Manual setup and validation checklist

1. **Choose storage locations first.** C: has 49.2 GB free. Place Docker's WSL data on D: through Docker Desktop's supported Settings → Resources → Advanced option, and keep benchmark/model artifacts on D:. Verify actual locations after setup; do not manually move a virtual disk file. [Docker WSL documentation](https://docs.docker.com/desktop/features/wsl/)
2. **Confirm Windows compatibility.** Run `winver` and check virtualization in Task Manager → Performance → CPU. The registry reported build 26200/25H2 but also returned an old “Windows 10 Home Single Language” label; use `winver` as the display check. Compare with [Docker Desktop's current Windows requirements](https://docs.docker.com/desktop/setup/install/windows-install/).
3. **Verify WSL2 operation.** WSL 3.0.1.0 reports as installed. In your own PowerShell, run `wsl --version`, `wsl --status` and `wsl --list --verbose`; this sandbox shell cannot read WSL status.
4. **Verify Docker Desktop.** Start Docker Desktop, select its WSL2 engine and Linux containers. Open a new PowerShell terminal and run `docker version`, `docker compose version` and `docker run --rm hello-world`; this sandbox shell cannot connect to the engine.
5. **Use the existing Windows Python 3.11 venv.** Activate `D:\Projects\AST-Code-Agent\.venv` with `.\.venv\Scripts\Activate.ps1`; verify `python --version` and `python -m pip check`. The venv is already created and does not need to be recreated.
6. **Verify existing frontend tools in PowerShell.** Run `node --version` and `npm --version`; pin them in project documentation and commit `package-lock.json`.
7. **Start PostgreSQL with pgvector.** Use a pinned Docker image, store credentials outside Git, apply Alembic migrations, enable the vector extension and run an API database health check.
8. **Test resources before selecting a model.** Record CPU/RAM/disk use during one small Docker benchmark pilot and one local model test. Select the model, quantization and batch size from measured behavior.
9. **Record completion evidence.** Add actual installation dates, versions, commands and smoke-test results below as each step succeeds.

## Installation verification log

| Check | Expected result | Actual result/date |
|---|---|---|
| `wsl --version` / `wsl --status` | WSL package and backend operational | Version 3.0.1.0 reports; status access denied in sandbox; user check pending |
| `docker version` in PowerShell | Client and server visible | CLI 29.8.2 installed; engine access denied in sandbox; user check pending |
| `docker run --rm hello-world` | Container exits successfully | Pending |
| `python --version` in project `.venv` | Selected pinned Python version | Python 3.11.9 verified; pip check passes |
| `node --version` / `npm --version` in PowerShell | Selected pinned frontend versions | Pending |
| PostgreSQL/pgvector check | Database connection and vector extension successful | Pending |
| API `GET /api/v1/health` | Healthy response | Pending |
| One isolated benchmark pilot | Task setup, execution and logs successful | Pending |
| One local model pilot | VRAM/RAM use, latency and token capacity measured | Pending |

Update this log with measured outcomes. The values above are inventory and setup targets, not evidence that the project environment is already operational.
