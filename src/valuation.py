from pydantic import BaseModel
from typing import List, Optional

class ValuationResult(BaseModel):
    ticker: str
    intrinsic_value: Optional[float] = None
    relative_value: Optional[float] = None
    current_price: float
    upside_percent: float
    method: str
    assumptions: list[str]

def calculate_dcf(
    ticker: str,
    free_cash_flow: float,
    growth_rate: float,
    discount_rate: float,
    terminal_growth_rate: float,
    current_price: float,
    shares_outstanding: float
) -> ValuationResult:
    """Performs a 5-Year Discounted Cash Flow (DCF) analysis."""
    
    # 1. Project Future Cash Flows (5 Years)
    future_cash_flows = []
    current_fcf = free_cash_flow
    
    for _ in range(5):
        current_fcf = current_fcf * (1 + growth_rate)
        future_cash_flows.append(current_fcf)
        
    # 2. Terminal Value (Gordon Growth)
    final_fcf = future_cash_flows[-1]
    terminal_value = (final_fcf * (1 + terminal_growth_rate)) / (discount_rate - terminal_growth_rate)
    
    # 3. Discount to Present Value
    pv_cash_flows = sum([fcf / ((1 + discount_rate) ** (i + 1)) for i, fcf in enumerate(future_cash_flows)])
    pv_terminal_value = terminal_value / ((1 + discount_rate) ** 5)
    
    enterprise_value = pv_cash_flows + pv_terminal_value
    intrinsic_value = enterprise_value / shares_outstanding
    
    upside = ((intrinsic_value - current_price) / current_price) * 100
    
    return ValuationResult(
        ticker=ticker,
        intrinsic_value=round(intrinsic_value, 2),
        current_price=current_price,
        upside_percent=round(upside, 2),
        method="Discounted Cash Flow",
        assumptions=[
            f"Growth: {growth_rate:.1%}",
            f"WACC: {discount_rate:.1%}",
            f"Terminal: {terminal_growth_rate:.1%}"
        ]
    )

def calculate_relative_valuation(
    ticker: str,
    current_price: float,
    company_eps: float,
    peer_pe_ratios: List[float]
) -> ValuationResult:
    """
    Valuates the company based on how competitors are priced.
    Formula: Fair Value = Company EPS * Average Peer P/E
    """
    if not peer_pe_ratios:
        return None

    avg_peer_pe = sum(peer_pe_ratios) / len(peer_pe_ratios)
    fair_value = company_eps * avg_peer_pe
    
    upside = ((fair_value - current_price) / current_price) * 100
    
    return ValuationResult(
        ticker=ticker,
        relative_value=round(fair_value, 2),
        current_price=current_price,
        upside_percent=round(upside, 2),
        method="Relative Valuation (Peer Comparison)",
        assumptions=[
            f"Company EPS: ${company_eps}",
            f"Avg Peer P/E: {round(avg_peer_pe, 1)}x",
            f"Peer Count: {len(peer_pe_ratios)}"
        ]
    )