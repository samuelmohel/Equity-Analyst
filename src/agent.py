import json
import time
import re
import datetime
import traceback
import ast
import google.generativeai as genai
from src.config import config
from src.state import ResearchState
from src.sec_tools import get_latest_10k_risks 
from src.tools import get_financials, search_web, analyze_risks, get_intrinsic_value, get_price_chart

genai.configure(api_key=config.GEMINI_API_KEY)

class FinancialAgent:
    def __init__(self):
        self.model_candidates = [
            "gemini-2.5-flash-lite",      
            "gemini-2.0-flash-lite-001",  
            "gemini-2.0-flash-001",       
            "gemini-pro"                  
        ]
        self.model = None
        self.chat = None
        self._connect_to_model()

    def _connect_to_model(self):
        for model_name in self.model_candidates:
            print(f"   🔌 Connecting to: {model_name}...")
            try:
                self.model = genai.GenerativeModel(model_name)
                self.chat = self.model.start_chat(history=[])
                print(f"   ✅ Connected to {model_name}.")
                return
            except Exception as e:
                print(f"   ❌ Failed to connect to {model_name}: {e}")
        print("   ❌ CRITICAL: Could not connect to any Gemini model.")

    def _clean_json(self, text):
        text = text.strip()
        try: return json.loads(text)
        except: pass
        match = re.search(r"```json\s*(\{.*?\})\s*```", text, re.DOTALL)
        if match: 
            try: return json.loads(match.group(1))
            except: pass
        match = re.search(r"(\{.*\})", text, re.DOTALL)
        if match: 
            try: return ast.literal_eval(match.group(1))
            except: pass
        if not text: return None
        return {"action": "final_answer", "report": text}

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
        max_retries = 2
        base_wait = 5
        for attempt in range(max_retries):
            try:
                return self.chat.send_message(message)
            except Exception as e:
                if "429" in str(e) or "quota" in str(e).lower():
                    wait = base_wait * (attempt + 1)
                    print(f"   ⏳ Quota Hit. Cooling down for {wait}s...")
                    time.sleep(wait)
                else:
                    print(f"   ⚠️ Network/Model Error: {e}")
                    time.sleep(5)
        raise Exception("Agent failed to communicate after multiple retries.")

    def run(self, ticker: str):
        state = ResearchState(ticker=ticker)
        print(f"🤖 [AGENT]: Starting Robust Analysis for {ticker}...")
        
        # --- PHASE 1: DATA ---
        try:
            print(f"⚡ [AUTO]: Fetching Financials...")
            fin_data = get_financials(ticker)
            state.update_financials(fin_data)
        except Exception as e:
            return f"Aborted. Data Error: {e}"

        # --- PHASE 2: REASONING ---
        today = datetime.date.today().strftime("%B %d, %Y")
        
        # INJECT DATA HERE
        financial_summary = f"""
        - Current Price: ${state.financials.price}
        - Market Cap: {state.financials.metrics.market_cap}
        - PE Ratio: {state.financials.metrics.pe_ratio}
        - Revenue Growth: {state.financials.metrics.revenue_growth}
        - Revenue (TTM): {state.financials.metrics.revenue_ttm}
        - Free Cash Flow: {state.financials.metrics.free_cash_flow}
        """
        
        system_prompt = f"""
        You are an AUTONOMOUS Wall Street Analyst. Date: {today}. Target: {ticker}
        
        KNOWN FINANCIAL DATA:
        {financial_summary}
        
        YOUR GOAL: Write a comprehensive investment memo (HTML format).
        
        AVAILABLE TOOLS:
        1. search_web(query) -> Returns news.
        2. get_latest_10k_risks(ticker) -> Returns SEC risks.
        3. get_price_chart(ticker) -> Generates a price chart image. USE THIS.
        4. get_intrinsic_value(ticker, growth_rate) -> Returns DCF valuation. 
           * Example usage: {{ "action": "get_intrinsic_value", "args": ["0.15"] }} 
           * Use 0.15 (15%) as the default growth rate unless you find data suggesting otherwise.
        
        STRICT RULES:
        1. DO NOT ask the user for input.
        2. You MUST use 'get_price_chart', 'search_web', 'get_latest_10k_risks', AND 'get_intrinsic_value'.
        3. NEVER use placeholders like "(To be updated)". Use the KNOWN FINANCIAL DATA provided above.
        4. OUTPUT FORMAT: JSON only.
        
        FINAL OUTPUT FORMAT:
        {{ "action": "final_answer", "report": "<html>...</html>" }}
        """
        
        try: 
            time.sleep(2) 
            self._safe_send(system_prompt)
        except Exception as e: 
            return f"Init Failed: {e}"
        
        completed = set()
        steps = 0
        
        while steps < 12: 
            try:
                # FORCE THE ORDER (Logic Hardening)
                missing = []
                if "search_web" not in completed: missing.append("search_web")
                elif "get_latest_10k_risks" not in completed: missing.append("get_latest_10k_risks") 
                elif "get_price_chart" not in completed: missing.append("get_price_chart")
                elif "get_intrinsic_value" not in completed: missing.append("get_intrinsic_value")
                
                if not missing:
                    instruction = "Analysis complete. Review all data gathered and generate the Final Report JSON."
                else:
                    # Explicitly tell it what to do to avoid confusion
                    next_tool = missing[0]
                    if next_tool == "get_intrinsic_value":
                        instruction = f"MANDATORY NEXT STEP: Call {{ 'action': 'get_intrinsic_value', 'args': ['0.15'] }} to check valuation."
                    else:
                        instruction = f"MANDATORY NEXT STEP: You have not used '{next_tool}' yet. Call it now."
                
                response = self._safe_send(instruction)
                
                # --- RESPONSE HANDLING ---
                if not response or not response.text:
                    print("   ⚠️ CRITICAL: Empty response.")
                    return "Error: Empty response"
                
                decision = self._clean_json(response.text)
                
                if not decision:
                    print(f"   ⚠️ Model talked instead of acting. Retrying...")
                    response = self._safe_send("ERROR: Return JSON only. Example: { \"action\": \"search_web\", \"args\": [\"TSLA news\"] }")
                    decision = self._clean_json(response.text)
                    if not decision: return "Error: Model refused JSON."

                action = decision.get("action")
                args = decision.get("args", [])
                
                print(f"🤖 [DECISION]: {action}")

                if action == "final_answer":
                    report_text = decision.get("report", "")
                    if len(report_text) < 100:
                        print("   ⚠️ Report too short, treating as failure.")
                        continue
                    return report_text

                if action in completed:
                    print(f"   ⚠️ Skipping duplicate: {action}")
                    continue

                # --- EXECUTION ---
                result = "Error"
                try:
                    if action == "search_web":
                        q = args[0] if args else f"{ticker} news"
                        result = search_web(q[:50]) 
                    
                    elif action == "get_latest_10k_risks":
                        result = get_latest_10k_risks(ticker)

                    elif action == "get_price_chart":
                        result = get_price_chart(ticker)

                    elif action == "analyze_risks":
                        context = f"Risks for {ticker}"
                        result = str(analyze_risks(context))

                    elif action == "get_intrinsic_value":
                        growth = self._extract_growth_rate(args)
                        # SAFETY MATH
                        revenue = state.financials.metrics.revenue_ttm or 0.0
                        market_cap = state.financials.metrics.market_cap or 0.0
                        price = state.financials.price or 1.0 
                        fcf = state.financials.metrics.free_cash_flow

                        result = get_intrinsic_value(
                            ticker, 
                            price, 
                            fcf,
                            market_cap / max(price, 1),
                            growth_rate=growth
                        )
                except Exception as tool_err:
                    print(f"   ❌ Tool Failed: {tool_err}")
                    result = f"Tool Error: {tool_err}"

                completed.add(action)
                
                # Feed result back to Brain
                result_str = str(result)
                snippet = result_str[:2000] + "..." if len(result_str) > 2000 else result_str
                self._safe_send(f"OUTPUT from {action}: {snippet}")
                steps += 1
                
            except Exception as e:
                print(f"   ⚠️ Loop Error: {e}")
                traceback.print_exc()
                time.sleep(5)
                
        return "Analysis Timed Out."