# 🏛️ QUANTUM | Autonomous Hedge Fund OS

> **An AI-powered equity research engine that performs end-to-end financial analysis, intrinsic valuation, and portfolio allocation.**

![Python](https://img.shields.io/badge/Python-3.10%2B-blue) ![Streamlit](https://img.shields.io/badge/Frontend-Streamlit-red) ![AI](https://img.shields.io/badge/AI-Gemini%202.0-purple) ![License](https://img.shields.io/badge/License-MIT-green)

## 📖 Overview

**QUANTUM** is an autonomous financial agent designed to solve the "Blank Page" problem for investors. It acts as a Senior Equity Analyst that works 24/7.

Unlike simple chatbots that summarize news, QUANTUM executes a **rigorous agentic workflow**:
1.  **Fetches Live Data:** Pulls real-time prices, financials, and 10-K metrics via `yfinance`.
2.  **Cleans & Normalizes:** Applies a "Debt Crusher" algorithm to sanitize messy financial data (e.g., normalizing debt ratios).
3.  **Visualizes Trends:** Generates professional Python-based technical charts (Matplotlib) on the fly.
4.  **Values Assets:** Runs a 3-scenario Discounted Cash Flow (DCF) model (Bear/Base/Bull) to find intrinsic value.
5.  **Authors Reports:** Compiles everything into a downloadable, professionally formatted **PDF Investment Memo**.

## 🚀 Key Features

* **🧠 Autonomous Agent:** Uses Google Gemini 2.5 Flash Lite to reason through data, not just recite it.
* **⚖️ The "Buffett Test":** Automatically flags high-quality businesses (High ROE, Low Debt) vs. value traps.
* **📊 Dynamic Charting:** Creates and embeds 1-Year Price History charts directly into PDF reports.
* **🛡️ Robust Error Handling:** Includes a "Retry Engine" for API calls and data sanitization for edge cases.
* **💼 Portfolio Manager:** Allocates capital based on conviction levels (High/Medium/Low) derived from the analysis.
* **🖥️ Professional UI:** A Bloomberg-inspired "Light Mode" interface built with Streamlit.

## 🛠️ Tech Stack

* **Core Logic:** Python 3.10+
* **AI Model:** Google Gemini 2.5 Flash Lite
* **Frontend:** Streamlit
* **Financial Data:** `yfinance`
* **Search:** `duckduckgo-search`
* **Visualization:** `matplotlib`
* **Reporting:** `xhtml2pdf`

## 📂 Project Structure

```bash
QUANTUM/
├── app.py                 # Main entry point (Streamlit Dashboard)
├── requirements.txt       # Dependencies
├── .env                   # API Keys (GitIgnored)
├── reports/               # Generated PDF Dossiers saved here
└── src/
    ├── agent.py           # The AI brain (Prompt Engineering & Logic)
    ├── tools.py           # The Tool Belt (Financials, Charts, Search)
    ├── portfolio.py       # Capital Allocation Logic
    ├── state.py           # Data structure for passing context
    └── config.py          # Configuration management
⚡ Quick Start
1. Clone the Repository
Bash
git clone [https://github.com/yourusername/quantum-hedge-fund.git](https://github.com/yourusername/quantum-hedge-fund.git)
cd quantum-hedge-fund
2. Install Dependencies
Bash
pip install -r requirements.txt
3. Set Up API Keys
Create a .env file in the root directory and add your Gemini API key:

Ini, TOML
GEMINI_API_KEY=your_api_key_here
4. Run the System
Bash
streamlit run app.py
🖥️ Usage Guide
Launch the App: Open the localhost link provided by Streamlit.

Configure Watchlist: Enter a comma-separated list of tickers (e.g., AAPL, NVDA, GOOGL).

Set Capital: Input your simulated portfolio size (e.g., $1,000,000).

Execute: Click "🚀 EXECUTE STRATEGY".

Note: The system includes a 5-second "cool-down" between stocks to prevent API rate limiting.

Review:

View the Allocation Table to see how much capital was deployed.

Download the PDF Dossiers for deep-dive reading.

📊 Sample Output (PDF Report)
Every analysis produces a 3-5 page PDF containing:

Executive Summary: The "Bottom Line" upfront.

Quality Score: A calculated 0-10 score based on profitability and leverage.

Valuation: Intrinsic value vs. Market Price.

Technical Chart: A generated line chart of price history.

Risks & Catalysts: Insights from web search.

🤝 Contributing
Contributions are welcome! Please fork the repository and submit a pull request for any features or bug fixes.

Disclaimer: This tool is for educational purposes only. It does not constitute financial advice.