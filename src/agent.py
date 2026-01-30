import warnings
warnings.filterwarnings("ignore")

import json
import time
import re
import datetime
import ast
import google.generativeai as genai
from src.config import config
from src.state import ResearchState
from src.tools import get_financials, search_web, get_intrinsic_value, get_price_chart, get_latest_10k_risks

genai.configure(api_key=config.GEMINI_API_KEY)

class FinancialAgent:
    def __init__(self):
        # Using the fast Flash model
        self.model_name = "gemini-2.5-flash-lite" 
        self.model = None
        self.chat = None
        self._connect_to_model()

    def _connect_to_model(self):
        try:
            self.model = genai.GenerativeModel(self.model_name)
            self.chat = self.model.start_chat(history=[])
            print(f"   ✅ Connected to {self.model_name}.")
        except Exception as e:
            print(f"   ❌ Connection Error: {e}")

    def _clean_json(self, text):
        text = text.strip()
        try: return json.loads(text)
        except: pass
        match = re.search(r"```json\s*(\{.*?\})\s*```", text, re.DOTALL)
        if match: return json.loads(match.group(1))
        match = re.search(r"(\{.*\})", text, re.DOTALL)
        if match: return ast.literal_eval(match.group(1))
        return None

    def _extract_growth_rate(self, args):
        default = 0.15
        if not args: return default
        for arg in args:
            try:
                cleaned = str(arg).replace("%", "").strip()
                matches = re.findall(r"[-+]?\d*\.\d+|\d+", cleaned)
                if matches:
                    val = float(matches[0])
                    if val > 1: val = val / 100
                    return val
            except: continue
        return default

    def _safe_send(self, message):
        max_retries = 3
        for attempt in range(max_retries):
            try:
                return self.chat.send_message(message)
            except Exception as e:
                time.sleep(2)
        return None

    def run(self, ticker: str):
        state = ResearchState(ticker=ticker)
        print(f"🤖 [AGENT]: Starting Deep Dive for {ticker}...")
        
        # --- PHASE 1: DATA GATHERING ---
        try:
            print(f"⚡ [AUTO]: Fetching Financials & Quality Metrics...")
            fin_data = get_financials(ticker)
            state.update_financials(fin_data)
        except Exception as e:
            return {"error": f"Data Error: {e}"}

        # --- PHASE 2: REASONING ---
        today = datetime.date.today().strftime("%B %d, %Y")
        metrics = state.financials.metrics
        
        financial_summary = f"""
        MARKET DATA:
        - Price: ${state.financials.price}
        - Market Cap: ${metrics.market_cap:,.0f}
        
        QUALITY METRICS (BUFFETT TEST):
        - ROE: {metrics.return_on_equity * 100:.2f}% (Target: >15%)
        - Net Margin: {metrics.net_profit_margin * 100:.2f}% (Target: >20%)
        - Debt/Equity: {metrics.debt_to_equity:.2f} (Target: <0.5)
        
        VALUATION DATA:
        - PE Ratio: {metrics.pe_ratio}
        - Free Cash Flow: ${metrics.free_cash_flow:,.0f}
        """
        
        system_prompt = f"""
        You are a SENIOR ANALYST. Date: {today}. Target: {ticker}
        
        DATA:
        {financial_summary}
        
        GOAL:
        Perform a deep analysis. You MUST output a structured JSON decision at the end.
        
        TOOLS:
        1. search_web(query)
        2. get_latest_10k_risks(ticker)
        3. get_price_chart(ticker)
        4. get_intrinsic_value(ticker, growth_rate) -> Returns Bear/Base/Bull scenarios.
        
        IMPORTANT HTML INSTRUCTION:
        When generating the 'report' HTML, you MUST include the price chart image using this specific tag:
        <img src="{ticker}_chart.png" style="width:100%; max-width:600px; border:1px solid #ddd; border-radius:5px; margin: 10px 0;">
        
        OUTPUT FORMAT (FINAL ANSWER):
        Your 'final_answer' MUST be a JSON object with TWO parts: 
        1. 'report': The full HTML investment memo.
        2. 'data': Structured metrics for the Portfolio Manager.
        
        Example:
        {{
            "action": "final_answer",
            "report": "<html>... <img src='{ticker}_chart.png'> ...</html>",
            "data": {{
                "quality_score": 8,
                "verdict": "BUY",
                "risk_level": "Medium",
                "conviction": "High"
            }}
        }}
        """
        
        try: self._safe_send(system_prompt)
        except: return {"error": "Init Failed"}
        
        completed = set()
        steps = 0
        
        while steps < 12: 
            try:
                # Guided sequence to ensure chart and valuation are always done
                if "get_intrinsic_value" not in completed:
                    instruction = "MANDATORY: Call get_intrinsic_value with args ['0.15'] to get the valuation range."
                elif "search_web" not in completed:
                    instruction = f"Search for '{ticker} moat and competitive advantage' and '{ticker} growth sustainability'."
                elif "get_price_chart" not in completed:
                    instruction = "Generate the price chart."
                else:
                    instruction = "Analysis complete. Generate the FINAL JSON with the HTML Report (don't forget the <img> tag) and the Structured Data."

                response = self._safe_send(instruction)
                if not response: return {"error": "AI Silent"}
                
                decision = self._clean_json(response.text)
                if not decision: continue

                action = decision.get("action")
                
                if action == "final_answer":
                    return {
                        "report": decision.get("report", ""),
                        "data": decision.get("data", {}),
                        "ticker": ticker
                    }

                if action in completed: continue

                # Execution
                result = "Error"
                args = decision.get("args", [])
                try:
                    if action == "search_web": result = search_web(args[0] if args else ticker)
                    elif action == "get_latest_10k_risks": result = get_latest_10k_risks(ticker)
                    elif action == "get_price_chart": result = get_price_chart(ticker)
                    elif action == "get_intrinsic_value":
                        growth = self._extract_growth_rate(args)
                        price = state.financials.price or 1.0
                        # Avoid div by zero
                        cap = state.financials.metrics.market_cap or 1000000
                        shares = cap / price
                        result = get_intrinsic_value(ticker, price, state.financials.metrics.free_cash_flow, shares, growth_rate=growth)
                except Exception as e: result = str(e)

                completed.add(action)
                self._safe_send(f"TOOL OUTPUT ({action}): {str(result)[:2000]}")
                steps += 1
                
            except: time.sleep(1)
                
        return {"error": "Timeout"}