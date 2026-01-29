from pydantic import BaseModel, Field
from typing import Optional, List

class FinancialMetrics(BaseModel):
    """Key financial metrics for valuation."""
    market_cap: Optional[int] = Field(None, description="The total market value of the company's shares")
    pe_ratio: Optional[float] = Field(None, description="Price to Earnings ratio (Trailing)")
    revenue_ttm: Optional[int] = Field(None, description="Revenue over the trailing 12 months")
    profit_margin: Optional[float] = Field(None, description="Profit margin as a decimal")
    dividend_yield: Optional[float] = Field(None, description="Dividend yield as a decimal")

class StockData(BaseModel):
    """The standardized output for any stock ticker request."""
    ticker: str
    price: float
    currency: str = "USD"
    metrics: FinancialMetrics
    
    # We will use this later for the LLM context
    def to_str(self) -> str:
        return (
            f"Stock: {self.ticker}\n"
            f"Price: {self.currency} {self.price}\n"
            f"Market Cap: {self.metrics.market_cap}\n"
            f"P/E Ratio: {self.metrics.pe_ratio}\n"
            f"Revenue (TTM): {self.metrics.revenue_ttm}"
        )