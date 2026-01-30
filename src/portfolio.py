import pandas as pd

class PortfolioManager:
    def __init__(self, initial_capital=1000000):
        self.capital = initial_capital
        
    def allocate_capital(self, analysis_results):
        """
        Takes a list of Analyst Results and allocates capital based on Quality & Verdict.
        """
        candidates = []
        
        print("\n💰 [PORTFOLIO MANAGER]: Analyzing Opportunities...")
        
        for res in analysis_results:
            if "error" in res: continue
            
            ticker = res.get("ticker")
            data = res.get("data", {})
            score = data.get("quality_score", 0)
            verdict = data.get("verdict", "HOLD").upper()
            
            # 1. Filter: Reject anything that isn't a BUY or High Score
            if verdict == "SELL":
                print(f"   ❌ REJECTED: {ticker} (Verdict: SELL)")
                continue
            
            if score < 6:
                print(f"   ❌ REJECTED: {ticker} (Low Quality Score: {score})")
                continue
                
            # 2. Weighting Logic
            weight_points = score
            if "STRONG" in verdict or "HIGH" in data.get("conviction", "").upper():
                weight_points += 2
                
            candidates.append({
                "ticker": ticker,
                "score": score,
                "verdict": verdict,
                "points": weight_points,
                "report": res.get("report")
            })
            
        # 3. Calculate Allocation
        total_points = sum(c["points"] for c in candidates)
        portfolio = []
        
        if total_points == 0:
            return {"positions": [], "total_capital": self.capital}
            
        for c in candidates:
            allocation_pct = c["points"] / total_points
            cash_value = self.capital * allocation_pct
            c["allocation_pct"] = round(allocation_pct * 100, 2)
            c["cash_value"] = round(cash_value, 2)
            portfolio.append(c)
            print(f"   ✅ ALLOCATED: {c['ticker']} ({c['allocation_pct']}%)")
            
        # Sort by allocation
        portfolio.sort(key=lambda x: x["allocation_pct"], reverse=True)
        return {"positions": portfolio, "total_capital": self.capital}