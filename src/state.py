from pydantic import BaseModel
from typing import List, Optional

class FinancialMetrics(BaseModel):
    pe_ratio: Optional[float] = None
    revenue_ttm: Optional[float] = None  # <--- Added this
    market_cap: Optional[float] = None   # <--- Added this

class FinancialData(BaseModel):
    price: float
    metrics: FinancialMetrics

class ResearchState:
    def __init__(self, ticker: str):
        self.ticker = ticker
        self.financials: Optional[FinancialData] = None
        self.risk_factors: str = ""
        self.news_summary: str = ""
    
    def update_financials(self, data: dict):
        # We parse the dictionary into our Pydantic models
        metrics = FinancialMetrics(**data.get("metrics", {}))
        self.financials = FinancialData(
            price=data.get("price", 0.0),
            metrics=metrics
        )