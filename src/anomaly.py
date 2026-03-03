"""
Anomaly detection utilities for pricing + cap rate deviation.

Uses z-score logic against ZIP baseline statistics.
"""

from typing import Optional, Dict


# --------------------------------------------------
# Core Z-Score
# --------------------------------------------------

def z_score(value: float, mean: float, std: float) -> Optional[float]:
    if value is None or mean is None or std in (None, 0):
        return None
    return (value - mean) / std


# --------------------------------------------------
# Mispricing Logic
# --------------------------------------------------

def evaluate_anomaly(
    ppsqft: float,
    zip_mean_ppsqft: float,
    zip_std_ppsqft: float,
    cap_rate: float,
    zip_mean_cap: float,
    ppsqft_threshold: float = -1.75,
    cap_threshold_boost: float = 0.005,
) -> Dict:
    """
    Returns structured anomaly evaluation:

    {
        "trigger": bool,
        "ppsqft_z": float,
        "cap_delta": float
    }
    """

    result = {
        "trigger": False,
        "ppsqft_z": None,
        "cap_delta": None,
    }

    # --------------------------------------------------
    # PPSQFT Anomaly
    # --------------------------------------------------

    z = z_score(ppsqft, zip_mean_ppsqft, zip_std_ppsqft)
    result["ppsqft_z"] = z

    # --------------------------------------------------
    # Cap Rate Strength
    # --------------------------------------------------

    if cap_rate is not None and zip_mean_cap is not None:
        cap_delta = cap_rate - zip_mean_cap
    else:
        cap_delta = None

    result["cap_delta"] = cap_delta

    # --------------------------------------------------
    # Trigger Logic
    # --------------------------------------------------

    underpriced = z is not None and z < ppsqft_threshold
    strong_cap = cap_delta is not None and cap_delta > cap_threshold_boost

    if underpriced and strong_cap:
        result["trigger"] = True

    return result


# --------------------------------------------------
# Backwards Compatibility Wrapper
# --------------------------------------------------

def is_mispriced(
    ppsqft: float,
    zip_mean_ppsqft: float,
    zip_std_ppsqft: float,
    cap_rate: float,
    zip_mean_cap: float,
) -> bool:

    result = evaluate_anomaly(
        ppsqft,
        zip_mean_ppsqft,
        zip_std_ppsqft,
        cap_rate,
        zip_mean_cap,
    )

    return result["trigger"]