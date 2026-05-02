import json
import os
from datetime import datetime

MEMORY_FILE = "memory.json"


def _is_high_quality_entry(item):
    required_fields = {"task", "result", "feedback", "score", "timestamp"}
    if not isinstance(item, dict) or not required_fields.issubset(item.keys()):
        return False
    return isinstance(item["score"], int) and item["score"] >= 7


def load_memory():
    if not os.path.exists(MEMORY_FILE):
        return {"history": []}

    with open(MEMORY_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)

    history = data.get("history", []) if isinstance(data, dict) else []
    filtered_history = [item for item in history if _is_high_quality_entry(item)]
    return {"history": filtered_history}

def save_memory(memory):
    with open(MEMORY_FILE, "w", encoding="utf-8") as f:
        json.dump(memory, f, indent=2)


def add_to_memory(task, result, feedback, score):
    # Store only approved/high-quality outputs.
    if score < 7:
        return

    memory = load_memory()

    memory["history"].append({
        "task": task,
        "result": result,
        "feedback": feedback,
        "score": score,
        "timestamp": datetime.utcnow().isoformat() + "Z"
    })

    save_memory(memory)