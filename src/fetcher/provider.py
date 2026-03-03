"""Provider adapters for licensed property APIs.

This file contains a BaseProvider and a DummyProvider. Replace DummyProvider
with an implementation for Estated/ATTOM or another licensed API.
"""
from abc import ABC, abstractmethod
from typing import List, Dict
import logging
import os

logger = logging.getLogger(__name__)


class BaseProvider(ABC):
    @abstractmethod
    def fetch_listings(self, zip_codes: List[str], min_price: int, max_price: int) -> List[Dict]:
        """Return list of raw listing dicts (provider-specific schema)."""


class DummyProvider(BaseProvider):
    def fetch_listings(self, zip_codes, min_price, max_price):
        logger.info('DummyProvider.fetch_listings called — replace with real provider')
        # Example empty response — real provider should return dicts with keys like:
        # external_id, address, zip_code, price, sqft, units, dom, built_year
        return []


# Lazy import provider adapters if available
try:
    from .estated_provider import EstatedProvider
except Exception:
    EstatedProvider = None

try:
    from .attom_provider import ATTOMProvider
except Exception:
    ATTOMProvider = None


def provider_from_env():
    # Select provider by env var PROPERTY_PROVIDER, else fallback behavior
    name = os.getenv('PROPERTY_PROVIDER', '').lower()
    key = os.getenv('PROPERTY_API_KEY')
    if name == 'attom' and ATTOMProvider:
        return ATTOMProvider(api_key=key)
    if name == 'estated' and EstatedProvider:
        return EstatedProvider(api_key=key)
    # If no explicit name, prefer ATTOM if available and key present
    if not name and key:
        if ATTOMProvider:
            return ATTOMProvider(api_key=key)
        if EstatedProvider:
            return EstatedProvider(api_key=key)
    return DummyProvider()
