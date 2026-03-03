"""Estated provider adapter.

This adapter calls Estated (or other provider compatible with the same params)
using `PROPERTY_API_KEY` from the environment. It attempts to be tolerant of
different response shapes — the normalizer will handle final canonical mapping.

Notes:
- Estated's public listing endpoints and response keys may vary; inspect the
  provider's API docs and adjust parsing fields as needed.
"""
import os
import requests
import logging
from typing import List, Dict

logger = logging.getLogger(__name__)


class EstatedProvider:
    def __init__(self, api_key: str = None):
        self.api_key = api_key or os.getenv('PROPERTY_API_KEY')
        # Default Estated v4 base (adjust if your account uses a different URL)
        self.base = os.getenv('PROPERTY_API_URL', 'https://apis.estated.com/v4')

    def _extract_list(self, resp_json: Dict) -> List[Dict]:
        # Estated responses may nest data under 'data' or 'properties' or 'results'
        for key in ('data', 'properties', 'results'):
            val = resp_json.get(key)
            if isinstance(val, list):
                return val
        # fallback: if root looks like a single property, return it as list
        if isinstance(resp_json, dict):
            return [resp_json]
        return []

    def fetch_listings(self, zip_codes: List[str], min_price: int, max_price: int) -> List[Dict]:
        if not self.api_key:
            logger.warning('EstatedProvider: no PROPERTY_API_KEY configured')
            return []

        out = []
        session = requests.Session()
        headers = {'Accept': 'application/json'}

        for z in zip_codes:
            params = {
                'api_key': self.api_key,
                'postal_code': z,
                'per_page': 50,
            }
            try:
                url = f"{self.base}/property"
                r = session.get(url, params=params, headers=headers, timeout=15)
                r.raise_for_status()
                j = r.json()
                candidates = self._extract_list(j)
                for p in candidates:
                    # Attempt to map common keys to a provider-agnostic shape
                    price = None
                    sqft = None
                    try:
                        # Estated may include 'improvements' -> 'building_area'
                        price = p.get('sale', {}).get('price') or p.get('valuation', {}).get('value') or p.get('listed_price') or p.get('price')
                        sqft = p.get('improvements', {}).get('building_area') or p.get('building_sqft') or p.get('sqft')
                    except Exception:
                        pass

                    mapped = {
                        'external_id': p.get('id') or p.get('fips') or p.get('property_id') or p.get('apn'),
                        'address': p.get('address') or p.get('full_address') or p.get('formatted_address'),
                        'zip_code': p.get('postal_code') or p.get('zip') or z,
                        'price': price,
                        'sqft': sqft,
                        'units': p.get('units') or p.get('number_of_units') or 1,
                        'days_on_market': p.get('dom') or p.get('days_on_market') or None,
                        'built_year': p.get('built_year') or p.get('year_built') or None,
                        'raw': p,
                    }
                    # Basic price filter
                    try:
                        if mapped['price'] is None:
                            continue
                        if float(mapped['price']) < min_price or float(mapped['price']) > max_price:
                            continue
                    except Exception:
                        continue

                    out.append(mapped)
            except Exception as e:
                logger.exception('EstatedProvider fetch failed for zip %s: %s', z, e)

        return out
