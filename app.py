import streamlit as st
import base64
import os
import time
import pandas as pd
from src.agent import FinancialAgent
from src.portfolio import PortfolioManager
from xhtml2pdf import pisa

st.set_page_config(page_title="QUANTUM | Hedge Fund OS", page_icon="🏛️", layout="wide")

# --- UI THEME: PROFESSIONAL LIGHT MODE ---
st.markdown("""
    <style>
    /* Main Background - White/Light Grey */
    .stApp { background-color: #F0F2F6; color: #000000; }
    
    /* Headings - Professional Blue */
    h1, h2, h3 { color: #003366 !important; font-family: 'Helvetica', sans-serif; }
    
    /* Metrics - Dark Blue */
    [data-testid="stMetricValue"] { color: #003366 !important; font-size: 26px; font-weight: bold; }
    
    /* Buttons - Blue with White Text */
    .stButton>button { 
        background-color: #0044CC; 
        color: white; 
        border-radius: 5px; 
        border: none;
        font-weight: bold;
    }
    .stButton>button:hover { background-color: #003399; color: white; }
    
    /* Text Inputs */
    .stTextArea textarea { background-color: #FFFFFF; color: #000000; }
    .stNumberInput input { background-color: #FFFFFF; color: #000000; }
    </style>
    """, unsafe_allow_html=True)

def create_pdf(html, filename):
    with open(filename, "wb") as f: pisa.CreatePDF(html, dest=f)
    return filename

def get_image_base64(filepath):
    if not os.path.exists(filepath): return ""
    with open(filepath, "rb") as f: return base64.b64encode(f.read()).decode()

# --- MEMORY ---
if "results" not in st.session_state: st.session_state.results = None
if "allocation" not in st.session_state: st.session_state.allocation = None
if "analysis_complete" not in st.session_state: st.session_state.analysis_complete = False

st.title("🏛️ QUANTUM | Hedge Fund OS")

with st.sidebar:
    st.header("⚙️ Configuration")
    tickers_input = st.text_area("Watchlist (Comma Separated)", value="AAPL, NVDA, GOOGL", height=100)
    capital_input = st.number_input("Capital To Deploy ($)", value=1000000, step=100000)
    
    st.divider()
    
    if st.button("🚀 EXECUTE STRATEGY", type="primary"):
        st.session_state.analysis_complete = False
        tickers = [t.strip().upper() for t in tickers_input.split(",") if t.strip()]
        
        agent = FinancialAgent()
        pm = PortfolioManager(initial_capital=capital_input)
        
        raw_results = []
        progress = st.progress(0)
        status = st.empty()
        
        for i, ticker in enumerate(tickers):
            status.text(f"🔍 Analyzing {ticker} ({i+1}/{len(tickers)})...")
            
            # CRITICAL: 5 Second Pause prevents crashes
            if i > 0: time.sleep(5) 
            
            res = agent.run(ticker)
            raw_results.append(res)
            progress.progress((i+1)/len(tickers))
            
        st.session_state.results = raw_results
        st.session_state.allocation = pm.allocate_capital(raw_results)
        st.session_state.analysis_complete = True
        st.rerun()

    if st.button("🔄 RESET SYSTEM"):
        st.session_state.results = None
        st.session_state.analysis_complete = False
        st.rerun()

# --- RENDER RESULTS ---
if st.session_state.analysis_complete and st.session_state.results:
    results = st.session_state.results
    
    st.header("🏆 Capital Allocation Strategy")
    positions = st.session_state.allocation.get("positions", [])
    if positions: 
        st.dataframe(pd.DataFrame(positions), use_container_width=True)
    else: 
        st.warning("All Cash. No opportunities found.")

    st.divider()
    st.header("📄 Investment Dossiers")
    
    tabs = st.tabs([r.get('ticker','Err') for r in results])
    
    for i, res in enumerate(results):
        with tabs[i]:
            if "error" in res:
                st.error(res['error'])
                continue
            
            ticker = res['ticker']
            chart_file = f"{ticker}_chart.png"
            abs_path = os.path.abspath(chart_file)
            clean_path = abs_path.replace("\\", "/") # Windows Fix
            
            # UI Display
            b64 = get_image_base64(chart_file)
            html_ui = res['report'].replace(f'src="{ticker}_chart.png"', f'src="data:image/png;base64,{b64}"')
            st.components.v1.html(html_ui, height=600, scrolling=True)
            
            # PDF Generation (Force Inject Logic)
            pdf_html = res['report']
            if f"{ticker}_chart.png" in pdf_html:
                pdf_html = pdf_html.replace(f'src="{ticker}_chart.png"', f'src="{clean_path}"')
            elif os.path.exists(abs_path):
                # If the AI forgot the image tag, we add it manually
                pdf_html += f'<br><div style="text-align:center"><h3>Technical Chart</h3><img src="{clean_path}" style="width:100%"></div>'
                
            pdf_name = f"reports/{ticker}_Memo.pdf"
            os.makedirs("reports", exist_ok=True)
            create_pdf(pdf_html, pdf_name)
            
            with open(pdf_name, "rb") as f:
                st.download_button(
                    f"⬇️ Download {ticker} Research PDF", 
                    f, 
                    file_name=pdf_name, 
                    key=f"d_{ticker}"
                )