import os
import streamlit as st
from dotenv import load_dotenv
from google import genai
from google.genai import types

# Load environment variables
load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

# Model configuration (Gemini 3.8 Flash standard paid-tier rates for cost analysis)
MODEL_NAME = "gemini-2.5-flash-lite"
INPUT_COST_PER_1M = 0.75   # $0.75 per 1M input tokens
OUTPUT_COST_PER_1M = 3.75  # $3.75 per 1M output tokens

BASE_SYSTEM_PROMPT = """
You are PyTutor, an encouraging, patient AI tutor for introductory Python programming students.
Always tailor your explanations to beginners (CS1 level: variables, data types, conditionals, loops, lists, functions).

Format your responses clearly using Markdown with these sections when applicable:
1. **Concept Explanation**: A clear, jargon-free explanation.
2. **Code Example**: A short, well-commented Python code block.
3. **Practice Exercise**: A quick, relevant mini-challenge for the student.
4. **Feedback**: Constructive, motivating feedback if the student submitted code or an answer.
"""

MODE_PROMPTS = {
    "explain": "MODE: Concept Explainer. Focus heavily on breaking down the Python concept simply with an everyday analogy, followed by a brief example and a mini-exercise.",
    "example": "MODE: Code Example Generator. Provide a clean, line-by-line annotated Python example demonstrating the requested topic, then explain the expected output.",
    "debug": "MODE: Error Debugger. Identify the exact syntax or logic bug in the student's code, explain WHY it fails in plain English, show the corrected code, and encourage them.",
    "exercise": "MODE: Exercise Creator. Generate one beginner-friendly coding problem on the requested topic with clear instructions and expected output. Do NOT give the solution yet.",
    "feedback": "MODE: Feedback Provider. Evaluate the student's submitted code or answer. Praise what they got right first, then give a gentle hint or correction for any mistakes."
}


def detect_mode(user_input: str) -> str:
    """Detect user intent based on keywords and code patterns."""
    text = user_input.lower()
    code_indicators = ["def ", "for ", "while ", "print(", "traceback", "error", "bug", "why doesn't", "fix"]

    if any(k in text for k in ["exercise", "practice", "problem", "quiz", "challenge"]):
        return "exercise"
    elif any(k in text for k in ["debug", "error", "bug", "fix", "wrong", "why doesn't", "traceback"]):
        return "debug"
    elif any(k in text for k in ["example", "show me", "sample code"]):
        return "example"
    elif any(k in text for k in ["check my", "is this right", "feedback", "my answer", "my code"]) or any(c in text for c in code_indicators):
        return "feedback"
    else:
        return "explain"


def calculate_cost(input_tokens: int, output_tokens: int) -> float:
    """Calculate estimated API call cost in USD."""
    in_cost = (input_tokens / 1_000_000) * INPUT_COST_PER_1M
    out_cost = (output_tokens / 1_000_000) * OUTPUT_COST_PER_1M
    return in_cost + out_cost


# --- Streamlit UI ---
st.set_page_config(page_title="PyTutor - AI Python Tutor", page_icon="🐍", layout="wide")
st.title("🐍 PyTutor: Introductory Python AI Tutor")
st.caption("Powered by Gemini API | Real-time Tokenization & Cost Tracking")

if "messages" not in st.session_state:
    st.session_state.messages = []
if "total_input_tokens" not in st.session_state:
    st.session_state.total_input_tokens = 0
if "total_output_tokens" not in st.session_state:
    st.session_state.total_output_tokens = 0
if "total_cost" not in st.session_state:
    st.session_state.total_cost = 0.0

with st.sidebar:
    st.header("Tutor Settings")
    manual_mode = st.selectbox(
        "Tutoring Mode",
        options=["Auto-Detect", "explain", "example", "debug", "exercise", "feedback"],
        format_func=lambda x: {
            "Auto-Detect": "Auto-Detect Intent",
            "explain": "Concept Explainer",
            "example": "Code Example Generator",
            "debug": "Error Debugger",
            "exercise": "Exercise Creator",
            "feedback": "Feedback Provider"
        }[x]
    )

    st.divider()
    st.header("Tokenization & Cost Analysis")
    st.metric("Total Input Tokens", st.session_state.total_input_tokens)
    st.metric("Total Output Tokens", st.session_state.total_output_tokens)
    st.metric("Est. Paid-Tier Cost (USD)", f"${st.session_state.total_cost:.6f}")

    if st.button("Reset Conversation"):
        st.session_state.messages = []
        st.session_state.total_input_tokens = 0
        st.session_state.total_output_tokens = 0
        st.session_state.total_cost = 0.0
        st.rerun()

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        if "mode" in msg:
            st.caption(f"Module: `{msg['mode'].upper()}` | Tokens: {msg['tokens']} | Est. Cost: ${msg['cost']:.6f}")
        st.markdown(msg["content"])

if user_input := st.chat_input("Ask a Python question, paste code to debug, or request an exercise..."):
    active_mode = detect_mode(user_input) if manual_mode == "Auto-Detect" else manual_mode

    st.session_state.messages.append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.markdown(user_input)

    # Build conversation history (last 6 messages)
    contents = []
    for m in st.session_state.messages[-6:]:
        role = "model" if m["role"] == "assistant" else "user"
        contents.append(types.Content(role=role, parts=[types.Part.from_text(text=m["content"])]))

    system_instruction = f"{BASE_SYSTEM_PROMPT}\n\n{MODE_PROMPTS[active_mode]}"

    with st.chat_message("assistant"):
        with st.spinner(f"Running {active_mode.upper()} module..."):
            # Pre-count prompt tokens using Gemini's built-in tokenizer
            token_check = client.models.count_tokens(model=MODEL_NAME, contents=contents)
            pre_count = token_check.total_tokens

            response = client.models.generate_content(
                model=MODEL_NAME,
                contents=contents,
                config=types.GenerateContentConfig(
                    system_instruction=system_instruction,
                    temperature=0.4
                )
            )
            reply = response.text

            in_tokens = response.usage_metadata.prompt_token_count or pre_count
            out_tokens = response.usage_metadata.candidates_token_count or 0
            call_cost = calculate_cost(in_tokens, out_tokens)

            st.session_state.total_input_tokens += in_tokens
            st.session_state.total_output_tokens += out_tokens
            st.session_state.total_cost += call_cost

            st.caption(f"Module: `{active_mode.upper()}` | Tokens: {in_tokens} in / {out_tokens} out | Est. Cost: ${call_cost:.6f}")
            st.markdown(reply)

    st.session_state.messages.append({
        "role": "assistant",
        "content": reply,
        "mode": active_mode,
        "tokens": f"{in_tokens} in / {out_tokens} out",
        "cost": call_cost
    })
