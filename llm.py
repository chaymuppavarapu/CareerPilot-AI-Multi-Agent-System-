import os
import re
import time
import requests


def _load_dotenv(dotenv_path=".env", override=True):
    """Lightweight .env loader (no external dependency required)."""
    if not os.path.exists(dotenv_path):
        return

    with open(dotenv_path, "r", encoding="utf-8") as env_file:
        for raw_line in env_file:
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            key = key.strip()
            value = value.strip().strip('"').strip("'")
            if not key:
                continue
            if override or key not in os.environ:
                os.environ[key] = value


_load_dotenv(override=True)


def call_llm(prompt, system_prompt="You are a helpful AI agent"):
    """Call Groq chat completions API and return assistant text."""
    # Reload .env each call so Streamlit reflects updated keys.
    _load_dotenv(override=True)
    groq_api_key = os.getenv("GROQ_API_KEY")
    if not groq_api_key:
        raise RuntimeError("GROQ_API_KEY is not set in environment variables.")

    url = "https://api.groq.com/openai/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {groq_api_key}",
        "Content-Type": "application/json",
    }
    data = {
        "model": "llama-3.1-8b-instant",
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": prompt},
        ],
    }

    max_attempts = 4
    for attempt in range(1, max_attempts + 1):
        try:
            response = requests.post(url, headers=headers, json=data, timeout=60)
            result = response.json()
        except Exception as exc:
            raise RuntimeError(f"LLM request failed: {exc}") from exc

        if "choices" in result:
            return result["choices"][0]["message"]["content"]

        error = result.get("error", {}) if isinstance(result, dict) else {}
        code = str(error.get("code", "")).strip().lower()
        message = str(error.get("message", ""))
        is_rate_limit = code in {"rate_limit_exceeded", "tokens"}

        if is_rate_limit and attempt < max_attempts:
            retry_after = 2.0
            match = re.search(r"Please try again in\s+([0-9.]+)s", message)
            if match:
                retry_after = max(1.0, float(match.group(1)))
            time.sleep(retry_after)
            continue

        raise RuntimeError(f"LLM API error: {result}")

    raise RuntimeError("LLM API error: exhausted retries.")