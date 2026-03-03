from dotenv import load_dotenv
import os

load_dotenv()

# Twilio / messaging
TWILIO_ACCOUNT_SID = os.getenv('TWILIO_ACCOUNT_SID')
TWILIO_AUTH_TOKEN = os.getenv('TWILIO_AUTH_TOKEN')
TWILIO_WHATSAPP_NUMBER = os.getenv('TWILIO_WHATSAPP_NUMBER')
YOUR_WHATSAPP_NUMBER = os.getenv('YOUR_WHATSAPP_NUMBER')

# Database
DATABASE_URL = os.getenv('DATABASE_URL')

# Watch configuration
PRICE_MIN = int(os.getenv('PRICE_MIN', 700000))
PRICE_MAX = int(os.getenv('PRICE_MAX', 1500000))

SEATTLE_ZIPS = ["98103", "98117", "98115", "98052"]
BAYAREA_ZIPS = ["94112", "94601", "95116", "94087"]

WATCH_ZIPS = {'seattle': SEATTLE_ZIPS, 'bayarea': BAYAREA_ZIPS}

# Thresholds
CAP_RATE_SEATTLE = float(os.getenv('CAP_RATE_SEATTLE', 0.052))
CAP_RATE_BAY = float(os.getenv('CAP_RATE_BAY', 0.048))
DSCR_TARGET = float(os.getenv('DSCR_TARGET', 1.25))
FLIP_MARGIN_THRESHOLD = float(os.getenv('FLIP_MARGIN_THRESHOLD', 0.18))

# Provider selection
PROPERTY_PROVIDER = os.getenv('PROPERTY_PROVIDER', 'none')
