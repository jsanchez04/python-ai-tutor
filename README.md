# 🐍 PyTutor: Introductory Python AI Tutor

**PyTutor** is a conversational AI tutoring web application built for introductory Python (CS1) students. Powered by the **Google Gemini API** and **Streamlit**, it provides structured, beginner-friendly explanations, annotated code examples, syntax/logic debugging, practice exercises, and constructive feedback—alongside real-time tokenization and API cost tracking.

---

## Features

* **5 Core Tutoring Modules:**
  * **Concept Explainer (`EXPLAIN`):** Breaks down Python fundamentals (variables, loops, conditionals, lists, functions) using plain English and everyday analogies.
  * **Code Example Generator (`EXAMPLE`):** Produces clean, commented Python snippets with expected output explanations.
  * **Error Debugger (`DEBUG`):** Identifies syntax and logic bugs in student code, explains *why* they fail, and shows the corrected version.
  * **Exercise Creator (`EXERCISE`):** Generates scoped beginner coding challenges while withholding the solution to encourage active learning.
  * **Feedback Provider (`FEEDBACK`):** Reviews student submissions by praising correct logic first and giving motivating hints for errors.
* **Automatic Intent Detection & Manual Override:** Routes prompts automatically based on keywords and code patterns, with a sidebar dropdown to manually lock any tutoring mode.
* **Conversation Memory:** Maintains a sliding window of the 6 most recent messages for multi-turn tutoring (e.g., generating an exercise and evaluating the student's follow-up attempt) while keeping token growth bounded.
* **Fault-Tolerant Model Fallback:** Automatically falls back across `gemini-3.5-flash-lite`, `gemini-4-hydrogen`, and `gemini-3.8-flash` if a model encounters temporary high-demand (`503`) spikes.
* **Real-Time Tokenization & Cost Analysis:** Tracks per-turn and cumulative input/output tokens and estimates paid-tier USD costs directly in the sidebar.

---

## Project Structure

```text
python-ai-tutor/
├── app.py              # Main Streamlit app, intent router, Gemini API integration, and cost tracker
├── requirements.txt    # Python dependencies (google-genai, streamlit, python-dotenv)
├── .gitignore          # Excludes venv/, __pycache__/, .env, and .DS_Store
└── README.md           # Project documentation
