from planner import create_plan
from executor import execute_task
from memory import add_to_memory
from critic_agent import critique

# -------- Multi-line Input Function --------
def multi_line_input(prompt):
    print(f"\n{prompt}")
    print("(Paste content. Press ENTER twice to finish)\n")

    lines = []
    while True:
        line = input()
        if line == "":
            break
        lines.append(line)

    return "\n".join(lines)


# -------- Main Execution --------
goal = input("Enter your goal: ")
user_profile = input("Describe yourself (skills, year, target role): ")

job_description = multi_line_input("Paste Job Description:")
resume = multi_line_input("Paste Your Resume:")

# -------- Planning --------
plan = create_plan(goal, job_description)
tasks = plan["tasks"]

print(f"\n[Planner] Generated {len(tasks)} tasks\n")
for task in tasks:
    print(task)

print("\n--- Executing Tasks ---\n")

final_results = []

for task_obj in tasks:
    task_id = task_obj["id"]
    task_text = task_obj["task"]
    attempts = 0
    approved = False
    latest_result = ""
    latest_feedback = ""
    latest_score = 0

    while attempts < 2 and not approved:
        attempts += 1
        print(f"[Executor] Running Task {task_id}...")
        execution = execute_task(task_text, goal, user_profile, job_description, resume)
        latest_result = execution["result"]

        review = critique(task_text, latest_result)
        latest_feedback = review["feedback"]
        latest_score = review["score"]
        approved = review["approved"]

        if approved:
            print(f"[Critic] Score: {latest_score} -> Approved")
            add_to_memory(task_text, latest_result, latest_feedback, latest_score)
        else:
            print(f"[Critic] Score: {latest_score} -> Not approved")
            if attempts < 2:
                print(f"[Executor] Retrying Task {task_id}...")

    final_results.append({
        "task_id": task_id,
        "task": task_text,
        "result": latest_result,
        "feedback": latest_feedback,
        "score": latest_score,
        "approved": approved
    })
    print("-" * 50)

print("\n=== Final Summary ===\n")
for item in final_results:
    status = "Approved" if item["approved"] else "Not Approved"
    print(f"Task {item['task_id']} ({status}, Score: {item['score']})")
    print(f"Task: {item['task']}")
    print(f"Feedback: {item['feedback']}\n")