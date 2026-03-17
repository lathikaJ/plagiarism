import streamlit as st
import requests
import logging
import time
import text_utils

# Configure logging for the frontend
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("AntigravityUI")

# --- UI CONFIGURATION ---
st.set_page_config(
    page_title="Antigravity AI Guard",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Custom Styling for a Premium Look
st.markdown("""
    <style>
    .stMetric {
        background-color: #f0f2f6;
        padding: 15px;
        border-radius: 10px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.05);
    }
    .main-title {
        font-size: 3rem;
        font-weight: 800;
        color: #1E3A8A;
        margin-bottom: 0px;
    }
    .sub-title {
        color: #64748B;
        margin-top: 0px;
        margin-bottom: 2rem;
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 10px;
    }
    .stTabs [data-baseweb="tab"] {
        height: 50px;
        white-space: pre-wrap;
        background-color: #F8FAFC;
        border-radius: 4px 4px 0px 0px;
        gap: 1px;
        padding-top: 10px;
        padding-bottom: 10px;
    }
    .stTabs [aria-selected="true"] {
        background-color: #EFF6FF !important;
        border-bottom: 2px solid #2563EB !important;
    }
    </style>
    """, unsafe_allow_html=True)

st.markdown('<h1 class="main-title">🛡️ Antigravity AI</h1>', unsafe_allow_html=True)
st.markdown('<p class="sub-title">Advanced Plagiarism Detection & AI Content Guardian</p>', unsafe_allow_html=True)

# --- SIDEBAR ---
with st.sidebar:
    st.header("Settings")
    backend_url = st.text_input("Backend API URL", "http://localhost:8000/check")
    st.info("Ensure the backend server is running on the specified URL.")

# --- HELPER FUNCTIONS ---
def get_text_from_input(source_type, label_prefix):
    """Abstraction for getting text from different UI components."""
    if source_type == "Paste Text":
        return st.text_area(f"{label_prefix}: Content", height=300, placeholder="Paste your text here...")
    
    elif source_type == "Upload File":
        uploaded_file = st.file_uploader(f"{label_prefix}: Choose File", type=["pdf", "docx", "txt"])
        if uploaded_file is not None:
            file_bytes = uploaded_file.read()
            if uploaded_file.type == "application/pdf":
                with st.spinner("Extracting PDF..."):
                    return text_utils.extract_text_from_pdf(file_bytes)
            elif uploaded_file.type == "application/vnd.openxmlformats-officedocument.wordprocessingml.document":
                with st.spinner("Extracting Word doc..."):
                    return text_utils.extract_text_from_docx(file_bytes)
            else:
                return str(file_bytes, "utf-8")
        return ""
    
    elif source_type == "Web URL":
        url = st.text_input(f"{label_prefix}: Enter URL")
        if url:
            with st.spinner("Fetching URL content..."):
                return text_utils.extract_text_from_url(url)
        return ""
    return ""

# --- INPUT SECTION ---
col1, col2 = st.columns(2)

with col1:
    st.subheader("Reference Document")
    ref_mode = st.radio("Reference Source", ["Paste Text", "Upload File", "Web URL"], horizontal=True, key="ref_src", label_visibility="collapsed")
    txt_ref = get_text_from_input(ref_mode, "Ref")
    if txt_ref and len(txt_ref) > 500:
        st.caption(f"✅ Loaded {len(txt_ref)} characters from {ref_mode}")

with col2:
    st.subheader("Suspicious Document")
    sus_mode = st.radio("Suspicious Source", ["Paste Text", "Upload File", "Web URL"], horizontal=True, key="sus_src", label_visibility="collapsed")
    txt_sus = get_text_from_input(sus_mode, "Sus")
    if txt_sus and len(txt_sus) > 500:
        st.caption(f"✅ Loaded {len(txt_sus)} characters from {sus_mode}")

# --- ANALYSIS ACTION (Reactive Flow) ---
if txt_ref.strip() and txt_sus.strip():
    with st.status("Engine is processing documents...", expanded=True) as status:
        try:
            # 1. Contact the Backend
            st.write("📡 Contacting ML Engine...")
            payload = {"text1": txt_ref, "text2": txt_sus}
            
            response = requests.post(backend_url, json=payload, timeout=45)
            
            if response.status_code == 200:
                data = response.json()
                status.update(label="Analysis Complete", state="complete", expanded=False)
                
                st.divider()
                
                # 2. Display Metrics
                m1, m2, m3 = st.columns(3)
                
                sim_score = data.get('score', 0.0)
                ai_prob = data.get('ai_probability', 0.0)
                risk_label = data.get('status', 'Unknown')
                
                m1.metric("Similarity Score", f"{sim_score*100:.1f}%", delta=f"{risk_label} Match", delta_color="inverse")
                m2.metric("AI Probability", f"{ai_prob*100:.1f}%")
                m3.metric("Analysis Result", data.get('ai_status', 'N/A'))
                
                # 3. Visual Alerts
                st.subheader("Detailed Breakdown")
                
                if sim_score >= 0.7:
                    st.error(f"🚨 **High Alert:** Extensive semantic similarity detected ({sim_score*100:.1f}%). Plagiarism is highly likely.")
                elif sim_score >= 0.35:
                    st.warning(f"⚠️ **Warning:** Notable similarity detected ({sim_score*100:.1f}%). Possible paraphrasing.")
                else:
                    st.success(f"✅ **Clear:** Low similarity detected. The suspicious document appears structurally unique.")

                if ai_prob > 0.65:
                    st.info(f"🤖 **AI Notice:** {data.get('ai_status')}. The text lacks the structural 'burstiness' typical of human writing.")
                
            else:
                st.error(f"❌ Backend Error: {response.status_code}")
                st.json(response.json())
        
        except requests.exceptions.ConnectionError:
            st.error("🔌 Connection Failed: Could not reach the backend server.")
            st.info("Step to fix: Run `python app.py` in your terminal first.")
        except Exception as e:
            st.error(f"Unexpected Error: {str(e)}")
            logger.error(f"UI Error: {str(e)}", exc_info=True)
else:
    if not txt_ref.strip() or not txt_sus.strip():
        st.info("💡 **Tip:** Analysis will start automatically as soon as you provide both documents (via Paste, Upload, or URL).")

# --- FOOTER ---
if st.button("🗑️ Clear All Inputs", use_container_width=True):
    for key in ["txt_ref", "txt_sus", "ref_src", "sus_src"]:
        if key in st.session_state:
            del st.session_state[key]
    st.rerun()

st.divider()
