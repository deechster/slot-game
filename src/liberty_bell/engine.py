"""Pure game logic for the 1899 Liberty Bell slot machine (no terminal I/O)."""

import random
from dataclasses import dataclass

from liberty_bell.machine import (
    BET_COST_NICKELS,
    DEFAULT_STARTING_NICKELS,
    REELS,
    THREE_OF_A_KIND_PAYOUTS,
    TWO_HORSESHOES_OTHER_PAYOUT,
    TWO_HORSESHOES_STAR_PAYOUT,
    Symbol,
)


@dataclass(frozen=True)
class PayoutResult:
    """Winning combination name and payout value in nickels."""

    label: str
    nickels: int


@dataclass(frozen=True)
class SpinResult:
    """Outcome of a single pull of the three-reel machine."""

    stops: tuple[int, int, int]
    symbols: tuple[Symbol, Symbol, Symbol]
    payout: PayoutResult


def evaluate_payout(r1: Symbol, r2: Symbol, r3: Symbol) -> PayoutResult:
    """Evaluate a three-reel outcome against the 1899 Liberty Bell paytable."""
    if r1 == r2 == r3 and r1 in THREE_OF_A_KIND_PAYOUTS:
        payout = THREE_OF_A_KIND_PAYOUTS[r1]
        label = "3 Liberty Bells" if r1 is Symbol.BELL else f"3 {r1.value}s"
        return PayoutResult(label=label, nickels=payout)

    if r1 is Symbol.HORSESHOE and r2 is Symbol.HORSESHOE:
        if r3 is Symbol.STAR:
            return PayoutResult(
                label="2 Horseshoes + 1 Star",
                nickels=TWO_HORSESHOES_STAR_PAYOUT,
            )
        return PayoutResult(
            label="2 Horseshoes + Any Other Symbol",
            nickels=TWO_HORSESHOES_OTHER_PAYOUT,
        )

    return PayoutResult(label="No win", nickels=0)


def spin(rng: random.Random | None = None) -> SpinResult:
    """Spin all three reels once and evaluate the resulting payout."""
    generator = rng if rng is not None else random.Random()
    stops = (
        generator.randrange(len(REELS[0])),
        generator.randrange(len(REELS[1])),
        generator.randrange(len(REELS[2])),
    )
    symbols = (
        REELS[0][stops[0]],
        REELS[1][stops[1]],
        REELS[2][stops[2]],
    )
    payout = evaluate_payout(*symbols)
    return SpinResult(stops=stops, symbols=symbols, payout=payout)


class SlotSession:
    """Track bankroll and session statistics across pulls without doing I/O."""

    def __init__(self, starting_nickels: int = DEFAULT_STARTING_NICKELS) -> None:
        if starting_nickels < 0:
            raise ValueError("starting_nickels cannot be negative")
        self.starting_nickels = starting_nickels
        self.balance_nickels = starting_nickels
        self.spins_played = 0
        self.winning_spins = 0
        self.total_wagered_nickels = 0
        self.total_won_nickels = 0
        self.peak_balance_nickels = starting_nickels
        self.peak_balance_spin = 0
        self.current_winning_streak = 0
        self.longest_winning_streak = 0
        self.current_losing_streak = 0
        self.longest_losing_streak = 0
        self.biggest_win_nickels = 0
        self.biggest_win_label = ""
        self.biggest_win_spin = 0
        self.balance_history: list[int] = [starting_nickels]

    @property
    def net_nickels(self) -> int:
        """Net gain or loss for the session in nickels."""
        return self.balance_nickels - self.starting_nickels

    @property
    def house_take_nickels(self) -> int:
        """Actual amount retained by the house in nickels."""
        return self.total_wagered_nickels - self.total_won_nickels

    @property
    def session_rtp(self) -> float | None:
        """Actual return to player for this session, or None if no spins played."""
        if self.total_wagered_nickels == 0:
            return None
        return self.total_won_nickels / self.total_wagered_nickels

    @property
    def hit_frequency(self) -> float | None:
        """Actual winning-spin rate for this session, or None if no spins played."""
        if self.spins_played == 0:
            return None
        return self.winning_spins / self.spins_played

    @property
    def turnover_multiple(self) -> float | None:
        """Ratio of total wagered to starting stake, or None if stake is 0."""
        if self.starting_nickels == 0:
            return None
        return self.total_wagered_nickels / self.starting_nickels

    def can_spin(self) -> bool:
        """Return True if the balance covers a single bet."""
        return self.balance_nickels >= BET_COST_NICKELS

    def pull(self, rng: random.Random | None = None) -> SpinResult:
        """Place a bet, spin the reels, credit any payout, and return the result."""
        if not self.can_spin():
            raise ValueError(
                f"Insufficient balance: need at least {BET_COST_NICKELS} nickel "
                f"to spin (have {self.balance_nickels})"
            )
        self.balance_nickels -= BET_COST_NICKELS
        self.total_wagered_nickels += BET_COST_NICKELS
        self.spins_played += 1

        result = spin(rng)
        payout = result.payout
        self.balance_nickels += payout.nickels
        self.total_won_nickels += payout.nickels
        self.balance_history.append(self.balance_nickels)

        if payout.nickels > 0:
            self.winning_spins += 1
            self.current_winning_streak += 1
            self.current_losing_streak = 0
            if self.current_winning_streak > self.longest_winning_streak:
                self.longest_winning_streak = self.current_winning_streak
            if payout.nickels > self.biggest_win_nickels:
                self.biggest_win_nickels = payout.nickels
                self.biggest_win_label = payout.label
                self.biggest_win_spin = self.spins_played
        else:
            self.current_losing_streak += 1
            self.current_winning_streak = 0
            if self.current_losing_streak > self.longest_losing_streak:
                self.longest_losing_streak = self.current_losing_streak

        if self.balance_nickels > self.peak_balance_nickels:
            self.peak_balance_nickels = self.balance_nickels
            self.peak_balance_spin = self.spins_played

        return result
