"""
Investor-grade WhatsApp alerting via Twilio.
"""

import logging
from typing import Dict, Optional
from twilio.rest import Client

from .config import (
    TWILIO_ACCOUNT_SID,
    TWILIO_AUTH_TOKEN,
    TWILIO_WHATSAPP_NUMBER,
    YOUR_WHATSAPP_NUMBER,
)

logger = logging.getLogger(__name__)


# --------------------------------------------------
# Twilio Client (lazy init)
# --------------------------------------------------

_client: Optional[Client] = None


def _get_client() -> Optional[Client]:
    global _client

    if not (TWILIO_ACCOUNT_SID and TWILIO_AUTH_TOKEN):
        return None

    if _client is None:
        _client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)

    return _client


# --------------------------------------------------
# Formatting Helpers
# --------------------------------------------------

def _fmt_currency(value):
    try:
        return f"${value:,.0f}"
    except Exception:
        return str(value)


def _fmt_pct(value):
    try:
        return f"{value*100:.2f}%"
    except Exception:
        return str(value)


# --------------------------------------------------
# Main Alert Function
# --------------------------------------------------

def send_whatsapp_alert(
    listing: Dict,
    note: str,
    cap_rate: Optional[float] = None,
    flip_margin: Optional[float] = None,
    anomaly_z: Optional[float] = None,
) -> bool:

    if not (
        TWILIO_ACCOUNT_SID
        and TWILIO_AUTH_TOKEN
        and TWILIO_WHATSAPP_NUMBER
        and YOUR_WHATSAPP_NUMBER
    ):
        logger.warning("Twilio not fully configured; skipping send")
        return False

    client = _get_client()
    if not client:
        return False

    address = listing.get("address", "Unknown Address")
    price = listing.get("price")
    units = listing.get("units")
    ppsqft = listing.get("ppsqft")

    body_lines = [
        "🚨 OPPORTUNITY DETECTED",
        "",
        f"{address}",
        f"Price: {_fmt_currency(price)}",
    ]

    if units:
        body_lines.append(f"Units: {units}")

    if ppsqft:
        body_lines.append(f"PPSQFT: {_fmt_currency(ppsqft)}")

    if cap_rate is not None:
        body_lines.append(f"Cap Rate: {_fmt_pct(cap_rate)}")

    if flip_margin is not None:
        body_lines.append(f"Flip Margin: {_fmt_pct(flip_margin)}")

    if anomaly_z is not None:
        body_lines.append(f"PPSQFT Z-Score: {anomaly_z:.2f}")

    body_lines.append("")
    body_lines.append(f"Signal: {note}")

    body = "\n".join(body_lines)

    try:
        msg = client.messages.create(
            body=body,
            from_=f"whatsapp:{TWILIO_WHATSAPP_NUMBER}",
            to=f"whatsapp:{YOUR_WHATSAPP_NUMBER}",
        )

        logger.info("WhatsApp alert sent SID=%s", msg.sid)
        return True

    except Exception as e:
        logger.exception("Failed to send WhatsApp alert: %s", e)
        return False