import streamlit as st
import os
import re
import tempfile
import time

# Set Streamlit page configurations
st.set_page_config(
    page_title="HearTrust - Scam Call Detector",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize Session State
if "page" not in st.session_state:
    st.session_state.page = "landing"
if "active_sim" not in st.session_state:
    st.session_state.active_sim = None

# ----------------------------------------------------
# 1. Custom CSS Theme (Cybersecurity Dashboard)
# ----------------------------------------------------
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;700&family=Share+Tech+Mono&display=swap');

    /* Global styling */
    html, body, [data-testid="stAppViewContainer"] {
        background: linear-gradient(135deg, #0F0A07 0%, #17110C 50%, #0F0A07 100%) !important;
        color: #D6D3D1 !important;
        font-family: 'Outfit', sans-serif !important;
    }

    /* Main block padding */
    .block-container {
        padding-top: 1rem !important;
        padding-bottom: 2rem !important;
    }

    /* Sidebar adjustments */
    [data-testid="stSidebar"] {
        background-color: #0F0A07 !important;
        border-right: 1px solid #2E241C !important;
    }
    [data-testid="stSidebar"] * {
        color: #D6D3D1 !important;
    }

    /* Inputs & selects */
    .stTextInput > div > div > input,
    .stTextArea > div > div > textarea,
    .stSelectbox > div > div {
        background-color: #1E1712 !important;
        border: 1px solid #2E241C !important;
        color: #D6D3D1 !important;
        border-radius: 8px !important;
    }

    /* Header/Title styles */
    .cyber-title {
        font-size: 3.5rem;
        font-weight: 700;
        background: linear-gradient(135deg, #FFFFFF 0%, #F59E0B 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-shadow: 0 0 25px rgba(245, 158, 11, 0.25);
        margin-bottom: 0px;
        letter-spacing: -0.5px;
    }

    .cyber-subtitle {
        font-family: 'Share Tech Mono', monospace;
        font-size: 1.15rem;
        color: #A8A29E;
        letter-spacing: 2px;
        margin-top: 5px;
        margin-bottom: 30px;
        border-left: 3px solid #F59E0B;
        padding-left: 12px;
    }

    /* Gradient dashboard cards */
    .cyber-card {
        background: rgba(30, 23, 18, 0.6);
        backdrop-filter: blur(12px);
        -webkit-backdrop-filter: blur(12px);
        border: 1px solid #2E241C;
        border-radius: 16px;
        padding: 24px;
        box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.5), 0 0 15px rgba(245, 158, 11, 0.03);
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        margin-bottom: 20px;
    }

    .cyber-card:hover {
        border-color: rgba(245, 158, 11, 0.4);
        box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.7), 0 0 25px rgba(245, 158, 11, 0.15);
        transform: translateY(-2px);
    }

    .metric-title {
        font-size: 0.8rem;
        text-transform: uppercase;
        letter-spacing: 1.5px;
        color: #A8A29E;
        margin-bottom: 8px;
        font-weight: 600;
    }

    .metric-value {
        font-size: 2rem;
        font-weight: 700;
        font-family: 'Share Tech Mono', monospace;
        color: #FFFFFF;
    }

    /* Score color classes */
    .risk-low  { color: #10b981; text-shadow: 0 0 10px rgba(16, 185, 129, 0.2); }
    .risk-medium { color: #f59e0b; text-shadow: 0 0 10px rgba(245, 158, 11, 0.2); }
    .risk-high { color: #FFB547; text-shadow: 0 0 10px rgba(255, 181, 71, 0.2); }
    .risk-critical { color: #ef4444; text-shadow: 0 0 12px rgba(239, 68, 68, 0.35); }
    .cyan-highlight { color: #FFB547; text-shadow: 0 0 8px rgba(255, 181, 71, 0.3); }

    /* Custom progress bar */
    .progress-container {
        background-color: #2E241C;
        border-radius: 10px;
        height: 12px;
        width: 100%;
        margin: 15px 0 20px 0;
        overflow: hidden;
    }
    .progress-bar {
        height: 100%;
        border-radius: 10px;
        box-shadow: 0 0 10px rgba(245, 158, 11, 0.4);
        transition: width 0.8s ease-in-out;
    }

    /* Keyword highlight */
    .highlight-keyword {
        background-color: rgba(239, 68, 68, 0.18);
        border: 1px solid rgba(239, 68, 68, 0.3);
        border-bottom: 2px solid #ef4444;
        padding: 1px 5px;
        border-radius: 3px;
        font-weight: 600;
        color: #fca5a5;
    }

    /* Risk factor checklist */
    .factor-container { display: flex; flex-direction: column; gap: 8px; }
    .factor-item {
        display: flex; align-items: center;
        padding: 12px 16px; border-radius: 8px;
        font-size: 0.95rem; transition: all 0.2s ease;
    }
    .factor-item.active {
        background: rgba(239, 68, 68, 0.06);
        border: 1px solid rgba(239, 68, 68, 0.15);
        border-left: 4px solid #ef4444; color: #fca5a5;
    }
    .factor-item.inactive {
        background: rgba(16, 185, 129, 0.03);
        border: 1px solid rgba(16, 185, 129, 0.08);
        border-left: 4px solid #10b981; color: #a7f3d0; opacity: 0.75;
    }
    .factor-icon { font-size: 1.2rem; margin-right: 12px; }

    /* Recommendation list */
    .rec-item {
        display: flex; align-items: center;
        padding: 12px 16px; border-radius: 8px;
        background: rgba(245, 158, 11, 0.04);
        border: 1px solid rgba(245, 158, 11, 0.12);
        border-left: 4px solid #F59E0B;
        color: #D6D3D1; margin-bottom: 8px; font-size: 0.95rem;
    }

    /* Status badges */
    .dashboard-badge {
        padding: 4px 8px; border-radius: 4px;
        font-family: 'Share Tech Mono', monospace;
        font-size: 0.75rem; font-weight: bold;
        text-transform: uppercase; display: inline-block; margin-bottom: 10px;
    }
    .badge-alert {
        background-color: rgba(239, 68, 68, 0.15);
        color: #ef4444; border: 1px solid rgba(239, 68, 68, 0.3);
    }
    .badge-cyan {
        background-color: rgba(245, 158, 11, 0.15);
        color: #FFB547; border: 1px solid rgba(245, 158, 11, 0.3);
    }

    /* ====================================================
       Hero Section Styles
       ==================================================== */
    .hero-container {
        text-align: center;
        padding: 40px 20px 10px 20px;
    }
    .logo-title-wrapper {
        background: radial-gradient(
            circle at center,
            rgba(245, 158, 11, 0.22) 0%,
            rgba(245, 158, 11, 0.08) 35%,
            transparent 70%
        );
        padding: 40px 60px;
        border-radius: 50%;
        display: inline-block;
        margin: 0 auto 20px auto;
    }
    .logo-container {
        display: flex; justify-content: center;
        align-items: center; margin-bottom: 10px;
    }
    .hero-title {
        font-size: 4rem; font-weight: 800; color: #FFFFFF;
        text-shadow: 0 0 20px rgba(245, 158, 11, 0.4);
        margin: 10px 0 0 0; letter-spacing: -1px;
        font-family: 'Outfit', sans-serif;
    }
    .hero-tagline {
        font-family: 'Share Tech Mono', monospace;
        font-size: 2rem; color: #F59E0B;
        text-align: center; letter-spacing: 2px;
        margin-top: 15px; margin-bottom: 25px;
        text-shadow: 0 0 10px rgba(245, 158, 11, 0.3);
        line-height: 1.3;
    }
    .hero-desc {
        font-size: 1.15rem; color: #A8A29E;
        max-width: 700px; margin: 0 auto 40px auto;
        line-height: 1.6; text-align: center;
        font-family: 'Outfit', sans-serif;
    }

    /* General styled button override */
    div.stButton > button {
        background: #F59E0B !important;
        color: #0F0A07 !important;
        border: 1px solid #F59E0B !important;
        border-radius: 20px !important;
        padding: 12px 28px !important;
        font-family: 'Outfit', sans-serif !important;
        font-weight: 700 !important;
        font-size: 1rem !important;
        letter-spacing: 0.5px !important;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1) !important;
        box-shadow: 0 0 10px rgba(245, 158, 11, 0.15) !important;
    }
    div.stButton > button:hover {
        background: #FFB547 !important;
        border-color: #FFB547 !important;
        box-shadow: 0 0 20px rgba(245, 158, 11, 0.4) !important;
        color: #0F0A07 !important;
        transform: scale(1.05) translateY(-2px) !important;
    }
    div.stButton > button:active { transform: translateY(0) !important; }

    /* Back button */
    .back-btn-container div.stButton > button {
        background: transparent !important;
        border-color: transparent !important;
        color: #A8A29E !important;
        font-family: 'Share Tech Mono', monospace !important;
        font-size: 0.9rem !important;
        padding: 5px 10px !important;
        box-shadow: none !important;
        border-radius: 0px !important;
    }
    .back-btn-container div.stButton > button:hover {
        color: #F59E0B !important;
        background: transparent !important;
        box-shadow: none !important;
        transform: none !important;
    }

    /* Live Monitoring Console */
    .console-header {
        display: flex; justify-content: space-between; align-items: center;
        background: rgba(30, 23, 18, 0.6);
        border: 1px solid rgba(245, 158, 11, 0.2);
        padding: 12px 20px; border-radius: 8px;
        margin-bottom: 20px;
        font-family: 'Share Tech Mono', monospace;
    }
    .console-screen {
        background: #0F0A07;
        border: 1px solid rgba(245, 158, 11, 0.15);
        border-radius: 12px; padding: 25px; min-height: 180px;
        font-family: 'Share Tech Mono', monospace; color: #D6D3D1;
        position: relative; overflow: hidden; margin-bottom: 20px;
    }
    .wave-container {
        display: flex; justify-content: center; align-items: center;
        height: 40px; gap: 6px; margin-bottom: 15px;
    }
    .wave-bar {
        width: 3px; height: 10px; background-color: #F59E0B;
        border-radius: 2px; animation: wave-anim 1s ease-in-out infinite;
    }
    .wave-bar:nth-child(2) { animation-delay: 0.1s; }
    .wave-bar:nth-child(3) { animation-delay: 0.2s; }
    .wave-bar:nth-child(4) { animation-delay: 0.3s; }
    .wave-bar:nth-child(5) { animation-delay: 0.4s; }
    .wave-bar:nth-child(6) { animation-delay: 0.5s; }
    .wave-bar:nth-child(7) { animation-delay: 0.6s; }

    @keyframes wave-anim { 0%, 100% { height: 10px; } 50% { height: 35px; } }
    @keyframes blink { 0%, 100% { opacity: 1; } 50% { opacity: 0.4; } }
    @keyframes fadeIn { from { opacity: 0; transform: translateY(10px); } to { opacity: 1; transform: translateY(0); } }
    @keyframes pulseGlow {
        0%, 100% { filter: drop-shadow(0 0 10px rgba(245, 158, 11, 0.4)); }
        50% { filter: drop-shadow(0 0 22px rgba(245, 158, 11, 0.7)); }
    }
    .fade-in-logo { animation: fadeIn 1s ease-out forwards, pulseGlow 3s ease-in-out infinite; }
    .fade-in-title { animation: fadeIn 1.2s ease-out forwards; }
    .fade-in-tagline { animation: fadeIn 1.5s ease-out forwards; }
    .fade-in-desc { animation: fadeIn 1.8s ease-out forwards; }
    div.stButton { animation: fadeIn 2s ease-out forwards; }
</style>
""", unsafe_allow_html=True)


# ----------------------------------------------------
# 2. Whisper Model Loading & Fallback Logic
# ----------------------------------------------------
@st.cache_resource(show_spinner=False)
def load_whisper_model():
    """Attempts to load Whisper Tiny. Returns model or None if it fails."""
    try:
        import whisper
        # Using Whisper 'tiny' as requested
        model = whisper.load_model("tiny")
        return model
    except Exception as e:
        # Fallback to None if there's any loading or import error
        return None

# Attempt to load model
whisper_model = load_whisper_model()
whisper_available = whisper_model is not None


# ----------------------------------------------------
# 3. Core Scam Detection Engine
# ----------------------------------------------------
def analyze_text(text, filename=""):
    """
    Analyzes input transcript and filename to perform scam classification,
    risk evaluation, and compilation of recommendations.
    """
    text_lower = text.lower()
    filename_lower = filename.lower()

    # 1. Voice Authenticity Simulation (Rule 5)
    # If filename contains "fake" (case-insensitive):
    #   Voice Authenticity: AI Generated, Synth Prob: 85%
    # Else:
    #   Voice Authenticity: Human Voice, Synth Prob: 10%
    is_fake_filename = "fake" in filename_lower if filename else False
    if is_fake_filename:
        voice_auth = "AI Generated"
        synth_prob = 0.85
    else:
        voice_auth = "Human Voice"
        synth_prob = 0.10

    # 2. Scam Keyword Scan (Rule 3)
    keywords = [
        "otp", "transfer", "money", "accident", "urgent", "bank",
        "share password", "immediately", "loan", "account blocked", "emergency"
    ]
    detected_keywords = []
    for kw in keywords:
        if kw in text_lower:
            detected_keywords.append(kw)

    # 3. Risk Factor Flagging (Rule 7)
    factor_ai_voice = synth_prob > 0.50
    factor_urgent = any(k in detected_keywords for k in ["urgent", "immediately", "account blocked"])
    factor_financial = any(k in detected_keywords for k in ["money", "transfer", "bank", "loan"])
    factor_otp = any(k in detected_keywords for k in ["otp", "share password"])
    factor_emotional = any(k in detected_keywords for k in ["accident", "emergency", "account blocked"])
    
    factors = {
        "AI Generated Voice": factor_ai_voice,
        "Urgent Request": factor_urgent,
        "Financial Transaction": factor_financial,
        "OTP Mentioned": factor_otp,
        "Emotional Manipulation": factor_emotional
    }

    # 4. Scam Category Detection (Rule 4)
    scam_category = "General Call (Safe)"
    
    if any(k in detected_keywords for k in ["accident", "emergency"]):
        scam_category = "Fake Emergency Scam"
    elif any(k in detected_keywords for k in ["otp", "share password"]):
        scam_category = "OTP Scam"
    elif any(k in detected_keywords for k in ["bank", "account blocked"]):
        scam_category = "Bank Impersonation Scam"
    elif any(k in detected_keywords for k in ["transfer", "money", "loan"]):
        scam_category = "Financial Transfer Scam"
    elif len(detected_keywords) > 0 or factor_ai_voice:
        scam_category = "Suspicious Call"
    
    # 5. Scam Probability & Risk Score Calculation
    scam_prob = 0.05
    if factor_ai_voice:
        scam_prob += 0.30
    if factor_otp:
        scam_prob += 0.25
    if factor_urgent:
        scam_prob += 0.20
    if factor_financial:
        scam_prob += 0.15
    if factor_emotional:
        scam_prob += 0.10
        
    scam_prob = min(scam_prob, 0.99)
    risk_score = int(scam_prob * 100)

    # 6. Safety Recommendations Generation (Rule 8)
    rec_status = {
        "Don't transfer money": factor_financial or risk_score >= 50,
        "Don't share OTP": factor_otp or risk_score >= 50,
        "Verify independently": risk_score >= 30,
        "Contact official bank numbers": (scam_category in ["Bank Impersonation Scam", "Financial Transfer Scam"]) or factor_financial
    }

    return {
        "risk_score": risk_score,
        "scam_prob": scam_prob,
        "voice_auth": voice_auth,
        "synth_prob": synth_prob,
        "scam_category": scam_category,
        "detected_keywords": detected_keywords,
        "factors": factors,
        "rec_status": rec_status
    }


def highlight_keywords(text, detected_keywords):
    """Wraps detected scam keywords inside a styled HTML block for highlighting."""
    if not detected_keywords:
        return text
    
    highlighted = text
    sorted_kws = sorted(detected_keywords, key=len, reverse=True)
    for kw in sorted_kws:
        pattern = re.compile(re.escape(kw), re.IGNORECASE)
        highlighted = pattern.sub(lambda m: f'<span class="highlight-keyword">{m.group(0)}</span>', highlighted)
    return highlighted


# ----------------------------------------------------
# 4. Preset Scenarios for Fallback/Demo Mode
# ----------------------------------------------------
PRESETS = {
    "📞 Preset 1: Bank Blocked Scam (High Risk)": {
        "filename": "fake_voice_bank_alert.mp3",
        "text": "Hello, this is emergency security calling from the central bank. We noticed immediately that your account was blocked due to a suspicious transfer of five thousand dollars. To secure your money, please read the otp code sent to your mobile phone. Do not share password with anyone else, just read the numbers to me now so we can stop this."
    },
    "📞 Preset 2: Kidnapping/Accident Scam (Critical Risk)": {
        "filename": "fake_relatives_accident.wav",
        "text": "Mom! I need help immediately, I was in a massive car accident. The police are going to take me to jail. They need a deposit right now for five thousand dollars. This is an urgent emergency, please transfer the money immediately to this account. Don't tell anyone, just do it!"
    },
    "📞 Preset 3: Pre-Approved Bank Loan (Medium Risk)": {
        "filename": "customer_loan_offer.wav",
        "text": "Good afternoon, I am calling from the bank loan division. Your profile has been pre-approved for an urgent personal credit limit. To transfer the money to your account, we just need to verify your account information. Let me know when you are ready to confirm your personal ID."
    },
    "📞 Preset 4: Safe Family Verification (Low Risk)": {
        "filename": "family_call.mp3",
        "text": "Hey there! Just calling to check in on you. I heard there was heavy rain down by your place. Let me know if you want me to drop off dinner or if you are all set. Call me back when you get a chance!"
    }
}


# ====================================================
# PAGE ROUTING CONTROLLERS
# ====================================================

# Hide sidebar by default on landing, live, and learn pages
if st.session_state.page in ["landing", "live", "learn"]:
    st.markdown("""
    <style>
        [data-testid="stSidebar"] {
            display: none !important;
        }
    </style>
    """, unsafe_allow_html=True)


# ----------------------------------------------------
# A. LANDING PAGE
# ----------------------------------------------------
if st.session_state.page == "landing":
    
    # Hero Logo, Title, Tagline and Description
    st.markdown("""
    <div class="hero-container">
        <div class="logo-title-wrapper fade-in-logo">
            <div class="logo-container">
                <svg width="120" height="120" viewBox="0 0 100 100" fill="none" xmlns="http://www.w3.org/2000/svg" style="filter: drop-shadow(0 0 8px rgba(245, 158, 11, 0.6));">
                    <path d="M50 10 L82 18 C82 48 70 75 50 90 C30 75 18 48 18 18 L50 10 Z" stroke="#F59E0B" stroke-width="3.5" stroke-linejoin="round" fill="rgba(245, 158, 11, 0.04)"/>
                    <path d="M46 34 C39 34 39 47 45 52 C48 55 51 53 49 59 C48 62 44 62 44 65" stroke="#F59E0B" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>
                    <path d="M52 38 C49 38 48 43 50 46 C52 48 53 48 52 51 C51 53 49 53 48 55" stroke="#FFB547" stroke-width="2.5" stroke-linecap="round"/>
                    <path d="M31 38 C28 44 28 54 31 60" stroke="#FFB547" stroke-width="2.5" stroke-linecap="round"/>
                    <path d="M25 32 C21 41 21 57 25 66" stroke="#F59E0B" stroke-width="1.8" stroke-linecap="round" opacity="0.7"/>
                    <path d="M69 38 C72 44 72 54 69 60" stroke="#FFB547" stroke-width="2.5" stroke-linecap="round"/>
                    <path d="M75 32 C79 41 79 57 75 66" stroke="#F59E0B" stroke-width="1.8" stroke-linecap="round" opacity="0.7"/>
                </svg>
            </div>
            <h1 class="hero-title fade-in-title">HearTrust</h1>
        </div>
        <p class="hero-tagline fade-in-tagline">Hear the Truth.<br>Trust the Call.</p>
        <div class="hero-desc fade-in-desc">
            <p style="font-size: 1.3rem; font-weight: 500; color: #FFFFFF; margin-bottom: 20px; font-family:'Outfit',sans-serif;">
                AI-powered real-time scam protection for elderly and non-tech-savvy users.
            </p>
            <p style="color: #FFB547; font-weight: 600; margin-bottom: 10px; font-size: 1.05rem; letter-spacing: 0.5px; font-family:'Share Tech Mono',monospace;">
                &#x1F6E1;&#xFE0F; ACTIVE DEFENSE SHIELD AGAINST:
            </p>
            <div style="display: inline-block; text-align: left; margin: 0 auto; line-height: 2; color: #A8A29E; font-size: 1.05rem; font-family:'Outfit',sans-serif;">
                <span style="color: #F59E0B; margin-right: 8px; font-weight: bold;">&#x25CF;</span> AI Voice Cloning<br>
                <span style="color: #F59E0B; margin-right: 8px; font-weight: bold;">&#x25CF;</span> OTP Fraud<br>
                <span style="color: #F59E0B; margin-right: 8px; font-weight: bold;">&#x25CF;</span> Fake Emergency Calls<br>
                <span style="color: #F59E0B; margin-right: 8px; font-weight: bold;">&#x25CF;</span> Bank Impersonation
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    # 3 Buttons center-aligned below description using Streamlit's columns layout
    col_space_l, col1, col2, col3, col_space_r = st.columns([1, 2, 2, 2, 1])
    
    with col1:
        if st.button("🎙 Start Live Monitoring", key="landing_btn_live", use_container_width=True):
            st.session_state.page = "live"
            st.rerun()
            
    with col2:
        if st.button("📂 Analyze Recording", key="landing_btn_analyze", use_container_width=True):
            st.session_state.page = "analyze"
            st.rerun()
            
    with col3:
        if st.button("📖 Learn About Scams", key="landing_btn_learn", use_container_width=True):
            st.session_state.page = "learn"
            st.rerun()


# ----------------------------------------------------
# B. LIVE MONITORING SIMULATION
# ----------------------------------------------------
elif st.session_state.page == "live":
    
    # Back to Home header
    st.markdown('<div class="back-btn-container">', unsafe_allow_html=True)
    if st.button("← Back to Home", key="back_live"):
        st.session_state.page = "landing"
        st.session_state.active_sim = None
        st.rerun()
    st.markdown('</div>', unsafe_allow_html=True)
    
    st.markdown('<div class="cyber-title" style="font-size:2.8rem; text-align:center;">HearTrust Live Shield</div>', unsafe_allow_html=True)
    st.markdown('<div class="cyber-subtitle" style="text-align:center; border-left: 3px solid #F59E0B; margin-bottom:40px;">Dynamic Call Correlation Interface</div>', unsafe_allow_html=True)
    
    col_sim_control, col_sim_status = st.columns([1, 1])
    
    with col_sim_control:
        st.markdown("""
        <div class="cyber-card" style="height: 100%;">
            <div class="dashboard-badge badge-cyan">SIMULATOR CONTROLS</div>
            <h4 style="color:#FFFFFF; margin-top:10px; margin-bottom:15px; font-family:'Share Tech Mono'; font-size:1.1rem;">
                Select a call protocol to simulate:
            </h4>
            <p style="color:#A8A29E; font-size:0.9rem; line-height:1.5; margin-bottom:25px;">
                Triggering a simulation feeds real-time audio segments into the transcription buffer. 
                The live model evaluates synthetic probability indices and updates the vulnerability profile line-by-line.
            </p>
        </div>
        """, unsafe_allow_html=True)
        
        # Place buttons inside the card container using relative positioning trick in streamlit columns
        col_btn1, col_btn2 = st.columns(2)
        with col_btn1:
            if st.button("🚨 Simulate Bank Scam Call", use_container_width=True):
                st.session_state.active_sim = "bank"
            if st.button("🚨 Simulate Ransom Call (AI Clone)", use_container_width=True):
                st.session_state.active_sim = "kidnapping"
        with col_btn2:
            if st.button("🟢 Simulate Safe Call", use_container_width=True):
                st.session_state.active_sim = "safe"
            if st.button("🛑 Stop Simulation", use_container_width=True):
                st.session_state.active_sim = None
                st.rerun()
                
    with col_sim_status:
        st.markdown("""
        <div class="cyber-card" style="height: 100%; display: flex; flex-direction: column; justify-content: center; text-align: center;">
            <div class="dashboard-badge badge-cyan" style="margin: 0 auto 15px auto;">HARDWARE ANTENNA</div>
            <h4 style="color:#F59E0B; font-family:'Share Tech Mono'; font-size:1.15rem;">Live Feed Status</h4>
        </div>
        """, unsafe_allow_html=True)
        
        # Display animation waveform in status area
        if st.session_state.active_sim:
            st.markdown("""
            <div class="wave-container">
                <div class="wave-bar"></div>
                <div class="wave-bar"></div>
                <div class="wave-bar"></div>
                <div class="wave-bar"></div>
                <div class="wave-bar"></div>
                <div class="wave-bar"></div>
                <div class="wave-bar"></div>
            </div>
            <p style="color:#f59e0b; text-align:center; font-family:'Share Tech Mono'; font-size:0.9rem; animation: blink 1s infinite;">
                ● CORRELATION FEED ACTIVE
            </p>
            """, unsafe_allow_html=True)
        else:
            st.markdown("""
            <div class="wave-container" style="opacity: 0.25;">
                <div class="wave-bar" style="animation: none; height: 10px;"></div>
                <div class="wave-bar" style="animation: none; height: 10px;"></div>
                <div class="wave-bar" style="animation: none; height: 10px;"></div>
                <div class="wave-bar" style="animation: none; height: 10px;"></div>
                <div class="wave-bar" style="animation: none; height: 10px;"></div>
                <div class="wave-bar" style="animation: none; height: 10px;"></div>
                <div class="wave-bar" style="animation: none; height: 10px;"></div>
            </div>
            <p style="color:#A8A29E; text-align:center; font-family:'Share Tech Mono'; font-size:0.9rem;">
                ● AWAITING STREAM...
            </p>
            """, unsafe_allow_html=True)
            
    st.markdown("---")
    
    # Run simulation stream loop
    if st.session_state.active_sim:
        sim_type = st.session_state.active_sim
        
        # Presets details for simulations
        if sim_type == "bank":
            filename = "fake_live_voice_bank_alert.mp3"
            sentences = [
                "Hello, this is security officer Davis calling from your bank.",
                "We noticed an urgent emergency: your account was blocked due to a suspicious transfer.",
                "To stop this immediately, we need you to read the otp code sent to your mobile phone.",
                "Do not share password, but please read the numbers to me now so we can stop this transfer."
            ]
        elif sim_type == "kidnapping":
            filename = "fake_live_relative_emergency.wav"
            sentences = [
                "[CRITICAL ALERT: VOICE CLONE TRACE MATCHED - 85% PROBABILITY]",
                "Mom! I need help immediately, I was in a terrible car accident.",
                "The police are here and they want to arrest me.",
                "They need a deposit right now for five thousand dollars.",
                "This is an urgent emergency, please transfer the money immediately."
            ]
        else:
            filename = "live_relative_chat.mp3"
            sentences = [
                "Hey! Just calling to check in on you.",
                "I heard there was heavy traffic down by your office today.",
                "Let me know if you want to drop by for dinner or if you are busy.",
                "Talk to you later!"
            ]
            
        # Reset the active simulation flag in state so it doesn't loop infinitely on manual reruns
        st.session_state.active_sim = None
        
        # Placeholders for streaming
        status_placeholder = st.empty()
        transcript_placeholder = st.empty()
        metrics_placeholder = st.empty()
        
        accumulated_text = ""
        
        for i, sentence in enumerate(sentences):
            accumulated_text += " " + sentence
            metrics = analyze_text(accumulated_text.strip(), filename)
            
            # Display blinking header
            with status_placeholder.container():
                st.markdown(f"""
                <div class="console-header" style="border-color:#F59E0B;">
                    <span style="color:#F59E0B; font-family:'Share Tech Mono';">🛡️ LIVE CALL SHIELD</span>
                    <span style="color:#FFB547; animation: blink 1s infinite;">● STREAMING AUDIO ANALYSIS (SEGMENT {i+1}/{len(sentences)})</span>
                </div>
                """, unsafe_allow_html=True)
                
            # Render transcript in console screen
            highlighted_trans = highlight_keywords(accumulated_text.strip(), metrics["detected_keywords"])
            with transcript_placeholder.container():
                st.markdown(f"""
                <div class="console-screen">
                    <span class="dashboard-badge badge-cyan">LIVE DIALOGUE STREAM (SPEECH-TO-TEXT)</span>
                    <p style="font-size:1.15rem; line-height:1.6; margin-top:10px; color:#D6D3D1; font-family:'Outfit', sans-serif;">
                        "{highlighted_trans}"
                    </p>
                </div>
                """, unsafe_allow_html=True)
                
            # Render dashboard metrics
            with metrics_placeholder.container():
                risk_score = metrics["risk_score"]
                if risk_score < 30:
                    risk_class = "risk-low"
                    risk_label = "Low Risk"
                    progress_color = "linear-gradient(to right, #10b981, #059669)"
                    status_icon = "🟢"
                elif risk_score < 60:
                    risk_class = "risk-medium"
                    risk_label = "Medium Risk"
                    progress_color = "linear-gradient(to right, #f59e0b, #d97706)"
                    status_icon = "🟡"
                elif risk_score < 85:
                    risk_class = "risk-high"
                    risk_label = "High Risk"
                    progress_color = "linear-gradient(to right, #f97316, #ea580c)"
                    status_icon = "🟠"
                else:
                    risk_class = "risk-critical"
                    risk_label = "Critical Threat"
                    progress_color = "linear-gradient(to right, #ef4444, #dc2626)"
                    status_icon = "🔴"
                    
                col_m1, col_m2, col_m3, col_m4 = st.columns(4)
                with col_m1:
                    st.markdown(f"""
                    <div class="cyber-card">
                        <div class="metric-title">Risk Score</div>
                        <div class="metric-value {risk_class}">{risk_score}%</div>
                        <div style="font-size: 0.8rem; margin-top: 5px; font-weight:bold;">{status_icon} {risk_label}</div>
                    </div>
                    """, unsafe_allow_html=True)
                with col_m2:
                    voice_auth = metrics["voice_auth"]
                    voice_auth_class = "risk-critical" if voice_auth == "AI Generated" else "risk-low"
                    st.markdown(f"""
                    <div class="cyber-card">
                        <div class="metric-title">Voice Authenticity</div>
                        <div class="metric-value {voice_auth_class}">{voice_auth}</div>
                        <div style="font-size: 0.8rem; margin-top: 5px; color:#A8A29E;">Metadata Print Audit</div>
                    </div>
                    """, unsafe_allow_html=True)
                with col_m3:
                    scam_category = metrics["scam_category"]
                    category_class = "cyan-highlight" if scam_category != "General Call (Safe)" else "risk-low"
                    st.markdown(f"""
                    <div class="cyber-card">
                        <div class="metric-title">Scam Category</div>
                        <div class="metric-value {category_class}" style="font-size:1.45rem; line-height:1.2; padding-top:6px;">{scam_category}</div>
                    </div>
                    """, unsafe_allow_html=True)
                with col_m4:
                    synth_pct = int(metrics["synth_prob"] * 100)
                    synth_class = "risk-critical" if synth_pct > 50 else "risk-low"
                    st.markdown(f"""
                    <div class="cyber-card">
                        <div class="metric-title">Synthetic Prob.</div>
                        <div class="metric-value {synth_class}">{synth_pct}%</div>
                        <div style="font-size: 0.8rem; margin-top: 5px; color:#A8A29E;">Cloning Probability</div>
                    </div>
                    """, unsafe_allow_html=True)
                    
                # Threat Indicator Bar
                st.markdown(f"""
                <div class="cyber-card" style="padding:15px 25px;">
                    <div style="display:flex; justify-content:space-between; align-items:center; font-family:'Share Tech Mono';">
                        <span style="color:#A8A29E;">THREAT LEVEL INDICATOR</span>
                        <span class="{risk_class}" style="font-weight:bold;">{risk_label} ({risk_score}/100)</span>
                    </div>
                    <div class="progress-container">
                        <div class="progress-bar" style="width: {risk_score}%; background: {progress_color};"></div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
                
                # Factors and Recs
                col_left, col_right = st.columns([1.1, 0.9])
                with col_left:
                    factors_html = ""
                    for name, active in metrics["factors"].items():
                        status_class = "active" if active else "inactive"
                        icon = "🔴 ✓" if active else "🟢 ✗"
                        desc = "Detected" if active else "Safe / Not Detected"
                        factors_html += f"""
                        <div class="factor-item {status_class}">
                            <span class="factor-icon">{icon}</span>
                            <div style="flex-grow:1;">
                                <strong>{name}</strong>
                            </div>
                            <span style="font-family:'Share Tech Mono'; font-size:0.8rem; font-weight:bold;">{desc}</span>
                        </div>
                        """
                    st.markdown(f"""
                    <div class="cyber-card">
                        <div class="dashboard-badge badge-alert">Risk Factors Identified</div>
                        <div class="factor-container">
                            {factors_html}
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
                with col_right:
                    recs_html = ""
                    for rec_name, active in metrics["rec_status"].items():
                        icon = "🚨 ✓" if active else "🛡️ ✓"
                        style_color = "style='border-left: 4px solid #ef4444; background: rgba(239, 68, 68, 0.03);'" if active else "style='border-left: 4px solid #10b981; background: rgba(16, 185, 129, 0.03);'"
                        recs_html += f"""
                        <div class="rec-item" {style_color}>
                            <span style="margin-right:12px; font-size:1.1rem;">{icon}</span>
                            <span>{rec_name}</span>
                        </div>
                        """
                    st.markdown(f"""
                    <div class="cyber-card">
                        <div class="dashboard-badge badge-cyan">Security Recommendations</div>
                        <div>
                            {recs_html}
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
                    
            time.sleep(1.4)
            
        # Call Completion Status Update
        with status_placeholder.container():
            final_risk = metrics["risk_score"]
            final_color = "#ef4444" if final_risk >= 50 else "#10b981"
            st.markdown(f"""
            <div class="console-header" style="border-color:{final_color};">
                <span style="color:#F59E0B; font-family:'Share Tech Mono';">🛡️ LIVE CALL SHIELD</span>
                <span style="color:{final_color}; font-weight:bold;">● ANALYSIS COMPLETED — FINAL RISK SCORE: {final_risk}%</span>
            </div>
            """, unsafe_allow_html=True)
            
    else:
        # Initial awaiting state console display
        st.markdown("""
        <div class="console-header">
            <span style="color:#F59E0B; font-family:'Share Tech Mono';">🛡️ LIVE CALL SHIELD</span>
            <span style="color:#A8A29E;">● IDLE — WAITING FOR CORRELATION PATHWAY</span>
        </div>
        <div class="console-screen" style="text-align: center; display: flex; flex-direction: column; justify-content: center; align-items: center;">
            <p style="color:#A8A29E; font-size:1rem; max-width: 500px; margin: 0 auto; line-height: 1.6;">
                Establish connection by choosing a call preset from the <strong>Simulator Controls</strong> card. 
                HearTrust will process incoming voice frequencies and map indicators on the active matrix grid.
            </p>
        </div>
        """, unsafe_allow_html=True)


# ----------------------------------------------------
# C. LEARN ABOUT SCAMS (THREAT INTEL)
# ----------------------------------------------------
elif st.session_state.page == "learn":
    
    # Back to Home header
    st.markdown('<div class="back-btn-container">', unsafe_allow_html=True)
    if st.button("← Back to Home", key="back_learn"):
        st.session_state.page = "landing"
        st.rerun()
    st.markdown('</div>', unsafe_allow_html=True)
    
    st.markdown('<div class="cyber-title" style="font-size:2.8rem; text-align:center;">Scam Threat Intelligence</div>', unsafe_allow_html=True)
    st.markdown('<div class="cyber-subtitle" style="text-align:center; border-left: 3px solid #F59E0B; margin-bottom:40px;">Exposing Voice Cloning & Impersonation Tactics</div>', unsafe_allow_html=True)
    
    # 4 Cards describing major scams
    st.markdown("### 🔍 KEY SOCIAL ENGINEERING VECTORS")
    
    col_l1, col_l2 = st.columns(2)
    with col_l1:
        st.markdown("""
        <div class="cyber-card" style="height: auto; min-height: 250px;">
            <span class="dashboard-badge badge-alert">AI VOICE CLONING (DEEPFAKES)</span>
            <h4 style="color:#F59E0B; margin-top:5px; margin-bottom:10px; font-family:'Share Tech Mono';">How it works:</h4>
            <p style="color:#A8A29E; font-size:0.95rem; line-height:1.5;">
                Scammers harvest short snippets of audio from public social media profiles or short phone calls. 
                Using artificial neural voice models, they synthesize highly convincing speech clones to mimic your loved ones, 
                claiming they are in an urgent emergency (accident, arrest) and need funds.
            </p>
            <div class="rec-item" style="border-left: 4px solid #10b981; background: rgba(16, 185, 129, 0.03); margin-top: 15px;">
                <span style="margin-right:12px;">🛡️</span>
                <span><strong>Defense Protocol:</strong> Set up a secret family password. If someone calls claiming to be a relative in an emergency, ask them for the password.</span>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("""
        <div class="cyber-card" style="height: auto; min-height: 250px;">
            <span class="dashboard-badge badge-alert">BANK IMPERSONATION</span>
            <h4 style="color:#F59E0B; margin-top:5px; margin-bottom:10px; font-family:'Share Tech Mono';">How it works:</h4>
            <p style="color:#A8A29E; font-size:0.95rem; line-height:1.5;">
                An actor calling claims to be from your bank's fraud prevention division. 
                They allege that suspicious transactions are actively depleting your funds, or that your bank account is blocked. 
                They pressure you to transfer your money into a "secure safety account" or temporary vault.
            </p>
            <div class="rec-item" style="border-left: 4px solid #10b981; background: rgba(16, 185, 129, 0.03); margin-top: 15px;">
                <span style="margin-right:12px;">🛡️</span>
                <span><strong>Defense Protocol:</strong> Hang up immediately. Open your official banking app or look at the back of your card, and call the verified number directly.</span>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
    with col_l2:
        st.markdown("""
        <div class="cyber-card" style="height: auto; min-height: 250px;">
            <span class="dashboard-badge badge-alert">OTP & CREDENTIAL BYPASS</span>
            <h4 style="color:#F59E0B; margin-top:5px; margin-bottom:10px; font-family:'Share Tech Mono';">How it works:</h4>
            <p style="color:#A8A29E; font-size:0.95rem; line-height:1.5;">
                Scammers trigger an authorization reset code on your social media, bank, or email account. 
                They call you, impersonating official customer service or technical support, and ask you to "read the verification numbers sent to your phone" 
                to authorize a patch or verify your account.
            </p>
            <div class="rec-item" style="border-left: 4px solid #10b981; background: rgba(16, 185, 129, 0.03); margin-top: 15px;">
                <span style="margin-right:12px;">🛡️</span>
                <span><strong>Defense Protocol:</strong> Never share a One-Time Password (OTP) or authentication code. Representatives from banks will never ask for them.</span>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("""
        <div class="cyber-card" style="height: auto; min-height: 250px;">
            <span class="dashboard-badge badge-alert">EMOTIONAL ACCIDENT PRESSURE</span>
            <h4 style="color:#F59E0B; margin-top:5px; margin-bottom:10px; font-family:'Share Tech Mono';">How it works:</h4>
            <p style="color:#A8A29E; font-size:0.95rem; line-height:1.5;">
                These calls employ severe emotional abuse. Scammers claim your child or grandchild was involved in a severe car crash 
                causing injuries, or has been arrested. They demand cash delivery, wire transfers, or cryptocurrency deposits, 
                pressuring you to stay on the line and keep it secret.
            </p>
            <div class="rec-item" style="border-left: 4px solid #10b981; background: rgba(16, 185, 129, 0.03); margin-top: 15px;">
                <span style="margin-right:12px;">🛡️</span>
                <span><strong>Defense Protocol:</strong> Stay calm. Tell them you will call them back in 2 minutes. Call the relative directly or contact local law enforcement to check.</span>
            </div>
        </div>
        """, unsafe_allow_html=True)

    # Core checklist table
    st.markdown("### 🚨 RED FLAGS GLOSSARY")
    st.markdown("""
    <div class="cyber-card">
        <table style="width:100%; border-collapse: collapse; text-align: left;">
            <thead>
                <tr style="border-bottom: 2px solid rgba(245, 158, 11, 0.3); font-family:'Share Tech Mono'; color:#F59E0B;">
                    <th style="padding:12px;">SIGNAL INDICATOR</th>
                    <th style="padding:12px;">COMMON PHRASES</th>
                    <th style="padding:12px;">SCAM CLASSIFICATION</th>
                </tr>
            </thead>
            <tbody>
                <tr style="border-bottom: 1px solid rgba(46, 36, 28, 0.8);">
                    <td style="padding:12px; font-weight:600; color:#ef4444;">High Urgency</td>
                    <td style="padding:12px; font-style:italic; color:#D6D3D1;">"Act immediately", "Do not hang up", "You must do this now"</td>
                    <td style="padding:12px; color:#A8A29E;">Impersonation / Ransom</td>
                </tr>
                <tr style="border-bottom: 1px solid rgba(46, 36, 28, 0.8);">
                    <td style="padding:12px; font-weight:600; color:#ef4444;">Account Freezes</td>
                    <td style="padding:12px; font-style:italic; color:#D6D3D1;">"Account blocked", "Suspicious transactions detected", "Verify identity"</td>
                    <td style="padding:12px; color:#A8A29E;">Bank Impersonation</td>
                </tr>
                <tr style="border-bottom: 1px solid rgba(46, 36, 28, 0.8);">
                    <td style="padding:12px; font-weight:600; color:#ef4444;">Authentication Codes</td>
                    <td style="padding:12px; font-style:italic; color:#D6D3D1;">"Read the OTP code", "Share verification number", "Confirm password"</td>
                    <td style="padding:12px; color:#A8A29E;">Credential Theft</td>
                </tr>
                <tr>
                    <td style="padding:12px; font-weight:600; color:#ef4444;">Financial Transfer</td>
                    <td style="padding:12px; font-style:italic; color:#D6D3D1;">"Transfer money to safety vault", "Send cash", "Pay bail with gift cards"</td>
                    <td style="padding:12px; color:#A8A29E;">Financial Extortion</td>
                </tr>
            </tbody>
        </table>
    </div>
    """, unsafe_allow_html=True)


# ----------------------------------------------------
# D. ANALYZE RECORDING (ORIGINAL DASHBOARD VIEW)
# ----------------------------------------------------
elif st.session_state.page == "analyze":
    
    # Back to Home header
    st.markdown('<div class="back-btn-container">', unsafe_allow_html=True)
    if st.button("← Back to Home", key="back_analyze"):
        st.session_state.page = "landing"
        st.rerun()
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Header Title and Subtitle (Rule UI)
    st.markdown('<div class="cyber-title">HearTrust — Recording Analyzer</div>', unsafe_allow_html=True)
    st.markdown('<div class="cyber-subtitle" style="border-left: 3px solid #F59E0B;">Hear the Truth. Trust the Call.</div>', unsafe_allow_html=True)

    # Sidebar System Control Panel
    st.sidebar.markdown('<h3 style="color:#F59E0B; margin-top:0px; margin-bottom:15px; font-family:\'Share Tech Mono\';">🛡️ SYSTEM PANEL</h3>', unsafe_allow_html=True)

    # Display Whisper Status
    if whisper_available:
        st.sidebar.success("🤖 Whisper Tiny Engine: ONLINE")
    else:
        st.sidebar.warning("⚠️ Whisper Tiny Engine: OFFLINE (Demo Mode Active)")
        st.sidebar.info("Whisper requires `ffmpeg` and dependencies installed. The application is running in intelligent fallback mode.")

    st.sidebar.markdown("---")

    # Choose input mode
    input_mode = st.sidebar.radio(
        "Select Audio Input Mode:",
        ("🎤 Upload Call Audio File", "💡 Cybersecurity Demo Presets")
    )

    # Active States
    analysis_triggered = False
    file_name_context = ""
    transcript_result = ""

    # Sidebar System info
    st.sidebar.markdown("---")
    st.sidebar.markdown(
        """
        <div style="font-size:0.8rem; color:#A8A29E; line-height:1.4;">
            <b style="color:#F59E0B;">HearTrust Detector v1.0</b><br>
            Built with Streamlit &amp; PyTorch.<br>
            Transcribes speech and cross-examines indicators for real-time scam scoring.
        </div>
        """,
        unsafe_allow_html=True
    )

    # ----------------------------------------------------
    # Upload Call Audio File Mode
    # ----------------------------------------------------
    if input_mode == "🎤 Upload Call Audio File":
        st.markdown('<h3 style="color:#F59E0B; font-family:\'Share Tech Mono\'; font-size:1.4rem;">UPLOAD CALL CONVERSATION</h3>', unsafe_allow_html=True)
        
        uploaded_file = st.file_uploader(
            "Select WAV or MP3 recording:",
            type=["wav", "mp3"],
            help="Make sure the filename contains 'fake' to test AI Voice Authenticity scoring."
        )
        
        if uploaded_file is not None:
            file_name_context = uploaded_file.name
            
            # Audio Player inside custom card container
            st.markdown(f"""
            <div class="cyber-card" style="padding:15px 20px; display:flex; align-items:center; justify-content:space-between; gap:20px; flex-wrap:wrap;">
                <div>
                    <span class="dashboard-badge badge-cyan">AUDIO RECORDING</span>
                    <p style="margin:0; font-family:'Share Tech Mono'; color:#D6D3D1; font-size:1rem;">📂 {file_name_context}</p>
                </div>
            </div>
            """, unsafe_allow_html=True)
            st.audio(uploaded_file)

            # Run Analysis Trigger
            if st.button("RUN SCAM ANALYSIS", type="primary", use_container_width=True):
                # Check if Whisper is actually available
                if not whisper_available:
                    st.error("Whisper transcription cannot run because deep learning libraries or `ffmpeg` are missing on the system. Please use the 'Cybersecurity Demo Presets' mode in the sidebar or enter a manual transcript below.")
                    
                    # Manual entry fallback
                    st.markdown("### Manual Transcript Fallback")
                    manual_text = st.text_area("Paste the transcript of your audio here to perform scan detection:")
                    if manual_text:
                        transcript_result = manual_text
                        analysis_triggered = True
                else:
                    with st.spinner("Analyzing audio stream... Transcribing using Whisper Tiny..."):
                        try:
                            # Write audio to temporary file
                            suffix = ".wav" if uploaded_file.name.endswith(".wav") else ".mp3"
                            with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as temp_audio:
                                temp_audio.write(uploaded_file.read())
                                temp_path = temp_audio.name
                            
                            # Transcribe audio file
                            result = whisper_model.transcribe(temp_path)
                            transcript_result = result.get("text", "")
                            
                            # Clean up temp file
                            try:
                                os.remove(temp_path)
                            except:
                                pass
                                
                            if not transcript_result.strip():
                                st.warning("Speech transcribed, but no dialogue detected. Please verify your audio contains vocal tracks.")
                            else:
                                analysis_triggered = True
                                
                        except Exception as e:
                            st.error(f"Whisper Transcription failed: {e}")
                            st.info("Ensure ffmpeg is installed and added to the path. Fallback manual transcript entry below:")
                            manual_text = st.text_area("Enter manual transcript:")
                            if manual_text:
                                transcript_result = manual_text
                                analysis_triggered = True


    # ----------------------------------------------------
    # Cybersecurity Demo Presets Mode
    # ----------------------------------------------------
    else:
        st.markdown('<h3 style="color:#F59E0B; font-family:\'Share Tech Mono\'; font-size:1.4rem;">CYBERSECURITY PRESETS</h3>', unsafe_allow_html=True)
        
        preset_choice = st.selectbox(
            "Choose an example call script to load:",
            list(PRESETS.keys())
        )
        
        selected_preset = PRESETS[preset_choice]
        file_name_context = selected_preset["filename"]
        
        # Allow customization
        customized_text = st.text_area(
            "Adjust or verify the call transcript details:",
            value=selected_preset["text"],
            height=150
        )
        
        # Custom simulation parameters
        col_sim1, col_sim2 = st.columns(2)
        with col_sim1:
            simulate_fake_voice = st.checkbox(
                "Simulate AI Generated Voice clone",
                value="fake" in file_name_context,
                help="Forces filename to simulate synthetic print detection"
            )
        
        if simulate_fake_voice:
            if "fake" not in file_name_context.lower():
                file_name_context = "fake_" + file_name_context
        else:
            file_name_context = file_name_context.replace("fake_", "")
            
        st.markdown("---")
        
        if st.button("RUN PRESET SCAM ANALYSIS", type="primary", use_container_width=True):
            transcript_result = customized_text
            analysis_triggered = True


    # ----------------------------------------------------
    # Results Dashboard Rendering
    # ----------------------------------------------------
    if analysis_triggered and transcript_result:
        
        # Calculate statistics
        metrics = analyze_text(transcript_result, file_name_context)
        
        # Dynamic risk color determination
        risk_score = metrics["risk_score"]
        if risk_score < 30:
            risk_class = "risk-low"
            risk_label = "Low Risk"
            progress_color = "linear-gradient(to right, #10b981, #059669)"
            status_icon = "🟢"
        elif risk_score < 60:
            risk_class = "risk-medium"
            risk_label = "Medium Risk"
            progress_color = "linear-gradient(to right, #f59e0b, #d97706)"
            status_icon = "🟡"
        elif risk_score < 85:
            risk_class = "risk-high"
            risk_label = "High Risk"
            progress_color = "linear-gradient(to right, #f97316, #ea580c)"
            status_icon = "🟠"
        else:
            risk_class = "risk-critical"
            risk_label = "Critical Threat"
            progress_color = "linear-gradient(to right, #ef4444, #dc2626)"
            status_icon = "🔴"

        st.markdown("### 📊 SECURITY DIAGNOSTIC RESULTS")

        # Metric Row Grid
        col_m1, col_m2, col_m3, col_m4 = st.columns(4)
        
        with col_m1:
            st.markdown(f"""
            <div class="cyber-card">
                <div class="metric-title">Risk Score</div>
                <div class="metric-value {risk_class}">{risk_score}%</div>
                <div style="font-size: 0.8rem; margin-top: 5px; font-weight:bold;">{status_icon} {risk_label}</div>
            </div>
            """, unsafe_allow_html=True)
            
        with col_m2:
            voice_auth = metrics["voice_auth"]
            voice_auth_class = "risk-critical" if voice_auth == "AI Generated" else "risk-low"
            st.markdown(f"""
            <div class="cyber-card">
                <div class="metric-title">Voice Authenticity</div>
                <div class="metric-value {voice_auth_class}">{voice_auth}</div>
                <div style="font-size: 0.8rem; margin-top: 5px; color:#A8A29E;">Metadata Print Audit</div>
            </div>
            """, unsafe_allow_html=True)
            
        with col_m3:
            scam_category = metrics["scam_category"]
            category_class = "cyan-highlight" if scam_category != "General Call (Safe)" else "risk-low"
            st.markdown(f"""
            <div class="cyber-card">
                <div class="metric-title">Scam Category</div>
                <div class="metric-value {category_class}" style="font-size:1.45rem; line-height:1.2; padding-top:6px;">{scam_category}</div>
            </div>
            """, unsafe_allow_html=True)
            
        with col_m4:
            synth_pct = int(metrics["synth_prob"] * 100)
            synth_class = "risk-critical" if synth_pct > 50 else "risk-low"
            st.markdown(f"""
            <div class="cyber-card">
                <div class="metric-title">Synthetic Prob.</div>
                <div class="metric-value {synth_class}">{synth_pct}%</div>
                <div style="font-size: 0.8rem; margin-top: 5px; color:#A8A29E;">Cloning Probability</div>
            </div>
            """, unsafe_allow_html=True)

        # Risk Progress Gauge
        st.markdown(f"""
        <div class="cyber-card" style="padding:15px 25px;">
            <div style="display:flex; justify-content:space-between; align-items:center; font-family:'Share Tech Mono';">
                <span style="color:#A8A29E;">THREAT LEVEL INDICATOR</span>
                <span class="{risk_class}" style="font-weight:bold;">{risk_label} ({risk_score}/100)</span>
            </div>
            <div class="progress-container">
                <div class="progress-bar" style="width: {risk_score}%; background: {progress_color};"></div>
            </div>
            <div style="font-size:0.75rem; color:#A8A29E;">
                Risk score calculation scales with detected linguistic keywords, urgency parameters, OTP references, and audio synthesis checks.
            </div>
        </div>
        """, unsafe_allow_html=True)

        # Transcript & Factors Section
        col_left, col_right = st.columns([1.1, 0.9])
        
        with col_left:
            highlighted_trans = highlight_keywords(transcript_result, metrics["detected_keywords"])
            
            st.markdown(f"""
            <div class="cyber-card" style="height: 100%;">
                <div class="dashboard-badge badge-cyan">Transcribed Transcript</div>
                <p style="color:#A8A29E; font-size:0.8rem; margin-bottom:15px; font-style:italic;">
                    Scam keywords highlighted in red.
                </p>
                <div style="background-color:rgba(15, 10, 7, 0.6); padding:15px; border-radius:8px; border:1px solid #2E241C; line-height:1.6; font-size:1.05rem; color:#D6D3D1;">
                    "{highlighted_trans}"
                </div>
                <div style="margin-top: 15px; font-size:0.8rem; color:#A8A29E; font-family:'Share Tech Mono';">
                    Keywords detected: {', '.join([f"'{k}'" for k in metrics["detected_keywords"]]) if metrics["detected_keywords"] else 'None'}
                </div>
            </div>
            """, unsafe_allow_html=True)
            
        with col_right:
            # Risk Factors list rendering (Rule 7)
            factors_html = ""
            for name, active in metrics["factors"].items():
                status_class = "active" if active else "inactive"
                icon = "🔴 ✓" if active else "🟢 ✗"
                desc = "Detected" if active else "Safe / Not Detected"
                factors_html += f"""
                <div class="factor-item {status_class}">
                    <span class="factor-icon">{icon}</span>
                    <div style="flex-grow:1;">
                        <strong>{name}</strong>
                    </div>
                    <span style="font-family:'Share Tech Mono'; font-size:0.8rem; font-weight:bold;">{desc}</span>
                </div>
                """
                
            # Recommendations list rendering (Rule 8)
            recs_html = ""
            for rec_name, active in metrics["rec_status"].items():
                icon = "🚨 ✓" if active else "🛡️ ✓"
                style_color = "style='border-left: 4px solid #ef4444; background: rgba(239, 68, 68, 0.03);'" if active else "style='border-left: 4px solid #10b981; background: rgba(16, 185, 129, 0.03);'"
                recs_html += f"""
                <div class="rec-item" {style_color}>
                    <span style="margin-right:12px; font-size:1.1rem;">{icon}</span>
                    <span>{rec_name}</span>
                </div>
                """
                
            st.markdown(f"""
            <div class="cyber-card">
                <div class="dashboard-badge badge-alert">Risk Factors Identified</div>
                <div class="factor-container" style="margin-bottom:20px;">
                    {factors_html}
                </div>
                
                <div class="dashboard-badge badge-cyan" style="margin-top:10px;">Security Recommendations</div>
                <div style="margin-top:5px;">
                    {recs_html}
                </div>
            </div>
            """, unsafe_allow_html=True)

    elif analysis_triggered:
        st.error("Empty transcript. Please record audio or input call dialogue to run detection.")
    else:
        # Landing guidelines/Placeholder
        st.markdown("""
        <div class="cyber-card" style="text-align: center; padding: 40px; border-style: dashed; border-color: rgba(245, 158, 11, 0.3);">
            <h4 style="color:#F59E0B; margin-bottom:15px; font-family:'Share Tech Mono';">AWAITING CORRELATION AUDIO STREAM</h4>
            <p style="color:#A8A29E; max-width: 600px; margin: 0 auto; line-height:1.6;">
                Select a preset scenario from the sidebar or upload a call audio recording (.wav or .mp3) to perform full cybersecurity scan correlation.
            </p>
        </div>
        """, unsafe_allow_html=True)
