import requests

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL = "llama3.1:8b"

# JSON schema that constrains Ollama output to an array of strings
_ARRAY_SCHEMA = {
    "type": "array",
    "items": {"type": "string"}
}


def generate_text(prompt):
    response = requests.post(
        OLLAMA_URL,
        json={
            "model": MODEL,
            "prompt": prompt,
            "stream": False,
            "format": _ARRAY_SCHEMA,
        },
        timeout=120,
    )
    response.raise_for_status()
    data = response.json()
    if "error" in data:
        raise RuntimeError(f"Ollama error: {data['error']}")
    return data["response"]