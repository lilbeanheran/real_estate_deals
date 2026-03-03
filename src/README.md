# src package — Core Modules

The `src` package contains all orchestration, data processing, and analytics logic for the Opportunity Hunter scanner.

## Module Breakdown

### Configuration & Setup

**`config.py`**
- Environment variable loader (via `python-dotenv`)
- Region/ZIP configuration (Seattle, Bay Area, etc.)
- Alert thresholds (cap rate, DSCR, flip margin)
- Database and Twilio credentials
- Property provider selector

**`db.py`**
- SQLAlchemy ORM models: `Listing`, `AlertSent`, `ZipBaseline`
- Database session management
- PostgreSQL integration
- Schema: listings with pricing, sqft, units; alerts tracking; ZIP-level statistics

### Data Fetching & Normalization

**`fetcher/`** — Pluggable property data providers
- **`provider.py`** — Abstract base and factory pattern
- **`attom_provider.py`** — ATTOM Property API adapter (sales/listings endpoint)
- **`estated_provider.py`** — Estated API adapter (property details)
- **`rent_provider.py`** — Rentcast adapter (rental comps & estimates)

**`normalizer.py`**
- Converts raw API responses to canonical listing schema
- Handles missing fields, type conversions, edge cases
- Outputs: `{external_id, address, zip_code, price, sqft, units, ppsqft, dom, built_year, ...}`

### Investment Analysis Models

**`rental_model.py`**
- `compute_noi(annual_rent, expenses)` — Net Operating Income
- `cap_rate(noi, purchase_price)` — Cap rate (NOI / price)
- `dscr(annual_rent, annual_debt_service, expenses)` — Debt Service Coverage Ratio
- `estimate_annual_rent_from_units(units, avg_rent_per_unit)` — Quick rent projection

Assumptions:
- 8% vacancy/concession factor (0.92 multiplier)
- Example: $1,500/unit/month for multi-family

**`flip_model.py`**
- `renovation_estimate(built_year, sqft)` — Estimate reno costs
  - Pre-1980: $65/sqft (conservative)
  - 1980+: $45/sqft
- `flip_margin(purchase_price, arv, reno, closing_costs)` — Profit margin %
  - Total outlay: purchase + reno + closing
  - Margin: (ARV - outlay) / outlay

### Anomaly Detection

**`anomaly.py`**
- `z_score(value, mean, std)` — Standardized deviation from mean
- `is_mispriced(ppsqft, zip_median, zip_std, cap_rate, zip_median_cap)` — Flags
  - Triggers if: **Z(ppsqft) < -2.0** AND **cap > local median**
  - Detects statistical outliers with strong fundamentals

### Alerting

**`alerting.py`**
- `send_whatsapp_alert(listing, note)` — Twilio WhatsApp sender
- Constructs message with address, price, cap rate, flip margin, anomaly flag
- Returns success/failure status

Messages look like:
```
🔥 OPPORTUNITY
📍 937 N 84th St, Seattle, WA 98103
💰 $450,000  |  1,200 sqft
📊 Cap: 5.8%  |  Flip Margin: 22%
📋 Note: cap=0.058 | flip_margin=0.22 | anomaly=false
```

### Main Orchestration

**`scanner.py`** — Production pipeline

Core flow:
1. **Fetch:** Get listings from provider (ZIP code ranges, price bounds)
2. **Normalize:** Convert to canonical schema
3. **Persist:** Save to DB (skip duplicates)
4. **Score:** Calculate rental cap rate & flip margin
5. **Anomaly Check:** Check vs. ZIP baseline
6. **Alert:** Send WhatsApp if thresholds met

Key functions:
- `run_scan(region)` — Entry point ("seattle" or "bayarea")
- `process_listing(session, listing_norm)` — Single listing pipeline
- `get_provider()` — Load from config

Alert triggers (any):
- Cap rate ≥ 5.2% (buy-and-hold)
- Flip margin > 18% (fix-and-flip)
- Anomaly detected (statistical mispricing)

### Additional Tools

**`openclaw_tool.py`**
- OpenClaw integration wrapper (e.g., API calls, data sync)
- Placeholder for external tool integration

---

## Usage Example

```python
from src.scanner import run_scan
import logging

logging.basicConfig(level=logging.INFO)

# Scan Seattle region
run_scan('seattle')

# Listings matching thresholds → WhatsApp alerts
```

Command-line:
```bash
python -m src.scanner seattle
```

---

## Testing

```bash
python -m unittest discover -v tests
```

Included:
- `tests/test_attom_provider.py` — Mock ATTOM API responses

---

## Environment Requirements

```bash
echo '.env' >> .gitignore

# .env
PROPERTY_PROVIDER=attom  # Options: attom, estated, rentcast

# API Keys for each provider (only needs one for your chosen provider)
PROPERTY_API_KEY=your_attom_api_key
ESTATED_API_KEY=your_estated_api_key
RENTCAST_API_KEY=your_rentcast_api_key

DATABASE_URL=postgresql://...
TWILIO_ACCOUNT_SID=...
TWILIO_AUTH_TOKEN=...
TWILIO_WHATSAPP_NUMBER=whatsapp:+...
YOUR_WHATSAPP_NUMBER=whatsapp:+...
PRICE_MIN=700000
PRICE_MAX=1500000
CAP_RATE_SEATTLE=0.052
FLIP_MARGIN_THRESHOLD=0.18
```

### Provider API Keys

**ATTOM** (`PROPERTY_API_KEY`)
- Sign up: [attomdata.com](https://www.attomdata.com/)
- Used for: Property sales, valuations, listings
- Endpoint: `https://api.gateway.attomdata.com/propertyapi/v1.0.0`

**Estated** (`ESTATED_API_KEY`)
- Sign up: [estated.com](https://www.estated.com/)
- Used for: Comprehensive property details
- Endpoint: `https://api.estated.com/`

**Rentcast** (`RENTCAST_API_KEY`)
- Sign up: [rentcast.io](https://rentcast.io/)
- Used for: Rent estimates, rental comps
- Endpoint: `https://api.rentcast.io/v1/`
- Free tier available; great for validating assumed rents

---

## Design Notes

- **Modular Providers:** Easy to swap ATTOM for Estated, MLS, etc.
- **Canonical Schema:** Normalizer handles provider differences
- **Database Persistence:** Avoids duplicate alerts and tracks history
- **Z-Score Anomalies:** Detects market outliers statistically
- **Configurable Thresholds:** All criteria driven by environment

---

## Future Enhancements

- [ ] Machine learning price prediction (vs. heuristic ARV)
- [ ] Market segmentation (type, location, condition)
- [ ] Rent comp integrations (Zillow API, etc.)
- [ ] Scheduled runs (APScheduler, Airflow)
- [ ] Web dashboard (Flask, React)
