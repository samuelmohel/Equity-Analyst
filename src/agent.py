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
from src.tools import get_financials, search_web, analyze_risks, get_intrinsic_value

genai.configure(api_key=config.GEMINI_API_KEY)

class FinancialAgent:
    def __init__(self):
        # Using Lite models to save quota
        self.model_candidates = [
            "gemini-2.5-flash-lite",      
            "gemini-2.0-flash-lite-001",  
            "gemini-2.0-flash-001",       
            "gemini-2.5-flash",           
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
        # Try simple JSON load
        try: return json.loads(text)
        except: pass
        # Try finding JSON block
        match = re.search(r"```json\s*(\{.*?\})\s*```", text, re.DOTALL)
        if match: 
            try: return json.loads(match.group(1))
            except: pass
        # Try finding raw JSON structure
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
        max_retries = 3
        base_wait = 20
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

    def _generate_fallback_report(self, state, error_msg):
        return f"""
        # FALLBACK REPORT: {state.ticker}
        (AI generation failed, providing raw data)
        ## Financials
        - Price: {state.financials.price}
        - Market Cap: {state.financials.metrics.market_cap}
        ## Error Log
        {error_msg}
        """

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
        
        # --- STRICT SYSTEM PROMPT ---
        system_prompt = f"""
        You are an AUTONOMOUS Wall Street Analyst. Date: {today}. Target: {ticker}
        
        YOUR GOAL: Write a comprehensive investment memo.
        
        AVAILABLE TOOLS:
        1. search_web(query) -> Returns news. USE THIS FIRST.
        2. get_latest_10k_risks(ticker) -> Returns SEC risks. USE THIS SECOND.
        3. analyze_risks(context) -> Summarizes risks.
        4. get_intrinsic_value(ticker, growth_rate) -> Returns DCF valuation.
        
        STRICT RULES:
        1. DO NOT ask the user for input. You must decide what to search (e.g., "{ticker} news", "{ticker} earnings").
        2. You MUST use 'search_web' and 'get_latest_10k_risks' BEFORE generating the final answer.
        3. OUTPUT FORMAT: You must return ONLY a JSON object. No conversational text.
        
        EXAMPLE OUTPUT:
        {{ "action": "search_web", "args": ["{ticker} news"] }}
        
        FINAL OUTPUT FORMAT:
        {{ "action": "final_answer", "report": "# Investment Memo for {ticker}..." }}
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
                elif "get_intrinsic_value" not in completed: missing.append("get_intrinsic_value")
                
                if not missing:
                    instruction = "Analysis complete. Review all data gathered and generate the Final Report JSON."
                else:
                    instruction = f"MANDATORY NEXT STEP: You have not used '{missing[0]}' yet. Call it now."
                
                response = self._safe_send(instruction)
                
                # --- RESPONSE HANDLING ---
                if not response or not response.text:
                    print("   ⚠️ CRITICAL: Empty response.")
                    return self._generate_fallback_report(state, "Empty model response.")
                
                decision = self._clean_json(response.text)
                
                if not decision:
                    # If model just talks, force it back to JSON
                    print(f"   ⚠️ Model talked instead of acting. Retrying...")
                    response = self._safe_send("ERROR: You must return JSON only. Example: { \"action\": \"search_web\", \"args\": [\"TSLA news\"] }")
                    decision = self._clean_json(response.text)
                    if not decision:
                         return self._generate_fallback_report(state, "Model refused to output JSON.")

                action = decision.get("action")
                args = decision.get("args", [])
                
                print(f"🤖 [DECISION]: {action}")

                if action == "final_answer":
                    report_text = decision.get("report", "")
                    if len(report_text) < 100:
                        # If report is short/empty, it failed.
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

                    elif action == "analyze_risks":
                        context = f"Risks for {ticker}"
                        result = str(analyze_risks(context))

                    elif action == "get_intrinsic_value":
                        growth = self._extract_growth_rate(args)
                        
                        # SAFETY MATH
                        revenue = state.financials.metrics.revenue_ttm or 0.0
                        market_cap = state.financials.metrics.market_cap or 0.0
                        price = state.financials.price or 1.0 

                        result = get_intrinsic_value(
                            ticker, 
                            price, 
                            revenue * 0.15,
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
                
        return self._generate_fallback_report(state, "Analysis Timed Out.")