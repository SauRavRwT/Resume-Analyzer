# ResumeAnalyzer

Streamlit app that analyzes PDF resumes using Google Gemini.

## Run

1. Activate your virtualenv (if applicable):
   - Windows: `venv\Scripts\activate`
   - macOS/Linux: `source venv/bin/activate`
2. Install deps: `pip install -r requirements.txt`
3. Run Streamlit:
   `streamlit run app.py`

> Do not run with `python app.py` or from a Jupyter notebook; that produces `missing ScriptRunContext` warnings and session state does not work.
