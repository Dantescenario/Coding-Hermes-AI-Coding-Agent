from app.services.llm_service import LLMService


llm = LLMService()

prompt = """
You are Coding Hermes.

Explain what this Python function does:

def inference(prompt):
    r = requests.post(
        "http://localhost:11434/api/generate",
        json={
            "model": "llama3.2",
            "prompt": prompt,
            "stream": False
        }
    )

    r.raise_for_status()

    return r.json()["response"]
"""

response = llm.generate(prompt)

print("\nCoding Hermes response:\n")
print(response)