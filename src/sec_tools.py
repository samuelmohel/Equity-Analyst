from edgar import Company, set_identity

# REQUIRED: Set this to look like an email (doesn't need to be real)
set_identity("Orelizzy012@gmail.com") 

def get_latest_10k_risks(ticker: str):
    """
    Downloads the latest 10-K from the SEC and extracts Item 1A (Risk Factors).
    """
    print(f"   🏛️ Fetching SEC 10-K for {ticker}...")
    try:
        company = Company(ticker)
        
        # Get the latest 10-K filing
        filings = company.get_filings(form="10-K")
        if not filings:
            return "No 10-K filings found."
            
        latest_10k = filings[0]
        print(f"   📄 Found 10-K dated: {latest_10k.filing_date}")
        
        # Download the HTML/Text of the filing
        doc = latest_10k.obj()
        
        # Extract "Item 1A" (Risk Factors)
        risk_section = doc['Item 1A']
        
        if not risk_section:
            return "Could not auto-extract Item 1A."
            
        # Return the first 5000 characters
        return f"SEC 10-K RISK FACTORS ({latest_10k.filing_date}):\n\n{risk_section[:5000]}..."
        
    except Exception as e:
        print(f"   ⚠️ SEC Tool Failed: {e}")
        return f"Error fetching SEC data: {e}"