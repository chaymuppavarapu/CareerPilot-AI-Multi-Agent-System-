import json
from llm import call_llm


def _parse_critic_json(raw_text):
    data = json.loads(raw_text)
    if not isinstance(data, dict):
        raise ValueError("Critic response must be a JSON object.")

    feedback = str(data.get("feedback", "")).strip()
    score = data.get("score")
    approved = data.get("approved")

    if not feedback:
        raise ValueError("Critic feedback cannot be empty.")
    if not isinstance(score, int) or score < 1 or score > 10:
        raise ValueError("Critic score must be an integer between 1 and 10.")
    if not isinstance(approved, bool):
        raise ValueError("Critic approved must be boolean.")

    # Enforce approval consistency with score policy.
    approved = score >= 7
    return {"feedback": feedback, "score": score, "approved": approved}


def critique(task, result):
    prompt = f"""
Evaluate whether the task execution output is high quality, actionable, and specific.

TASK:
{task}

RESULT:
{result}

Scoring rubric:
- 1 to 3: vague or unusable
- 4 to 6: somewhat useful but lacks specificity
- 7 to 10: high-quality and actionable

Return EXACTLY valid JSON and no extra text:
{{
  "feedback": "string",
  "score": 1,
  "approved": false
}}
Rules:
- set approved true only when score >= 7
"""
    system_prompt = "You are Critic Agent. Return strict JSON only."

    for _ in range(2):
        raw = call_llm(prompt, system_prompt)
        try:
            return _parse_critic_json(raw)
        except (json.JSONDecodeError, ValueError):
            continue

    raise RuntimeError("Critic Agent failed to return valid JSON after one retry.")
