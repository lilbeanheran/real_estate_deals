"""
Production Orchestrator:
fetch → normalize → persist → score → anomaly → alert
"""

import logging
from sqlalchemy.exc import IntegrityError

from .config import PROPERTY_PROVIDER, PRICE_MIN, PRICE_MAX, WATCH_ZIPS
from .fetcher.provider import provider_from_env
from .normalizer import normalize
from .rental_model import analyze_rental
from .fetcher.rent_provider import RentCastProvider
from .flip_model import analyze_flip
from .anomaly import is_mispriced
from .alerting import send_whatsapp_alert
from .db import get_session, Listing, AlertSent, ZipBaseline

logger = logging.getLogger(__name__)


# --------------------------------------------------
# Provider
# --------------------------------------------------

def get_provider():
    return provider_from_env()


# --------------------------------------------------
# Core Listing Processing
# --------------------------------------------------

def process_listing(session, listing_norm: dict):

    if not listing_norm:
        return

    external_id = listing_norm["external_id"]

    # --------------------------------------------------
    # Duplicate Check
    # --------------------------------------------------

    existing = session.query(Listing).filter_by(external_id=external_id).first()
    if existing:
        logger.debug("Skipping duplicate %s", external_id)
        return

    # --------------------------------------------------
    # Persist Listing
    # --------------------------------------------------

    l = Listing(**{
        k: listing_norm[k]
        for k in [
            "external_id",
            "address",
            "zip_code",
            "price",
            "sqft",
            "units",
            "ppsqft",
            "dom",
        ]
    })

    session.add(l)

    try:
        session.commit()
    except IntegrityError:
        session.rollback()
        return

    # --------------------------------------------------
    # Rental Model
    # --------------------------------------------------

    price = l.price
    sqft = l.sqft
    units = l.units or 1

    # Fetch rent per ZIP (cached)
    if l.zip_code not in rent_cache:
        rent_cache[l.zip_code] = rent_provider.estimate_rent_per_unit(l.zip_code)

    rent_per_unit = rent_cache[l.zip_code] or 1500  # fallback safety
    print(f"ZIP {l.zip_code} | Rent used: {rent_per_unit}")
    analysis = analyze_rental(
        purchase_price=l.price,
        units=l.units or 1,
        avg_rent_per_unit=rent_per_unit,
    )

    cap = analysis["cap_rate"]

    # --------------------------------------------------
    # Flip Model
    # --------------------------------------------------

    flip = analyze_flip(
        purchase_price=price,
        arv=price * 1.2,  # placeholder until comp engine
        sqft=sqft,
        built_year=None,
        tier="medium",
    )

    margin = flip["margin"]

    # --------------------------------------------------
    # ZIP Baseline
    # --------------------------------------------------

    baseline = session.query(ZipBaseline).filter_by(zip_code=l.zip_code).first()

    anomaly = False
    if baseline and l.ppsqft:
        anomaly = is_mispriced(
            l.ppsqft,
            baseline.median_ppsqft,
            baseline.std_ppsqft,
            cap,
            baseline.median_cap_rate,
        )

    # --------------------------------------------------
    # Alert Logic
    # --------------------------------------------------

    should_alert = (
        anomaly
        or (cap and cap >= 0.05)
        or (margin and margin > 0.18)
    )

    if not should_alert:
        return

    # Prevent duplicate alerts
    already = session.query(AlertSent).filter_by(listing_id=l.id).first()
    if already:
        return

    note = f"cap={cap:.3f} | flip_margin={margin:.2f} | anomaly={anomaly}"

    ok = send_whatsapp_alert(listing_norm, note)

    if ok:
        session.add(AlertSent(listing_id=l.id))
        session.commit()
        logger.info("Alert sent for %s", l.external_id)


# --------------------------------------------------
# Scanner Entry
# --------------------------------------------------

def run_scan(region: str = "seattle"):

    provider = get_provider()
    zips = WATCH_ZIPS.get(region, [])

    if not zips:
        logger.warning("No ZIP codes configured for region %s", region)
        return

    session = get_session()

    raw_listings = provider.fetch_listings(
        zip_codes=zips,
        min_price=PRICE_MIN,
        max_price=PRICE_MAX,
    )

    logger.info("Fetched %s raw listings", len(raw_listings))

    for raw in raw_listings:
        try:
            norm = normalize(raw)
            process_listing(session, norm)
        except Exception:
            logger.exception("Failed processing listing")

    session.close()


if __name__ == "__main__":
    rent_provider = RentCastProvider()
    rent_cache = {}
    logging.basicConfig(level=logging.INFO)
    run_scan("seattle")