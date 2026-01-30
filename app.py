import streamlit as st
import base64
import os
import time
import pandas as pd
from src.agent import FinancialAgent
from src.portfolio import PortfolioManager
from xhtml2pdf import pisa

st.set_page_config(page_title="QUANTUM | Hedge Fund OS", page_icon="🏛️", layout="wide")

st.markdown("""
    <style>
    .stApp { background-color: #0E1117; color: #E6E6E6; }
    h1, h2, h3 { color: #4DA6FF !important; }
    [data-testid="stMetricValue"] { color: #00FF99 !important; font-size: 24px; }
    .stButton>button { background-color: #238636; color: white; border-radius: 6px; }
    </style>
    """, unsafe_allow_html=True)

def create_pdf(html_content, filename):
    with open(filename, "wb") as result_file:
        pisa.CreatePDF(html_content, dest=result_file)
    return filename

def get_image_base64(filepath):
    if not os.path.exists(filepath): return ""
    with open(filepath, "rb") as f: data = f.read()
    return base64.b64encode(data).decode()

# --- MEMORY ---
if "results" not in st.session_state: st.session_state.results = None
if "allocation" not in st.session_state: st.session_state.allocation = None
if "analysis_complete" not in st.session_state: st.session_state.analysis_complete = False

st.title("🏛️ QUANTUM | Autonomous Hedge Fund")

with st.sidebar:
    tickers_input = st.text_area("Watchlist", value="AAPL, NVDA, GOOGL", height=100)
    capital_input = st.number_input("Capital ($)", value=1000000, step=100000)
    
    if st.button("🚀 EXECUTE STRATEGY", type="primary"):
        st.session_state.analysis_complete = False
        tickers = [t.strip().upper() for t in tickers_input.split(",") if t.strip()]
        
        agent = FinancialAgent()
        pm = PortfolioManager(initial_capital=capital_input)
        
        raw_results = []
        progress = st.progress(0)
        status_text = st.empty()
        
        for i, ticker in enumerate(tickers):
            status_text.text(f"Analyzing {ticker} ({i+1}/{len(tickers)})...")
            
            # 1. DELAY TO PREVENT CRASHES (The "Only Google" Fix)
            if i > 0: time.sleep(3) 
            
            res = agent.run(ticker)
            
            # Always append, even if error, so we can see it in UI
            raw_results.append(res)
            progress.progress((i + 1) / len(tickers))
            
        alloc = pm.allocate_capital(raw_results)
        
        st.session_state.results = raw_results
        st.session_state.allocation = alloc
        st.session_state.analysis_complete = True
        st.rerun()

    if st.button("🔄 RESET"):
        st.session_state.results = None
        st.session_state.analysis_complete = False
        st.rerun()

# --- RENDER RESULTS ---
if st.session_state.analysis_complete and st.session_state.results:
    results = st.session_state.results
    allocation = st.session_state.allocation
    positions = allocation.get("positions", [])

    st.header("🏆 Fund Allocation")
    if positions:
        st.dataframe(pd.DataFrame(positions), use_container_width=True)
    else:
        st.warning("All Cash. No opportunities found.")

    st.header("📄 Dossiers")
    # Handle case where results might be empty or errors
    valid_tickers = [r.get('ticker', f"Unknown-{i}") for i, r in enumerate(results)]
    tabs = st.tabs(valid_tickers)
    
    for i, res in enumerate(results):
        with tabs[i]:
            if "error" in res:
                st.error(f"Analysis Failed: {res['error']}")
                continue
                
            ticker = res['ticker']
            chart_file = f"{ticker}_chart.png"
            abs_chart_path = os.path.abspath(chart_file)
            
            # UI Display
            b64_img = get_image_base64(chart_file)
            html_ui = res['report'].replace(f'src="{ticker}_chart.png"', f'src="data:image/png;base64,{b64_img}"')
            st.components.v1.html(html_ui, height=600, scrolling=True)
            
            # PDF Generation (The Force Inject Fix)
            pdf_html = res['report']
            
            # Normalize path for PDF (Handle Windows backslashes)
            clean_path = abs_chart_path.replace("\\", "/")
            
            if f"{ticker}_chart.png" in pdf_html:
                pdf_html = pdf_html.replace(f'src="{ticker}_chart.png"', f'src="{clean_path}"')
            else:
                # Force append if missing
                if os.path.exists(abs_chart_path):
                    pdf_html += f'<br><div style="text-align:center"><h3>Technical Chart</h3><img src="{clean_path}" style="width:100%;"></div>'
            
            pdf_name = f"reports/{ticker}_Memo.pdf"
            os.makedirs("reports", exist_ok=True)
            create_pdf(pdf_html, pdf_name)
            
            with open(pdf_name, "rb") as f:
                st.download_button(f"⬇️ Download {ticker} PDF", f, file_name=pdf_name, key=f"dl_{ticker}")