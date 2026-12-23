"""Original IPL Analytics Platform, with a Windows / Linux cloud launcher."""
import os
import sys
import atexit
import time
import subprocess
import gzip
import shutil
from pathlib import Path

for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "LOKY_MAX_CPU_COUNT"):
    os.environ.setdefault(name, "1")

import streamlit as st
import httpx

ROOT = Path(__file__).resolve().parent
LAB = ROOT / "ipl_prediction_project"
API_PORT = int(os.environ.get("IPL_API_PORT", "8001"))
os.environ["IPL_API_URL"] = f"http://127.0.0.1:{API_PORT}"
st.set_page_config(page_title="Merged IPL Project", page_icon="🏏", layout="wide", initial_sidebar_state="expanded")


@st.cache_resource(show_spinner=False)
def restore_data(section):
    """Restore the original CSV bytes once, without storing huge files in Git."""
    targets = (ROOT / "pythonmlproject/IPL.csv",) if section == "players" else (
        LAB / "data/ipl_ball_by_ball.csv",
        LAB / "data/processed_ipl_ball_by_ball.csv",
    )
    for target in targets:
        source = target.with_suffix(".csv.gz")
        if target.is_file() and target.stat().st_mtime >= source.stat().st_mtime:
            continue
        temp = target.with_suffix(f".tmp-{os.getpid()}")
        try:
            with gzip.open(source, "rb") as inp, temp.open("wb") as dst:
                shutil.copyfileobj(inp, dst, 1024 * 1024)
            temp.replace(target)
        finally:
            temp.unlink(missing_ok=True)
    return True




@st.cache_resource(show_spinner="Starting Learning Lab…")
def boot_lab():
    """Bind the API only to loopback. Wait until its routes are ready."""
    proc = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "main:app", "--host", "127.0.0.1",
         "--port", str(API_PORT), "--no-access-log", "--log-level", "warning"],
        cwd=LAB / "backend",
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
    )

    def shutdown():
        if proc.poll() is None:
            proc.terminate()
            try:
                proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait()

    atexit.register(shutdown)
    deadline = time.monotonic() + 90
    with httpx.Client(trust_env=False, timeout=1) as client:
        while time.monotonic() < deadline:
            if proc.poll() is not None:
                raise RuntimeError("Check the server logs and the internal API port.")
            try:
                response = client.get(os.environ["IPL_API_URL"] + "/")
                if response.is_success and response.json().get("status") == "healthy":
                    return proc
            except httpx.HTTPError:
                pass
            time.sleep(0.2)
    shutdown()
    raise RuntimeError("The API did not start in time.")


def ensure_lab():
    if boot_lab().poll() is not None:
        boot_lab.clear()
        boot_lab()


# 3. Home Page Function
def home_page_view():
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Outfit:wght@400;500;600;700;800&display=swap');
    
    body, .stApp {
        font-family: 'Inter', sans-serif;
        background-color: #0B0F19;
        background-image: 
            radial-gradient(circle at 15% 50%, rgba(255, 107, 0, 0.05) 0%, transparent 50%),
            radial-gradient(circle at 85% 30%, rgba(31, 56, 100, 0.15) 0%, transparent 50%);
        color: #E8EDF5;
    }
    
    /* Clean up default padding */
    .block-container {
        padding-top: 3rem !important;
        max-width: 1350px !important;
    }
        div[data-testid="stMainBlockContainer"] {
        max-width: 1350px !important;
    }
    /* Typography */
    .hero-title {
        text-align: center;
        font-family: 'Outfit', sans-serif;
        font-size: 4.5rem;
        font-weight: 800;
        background: linear-gradient(135deg, #FFFFFF 0%, #A0B0C0 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.5rem;
        letter-spacing: -1px;
    }
    .hero-subtitle {
        text-align: center;
        font-size: 1.4rem;
        color: #8A9BAE;
        font-weight: 400;
        margin-bottom: 4rem;
        letter-spacing: 0.5px;
    }
    
    /* Module Cards (Columns) */
    div[data-testid="stColumn"] {
        background: rgba(22, 27, 39, 0.6);
        backdrop-filter: blur(12px);
        -webkit-backdrop-filter: blur(12px);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 24px;
        padding: 2.5rem;
        transition: all 0.4s cubic-bezier(0.175, 0.885, 0.32, 1.275);
        display: flex;
        flex-direction: column;
        justify-content: space-between;
        min-height: 400px;
    }
    div[data-testid="stColumn"]:hover {
        transform: translateY(-10px);
        border: 1px solid rgba(255, 255, 255, 0.15);
        box-shadow: 0 20px 40px rgba(0, 0, 0, 0.4);
    }
    
    /* Column 1 Specific Hover Glow (Learning) */
    div[data-testid="stColumn"]:nth-child(1):hover {
        box-shadow: 0 20px 40px rgba(31, 56, 100, 0.5);
    }
    
    /* Column 2 Specific Hover Glow (Implementation) */
    div[data-testid="stColumn"]:nth-child(2):hover {
        box-shadow: 0 20px 40px rgba(255, 107, 0, 0.25);
    }
    
    /* Buttons */
    div.stButton > button {
        width: 100%;
        height: 60px;
        font-family: 'Outfit', sans-serif;
        font-size: 1.2rem;
        font-weight: 700;
        border-radius: 12px;
        border: none;
        transition: all 0.3s ease;
        margin-top: 1rem;
    }
    
    /* Button 1 (Learning) */
    div[data-testid="stColumn"]:nth-child(1) div.stButton > button {
        background: linear-gradient(135deg, #1F3864 0%, #2A4C87 100%);
        color: white;
        box-shadow: 0 8px 20px rgba(31, 56, 100, 0.4);
    }
    div[data-testid="stColumn"]:nth-child(1) div.stButton > button:hover {
        background: linear-gradient(135deg, #2A4C87 0%, #365D9E 100%);
        box-shadow: 0 12px 25px rgba(31, 56, 100, 0.6);
        transform: scale(1.02);
    }
    
    /* Button 2 (Implementation) */
    div[data-testid="stColumn"]:nth-child(2) div.stButton > button {
        background: linear-gradient(135deg, #FF6B00 0%, #FF8E3C 100%);
        color: white;
        box-shadow: 0 8px 20px rgba(255, 107, 0, 0.3);
    }
    div[data-testid="stColumn"]:nth-child(2) div.stButton > button:hover {
        background: linear-gradient(135deg, #FF8E3C 0%, #FFA25E 100%);
        box-shadow: 0 12px 25px rgba(255, 107, 0, 0.5);
        transform: scale(1.02);
    }
    
    /* Content styling inside cards */
    .card-icon {
        font-size: 3rem;
        margin-bottom: 1rem;
    }
    .card-title {
        font-family: 'Outfit', sans-serif;
        font-size: 2rem;
        font-weight: 700;
        color: #FFFFFF;
        margin-bottom: 1rem;
    }
    .card-desc {
        color: #9CA3AF;
        font-size: 1.1rem;
        line-height: 1.6;
        margin-bottom: 2rem;
    }
    
    /* Footer */
    .footer-text {
        text-align: center;
        color: #6B7280;
        font-size: 0.95rem;
        margin-top: 5rem;
        border-top: 1px solid rgba(255,255,255,0.05);
        padding-top: 2rem;
    }
    </style>
    """, unsafe_allow_html=True)

    # Hero Section
    st.markdown("<div class='hero-title'>IPL Analytics Platform</div>", unsafe_allow_html=True)
    st.markdown("<div class='hero-subtitle'>A unified ecosystem for Machine Learning & Predictive Analytics</div>", unsafe_allow_html=True)

    # Cards Section
    col1, col2 = st.columns(2, gap="large")

    with col1:
        st.markdown("""
        <div>
            <div class='card-icon'>🔬</div>
            <div class='card-title'>Learning Lab</div>
            <div class='card-desc'>
                Explore datasets, perform Exploratory Data Analysis, handle missing values, 
                and run Dimensionality Reduction (PCA) in real-time.
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        # Spacer to push button to bottom
        st.write("")
        st.write("")
        
        if st.button("Launch Learning Module", key="btn_learn"):
            st.switch_page(r"ipl_prediction_project/frontend/app.py")

    with col2:
        st.markdown("""
        <div>
            <div class='card-icon'>⚡</div>
            <div class='card-title'>Implementation</div>
            <div class='card-desc'>
                Deploy production-ready models on historical IPL data. 
                Predict match outcomes, simulate scores, analyze deep player profiles, 
                and optimize team compositions using advanced algorithms.
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        # Spacer to push button to bottom
        st.write("")
        st.write("")
        
        if st.button("Launch Implementation", key="btn_impl"):
            st.switch_page(r"pythonmlproject/app.py")

    # Footer
   


# 4. Define Pages using Streamlit 1.36+ Navigation
home_page = st.Page(home_page_view, title="Home", icon="🏠", default=True)

learning_page = st.Page(r"ipl_prediction_project/frontend/app.py", title="Learning Module", icon="📚", url_path="learning")

impl_home = st.Page(r"pythonmlproject/app.py", title="Implementation Overview", icon="⚙️", url_path="implementation_home")
impl_history = st.Page(r"pythonmlproject/pages/02_history.py", title="History & EDA", icon="📜")
impl_match = st.Page(r"pythonmlproject/pages/03_match_prediction.py", title="Match Prediction", icon="🎯")
impl_score = st.Page(r"pythonmlproject/pages/04_score_prediction.py", title="Score Prediction", icon="📈")
impl_player = st.Page(r"pythonmlproject/pages/06_player_profiles.py", title="Player Analytics", icon="👤")
impl_team = st.Page(r"pythonmlproject/pages/08_team_optimizer.py", title="Team Optimizer", icon="🏆")
impl_algo = st.Page(r"pythonmlproject/pages/09_algo_lab.py", title="Algo Lab", icon="🔬")

# Group pages into sections in the sidebar
pg = st.navigation({
    "Main": [home_page],
    "Learning Section": [learning_page],
    "Implementation Section": [
        impl_home, impl_history, impl_match, impl_score, 
        impl_player, impl_team, impl_algo
    ]
})

if pg in (impl_player, impl_team):
    restore_data("players")
if pg == learning_page:
    try:
        restore_data("lab")
        ensure_lab()
    except Exception as exc:
        st.error(f"Learning Lab could not start. {exc}")
        st.stop()

pg.run()

