from pathlib import PurePosixPath
from typing import Any


def validate_patch(patch: dict[str, Any]) -> dict[str, Any]:
    files = patch.get("files")
    if not isinstance(files, list) or not files:
        raise ValueError("patch must contain at least one file")
    for item in files:
        if not isinstance(item, dict):
            raise ValueError("each patch file must be an object")
        raw_path = item.get("path")
        content = item.get("content")
        if not isinstance(raw_path, str) or not raw_path or not isinstance(content, str):
            raise ValueError("patch file requires path and content strings")
        path = PurePosixPath(raw_path)
        if (
            raw_path.startswith("/")
            or "\\" in raw_path
            or ":" in raw_path
            or path.is_absolute()
            or any(part in ("", ".", "..") for part in raw_path.split("/"))
        ):
            raise ValueError("patch path must stay inside the repository")
    return patch
