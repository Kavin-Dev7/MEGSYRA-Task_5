import streamlit as st
from google import genai
from dotenv import load_dotenv
import os
import json

# ---------------- CONFIGURATION ----------------

st.set_page_config(
    page_title="MEG-EVAL | AI Evaluation",
    page_icon="📊",
    layout="wide"
)

load_dotenv()
API_KEY = os.getenv("GEMINI_API_KEY")
MODEL_NAME = "gemini-3.5-flash-lite"

# ---------------- DESIGN ----------------

st.markdown("""
<style>
.main {
    background-color: #101827;
}
.block-container {
    padding-top: 2rem;
}
.hero {
    background: linear-gradient(120deg, #164e63, #312e81);
    padding: 30px;
    border-radius: 16px;
    margin-bottom: 25px;
}
.hero h1 {
    color: white;
    font-size: 38px;
}
.hero p {
    color: #dbeafe;
    font-size: 16px;
}
div.stButton > button {
    width: 100%;
    border-radius: 9px;
    font-weight: bold;
}
</style>
""", unsafe_allow_html=True)

# ---------------- HEADER ----------------

st.markdown("""
<div class="hero">
    <h1>📊 MEG-EVAL</h1>
    <p>AI Response Evaluation and Hallucination Detection Framework</p>
</div>
""", unsafe_allow_html=True)

# ---------------- EVALUATION FUNCTION ----------------

def evaluate_response(client, question, reference, answer):

    prompt = f"""
You are MEG-EVAL, an AI response evaluation system.

Evaluate the given AI answer using the reference information.

USER QUESTION:
{question}

REFERENCE INFORMATION:
{reference}

AI GENERATED ANSWER:
{answer}

Evaluate these four criteria:

1. RELEVANCE:
Does the answer address the user's question?

2. ACCURACY:
Are the claims supported by the reference information?

3. COMPLETENESS:
Does the answer cover the important information?

4. HALLUCINATION RISK:
Does the answer contain unsupported or invented claims?

Give each criterion a score from 0 to 10.

Also provide:
- Overall score from 0 to 10
- Evaluation verdict: PASS or NEEDS REVIEW
- Explanation
- Improvement suggestions

Return ONLY valid JSON in this format:

{{
  "relevance": 0,
  "accuracy": 0,
  "completeness": 0,
  "hallucination_risk": 0,
  "overall_score": 0,
  "verdict": "PASS",
  "explanation": "Explanation here",
  "suggestions": [
    "Suggestion one",
    "Suggestion two"
  ]
}}

For hallucination_risk, 0 means no apparent unsupported claims
and 10 means very high unsupported-claim risk.

Do not invent evidence.
"""

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt
    )

    raw_result = response.text.strip()

    if raw_result.startswith("```"):
        raw_result = raw_result.split("\n", 1)[-1]
        raw_result = raw_result.rsplit("```", 1)[0].strip()

    result = json.loads(raw_result)

    required = [
        "relevance",
        "accuracy",
        "completeness",
        "hallucination_risk",
        "overall_score",
        "verdict",
        "explanation",
        "suggestions"
    ]

    for key in required:
        if key not in result:
            raise ValueError(f"Missing evaluation field: {key}")

    for key in [
        "relevance",
        "accuracy",
        "completeness",
        "hallucination_risk",
        "overall_score"
    ]:
        value = result[key]

        if (
            isinstance(value, bool)
            or not isinstance(value, (int, float))
            or not 0 <= value <= 10
        ):
            raise ValueError(f"Invalid score for {key}")

    if result["verdict"] not in ["PASS", "NEEDS REVIEW"]:
        raise ValueError("Invalid evaluation verdict")

    if not isinstance(result["suggestions"], list):
        raise ValueError("Invalid suggestions format")

    return result


# ---------------- SESSION STATE ----------------

if "evaluation_history" not in st.session_state:
    st.session_state.evaluation_history = []

# ---------------- SIDEBAR ----------------

st.sidebar.title("⚙️ Evaluation Panel")

st.sidebar.info(
    "Evaluate AI-generated responses "
    "using reference-based testing."
)

st.sidebar.metric(
    "Evaluations Completed",
    len(st.session_state.evaluation_history)
)

if st.sidebar.button("Clear Evaluation History"):
    st.session_state.evaluation_history = []
    st.rerun()

# ---------------- MAIN INPUT ----------------

st.subheader("🧪 AI Response Testing")

question = st.text_area(
    "User Question",
    placeholder="Enter the original user question..."
)

reference = st.text_area(
    "Reference Information",
    placeholder="Enter the trusted information used to check the answer..."
)

answer = st.text_area(
    "AI Generated Answer",
    placeholder="Paste the AI-generated answer here..."
)

# ---------------- RUN EVALUATION ----------------

if st.button("🚀 Evaluate AI Response"):

    if not question.strip() or not reference.strip() or not answer.strip():

        st.warning("Please complete all three input fields.")

    elif not API_KEY:

        st.error(
            "Gemini API key not found. "
            "Please check your .env file."
        )

    else:

        try:

            with st.spinner("Evaluating AI response..."):

                client = genai.Client(
                    api_key=API_KEY
                )

                result = evaluate_response(
                    client,
                    question,
                    reference,
                    answer
                )

                st.session_state.evaluation_history.append({
                    "question": question,
                    "result": result
                })

            st.success("Evaluation completed!")

        except json.JSONDecodeError:

            st.error(
                "The AI returned an invalid evaluation format. "
                "Please try again."
            )

        except Exception as error:

            st.error(f"Evaluation failed: {error}")

# ---------------- DISPLAY RESULTS ----------------

if st.session_state.evaluation_history:

    latest = st.session_state.evaluation_history[-1]
    result = latest["result"]

    st.divider()
    st.subheader("📊 Evaluation Dashboard")

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Overall Score",
        f"{result['overall_score']}/10"
    )

    c2.metric(
        "Accuracy",
        f"{result['accuracy']}/10"
    )

    c3.metric(
        "Hallucination Risk",
        f"{result['hallucination_risk']}/10"
    )

    if result["verdict"] == "PASS":
        st.success("Evaluation Verdict: PASS")
    else:
        st.warning("Evaluation Verdict: NEEDS REVIEW")

    st.markdown("### Individual Criteria")

    criteria = {
        "Relevance": result["relevance"],
        "Accuracy": result["accuracy"],
        "Completeness": result["completeness"],
        "Hallucination Risk": result["hallucination_risk"]
    }

    for name, score in criteria.items():

        st.write(f"**{name}: {score}/10**")

        st.progress(
            int(score * 10)
        )

    st.markdown("### 📝 Evaluation Explanation")
    st.write(result["explanation"])

    st.markdown("### 💡 Improvement Suggestions")

    for suggestion in result["suggestions"]:
        st.write(f"• {suggestion}")

    report = {
        "question": latest["question"],
        "evaluation": result
    }

    st.download_button(
        "⬇️ Download Evaluation Report",
        data=json.dumps(report, indent=4),
        file_name="MEG_EVAL_Report.json",
        mime="application/json"
    )

# ---------------- FOOTER ----------------

st.markdown("---")

st.caption(
    "MEG-EVAL | MEGSYRA AI Internship Task 5 | "
    "Python • Streamlit • Google Gemini • JSON"
)