import streamlit as st
import time
import os
import base64
from src.agent import FinancialAgent
from xhtml2pdf import pisa

# --- PAGE CONFIGURATION ---
st.set_page_config(
    page_title="QUANTUM | AI Equity Research",
    page_icon="🦅",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- CUSTOM CSS FOR "HEDGE FUND" LOOK ---
st.markdown("""
    <style>
    /* Main Background */
    .stApp {
        background-color: #0e1117;
        color: #c9d1d9;
    }
    /* Sidebar */
    [data-testid="stSidebar"] {
        background-color: #161b22;
        border-right: 1px solid #30363d;
    }
    /* Headers */
    h1, h2, h3 {
        color: #58a6ff !important;
        font-family: 'Helvetica Neue', sans-serif;
    }
    /* Buttons */
    .stButton>button {
        background-color: #238636;
        color: white;
        border: none;
        border-radius: 4px;
        font-weight: bold;
    }
    .stButton>button:hover {
        background-color: #2ea043;
    }
    /* Metrics */
    [data-testid="stMetricValue"] {
        color: #3fb950;
        font-family: 'Courier New', monospace;
    }
    /* Terminal Logs */
    .terminal-box {
        background-color: #0d1117;
        border: 1px solid #30363d;
        border-radius: 6px;
        padding: 15px;
        font-family: 'Courier New', monospace;
        font-size: 12px;
        color: #8b949e;
        height: 300px;
        overflow-y: scroll;
        box-shadow: inset 0 0 10px #000;
    }
    .log-entry { margin-bottom: 5px; }
    .log-agent { color: #58a6ff; font-weight: bold; }
    .log-tool { color: #d2a8ff; }
    .log-error { color: #ff7b72; }
    </style>
    """, unsafe_allow_html=True)

# --- HELPER FUNCTIONS ---
def get_pdf_download_link(pdf_path, filename):
    with open(pdf_path, "rb") as f:
        data = f.read()
    b64 = base64.b64encode(data).decode()
    return f'<a href="data:application/octet-stream;base64,{b64}" download="{filename}" style="text-decoration:none; color:#58a6ff; font-weight:bold;">📄 Download Full PDF Report</a>'

# --- MAIN APP UI ---

# Sidebar
with st.sidebar:
    st.image("https://cdn-icons-png.flaticon.com/512/4149/4149663.png", width=50)
    st.title("QUANTUM\nRESEARCH")
    st.markdown("---")
    
    ticker = st.text_input("ENTER TICKER", value="NVDA").upper()
    
    st.markdown("### Model Settings")
    model_type = st.selectbox("Reasoning Engine", ["Gemini 2.5 Flash", "Gemini Pro (Legacy)"])
    
    run_btn = st.button("🚀 INITIATE ANALYSIS", use_container_width=True)
    
    st.markdown("---")
    st.caption("v2.1.0 | Connected to SEC EDGAR & Global News")

# Main Page
st.title(f"Market Intelligence: {ticker}")
st.markdown(f"**Status:** {'Ready' if not run_btn else 'Processing...'}")

if run_btn:
    # Layout: 2 Columns (Live Logs | Results)
    col_logs, col_results = st.columns([1, 1.5])

    # Initialize Agent
    agent = FinancialAgent()
    
    with col_logs:
        st.subheader("📡 Autonomous Agent Stream")
        log_container = st.empty()
        
        # We wrap the execution to catch updates (Simulating a stream for UI)
        with st.spinner("Connecting to Neural Network..."):
            try:
                # 1. RUN THE AGENT
                # (In a real production app, we would use a generator to stream logs line-by-line)
                report_html = agent.run(ticker) 
                
                # 2. GENERATE PDF
                pdf_filename = f"reports/{ticker}_Investment_Memo.pdf"
                os.makedirs("reports", exist_ok=True)
                with open(pdf_filename, "wb") as pdf_file:
                    pisa.CreatePDF(report_html, dest=pdf_file)
                    
                st.success("Analysis Cycle Complete.")
                
            except Exception as e:
                st.error(f"Critical Failure: {e}")
                report_html = None

    # Display Results if successful
    if report_html:
        with col_results:
            st.subheader("📂 Research Dossier")
            
            tab1, tab2, tab3 = st.tabs(["📝 Memo", "📈 Technicals", "💾 Raw Data"])
            
            with tab1:
                # PDF Download Button
                st.markdown(get_pdf_download_link(pdf_filename, f"{ticker}_Memo.pdf"), unsafe_allow_html=True)
                st.divider()
                # Render HTML Report securely
                st.components.v1.html(report_html, height=600, scrolling=True)
            
            with tab2:
                st.write("Price Action Analysis")
                chart_path = f"{ticker}_chart.png"
                if os.path.exists(chart_path):
                    st.image(chart_path, use_container_width=True)
                else:
                    st.warning("Chart data unavailable.")
                    
            with tab3:
                st.json({
                    "Ticker": ticker,
                    "Timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
                    "Agent_Model": "Gemini-2.5-Flash",
                    "Data_Sources": ["Yahoo Finance", "DuckDuckGo", "SEC.gov"]
                })

else:
    # Idle State Display
    st.info("Awaiting Input. Enter a ticker symbol in the sidebar to begin autonomous research.")
    
    # Fake "Matrix" background effect or placeholder
    st.markdown("""
    <div style="opacity: 0.3; text-align: center; margin-top: 50px;">
        <h3>SYSTEM READY</h3>
        <p>AWAITING TARGET ACQUISITION</p>
    </div>
    """, unsafe_allow_html=True)