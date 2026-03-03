"""
ATTOM Sales & Listings Provider Adapter

Uses ATTOM Property API production gateway:
https://api.gateway.attomdata.com/propertyapi/v1.0.0

Requires:
    PROPERTY_API_KEY in environment

This adapter pulls ACTIVE sale listings via:
    /sale/snapshot

Returns canonical listing dictionaries for normalization.
"""

import os
import logging
import requests
from typing import List, Dict, Optional

logger = logging.getLogger(__name__)


class ATTOMProvider:
    def __init__(self, api_key: Optional[str] = None, base: Optional[str] = None):
        self.api_key = api_key or os.getenv("PROPERTY_API_KEY")
        self.base = base or os.getenv(
            "PROPERTY_API_URL",
            "https://api.gateway.attomdata.com/propertyapi/v1.0.0",
        )

        if not self.api_key:
            raise ValueError("PROPERTY_API_KEY not set")
        
        print(f"[DEBUG] ATTOMProvider initialized with base: {self.base}")
        print(f"[DEBUG] API Key loaded: {self.api_key[:10]}..." if self.api_key else "[DEBUG] No API key")

    # --------------------------------------------------
    # Internal Helpers
    # --------------------------------------------------

    def _extract_items(self, resp_json: Dict) -> List[Dict]:
        """
        ATTOM responses can have properties at top-level 'property' key
        or nested under response.result.package.item
        """
        try:
            # Try top-level 'property' key first (most common for /sale/snapshot)
            items = resp_json.get("property")
            if isinstance(items, list) and items:
                print(f"[DEBUG] Found items under top-level 'property' key")
                return items
            
            # Fallback to nested structure
            response = resp_json.get("response", resp_json)
            result = response.get("result", {})
            package = result.get("package", {})
            items = package.get("item", [])

            if isinstance(items, list):
                print(f"[DEBUG] Found items under response.result.package.item")
                return items

            return []
        except Exception as e:
            print(f"[DEBUG] Error extracting items: {e}")
            return []

    def _safe_float(self, value):
        try:
            return float(value)
        except Exception:
            return None

    def _safe_int(self, value, default=None):
        try:
            return int(value)
        except Exception:
            return default

    def _map_listing(self, p: Dict, zip_code: str) -> Optional[Dict]:
        """
        Maps ATTOM listing object → canonical listing dict
        """

        try:
            identifier = (
                p.get("identifier", {}).get("attomId")
                or p.get("attomId")
                or p.get("id")
            )

            address = (
                p.get("address", {}).get("oneLine")
                or p.get("address", {}).get("formatted")
                or p.get("address")
            )

            # Price can be nested under sale.amount.saleamt or at multiple levels
            price = (
                p.get("sale", {}).get("amount", {}).get("saleamt")
                or p.get("sale", {}).get("amount")
                or p.get("saleAmt")
                or p.get("listPrice")
            )

            # Building size is under building.size.universalsize (lowercase)
            sqft = (
                p.get("building", {}).get("size", {}).get("universalsize")
                or p.get("building", {}).get("size", {}).get("universalSize")
                or p.get("buildingSize")
                or p.get("sqft")
            )

            # Units may not be available in /sale/snapshot endpoint; default to 1
            units = (
                p.get("building", {}).get("units")
                or p.get("units")
                or 1
            )

            dom = (
                p.get("listing", {}).get("daysOnMarket")
                or p.get("dom")
            )

            year_built = (
                p.get("summary", {}).get("yearbuilt")  # lowercase 'yearbuilt'
                or p.get("summary", {}).get("yearBuilt")
                or p.get("yearBuilt")
            )

            price = self._safe_float(price)
            sqft = self._safe_float(sqft)
            units = self._safe_int(units, 1)

            if not identifier or not price or not sqft:
                return None

            return {
                "external_id": str(identifier),
                "address": address,
                "zip_code": str(zip_code),
                "price": price,
                "sqft": sqft,
                "units": units,
                "dom": self._safe_int(dom),
                "built_year": self._safe_int(year_built),
                "raw": p,
            }

        except Exception:
            return None

    # --------------------------------------------------
    # Public API
    # --------------------------------------------------

    def fetch_listings(
        self,
        zip_codes: List[str],
        min_price: int,
        max_price: int,
        property_type: Optional[str] = None,
    ) -> List[Dict]:
        print(f"\n[DEBUG] fetch_listings called with ZIPs: {zip_codes}, price range: ${min_price}-${max_price}")

        session = requests.Session()
        headers = {
            "Accept": "application/json",
            "APIKey": self.api_key,
        }

        results: List[Dict] = []
        print(f"[DEBUG] Using headers: {headers}")

        for z in zip_codes:
            try:
                params = {
                    "postalcode": z,
                    "pageSize": 100,
                    "page": 1,
                }

                url = f"{self.base}/sale/snapshot"
                print(f"\n[DEBUG] Requesting ZIP {z} with URL: {url}")
                print(f"[DEBUG] Params: {params}")

                resp = session.get(
                    url,
                    params=params,
                    headers=headers,
                    timeout=20,
                )
                
                print(f"[DEBUG] Response status: {resp.status_code}")
                print(f"[DEBUG] Response headers: {resp.headers}")

                resp.raise_for_status()
                data = resp.json()
                print(f"[DEBUG] Raw response (first 500 chars): {str(data)[0:500]}")

                items = self._extract_items(data)

                print(f"[DEBUG] Extracted {len(items)} items from response")
                logger.info("ATTOM returned %s records for ZIP %s", len(items), z)

                for p in items:
                    mapped = self._map_listing(p, z)
                    if not mapped:
                        print(f"[DEBUG] Failed to map listing: {p.get('id', 'unknown')}")
                        continue
                    
                    print(f"[DEBUG] Mapped listing {mapped['external_id']}: price=${mapped['price']}, sqft={mapped['sqft']}, units={mapped['units']}")

                    # Price bounds
                    if mapped["price"] < min_price or mapped["price"] > max_price:
                        print(f"[DEBUG]   ✗ Price ${mapped['price']} outside range ${min_price}-${max_price}")
                        continue

                    # Note: units may default to 1 if not in /sale/snapshot data
                    # Adjust filter if needed or remove this check
                    # if mapped["units"] not in (2, 3):
                    #     print(f"[DEBUG]   ✗ Units {mapped['units']} not in (2,3)")
                    #     continue

                    # Filter junk square footage (only if sqft is present)
                    if mapped["sqft"] and mapped["sqft"] < 1000:
                        print(f"[DEBUG]   ✗ Sqft {mapped['sqft']} < 1000")
                        continue

                    print(f"[DEBUG]   ✓ PASS all filters, adding to results")
                    results.append(mapped)

            except Exception as e:
                print(f"[DEBUG] ERROR fetching ZIP {z}: {type(e).__name__}: {str(e)}")
                logger.exception(
                    "ATTOM fetch failed for ZIP %s: %s",
                    z,
                    str(e),
                )

        print(f"\n[DEBUG] Final results: {len(results)} listings matched all filters\n")
        return results