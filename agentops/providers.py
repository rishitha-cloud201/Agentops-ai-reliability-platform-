"""Opt-in local Ollama planner; no network calls at import time."""
import httpx

class LocalModelPlanner:
    """Use an explicitly supplied HTTP client for local inference and offline tests."""

    def __init__(self, client: httpx.Client, model: str, timeout: float = 10.0):
        if not model.strip() or not 0 < timeout <= 60:
            raise ValueError("A model and timeout between 0 and 60 seconds are required.")
        self.client = client
        self.model = model
        self.timeout = timeout

    def propose(self, incident: str) -> str:
        response = self.client.post(
            "http://127.0.0.1:11434/api/chat",
            json={
                "model": self.model,
                "stream": False,
                "format": "json",
                "messages": [
                    {"role": "system", "content": 'Return only JSON with a single tool field: "lookup" or "restart". Prefer lookup. Never add fields.'},
                    {"role": "user", "content": incident},
                ],
                "options": {"num_predict": 64},
            },
            timeout=self.timeout,
            follow_redirects=False,
        )
        response.raise_for_status()
        content = response.json()["message"]["content"]
        if not isinstance(content, str):
            raise ValueError("Invalid model response")
        return content
