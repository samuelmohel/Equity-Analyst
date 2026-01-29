import time
import yfinance as yf
from duckduckgo_search import DDGS
from src.scraper import scrape_article


def get_financials(ticker: str):
    """Fetches financial data with strict type safety (No Nones)."""
    print(f"   📊 Fetching data for {ticker}...")
    try:
        stock = yf.Ticker(ticker)
        info = stock.info
        
        # Helper to safely get numbers
        def get_num(key):
            val = info.get(key)
            return float(val) if val is not None else 0.0

        # Get Key Metrics
        price = info.get('currentPrice') or info.get('previousClose') or 0.0
        market_cap = get_num('marketCap')
        pe_ratio = get_num('trailingPE')
        rev_growth = get_num('revenueGrowth')
        
        # Get Financial Statements (TTM)
        revenue = 0.0
        try:
            financials = stock.financials
            if not financials.empty and 'Total Revenue' in financials.index:
                revenue = float(financials.loc['Total Revenue'].iloc[0])
        except:
            pass # Keep revenue as 0.0 if parsing fails

        return {
            "price": price,
            "market_cap": market_cap,
            "pe_ratio": pe_ratio,
            "revenue_growth": rev_growth,
            "revenue_ttm": revenue
        }
    except Exception as e:
        print(f"   ⚠️ yfinance failed: {e}")
        return {
            "price": 0.0, "market_cap": 0.0, "pe_ratio": 0.0, 
            "revenue_growth": 0.0, "revenue_ttm": 0.0
        }

def search_web(query: str):
    """Searches web with Retries and Timeout protection."""
    print(f"   🌍 Searching web for: {query[:50]}...")
    
    # 1. RETRY LOGIC (3 Attempts)
    for attempt in range(3):
        try:
            results = []
            with DDGS() as ddgs:
                # Simple text search
                ddgs_gen = ddgs.text(query, max_results=3)
                if ddgs_gen:
                    for r in ddgs_gen:
                        results.append(r)
            
            if not results:
                return "No search results found."

            # 2. SUCCESS - Build Report
            snippets = "\n".join([f"- {r['title']}: {r['body']}" for r in results])
            
            # Try to scrape the top result (Fail-Soft)
            deep_content = ""
            try:
                top_url = results[0]['href']
                deep_content = scrape_article(top_url)
            except:
                deep_content = "(Scraping skipped due to error)"

            return f"SEARCH SNIPPETS:\n{snippets}\n\nDEEP DIVE ({top_url}):\n{deep_content}"

        except Exception as e:
            print(f"   ⚠️ Search attempt {attempt+1} failed: {e}")
            time.sleep(2) # Wait 2s before retrying

    return "Search failed after 3 attempts."

def analyze_risks(context: str):
    return f"Risk Analysis based on: {context[:500]}..."

def get_intrinsic_value(ticker, price, free_cash_flow, shares_outstanding, growth_rate=0.15, discount_rate=0.10, terminal_growth=0.03, years=5):
    """Calculates DCF with safety checks."""
    print(f"   🧮 Calculating DCF for {ticker} (Growth: {growth_rate*100}%)")
    
    try:
        # Safety checks
        if not price or price <= 0: return "Error: Invalid Price."
        if not free_cash_flow or free_cash_flow <= 0: return "Error: Negative/Zero FCF."
        if not shares_outstanding or shares_outstanding <= 0: return "Error: Invalid Shares Count."

        # Project Future Cash Flows
        future_cash_flows = []
        for i in range(1, years + 1):
            fcf = free_cash_flow * ((1 + growth_rate) ** i)
            discounted_fcf = fcf / ((1 + discount_rate) ** i)
            future_cash_flows.append(discounted_fcf)
        
        # Terminal Value
        terminal_value = (future_cash_flows[-1] * (1 + terminal_growth)) / (discount_rate - terminal_growth)
        discounted_tv = terminal_value / ((1 + discount_rate) ** years)
        
        # Sum it up
        total_value = sum(future_cash_flows) + discounted_tv
        intrinsic_value_per_share = total_value / shares_outstanding
        
        return round(intrinsic_value_per_share, 2)
    except Exception as e:
        return f"Math Error: {e}"
    