import json
from llm import call_llm


def _parse_planner_json(raw_text):
    data = json.loads(raw_text)
    if "tasks" not in data or not isinstance(data["tasks"], list):
        raise ValueError("Planner response must contain a 'tasks' list.")

    validated_tasks = []
    for idx, item in enumerate(data["tasks"], start=1):
        if not isinstance(item, dict):
            raise ValueError("Each task must be a JSON object.")
        task_text = str(item.get("task", "")).strip()
        priority = str(item.get("priority", "")).strip().lower()
        task_id = item.get("id", idx)
        if not task_text:
            raise ValueError("Task text cannot be empty.")
        if priority not in {"high", "medium", "low"}:
            raise ValueError("Priority must be high, medium, or low.")
        validated_tasks.append({"id": int(task_id), "task": task_text, "priority": priority})

    return {"tasks": validated_tasks}


def create_plan(goal, job_description):
    prompt = f"""
Generate a job-preparation execution plan.

GOAL:
{goal}

JOB DESCRIPTION:
{job_description}

Return EXACTLY valid JSON with this schema and no extra text:
{{
  "tasks": [
    {{"id": 1, "task": "string", "priority": "high"}}
  ]
}}
Rules:
- priority must be one of: high, medium, low
- include practical, specific tasks tailored to the job description
- include at least 3 tasks
"""
    system_prompt = "You are Planner Agent. Return strict JSON only."

    for _ in range(2):
        raw = call_llm(prompt, system_prompt)
        try:
            return _parse_planner_json(raw)
        except (json.JSONDecodeError, ValueError):
            continue

    raise RuntimeError("Planner Agent failed to return valid JSON after one retry.")