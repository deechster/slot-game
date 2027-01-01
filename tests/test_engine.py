"""Unit and exhaustive combinatorial tests for the Liberty Bell engine."""

import random
from collections import Counter
from itertools import product

import pytest

from liberty_bell import (
    BET_COST_NICKELS,
    NICKEL_VALUE_CENTS,
    REEL_1,
    REEL_2,
    REEL_3,
    REELS,
    SlotSession,
    Symbol,
    evaluate_payout,
    spin,
)


def test_reel_lengths_and_symbol_counts() -> None:
    """Each reel has 10 stops with the exact historical symbol counts."""
    assert [len(reel) for reel in REELS] == [10, 10, 10]

    assert Counter(REEL_1) == Counter(
        {
            Symbol.BELL: 1,
            Symbol.HEART: 1,
            Symbol.DIAMOND: 1,
            Symbol.SPADE: 2,
            Symbol.HORSESHOE: 5,
        }
    )
    assert Counter(REEL_2) == Counter(REEL_1)
    assert Counter(REEL_3) == Counter(
        {
            Symbol.BELL: 2,
            Symbol.HEART: 1,
            Symbol.DIAMOND: 3,
            Symbol.SPADE: 2,
            Symbol.STAR: 2,
        }
    )


@pytest.mark.parametrize(
    ("r1", "r2", "r3", "expected_label", "expected_nickels"),
    [
        (Symbol.BELL, Symbol.BELL, Symbol.BELL, "3 Liberty Bells", 20),
        (Symbol.HEART, Symbol.HEART, Symbol.HEART, "3 Hearts", 16),
        (Symbol.DIAMOND, Symbol.DIAMOND, Symbol.DIAMOND, "3 Diamonds", 12),
        (Symbol.SPADE, Symbol.SPADE, Symbol.SPADE, "3 Spades", 8),
        (
            Symbol.HORSESHOE,
            Symbol.HORSESHOE,
            Symbol.STAR,
            "2 Horseshoes + 1 Star",
            4,
        ),
        (
            Symbol.HORSESHOE,
            Symbol.HORSESHOE,
            Symbol.BELL,
            "2 Horseshoes + Any Other Symbol",
            2,
        ),
        (Symbol.BELL, Symbol.BELL, Symbol.HEART, "No win", 0),
        (Symbol.HORSESHOE, Symbol.BELL, Symbol.STAR, "No win", 0),
        (Symbol.BELL, Symbol.HORSESHOE, Symbol.HORSESHOE, "No win", 0),
    ],
)
def test_evaluate_payout(
    r1: Symbol,
    r2: Symbol,
    r3: Symbol,
    expected_label: str,
    expected_nickels: int,
) -> None:
    """Direct payout checks for all six winning rules and losing spins."""
    result = evaluate_payout(r1, r2, r3)
    assert result.label == expected_label
    assert result.nickels == expected_nickels


def test_exhaustive_1000_combinations_match_readme() -> None:
    """Every figure matches README.md across all 1,000 stop combinations."""
    outcomes = [evaluate_payout(r1, r2, r3) for r1, r2, r3 in product(*REELS)]
    assert len(outcomes) == 1000

    counts = Counter(outcome.label for outcome in outcomes)
    assert counts == {
        "3 Liberty Bells": 2,
        "3 Hearts": 1,
        "3 Diamonds": 3,
        "3 Spades": 8,
        "2 Horseshoes + 1 Star": 50,
        "2 Horseshoes + Any Other Symbol": 200,
        "No win": 736,
    }

    winning_spins = sum(1 for outcome in outcomes if outcome.nickels > 0)
    total_payout_nickels = sum(outcome.nickels for outcome in outcomes)
    total_payout_cents = total_payout_nickels * NICKEL_VALUE_CENTS
    total_wagered_cents = len(outcomes) * BET_COST_NICKELS * NICKEL_VALUE_CENTS
    rtp = total_payout_cents / total_wagered_cents

    assert winning_spins == 264
    assert total_payout_nickels == 756
    assert total_payout_cents == 3780
    assert total_wagered_cents == 5000
    assert rtp == pytest.approx(0.756)
    assert 1.0 - rtp == pytest.approx(0.244)


def test_spin_is_deterministic_with_seed() -> None:
    """Passing identically seeded Random instances reproduces the exact spin."""
    first = spin(random.Random(42))
    second = spin(random.Random(42))
    assert first == second

    for reel, stop, symbol in zip(REELS, first.stops, first.symbols, strict=True):
        assert 0 <= stop < len(reel)
        assert reel[stop] is symbol


def test_slot_session_tracks_balance_and_stats() -> None:
    """SlotSession deducts bets, credits payouts, and updates summary totals."""
    session = SlotSession(starting_nickels=5)
    rng = random.Random(7)

    result = session.pull(rng)
    assert session.spins_played == 1
    assert session.total_wagered_nickels == 1
    assert session.total_won_nickels == result.payout.nickels
    assert session.balance_nickels == 5 - 1 + result.payout.nickels
    assert session.net_nickels == result.payout.nickels - 1


def test_slot_session_rejects_negative_start_and_broke_pull() -> None:
    """Invalid session construction or pulling with 0 nickels raises ValueError."""
    with pytest.raises(ValueError, match="negative"):
        SlotSession(starting_nickels=-1)

    empty = SlotSession(starting_nickels=0)
    assert not empty.can_spin()
    assert empty.session_rtp is None
    assert empty.hit_frequency is None
    assert empty.turnover_multiple is None
    with pytest.raises(ValueError, match="Insufficient balance"):
        empty.pull()


def test_slot_session_tracks_extended_analytics() -> None:
    """SlotSession tracks streaks, peak balance, biggest win, and history."""
    session = SlotSession(starting_nickels=20)
    rng = random.Random(42)

    results = [session.pull(rng) for _ in range(15)]
    expected_wins = sum(1 for r in results if r.payout.nickels > 0)
    expected_won = sum(r.payout.nickels for r in results)

    assert session.winning_spins == expected_wins
    assert session.total_won_nickels == expected_won
    assert session.house_take_nickels == 15 - expected_won
    assert session.session_rtp == pytest.approx(expected_won / 15)
    assert session.hit_frequency == pytest.approx(expected_wins / 15)
    assert session.turnover_multiple == pytest.approx(15 / 20)
    assert len(session.balance_history) == 16
    assert session.balance_history[0] == 20
    assert session.balance_history[-1] == session.balance_nickels
    assert session.peak_balance_nickels == max(session.balance_history)
    assert session.peak_balance_nickels >= 20
    assert session.longest_losing_streak >= session.current_losing_streak
    assert session.longest_winning_streak >= session.current_winning_streak
    if expected_wins > 0:
        assert session.biggest_win_nickels == max(r.payout.nickels for r in results)
        assert session.biggest_win_spin >= 1
        assert session.biggest_win_label != ""
    else:
        assert session.biggest_win_nickels == 0
        assert session.biggest_win_spin == 0
