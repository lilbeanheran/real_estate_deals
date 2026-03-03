"""
Normalize canonical provider listing dict → validated DB-ready schema
"""

from typing import Dict, Optional


def _safe_float(value) -> Optional[float]:
    try:
        return float(value)
    except Exception:
        return None


def _safe_int(value) -> Optional[int]:
    try:
        return int(value)
    except Exception:
        return None


def normalize(raw: Dict) -> Optional[Dict]:
    """
    Expects canonical dict from provider:

    {
        external_id,
        address,
        zip_code,
        price,
        sqft,
        units,
        dom,
        built_year,
        raw
    }

    Returns validated dict ready for DB insert.
    """

    if not raw:
        return None

    external_id = raw.get("external_id")
    price = _safe_float(raw.get("price"))
    sqft = _safe_float(raw.get("sqft"))
    units = _safe_int(raw.get("units"))
    dom = _safe_int(raw.get("dom"))

    if not external_id or not price or not sqft:
        return None

    # Compute price per sqft
    ppsqft = None
    if sqft > 0:
        ppsqft = price / sqft

    return {
        "external_id": str(external_id),
        "address": raw.get("address"),
        "zip_code": str(raw.get("zip_code")),
        "price": price,
        "sqft": sqft,
        "units": units,
        "ppsqft": ppsqft,
        "dom": dom,
        "raw": raw.get("raw"),
    }