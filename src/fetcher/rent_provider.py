"""
Rent estimation provider using RentCast API.
"""

import os
import requests
import logging
from typing import Optional

logger = logging.getLogger(__name__)


class RentCastProvider:

    def __init__(self):
        self.api_key = os.getenv("RENTCAST_API_KEY")
        self.base = "https://api.rentcast.io/v1/markets"

    def estimate_rent_per_unit(self, zip_code: str) -> Optional[float]:

        if not self.api_key:
            logger.warning("No RENTCAST_API_KEY configured")
            return None

        try:
            headers = {
                "X-Api-Key": self.api_key
            }

            params = {
                "zipCode": zip_code,
                "propertyType": "Single Family"
            }

            resp = requests.get(
                f"{self.base}/rent-estimate",
                headers=headers,
                params=params,
                timeout=15
            )

            resp.raise_for_status()
            data = resp.json()

            # Expected shape:
            # { "rent": 2350 }

            rent = data.get("rent")

            if rent:
                return float(rent)

        except Exception as e:
            logger.warning("RentCast failed for %s: %s", zip_code, e)

        return None