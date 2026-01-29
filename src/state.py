from pydantic import BaseModel
from typing import Optional, Any, Dict

class FinancialMetrics(BaseModel):
    market_cap: float = 0.0
    pe_ratio: float = 0.0
    revenue_growth: float = 0.0  # <--- NEW
    revenue_ttm: float = 0.0     # <--- NEW
    free_cash_flow: float = 0.0  # <--- NEW

class Financials(BaseModel):
    price: float = 0.0
    metrics: FinancialMetrics = FinancialMetrics()

class ResearchState:
    def __init__(self, ticker: str):
        self.ticker = ticker
        self.financials = Financials()
        self.notes = []
    
    def update_financials(self, data: Dict[str, Any]):
        """Updates financial data while handling missing fields gracefully."""
        self.financials.price = data.get("price", 0.0)
        
        # Safely update metrics
        self.financials.metrics.market_cap = data.get("market_cap", 0.0)
        self.financials.metrics.pe_ratio = data.get("pe_ratio", 0.0)
        self.financials.metrics.revenue_growth = data.get("revenue_growth", 0.0)
        self.financials.metrics.revenue_ttm = data.get("revenue_ttm", 0.0)
        self.financials.metrics.free_cash_flow = data.get("free_cash_flow", 0.0)