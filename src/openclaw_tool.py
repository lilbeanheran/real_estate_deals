"""OpenClaw tool wrapper to expose `run_opportunity_scan`.

OpenClaw can be wired to call `run_opportunity_scan` which triggers the scanner.
"""
import logging
from .scanner import run_scan

logger = logging.getLogger(__name__)


def run_opportunity_scan(region: str = 'seattle') -> str:
    try:
        run_scan(region)
        return f'Opportunity scan for {region} completed.'
    except Exception as e:
        logger.exception('OpenClaw run_opportunity_scan failed: %s', e)
        return f'Opportunity scan for {region} failed: {e}'
