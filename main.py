print("--- DEBUG: Starting Main Script ---")
from src.agent import FinancialAgent
import datetime
import os

print("--- DEBUG: Imports Successful ---")

if __name__ == "__main__":
    print("--- DEBUG: Running Agent ---")
    
    # Initialize
    agent = FinancialAgent()
    ticker = "TSLA"
    
    # Run
    print(f"--- DEBUG: Calling agent.run('{ticker}') ---")
    report = agent.run(ticker)
    
    # Print & Save
    print("\n\n========================================")
    print("FINAL INVESTMENT MEMO")
    print("========================================")
    print(report)
    
    if report and "Analysis Failed" not in report:
        if not os.path.exists("reports"):
            os.makedirs("reports")
        filename = f"reports/{ticker}_Report_{datetime.date.today()}.md"
        with open(filename, "w", encoding="utf-8") as f:
            f.write(report)
        print(f"\n✅ Report saved to: {filename}")