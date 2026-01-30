import time
import matplotlib.pyplot as plt
import yfinance as yf
from duckduckgo_search import DDGS
import os
import re

def get_financials(ticker: str):
    print(f"   📊 Fetching deep financial data for {ticker}...")
    try:
        stock = yf.Ticker(ticker)
        price = stock.fast_info.last_price
        mkt_cap = stock.fast_info.market_cap
        
        try:
            info = stock.info
            pe = info.get('trailingPE', 0.0)
            fcf = info.get('freeCashflow', 0.0)
            roe = info.get('returnOnEquity', 0.0)
            net_margin = info.get('profitMargins', 0.0)
            
            # --- THE FINAL DEBT FIX ---
            # We handle every possible format (String, Int, Float)
            raw_de = info.get('debtToEquity', 0.0)
            try:
                de = float(raw_de) # Force to number
            except:
                de = 0.0
            
            # If 152 => 1.52. If 0.8 => 0.8.
            if de > 5: 
                de = de / 100.0
            
        except:
            pe, fcf, roe, net_margin, de = 0.0, 0.0, 0.0, 0.0, 0.0

        return {
            "price": round(price, 2),
            "market_cap": mkt_cap,
            "pe_ratio": pe,
            "free_cash_flow": fcf,
            "return_on_equity": roe,
            "net_profit_margin": net_margin,
            "debt_to_equity": de,
        }
    except Exception as e:
        return {"price": 0.0, "market_cap": 0.0, "error": str(e)}

def get_price_chart(ticker: str):
    print(f"   📈 Generating Chart for {ticker}...")
    
    # RETRY LOGIC: Try twice if the first time fails
    for attempt in range(2):
        try:
            stock = yf.Ticker(ticker)
            hist = stock.history(period="1y", timeout=10) 
            
            if hist.empty: 
                if attempt == 0: continue # Try again
                return "Error: No price history found."
                
            plt.figure(figsize=(10, 5))
            plt.plot(hist.index, hist['Close'], color='#0044CC', linewidth=2) 
            plt.title(f"{ticker} 1-Year Price History") # Explicitly "Price History" (Line Chart)
            plt.grid(True, linestyle='--', alpha=0.3)
            plt.ylabel("Price ($)")
            
            # ABSOLUTE PATH (Critical for PDF)
            filename = f"{ticker}_chart.png"
            abs_path = os.path.abspath(filename)
            
            if os.path.exists(abs_path): os.remove(abs_path)
            plt.savefig(abs_path, bbox_inches='tight')
            plt.close()
            
            return f"Chart generated. Image saved at: {abs_path}"
        except Exception as e:
            if attempt == 1: return f"Chart Error: {e}"
            time.sleep(1)

def search_web(query: str):
    print(f"   🌍 Searching: {query[:30]}...")
    try:
        results = []
        with DDGS(timeout=5) as ddgs:
            ddgs_gen = ddgs.text(query, max_results=3) 
            if ddgs_gen:
                for r in ddgs_gen: results.append(r)
        if not results: return "No results."
        return "\n".join([f"- {r['title']}: {r['body']}" for r in results])
    except:
        return "Search timed out."

def get_latest_10k_risks(ticker: str):
    return "SEC Risk Tool Placeholder"

def get_intrinsic_value(ticker, price, free_cash_flow, shares_outstanding, growth_rate=0.15):
    try:
        price = float(price)
        fcf = float(free_cash_flow)
        shares = float(shares_outstanding)
        
        if isinstance(growth_rate, list): growth_rate = growth_rate[0]
        if isinstance(growth_rate, str):
            clean = re.findall(r"[-+]?\d*\.\d+|\d+", growth_rate)
            growth_rate = float(clean[0]) if clean else 0.15
        if growth_rate > 1: growth_rate = growth_rate / 100.0
        
    except: return "Input Error"

    if fcf <= 0 or shares <= 0: return "Error: Bad Data"

    try:
        discount_rate = 0.10
        years = 5
        def calc(g, term_g):
            future = [fcf * ((1 + g) ** i) for i in range(1, years + 1)]
            term = (future[-1] * (1 + term_g)) / (discount_rate - term_g)
            dcf = sum([f / ((1 + discount_rate) ** (i+1)) for i, f in enumerate(future)]) 
            tv = term / ((1 + discount_rate) ** years)
            return (dcf + tv) / shares

        return str({
            "bear_case": {"value": round(calc(max(0.02, growth_rate - 0.05), 0.02), 2)},
            "base_case": {"value": round(calc(growth_rate, 0.03), 2)},
            "bull_case": {"value": round(calc(growth_rate + 0.05, 0.04), 2)},
            "current_price": price
        })
    except Exception as e: return f"Math Error: {e}"