"""
Flip model: renovation estimate + ARV margin analysis.
"""

from typing import Optional, Dict


# --------------------------------------------------
# Renovation Cost Tiers (modifiable)
# --------------------------------------------------

RENO_TIERS = {
    "light": 40,     # cosmetic
    "medium": 65,    # partial systems + cosmetic
    "heavy": 90,     # full gut
}


# --------------------------------------------------
# Renovation Estimate
# --------------------------------------------------

def renovation_estimate(
    sqft: float,
    tier: str = "medium",
    built_year: Optional[int] = None,
    override_cost_per_sqft: Optional[float] = None,
) -> float:

    if not sqft or sqft <= 0:
        return 0.0

    if override_cost_per_sqft:
        cost_per_sqft = override_cost_per_sqft
    else:
        cost_per_sqft = RENO_TIERS.get(tier, RENO_TIERS["medium"])

    # Pre-1970 multiplier bump
    if built_year and built_year < 1970:
        cost_per_sqft *= 1.15

    return cost_per_sqft * sqft


# --------------------------------------------------
# Flip Margin
# --------------------------------------------------

def flip_margin(
    purchase_price: float,
    arv: float,
    reno_cost: float,
    closing_costs: float = 20000,
    holding_costs: float = 15000,
    financing_costs: float = 0,
) -> float:

    if not purchase_price or not arv:
        return 0.0

    total_invested = (
        purchase_price
        + reno_cost
        + closing_costs
        + holding_costs
        + financing_costs
    )

    if total_invested <= 0:
        return 0.0

    profit = arv - total_invested
    return profit / total_invested


# --------------------------------------------------
# Full Flip Analysis Wrapper
# --------------------------------------------------

def analyze_flip(
    purchase_price: float,
    arv: float,
    sqft: float,
    built_year: Optional[int] = None,
    tier: str = "medium",
    closing_costs: float = 20000,
    holding_costs: float = 15000,
    financing_costs: float = 0,
) -> Dict:

    reno = renovation_estimate(
        sqft=sqft,
        tier=tier,
        built_year=built_year,
    )

    margin = flip_margin(
        purchase_price=purchase_price,
        arv=arv,
        reno_cost=reno,
        closing_costs=closing_costs,
        holding_costs=holding_costs,
        financing_costs=financing_costs,
    )

    return {
        "reno_cost": reno,
        "margin": margin,
        "arv": arv,
        "total_invested": (
            purchase_price
            + reno
            + closing_costs
            + holding_costs
            + financing_costs
        ),
    }