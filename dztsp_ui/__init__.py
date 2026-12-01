"""Interactive dashboard package for the DzTSP laboratory."""

from .algorithms import ALGORITHM_SPECS, SPECS_BY_KEY
from .controller import DashboardController, UiStatus
from .dashboard import create_app

__all__ = [
    "ALGORITHM_SPECS",
    "DashboardController",
    "SPECS_BY_KEY",
    "UiStatus",
    "create_app",
]
