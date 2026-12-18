MEGSYRA Task 5 – MEG-EVAL

AI Response Evaluation and Hallucination Detection Framework

Overview

MEG-EVAL is an AI-powered application developed using Python, Streamlit, and Google Gemini API. It evaluates AI-generated responses against reference information to assess response quality.

Features

- Relevance evaluation
- Accuracy evaluation
- Completeness evaluation
- Hallucination risk estimation
- Overall evaluation score
- PASS / NEEDS REVIEW verdict
- Explanation and improvement suggestions
- Downloadable JSON evaluation report
- Evaluation history dashboard

Technologies Used

- Python
- Streamlit
- Google Gemini API
- JSON
- Python-dotenv

How It Works

1. Enter a question.
2. Provide reference information.
3. Enter the AI-generated answer.
4. Run the evaluation.
5. View scores and suggestions.
6. Download the JSON report.

Installation

Install the required packages:

pip install streamlit google-genai python-dotenv

API Configuration

Create a ".env" file in the project folder and add:

GEMINI_API_KEY=your_api_key_here

Never upload your actual API key or ".env" file to GitHub.

Run the Application

streamlit run task5_ai_evaluation.py

Project Status

Successfully developed and tested.

Author

Kavin

Internship

Megsyra Solutions – AI Internship
