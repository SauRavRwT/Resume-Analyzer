import streamlit as st
import PyPDF2
from google import genai
import os
from dotenv import load_dotenv
import markdown
from xhtml2pdf import pisa
from io import BytesIO

# Load environment variables
load_dotenv()

# Set page configuration
st.set_page_config(
    page_title="Resume Tailor & Rewriter",
    page_icon="📄",
    layout="wide",
)


# Function to extract text from a PDF file
def extract_text_from_pdf(uploaded_file):
    try:
        pdf_reader = PyPDF2.PdfReader(uploaded_file)
        text = ""
        for page_num in range(len(pdf_reader.pages)):
            page = pdf_reader.pages[page_num]
            text += page.extract_text()
        return text
    except Exception as e:
        st.error(f"Error reading PDF: {e}")
        return None


# Function to convert Markdown to PDF
def generate_pdf(markdown_text):
    html = markdown.markdown(markdown_text, extensions=["extra", "codehilite"])

    # Add some basic CSS for better rendering
    styled_html = f"""
    <html>
    <head>
    <style>
        @page {{
            size: A4;
            margin: 2cm;
        }}
        body {{ font-family: Helvetica, Arial, sans-serif; font-size: 11pt; line-height: 1.5; color: #333; }}
        h1, h2, h3 {{ color: #2C3E50; }}
        h1 {{ border-bottom: 2px solid #2C3E50; padding-bottom: 5px; margin-bottom: 15px; font-size: 18pt; }}
        h2 {{ border-bottom: 1px solid #BDC3C7; padding-bottom: 4px; margin-bottom: 12px; font-size: 14pt; }}
        h3 {{ margin-bottom: 8px; font-size: 12pt; }}
        ul {{ margin-bottom: 10px; margin-left: 20px; padding-left: 0; }}
        li {{ margin-bottom: 5px; }}
        p {{ margin-bottom: 10px; }}
        strong {{ font-weight: bold; color: #000; }}
    </style>
    </head>
    <body>
    {html}
    </body>
    </html>
    """

    result = BytesIO()
    pdf = pisa.pisaDocument(BytesIO(styled_html.encode("utf-8")), result)
    if not pdf.err:
        return result.getvalue()
    return None


# Function to rewrite resume via Gemini
def rewrite_resume(api_key, resume_text, job_role, job_description):
    try:
        # Configure the Gemini API client
        client = genai.Client(api_key=api_key)

        # Construct the prompt
        prompt = f"""
        Act as an expert Technical Recruiter and Resume Writer. 
        
        I have a candidate's resume, and I want you to rewrite it so that it is perfectly tailored for the following target role and job description.
        
        **Target Role:** {job_role}
        **Job Description:** {job_description}
        
        **Candidate's Current Resume Text:**
        {resume_text}
        
        **Instructions for Rewriting:**
        1. **ATS-Friendly Formatting**: Output the rewritten resume in clean, professional Markdown format. Use clear headings (e.g., Professional Experience, Skills, Education, Projects).
        2. **No Buzzwords**: Eliminate meaningless fluff, clichés, and buzzwords (e.g., "go-getter", "synergy", "dynamic", "thought leader"). Replace them with concrete, quantifiable achievements.
        3. **No Repeated Words**: Avoid repetitive action verbs or descriptive words. Use a diverse and strong vocabulary.
        4. **Tailored to the Job**: Emphasize the skills, experiences, and achievements from the original resume that are most relevant to the provided Target Role and Job Description.
        5. **Strictly Factual**: Use ONLY the information provided in the candidate's current resume. Do NOT hallucinate, invent, or add any new experiences, skills, jobs, or degrees that are not present in the original text.
        6. **Action-Oriented**: Ensure bullet points start with strong action verbs and, where possible, follow the 'Action + Context + Result' format (using the provided facts).
        
        Please provide the complete rewritten resume below.
        """

        # Generate the response
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt,
        )
        return response.text

    except Exception as e:
        st.error(f"Error communicating with Gemini API: {e}")
        return None


# Main Streamlit App UI

# Sidebar for Setup
with st.sidebar:
    st.header("⚙️ Configuration")
    user_api_key = st.text_input(
        "Gemini API Key", type="password", help="Get your API key from Google AI Studio"
    )
    if not user_api_key:
        st.warning("Please enter your Gemini API Key to run the analysis.")
    st.markdown("---")
    st.markdown("### How to use:")
    st.markdown("1. Enter your API Key above.")
    st.markdown("2. Upload your Resume (PDF).")
    st.markdown("3. Enter the target Job Role and Job Description.")
    st.markdown("4. Click Rewrite Resume!")

# Main Body
st.title("📄 Resume Tailor & Rewriter")
st.markdown(
    "Rewrite your resume to perfectly match a target role and job description. Get an ATS-friendly, buzzword-free resume in seconds."
)

# Inputs Layout
col1, col2 = st.columns(2)

with col1:
    st.subheader("1. Target Job Details")
    target_role = st.text_input(
        "Job Profile / Role",
        placeholder="e.g., Senior Data Scientist, Flutter Developer",
    )
    target_description = st.text_area(
        "Job Description",
        placeholder="Paste the full job description here for better results...",
    )

with col2:
    st.subheader("2. Your Resume")
    uploaded_file = st.file_uploader("Upload your resume (PDF format)", type=["pdf"])

# Processing and Output
if st.button("Rewrite Resume", type="primary"):
    if not user_api_key:
        st.error("Please provide a Gemini API Key in the sidebar.")
    elif not uploaded_file:
        st.error("Please upload your PDF resume.")
    elif not target_role:
        st.error("Please provide at least the target job profile/role.")
    else:
        with st.spinner("Rewriting resume..."):

            # Step 1: Extract Text
            resume_content = extract_text_from_pdf(uploaded_file)

            if resume_content:
                # Step 2: Call Gemini API
                rewritten_resume = rewrite_resume(
                    api_key=user_api_key,
                    resume_text=resume_content,
                    job_role=target_role,
                    job_description=target_description,
                )

                # Step 3: Display Results
                if rewritten_resume:
                    st.success("Resume Rewritten Successfully!")
                    st.markdown("---")

                    pdf_bytes = generate_pdf(rewritten_resume)
                    if pdf_bytes:
                        st.download_button(
                            label="📥 Download Resume as PDF",
                            data=pdf_bytes,
                            file_name="Tailored_Resume.pdf",
                            mime="application/pdf",
                        )
                        st.markdown("---")

                    st.markdown("### Preview:")
                    st.markdown(rewritten_resume)
