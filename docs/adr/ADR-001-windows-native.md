# ADR-001: Windows-native development with Linux containers

Status: selected for Phase 0; benchmark compatibility to validate.

The API, worker, frontend and research scripts run on Windows using PowerShell and Python 3.11. Docker Desktop's WSL2 engine runs PostgreSQL and eventual isolated Linux evaluation containers. An Ubuntu user distribution is not required. Docker data and large artifacts reside on D: due to C: capacity. Windows paths must be normalized and tested at container boundaries. If a benchmark adapter requires a Linux host workflow, document the exception and use a disposable Linux environment for that adapter.
