import requests
from bs4 import BeautifulSoup

def scrape_article(url):
    """
    Visits a URL and extracts the main text content.
    Returns: A clean string of text.
    """
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
    }
    
    try:
        print(f"   👀 Scraper visiting: {url[:50]}...")
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # KILL SWITCH: Remove script, style, nav, footer to reduce noise
        for element in soup(["script", "style", "nav", "footer", "header", "aside"]):
            element.decompose()
            
        # Extract text
        text = soup.get_text(separator=' ', strip=True)
        
        # Chunking: Cut it down if it's too huge (limit to ~4000 chars for now)
        return text[:4000]
        
    except Exception as e:
        print(f"   ❌ Scraping failed: {e}")
        return ""