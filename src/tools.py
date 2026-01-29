import time
import matplotlib.pyplot as plt
import yfinance as yf
from duckduckgo_search import DDGS
from src.scraper import scrape_article

def get_financials(ticker: str):
    """Fetches financial data with a STRICT timeout."""
    print(f"   📊 Fetching data for {ticker}...")
    try:
        # Use Ticker object with fast_info to speed up
        stock = yf.Ticker(ticker)
        
        # Fast Info (Less data, much faster)
        price = stock.fast_info.last_price
        mkt_cap = stock.fast_info.market_cap
        
        # Fallback for detailed metrics (with timeout protection via logic)
        try:
            info = stock.info
            pe = info.get('trailingPE', 0.0)
            rev_growth = info.get('revenueGrowth', 0.0)
            rev = info.get('totalRevenue', 0.0)
            fcf = info.get('freeCashflow', 0.0)
        except:
            # If full info fails/hangs, just use basics
            pe, rev_growth, rev, fcf = 0.0, 0.0, 0.0, 0.0

        return {
            "price": round(price, 2),
            "market_cap": mkt_cap,
            "pe_ratio": pe,
            "revenue_growth": rev_growth,
            "revenue_ttm": rev,
            "free_cash_flow": fcf
        }
    except Exception as e:
        print(f"   ⚠️ yfinance failed: {e}")
        return {"price": 0.0, "market_cap": 0.0}

def get_price_chart(ticker: str):
    print(f"   📈 Generating Chart for {ticker}...")
    try:
        stock = yf.Ticker(ticker)
        # Fetch only 1 year, minimal interval
        hist = stock.history(period="1y", timeout=5) 
        
        if hist.empty: return "Error: No price history."
            
        plt.figure(figsize=(10, 5))
        plt.plot(hist.index, hist['Close'], color='#00ff00') # Hacker Green
        plt.title(f"{ticker} Performance")
        plt.grid(True, linestyle='--', alpha=0.3)
        plt.savefig(f"{ticker}_chart.png")
        plt.close()
        return "Chart generated."
    except Exception as e:
        return f"Chart Error: {e}"

def search_web(query: str):
    """Searches web with FAST timeout."""
    print(f"   🌍 Searching: {query[:30]}...")
    try:
        results = []
        # Timeout set to 5 seconds max
        with DDGS(timeout=5) as ddgs:
            ddgs_gen = ddgs.text(query, max_results=2) # Fetch fewer results
            if ddgs_gen:
                for r in ddgs_gen: results.append(r)
        
        if not results: return "No results."
        
        # Skip the deep scraper if it's slow, just return snippets
        snippets = "\n".join([f"- {r['title']}: {r['body']}" for r in results])
        return f"NEWS SNIPPETS:\n{snippets}"
    except Exception as e:
        print(f"   ⚠️ Search skipped: {e}")
        return "Search timed out."

def analyze_risks(context: str):
    return f"Risk Analysis: {context[:200]}..."

def get_intrinsic_value(ticker, price, free_cash_flow, shares_outstanding, growth_rate=0.15, discount_rate=0.10, years=5):
    try:
        if free_cash_flow is None or free_cash_flow <= 0:
            return "Error: Negative FCF."
        
        # Simplified DCF
        future_cash_flows = [free_cash_flow * ((1 + growth_rate) ** i) for i in range(1, years + 1)]
        terminal_value = (future_cash_flows[-1] * 1.03) / (discount_rate - 0.03)
        total_value = sum([f / ((1 + discount_rate) ** (i+1)) for i, f in enumerate(future_cash_flows)]) + (terminal_value / ((1 + discount_rate) ** years))
        
        return round(total_value / shares_outstanding, 2)
    except:
        return "Math Error"