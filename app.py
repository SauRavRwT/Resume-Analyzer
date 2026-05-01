import streamlit as st
import PyPDF2
from google import genai
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Set page configuration
st.set_page_config(
    page_title="Resume Strategy Analyzer",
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

# Function to analyze resume and get recommendations via Gemini
def analyze_resume(api_key, resume_text, job_role, job_domain):
    try:
        # Configure the Gemini API client
        client = genai.Client(api_key=api_key)
        
        # Construct the prompt
        prompt = f"""
        Act as an expert Technical Recruiter and Career Coach. 
        
        I have a candidate's resume, and I want you to evaluate its suitability for a specific job role and domain.
        
        **Target Role:** {job_role}
        **Target Domain/Industry:** {job_domain}
        
        **Here is the Candidate's Resume Text:**
        {resume_text}
        
        Please provide a detailed analysis formatted in Markdown. Your response MUST include the following 3 sections exactly:
        
        ## 1. Match Percentage
        Provide an estimated percentage match (0-100%) indicating how well the candidate's current resume aligns with the target role and domain. Briefly explain why.
        
        ## 2. Missing Skills & Keywords
        List specific technical skills, soft skills, tools, or keywords that are missing from the resume but are crucial or highly desirable for this {job_role} role in the {job_domain} domain.
        
        ## 3. Recommended Projects & Additions for Shortlisting
        Suggest 2 to 3 highly specific, practical portfolio projects the candidate should build and add to their resume to significantly boost their chances of getting shortlisted for this specific role. For each project, briefly explain what technologies to use and what problem it solves. Provide actionable advice.
        """
        
        # Generate the response
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt,
        )
        return response.text
        
    except Exception as e:
        st.error(f"Error communicating with Gemini API: {e}")
        return None

# --- Main Streamlit App UI ---

# Sidebar for Setup
with st.sidebar:
    st.header("⚙️ Configuration")
    user_api_key = st.text_input("Gemini API Key", type="password", help="Get your API key from Google AI Studio")
    if not user_api_key:
        st.warning("Please enter your Gemini API Key to run the analysis.")
    st.markdown("---")
    st.markdown("### How to use:")
    st.markdown("1. Enter your API Key above.")
    st.markdown("2. Upload your Resume (PDF).")
    st.markdown("3. Enter the target Job Role and Domain.")
    st.markdown("4. Click Analyze!")

# Main Body
st.title("📄 Resume Strategy Analyzer")
st.markdown("Analyze your resume against a target role and discover exactly what **skills** and **projects** you need to add to get shortlisted.")

# Inputs Layout
col1, col2 = st.columns(2)

with col1:
    st.subheader("1. Target Job Details")
    target_role = st.text_input("Job Profile / Role", placeholder="e.g., Senior Data Scientist, Flutter Developer")
    target_domain = st.text_input("Industry / Domain", placeholder="e.g., Healthcare, FinTech, E-commerce")

with col2:
    st.subheader("2. Your Resume")
    uploaded_file = st.file_uploader("Upload your resume (PDF format)", type=["pdf"])

# Processing and Output
if st.button("Analyze Resume Suitability", type="primary"):
    if not user_api_key:
        st.error("Please provide a Gemini API Key in the sidebar.")
    elif not uploaded_file:
        st.error("Please upload your PDF resume.")
    elif not target_role or not target_domain:
        st.error("Please provide both the target job profile and industry domain.")
    else:
        with st.spinner("Analyzing resume and generating strategy..."):
            
            # Step 1: Extract Text
            resume_content = extract_text_from_pdf(uploaded_file)
            
            if resume_content:
                # Step 2: Call Gemini API
                analysis_results = analyze_resume(
                    api_key=user_api_key,
                    resume_text=resume_content,
                    job_role=target_role,
                    job_domain=target_domain
                )
                
                # Step 3: Display Results
                if analysis_results:
                    st.success("Analysis Complete!")
                    st.markdown("---")
                    st.markdown(analysis_results)
                    
