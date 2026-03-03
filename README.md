# 🏘️ Opportunity Hunter

**Real-time multifamily property scanner** that automatically identifies underpriced investments and sends instant WhatsApp alerts.

Opportunity Hunter analyzes property data from licensed sources (ATTOM, Estated), scores each listing against rental and flip economics, detects statistical anomalies, and alerts you to deals that meet your investment criteria—all in seconds.

---

## Features

✅ **Multi-Source Data Integration** — Seamlessly fetch from ATTOM Property API, Estated, Rentcast, and other providers

✅ **Rental Economics Scoring** — Calculate NOI, cap rates, and DSCR for buy-and-hold analysis

✅ **Flip Analysis** — Estimate renovation costs, ARV, and profit margins for fix-and-flip deals

✅ **Anomaly Detection** — Z-score-based detection flags mispriced properties vs. local market baselines

✅ **Real-Time Alerts** — Sends WhatsApp notifications for deals matching your thresholds

✅ **Duplicate Prevention** — Tracks processed and alerted listings to avoid noise

✅ **Regional Configuration** — Watch multiple ZIP code regions (Seattle, Bay Area, etc.) simultaneously

---

## Quick Start

### Prerequisites

- Python 3.12+
- PostgreSQL database
- ATTOM API key (or other property data provider)
- Twilio account for WhatsApp alerts

### Setup

1. **Create virtual environment:**
   ```bash
   python3 -m venv real_estate
   source real_estate/bin/activate
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure environment (`.env`):**
   ```bash
   # Property Data Providers
   PROPERTY_PROVIDER=attom  # Options: attom, estated, rentcast
   PROPERTY_API_KEY=your_attom_api_key
   ESTATED_API_KEY=your_estated_api_key
   RENTCAST_API_KEY=your_rentcast_api_key
   
   # Database
   DATABASE_URL=postgresql://user:password@localhost/opportunity_hunter
   
   # Twilio WhatsApp
   TWILIO_ACCOUNT_SID=your_account_sid
   TWILIO_AUTH_TOKEN=your_auth_token
   TWILIO_WHATSAPP_NUMBER=whatsapp:+1234567890
   YOUR_WHATSAPP_NUMBER=whatsapp:+yourphone
   
   # Search Criteria
   PRICE_MIN=700000
   PRICE_MAX=1500000
   
   # Thresholds
   CAP_RATE_SEATTLE=0.052
   FLIP_MARGIN_THRESHOLD=0.18
   ```

4. **Initialize database:**
   ```bash
   python -m src.db  # Creates tables
   ```

### Run the Scanner

```bash
# Scan Seattle region
python -m src.scanner seattle

# Or Bay Area
python -m src.scanner bayarea
```

### Run Tests

```bash
python -m unittest discover -v tests
```

---

## Architecture

```
Fetch (ATTOM/Estated)
    ↓
Normalize (canonical schema)
    ↓
Persist (PostgreSQL)
    ↓
Score (rental + flip models)
    ↓
Detect Anomalies (Z-score vs. ZIP baseline)
    ↓
Alert (WhatsApp if thresholds met)
```

See [src/README.md](src/README.md) for detailed module documentation.

---

## Configuration

All settings live in `src/config.py` and are driven by environment variables:

- **Regions:** Define ZIP code lists for different markets
- **Thresholds:** Cap rate, DSCR, flip margin targets
- **Provider:** Switch between ATTOM, Estated, Rentcast, or other adapters
- **Database:** PostgreSQL connection string

### Provider Options

| Provider | API Key | Use Case | Data Type |
|----------|---------|----------|-----------|
| **ATTOM** | `PROPERTY_API_KEY` | Property sales, MLS listings, ownership | Sales history, valuations |
| **Estated** | `ESTATED_API_KEY` | Property details, property facts | Comprehensive property data |
| **Rentcast** | `RENTCAST_API_KEY` | Rental comps, rental estimates | Rent predictions, market rates |

**Rentcast API Details:**
- Provides AI-powered rent estimates for properties
- Returns median rentals, rental ranges by property type
- Great for validating assumed rents in cap rate calculations
- API Endpoint: `https://api.rentcast.io/v1/...`
- Requires free or paid API key from [rentcast.io](https://rentcast.io)

---

## Modules at a Glance

| Module | Role |
|--------|------|
| `scanner.py` | Main orchestrator (fetch → score → alert) |
| `fetcher/` | Property provider adapters |
| `normalizer.py` | Converts raw API to canonical schema |
| `rental_model.py` | NOI, cap rate, DSCR calculations |
| `flip_model.py` | Renovation estimates, ARV, flip margin |
| `anomaly.py` | Z-score detection, mispricing flags |
| `alerting.py` | WhatsApp alert dispatcher |
| `db.py` | SQLAlchemy ORM, listing persistence |
| `config.py` | Environment and constants |

---

## Alert Logic

An alert is sent if **any** of these conditions is true:

1. **Rental Deal:** Cap rate ≥ 5.2% (configurable)
2. **Flip Deal:** Profit margin > 18% (configurable)
3. **Anomaly:** Z-score < -2.0 AND cap rate > market median (mispriced)

Duplicate alerts are prevented automatically.

---

## Development

- Unit tests: `tests/test_attom_provider.py`
- Debug logging included in provider fetchers
- Modular design allows easy provider swaps

---

## License

MIT
