import streamlit as st
from PyPDF2 import PdfReader

from planner import create_plan
from executor import execute_task
from memory import add_to_memory
from critic_agent import critique
from llm import call_llm


# -------- PDF Reader --------
def read_pdf(file):
    reader = PdfReader(file)
    text = ""
    for page in reader.pages:
        if page.extract_text():
            text += page.extract_text() + "\n"
    return text


# -------- Summarization --------
def summarize_text(text, label):
    text = text[:3000]  # 🔥 limit for speed

    prompt = f"""
Summarize the following {label} into key points only.
Keep it short and relevant for job preparation.

{text}
"""
    return call_llm(prompt, "You are a concise career document summarizer.")


# -------- UI --------
st.set_page_config(page_title="AI Career Copilot", layout="wide")

st.title("🚀 AI Career Copilot")
st.caption("Analyze your resume vs job description and get actionable insights")

goal = st.text_input("Enter your goal")
user_profile = st.text_area("Describe yourself (skills, experience, target role)")

jd_file = st.file_uploader("Upload Job Description (PDF)", type="pdf")
resume_file = st.file_uploader("Upload Resume (PDF)", type="pdf")

run_button = st.button("Run Agent")


# -------- Execution --------
if run_button:
    if not goal or not user_profile or not jd_file or not resume_file:
        st.warning("Please fill all inputs")
    else:
        # Step 1: Read PDFs
        job_description_raw = read_pdf(jd_file)
        resume_raw = read_pdf(resume_file)

        # Step 2: Summarize
        with st.spinner("📄 Summarizing documents..."):
            job_description = summarize_text(job_description_raw, "job description")
            resume = summarize_text(resume_raw, "resume")

        # Step 3: Planning
        plan = create_plan(goal, job_description)
        tasks = plan["tasks"]

        # -------- Tabs UI --------
        tab1, tab2, tab3 = st.tabs(["📌 Tasks", "⚙️ Results", "🚨 Insights"])

        # -------- TAB 1: TASKS --------
        with tab1:
            st.subheader("Generated Tasks")
            for task in tasks:
                st.write(f"Task {task['id']} [{task['priority']}]: {task['task']}")

        # -------- TAB 2: RESULTS --------
        with tab2:
            all_outputs = []
            if len(tasks) > 0:
                for task_obj in tasks:
                    task_id = task_obj["id"]
                    task_text = task_obj["task"]
                    attempts = 0
                    approved = False
                    result_text = ""
                    feedback = ""
                    score = 0

                    while attempts < 2 and not approved:
                        attempts += 1
                        st.write(f"[Executor] Running Task {task_id}...")
                        execution = execute_task(
                            task_text, goal, user_profile, job_description, resume
                        )
                        result_text = execution["result"]

                        review = critique(task_text, result_text)
                        feedback = review["feedback"]
                        score = review["score"]
                        approved = review["approved"]

                        if not approved and attempts < 2:
                            st.write(f"[Executor] Retrying Task {task_id}...")

                    if approved:
                        add_to_memory(task_text, result_text, feedback, score)

                    all_outputs.append({
                        "task_id": task_id,
                        "task": task_text,
                        "result": result_text,
                        "feedback": feedback,
                        "score": score,
                        "approved": approved
                    })

                for output in all_outputs:
                    status = "Approved" if output["approved"] else "Not Approved"
                    st.markdown(f"### Task {output['task_id']} - {status}")
                    st.write(output["task"])
                    st.write("Result:")
                    st.success(output["result"])
                    st.write(f"Critic Score: {output['score']}/10")
                    st.info(f"Critic Feedback: {output['feedback']}")

                final_report = []
                final_report.append("AI Career Copilot - Final Multi-Agent Report")
                final_report.append("=" * 50)
                for output in all_outputs:
                    final_report.append(
                        f"\nTask {output['task_id']} ({'Approved' if output['approved'] else 'Not Approved'})"
                    )
                    final_report.append(f"Task: {output['task']}")
                    final_report.append(f"Result: {output['result']}")
                    final_report.append(f"Critic Score: {output['score']}")
                    final_report.append(f"Critic Feedback: {output['feedback']}")

                final_report_text = "\n".join(final_report)

                st.download_button(
                    label="📄 Download Full Report",
                    data=final_report_text,
                    file_name="career_full_report.txt"
                )

        # -------- TAB 3: INSIGHTS --------
        with tab3:
            st.subheader("🚨 Key Skill Gaps")

            st.info("Critic insights are shown in the Results tab for each executed task.")