from backend.app.services.patches import validate_patch


class MockLLMProvider:
    model_id = "mock-deterministic-v1"

    def generate_patch(self, task: str) -> dict:
        return validate_patch({
            "files": [{
                "path": "MOCK_RESULT.txt",
                "content": f"Mock result for task: {task.strip()}\n",
            }]
        })
