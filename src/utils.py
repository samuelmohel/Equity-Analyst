import requests
from bs4 import BeautifulSoup

def clean_text(text: str) -> str:
    """Helper to strip extra whitespace and newlines."""
    lines = (line.strip() for line in text.splitlines())
    chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
    return '\n'.join(chunk for chunk in chunks if chunk)

def scrape_url(url: str) -> str:
    """
    Fetches the content of a URL and returns the raw text.
    Implements a User-Agent to avoid getting blocked by basic firewalls.
    """
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
    }
    
    try:
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Kill all script and style elements (noise)
        for script in soup(["script", "style", "nav", "footer"]):
            script.extract()
            
        # Get text
        text = soup.get_text()
        return clean_text(text)
        
    except Exception as e:
        return f"Error scraping {url}: {str(e)}"