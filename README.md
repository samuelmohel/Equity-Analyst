# 🦅 Quantum | AI Equity Research Agent

**An autonomous financial analyst powered by Google Gemini-2.5-flash-lite.**

Quantum is an AI-powered research engine that acts as an autonomous "Junior Analyst." It takes a stock ticker (e.g., NVDA, TSLA) as input, performs a comprehensive multi-step analysis, and generates a professional investment memo (PDF) complete with valuation models, risk assessments, and technical charts.

![Quantum Interface Screenshot](https://raw.githubusercontent.com/streamlit/streamlit/develop/lib/streamlit/static/favicon.png) 
*(Note: Replace this image link with a screenshot of your actual app if you wish!)*

---

## 🚀 Key Features

* **🧠 Autonomous Reasoning:** The agent decides *which* tools to use and *when*. It doesn't follow a rigid script; it reacts to data (e.g., *"Cash flow is negative? I need to switch from DCF to a risk-based analysis"*).
* **🛠️ Multi-Tool Arsenal:**
    * **Live Financials:** Real-time price, market cap, and PE ratios via `yfinance`.
    * **Web Search:** Scrapes news and sentiment analysis using DuckDuckGo.
    * **SEC Analysis:** Retrieves and summarizes risk factors from 10-K filings.
    * **Technical Analysis:** Generates 1-year price performance charts (`matplotlib`).
    * **Valuation:** Performs intrinsic value calculations (Discounted Cash Flow) on the fly.
* **💻 "Bloomberg" Style UI:** A dark-mode, professional web interface built with **Streamlit**.
* **📄 PDF Reporting:** Automatically compiles findings into a clean, downloadable PDF Investment Memo.

---

## 🛠️ Tech Stack

* **Core Logic:** Python 3.10+
* **AI Model:** Google Gemini-2.5-flash-lite (via `google-genai`)
* **Data Sources:** Yahoo Finance (`yfinance`), DuckDuckGo (`ddgs`), SEC EDGAR
* **Interface:** Streamlit
* **Reporting:** `xhtml2pdf` (HTML to PDF conversion)

---

## 📦 Installation Guide

### 1. Clone the Repository
```bash
git clone [https://github.com/your-username/quantum-equity-agent.git](https://github.com/your-username/quantum-equity-agent.git)
cd quantum-equity-agent