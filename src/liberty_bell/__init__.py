"""Charles Fey's 1899 Liberty Bell slot machine simulator."""

from importlib.metadata import version

from liberty_bell.analysis import AnalysisSummary, exact_analysis, simulate_spins
from liberty_bell.engine import (
    PayoutResult,
    SlotSession,
    SpinResult,
    evaluate_payout,
    spin,
)
from liberty_bell.machine import (
    BET_COST_NICKELS,
    DEFAULT_STARTING_NICKELS,
    NICKEL_VALUE_CENTS,
    REEL_1,
    REEL_2,
    REEL_3,
    REELS,
    SYMBOL_DISPLAY,
    Symbol,
)

__version__ = version("liberty-bell")

__all__ = [
    "AnalysisSummary",
    "BET_COST_NICKELS",
    "DEFAULT_STARTING_NICKELS",
    "NICKEL_VALUE_CENTS",
    "PayoutResult",
    "REEL_1",
    "REEL_2",
    "REEL_3",
    "REELS",
    "SYMBOL_DISPLAY",
    "SlotSession",
    "SpinResult",
    "Symbol",
    "__version__",
    "evaluate_payout",
    "exact_analysis",
    "simulate_spins",
    "spin",
]
