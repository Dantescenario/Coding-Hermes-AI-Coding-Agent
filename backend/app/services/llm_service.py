import requests


class LLMService:

    OLLAMA_URL = "http://localhost:11434/api/generate"
    MODEL_NAME = "llama3.2"

    def generate(
        self,
        prompt: str,
    ) -> str:

        response = requests.post(
            self.OLLAMA_URL,
            json={
                "model": self.MODEL_NAME,
                "prompt": prompt,
                "stream": False,
            },
            timeout=120,
        )

        response.raise_for_status()

        data = response.json()

        if "response" not in data:
            raise RuntimeError(
                "Ollama response did not contain "
                "a response field"
            )

        return data["response"]