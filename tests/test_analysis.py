"""Tests for exact combinatorial analysis and Monte Carlo simulation."""

import math

import pytest

from liberty_bell import exact_analysis, simulate_spins


def test_exact_analysis_matches_readme_and_variance() -> None:
    """Exact enumeration matches all documented Liberty Bell statistics."""
    summary = exact_analysis()

    assert summary.total_spins == 1000
    assert summary.winning_spins == 264
    assert summary.total_wagered_nickels == 1000
    assert summary.total_won_nickels == 756
    assert summary.total_wagered_cents == 5000
    assert summary.total_won_cents == 3780
    assert summary.hit_frequency == pytest.approx(0.264)
    assert summary.rtp == pytest.approx(0.756)
    assert summary.house_edge == pytest.approx(0.244)
    assert summary.expected_value_nickels == pytest.approx(0.756)
    assert summary.std_dev_nickels == pytest.approx(math.sqrt(3.6 - 0.756**2))

    assert summary.outcome_counts == {
        "3 Liberty Bells": 2,
        "3 Hearts": 1,
        "3 Diamonds": 3,
        "3 Spades": 8,
        "2 Horseshoes + 1 Star": 50,
        "2 Horseshoes + Any Other Symbol": 200,
        "No win": 736,
    }


@pytest.mark.parametrize("bad_count", [0, -1, -100])
def test_simulate_spins_rejects_non_positive_count(bad_count: int) -> None:
    """simulate_spins raises ValueError when num_spins is not positive."""
    with pytest.raises(ValueError, match="positive integer"):
        simulate_spins(bad_count)


def test_simulate_spins_is_deterministic_with_seed() -> None:
    """Identical seeds produce identical simulation summaries."""
    first = simulate_spins(5000, seed=42)
    second = simulate_spins(5000, seed=42)
    assert first == second


def test_simulate_spins_converges_toward_exact_rtp() -> None:
    """A large seeded Monte Carlo run closely matches exact RTP and hit rate."""
    exact = exact_analysis()
    simulated = simulate_spins(50_000, seed=123)

    assert simulated.total_spins == 50_000
    assert sum(simulated.outcome_counts.values()) == 50_000
    assert simulated.rtp == pytest.approx(exact.rtp, abs=0.02)
    assert simulated.hit_frequency == pytest.approx(exact.hit_frequency, abs=0.01)
    assert simulated.std_dev_nickels == pytest.approx(exact.std_dev_nickels, abs=0.05)
