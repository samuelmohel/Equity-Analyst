import warnings
warnings.filterwarnings("ignore")

import json, time, re, datetime, ast
import google.generativeai as genai
from src.config import config
from src.state import ResearchState
from src.tools import get_financials, search_web, get_intrinsic_value, get_price_chart, get_latest_10k_risks

genai.configure(api_key=config.GEMINI_API_KEY)

class FinancialAgent:
    def __init__(self):
        self.model_name = "gemini-2.5-flash-lite" 
        self.model = genai.GenerativeModel(self.model_name)
        self.chat = self.model.start_chat(history=[])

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

    def run(self, ticker: str):
        state = ResearchState(ticker=ticker)
        print(f"🤖 Analyzing {ticker}...")
        
        try: 
            fin_data = get_financials(ticker)
            state.update_financials(fin_data)
        except Exception as e: return {"error": f"Data Error: {e}"}

        today = datetime.date.today().strftime("%B %d, %Y")
        metrics = state.financials.metrics
        
        system_prompt = f"""
        You are a SENIOR ANALYST. Date: {today}. Target: {ticker}
        
        DATA:
        - Price: ${state.financials.price}
        - Market Cap: ${metrics.market_cap:,.0f}
        - ROE: {metrics.return_on_equity * 100:.2f}% 
        - Debt/Equity: {metrics.debt_to_equity:.2f} (Target < 0.5)
        
        GOAL:
        Output a structured JSON decision.
        
        TOOLS:
        1. search_web
        2. get_price_chart (Generates a LINE CHART of price history. DO NOT ask for Pie Charts.)
        3. get_intrinsic_value (Bear/Base/Bull scenarios)
        
        IMPORTANT: In the HTML report, you MUST include the chart using this tag:
        <img src="{ticker}_chart.png" style="width:100%;">
        
        OUTPUT FORMAT:
        {{
            "action": "final_answer",
            "report": "<html>...</html>",
            "data": {{ "quality_score": 8, "verdict": "BUY/HOLD/SELL" }}
        }}
        """
        
        try: self.chat.send_message(system_prompt)
        except: return {"error": "Init Failed"}
        
        completed = set()
        steps = 0
        while steps < 10: 
            try:
                if "get_intrinsic_value" not in completed: msg = "Call get_intrinsic_value(0.15)."
                elif "get_price_chart" not in completed: msg = "Generate the price chart."
                elif "search_web" not in completed: msg = f"Search news for {ticker}."
                else: msg = "Finish. Generate Final JSON."

                resp = self.chat.send_message(msg)
                decision = self._clean_json(resp.text)
                if not decision: continue

                action = decision.get("action")
                if action == "final_answer":
                    return {
                        "report": decision.get("report", ""),
                        "data": decision.get("data", {}),
                        "ticker": ticker
                    }

                if action not in completed:
                    args = decision.get("args", [])
                    result = "Done"
                    if action == "get_price_chart": result = get_price_chart(ticker)
                    elif action == "search_web": result = search_web(args[0] if args else ticker)
                    elif action == "get_intrinsic_value":
                        growth = self._extract_growth_rate(args)
                        shares = (metrics.market_cap or 1) / (state.financials.price or 1)
                        result = get_intrinsic_value(ticker, state.financials.price, metrics.free_cash_flow, shares, growth)
                    
                    self.chat.send_message(f"TOOL OUTPUT: {str(result)[:2000]}")
                    completed.add(action)
                steps += 1
            except: time.sleep(1)
        return {"error": "Timeout"}