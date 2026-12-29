"""Exact combinatorial math and Monte Carlo simulation for Liberty Bell."""

import math
import random
from collections import Counter
from dataclasses import dataclass
from itertools import product

from liberty_bell.engine import evaluate_payout, spin
from liberty_bell.machine import BET_COST_NICKELS, NICKEL_VALUE_CENTS, REELS


@dataclass(frozen=True)
class AnalysisSummary:
    """Summary statistics for either an exact enumeration or a simulation run."""

    total_spins: int
    winning_spins: int
    total_wagered_nickels: int
    total_won_nickels: int
    std_dev_nickels: float
    outcome_counts: dict[str, int]

    @property
    def total_wagered_cents(self) -> int:
        """Total amount wagered in cents."""
        return self.total_wagered_nickels * NICKEL_VALUE_CENTS

    @property
    def total_won_cents(self) -> int:
        """Total payout returned in cents."""
        return self.total_won_nickels * NICKEL_VALUE_CENTS

    @property
    def hit_frequency(self) -> float:
        """Fraction of spins that paid out more than zero nickels."""
        return self.winning_spins / self.total_spins

    @property
    def rtp(self) -> float:
        """Return to player (total won divided by total wagered)."""
        return self.total_won_nickels / self.total_wagered_nickels

    @property
    def house_edge(self) -> float:
        """Expected fraction retained by the machine (1 - RTP)."""
        return 1.0 - self.rtp

    @property
    def expected_value_nickels(self) -> float:
        """Average payout per spin in nickels."""
        return self.total_won_nickels / self.total_spins


def _build_summary(
    total_spins: int,
    winning_spins: int,
    total_won_nickels: int,
    sum_sq_nickels: int,
    counts: Counter[str],
) -> AnalysisSummary:
    mean = total_won_nickels / total_spins
    variance = max(0.0, (sum_sq_nickels / total_spins) - (mean * mean))
    return AnalysisSummary(
        total_spins=total_spins,
        winning_spins=winning_spins,
        total_wagered_nickels=total_spins * BET_COST_NICKELS,
        total_won_nickels=total_won_nickels,
        std_dev_nickels=math.sqrt(variance),
        outcome_counts=dict(counts),
    )


def exact_analysis() -> AnalysisSummary:
    """Enumerate all 1,000 reel stop combinations for exact machine statistics."""
    total_spins = 0
    winning_spins = 0
    total_won_nickels = 0
    sum_sq_nickels = 0
    counts: Counter[str] = Counter()

    for r1, r2, r3 in product(*REELS):
        payout = evaluate_payout(r1, r2, r3)
        total_spins += 1
        counts[payout.label] += 1
        if payout.nickels > 0:
            winning_spins += 1
            total_won_nickels += payout.nickels
            sum_sq_nickels += payout.nickels * payout.nickels

    return _build_summary(
        total_spins=total_spins,
        winning_spins=winning_spins,
        total_won_nickels=total_won_nickels,
        sum_sq_nickels=sum_sq_nickels,
        counts=counts,
    )


def simulate_spins(num_spins: int, seed: int | None = None) -> AnalysisSummary:
    """Run a Monte Carlo simulation of ``num_spins`` pulls."""
    if num_spins <= 0:
        raise ValueError("num_spins must be a positive integer")

    rng = random.Random(seed)
    winning_spins = 0
    total_won_nickels = 0
    sum_sq_nickels = 0
    counts: Counter[str] = Counter()

    for _ in range(num_spins):
        payout = spin(rng).payout
        counts[payout.label] += 1
        if payout.nickels > 0:
            winning_spins += 1
            total_won_nickels += payout.nickels
            sum_sq_nickels += payout.nickels * payout.nickels

    return _build_summary(
        total_spins=num_spins,
        winning_spins=winning_spins,
        total_won_nickels=total_won_nickels,
        sum_sq_nickels=sum_sq_nickels,
        counts=counts,
    )
