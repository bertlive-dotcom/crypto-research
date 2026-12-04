"""AI CORE crypto market monitor (simulation-first, read-only)."""
from .config import DEFAULT_CONFIG, WATCHLIST
from .service import CryptoMonitorService

__all__ = ["DEFAULT_CONFIG", "WATCHLIST", "CryptoMonitorService"]
