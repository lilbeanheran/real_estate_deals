"""
Rental yield + underwriting calculations.
"""

from typing import Optional, Dict


# --------------------------------------------------
# Core Metrics
# --------------------------------------------------

def compute_noi(
    annual_rent: float,
    expense_ratio: float = 0.35,
    vacancy_rate: float = 0.08,
) -> float:
    """
    NOI = Effective Gross Income - Operating Expenses

    Effective Gross = annual_rent * (1 - vacancy_rate)
    Operating Expenses = expense_ratio * annual_rent
    """

    if not annual_rent:
        return 0.0

    effective_gross = annual_rent * (1 - vacancy_rate)
    expenses = annual_rent * expense_ratio

    return effective_gross - expenses


def cap_rate(noi: float, purchase_price: float) -> float:
    if not purchase_price or purchase_price <= 0:
        return 0.0
    return noi / purchase_price


def dscr(noi: float, annual_debt_service: float) -> float:
    if not annual_debt_service or annual_debt_service == 0:
        return float("inf")
    return noi / annual_debt_service


# --------------------------------------------------
# Rent Estimation
# --------------------------------------------------

def estimate_annual_rent_from_units(
    units: int,
    avg_rent_per_unit: float,
) -> float:

    if not units or not avg_rent_per_unit:
        return 0.0

    return units * avg_rent_per_unit * 12


# --------------------------------------------------
# Full Rental Analysis Wrapper
# --------------------------------------------------

def analyze_rental(
    purchase_price: float,
    units: int,
    avg_rent_per_unit: float,
    expense_ratio: float = 0.35,
    vacancy_rate: float = 0.08,
    annual_debt_service: Optional[float] = None,
) -> Dict:
    """
    Returns structured rental analysis:

    {
        annual_rent,
        noi,
        cap_rate,
        dscr
    }
    """

    annual_rent = estimate_annual_rent_from_units(
        units,
        avg_rent_per_unit,
    )

    noi = compute_noi(
        annual_rent,
        expense_ratio=expense_ratio,
        vacancy_rate=vacancy_rate,
    )

    cap = cap_rate(noi, purchase_price)

    debt_ratio = None
    if annual_debt_service is not None:
        debt_ratio = dscr(noi, annual_debt_service)

    return {
        "annual_rent": annual_rent,
        "noi": noi,
        "cap_rate": cap,
        "dscr": debt_ratio,
    }