from pydantic import BaseModel
from typing import Optional, Any, Dict

class FinancialMetrics(BaseModel):
    market_cap: float = 0.0
    pe_ratio: float = 0.0
    revenue_growth: float = 0.0
    revenue_ttm: float = 0.0
    free_cash_flow: float = 0.0
    
    # --- LEVEL 4 UPGRADE: BUFFETT METRICS ---
    return_on_equity: float = 0.0
    net_profit_margin: float = 0.0
    operating_margin: float = 0.0
    debt_to_equity: float = 0.0
    current_ratio: float = 0.0

class Financials(BaseModel):
    price: float = 0.0
    metrics: FinancialMetrics = FinancialMetrics()

class ResearchState:
    def __init__(self, ticker: str):
        self.ticker = ticker
        self.financials = Financials()
    
    def update_financials(self, data: Dict[str, Any]):
        self.financials.price = data.get("price", 0.0)
        
        # Map dictionary to Pydantic model
        self.financials.metrics.market_cap = data.get("market_cap", 0.0)
        self.financials.metrics.pe_ratio = data.get("pe_ratio", 0.0)
        self.financials.metrics.revenue_growth = data.get("revenue_growth", 0.0)
        self.financials.metrics.revenue_ttm = data.get("revenue_ttm", 0.0)
        self.financials.metrics.free_cash_flow = data.get("free_cash_flow", 0.0)
        
        self.financials.metrics.return_on_equity = data.get("return_on_equity", 0.0)
        self.financials.metrics.net_profit_margin = data.get("net_profit_margin", 0.0)
        self.financials.metrics.operating_margin = data.get("operating_margin", 0.0)
        self.financials.metrics.debt_to_equity = data.get("debt_to_equity", 0.0)
        self.financials.metrics.current_ratio = data.get("current_ratio", 0.0)