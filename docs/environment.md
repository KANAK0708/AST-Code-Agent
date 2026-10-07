# Development environment audit — 7 October 2026

## Installed and verified here

Windows 25H2/build 26200 was reported by the registry; confirm the edition in `winver` if needed. The existing project `.venv` runs Python 3.11.9. Git 2.54.0, Node 24.16.0 and npm 11.13.0 respond. Docker CLI 29.8.2 and Compose 5.5.1 respond. `wsl --version` reports WSL 3.0.1.0. Docker Desktop is installed, and `D:\DOCKER\DockerDesktopWSL\main\ext4.vhdx` exists. No Ubuntu user distribution is required by this Windows-native plan.

Project-specific Python packages and frontend packages were installed on 7 October. `pip check`, eight Python tests, a frontend production build and an Alembic upgrade against local SQLite passed. The SQLite file is for local setup validation only; it does not replace the planned PostgreSQL/pgvector database.

## Pending operational check

This Codex session receives `Wsl/E_ACCESSDENIED` from `wsl --status` and permission denied from the Docker Linux-engine named pipe. The installed CLI and D: VHDX do not prove that the engine can run containers. In a PowerShell opened by you, run:

```powershell
wsl --status
docker info --format 'Server={{.ServerVersion}} OS={{.OSType}}'
docker compose ps
```

After `docker info` shows `OS=linux`, use the database commands in the README. Do not open or edit Docker's `ext4.vhdx` directly. Verify Docker Desktop → Settings → Resources → Advanced shows data stored on D:. This session did not download a Docker image or start PostgreSQL.
