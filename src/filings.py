import requests
import time
from bs4 import BeautifulSoup
from src.config import config

# ---------------------------------------------------------------------------
# "BARE METAL" CONFIGURATION
# ---------------------------------------------------------------------------
session = requests.Session()
# SEC requires specific User-Agent format: AppName/Version (Email)
session.headers.update({
    "User-Agent": f"EquityAnalyst/1.0 ({config.SEC_EMAIL})",
    "Accept-Encoding": "gzip, deflate",
    "Host": "www.sec.gov"
})

# LAYER 1: Hardcoded Cache for Stability
# This prevents network errors for the most common stocks used in testing
CIK_CACHE = {
    "TSLA": "0001318605",
    "AAPL": "0000320193",
    "MSFT": "0000789019",
    "NVDA": "0001045810",
    "GOOG": "0001652044",
    "GOOGL": "0001652044",
    "AMZN": "0001018724",
    "META": "0001326801"
}

def get_cik_from_ticker(ticker: str) -> str:
    """
    Resolves Ticker -> CIK.
    Strategy: Check Cache -> Fetch from SEC -> Retry 3x.
    """
    ticker = ticker.upper()
    
    # 1. Check Local Cache (Instant, no network)
    if ticker in CIK_CACHE:
        print(f"--- [Cache Hit] Using known CIK for {ticker} ---")
        return CIK_CACHE[ticker]
        
    # 2. Network Lookup (If not in cache)
    url = "https://www.sec.gov/files/company_tickers.json"
    print(f"--- Resolving CIK for {ticker} (Network) ---")
    
    for attempt in range(3):
        try:
            # INCREASED TIMEOUT to 30s for slow connections
            r = session.get(url, timeout=30) 
            r.raise_for_status()
            data = r.json()
            
            for entry in data.values():
                if entry['ticker'] == ticker:
                    return str(entry['cik_str']).zfill(10)
            raise ValueError("Ticker not found in SEC database.")
            
        except Exception as e:
            print(f"   ⚠️ Attempt {attempt+1}/3 failed: {e}")
            time.sleep(2) # Wait 2 seconds before retry
            
    print("❌ All network attempts failed.")
    return None

def get_latest_10k_url(cik: str) -> str:
    """
    Fetches metadata to find the latest 10-K URL.
    Includes retry logic.
    """
    url = f"https://data.sec.gov/submissions/CIK{cik}.json"
    session.headers.update({"Host": "data.sec.gov"})
    
    print(f"--- Fetching Filing Metadata ---")
    
    for attempt in range(3):
        try:
            r = session.get(url, timeout=30)
            r.raise_for_status()
            data = r.json()
            
            recent = data['filings']['recent']
            for i, form in enumerate(recent['form']):
                if form == '10-K':
                    accession = recent['accessionNumber'][i].replace("-", "")
                    primary_doc = recent['primaryDocument'][i]
                    cik_int = int(cik)
                    file_url = f"https://www.sec.gov/Archives/edgar/data/{cik_int}/{accession}/{primary_doc}"
                    print(f"Found 10-K URL: {file_url}")
                    return file_url
            raise ValueError("No 10-K found.")
            
        except Exception as e:
             print(f"   ⚠️ Metadata Attempt {attempt+1}/3 failed: {e}")
             time.sleep(2)
             
    return None

def download_file_stream(url: str) -> str:
    """
    Streams the file download in chunks. 
    """
    session.headers.update({"Host": "www.sec.gov"})
    print("--- Streaming Document (Chunked Download) ---")
    
    for attempt in range(3):
        try:
            # stream=True is critical
            with session.get(url, stream=True, timeout=30) as r:
                r.raise_for_status()
                content = []
                downloaded = 0
                
                for chunk in r.iter_content(chunk_size=10240): 
                    if chunk:
                        content.append(chunk.decode('utf-8', errors='ignore'))
                        downloaded += len(chunk)
                        if downloaded % 1_000_000 < 10240:
                            print(".", end="", flush=True)
                
                print(f"\n✅ Download Complete: {downloaded/1024/1024:.2f} MB")
                return "".join(content)
        except Exception as e:
             print(f"\n   ⚠️ Download Attempt {attempt+1}/3 failed: {e}")
             time.sleep(3)
             
    return None

def extract_risk_factors(html_text: str) -> str:
    """
    Parses the raw HTML to find 'Item 1A. Risk Factors'.
    """
    soup = BeautifulSoup(html_text, 'html.parser')
    text = soup.get_text("\n")
    
    # Try different markers used in 10-Ks
    markers = ["Item 1A.", "ITEM 1A", "Risk Factors"]
    
    # Skip TOC (approx first 20k chars)
    search_start = 20000 if len(text) > 20000 else 0
    
    for marker in markers:
        idx = text.find(marker, search_start)
        if idx != -1:
            # Return 2000 chars of risks
            return text[idx:idx+2000] + "\n...[truncated]"
    
    return "Could not auto-extract specific 'Item 1A' section, but file was downloaded."

# ---------------------------------------------------------------------------
# MAIN EXPORT
# ---------------------------------------------------------------------------

def analyze_risks(ticker: str) -> str:
    # 1. Get CIK (Uses Cache First)
    cik = get_cik_from_ticker(ticker)
    if not cik: return "Error: CIK not found."
    
    # 2. Get URL
    url = get_latest_10k_url(cik)
    if not url: return "Error: 10-K URL not found."
    
    # 3. Stream Download
    raw_html = download_file_stream(url)
    if not raw_html: return "Error: Download failed."
    
    # 4. Parse
    return extract_risk_factors(raw_html)