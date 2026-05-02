import json
from llm import call_llm
from memory import load_memory


def _parse_executor_json(raw_text):
    data = json.loads(raw_text)
    if not isinstance(data, dict):
        raise ValueError("Executor response must be a JSON object.")
    if str(data.get("status", "")).strip() != "completed":
        raise ValueError("Executor status must be 'completed'.")
    result = str(data.get("result", "")).strip()
    if not result:
        raise ValueError("Executor result cannot be empty.")
    return {"result": result, "status": "completed"}


def execute_task(task, goal, user_profile, job_description, resume):
    memory = load_memory()
    history_text = ""
    for item in memory["history"]:
        history_text += (
            f"Task: {item['task']}\n"
            f"Result: {item['result']}\n"
            f"Feedback: {item['feedback']}\n"
            f"Score: {item['score']}\n\n"
        )

    prompt = f"""
Execute the task for job preparation with practical and specific guidance.

USER PROFILE:
{user_profile}

JOB DESCRIPTION:
{job_description}

USER RESUME:
{resume}

GOAL:
{goal}

PAST HIGH-QUALITY CONTEXT:
{history_text}

CURRENT TASK:
{task}

Return EXACTLY valid JSON and no extra text:
{{
  "result": "string",
  "status": "completed"
}}
"""
    system_prompt = "You are Executor Agent. Return strict JSON only."

    for _ in range(2):
        raw = call_llm(prompt, system_prompt)
        try:
            return _parse_executor_json(raw)
        except (json.JSONDecodeError, ValueError):
            continue

    raise RuntimeError("Executor Agent failed to return valid JSON after one retry.")