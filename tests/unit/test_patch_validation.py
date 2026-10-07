import pytest

from backend.app.services.patches import validate_patch


@pytest.mark.parametrize("path", ["../secret.txt", "/absolute.txt", r"..\secret.txt", "C:/secret.txt", "a/./b", "a//b"])
def test_patch_cannot_escape_repository(path):
    with pytest.raises(ValueError):
        validate_patch({"files": [{"path": path, "content": "bad"}]})
