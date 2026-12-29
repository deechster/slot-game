# Design Document: Charles Fey's 1899 Liberty Bell Slot Machine

## Project Overview

This document outlines the architecture, mathematical specification, and implementation roadmap for a Python simulation of **Charles Fey's 1899 Liberty Bell** slot machine.

The simulator uses **zero runtime dependencies** (Python standard library only). Development tools (`pytest`, `ruff`) are managed with `uv`.

---

## 1. Historical Mathematics & Symbol Distribution

### Asymmetrical Reel Configuration (10 Stops per Reel)

Each reel has 10 equally likely stops. To reproduce the exact odds documented in `README.md`, define explicit reel strips:

- **Reel 1:** 1 Bell, 1 Heart, 1 Diamond, 2 Spades, 5 Horseshoes
- **Reel 2:** 1 Bell, 1 Heart, 1 Diamond, 2 Spades, 5 Horseshoes
- **Reel 3:** 2 Bells, 1 Heart, 3 Diamonds, 2 Spades, 2 Stars

```python
REEL_1 = (
    "Bell",
    "Heart",
    "Diamond",
    "Spade",
    "Spade",
    "Horseshoe",
    "Horseshoe",
    "Horseshoe",
    "Horseshoe",
    "Horseshoe",
)
REEL_2 = (
    "Bell",
    "Heart",
    "Diamond",
    "Spade",
    "Spade",
    "Horseshoe",
    "Horseshoe",
    "Horseshoe",
    "Horseshoe",
    "Horseshoe",
)
REEL_3 = (
    "Bell",
    "Bell",
    "Heart",
    "Diamond",
    "Diamond",
    "Diamond",
    "Spade",
    "Spade",
    "Star",
    "Star",
)
```

### Exact Probability & Paytable Specification

- **Bet size:** 1 nickel (5¢) per spin
- **Default starting stake:** 20 nickels ($1.00)
- **Total combination space:** $10 \times 10 \times 10 = 1{,}000$ outcomes
- **Overall hit frequency:** $26.4\%$ (264 wins per 1,000 spins; 1 win per 3.79 spins)
- **Return to player (RTP):** $75.6\%$ (house edge: $24.4\%$)

| Winning Event | Symbol Combination | Payout (Nickels) | Probability | Expected Wins / 1,000 Spins |
| :--- | :--- | :---: | :---: | :---: |
| **Jackpot** | 3 × Bell | 20 | $2/1{,}000 = 0.002$ | 2 |
| **2nd Prize** | 3 × Heart | 16 | $1/1{,}000 = 0.001$ | 1 |
| **3rd Prize** | 3 × Diamond | 12 | $3/1{,}000 = 0.003$ | 3 |
| **4th Prize** | 3 × Spade | 8 | $8/1{,}000 = 0.008$ | 8 |
| **5th Prize** | 2 × Horseshoe (Reels 1 & 2) + 1 Star | 4 | $50/1{,}000 = 0.050$ | 50 |
| **6th Prize** | 2 × Horseshoe (Reels 1 & 2) + Any Other Symbol | 2 | $200/1{,}000 = 0.200$ | 200 |

---

## 2. Package Architecture (`src/` Layout)

Game logic is intentionally separated from terminal I/O so the core engine and math analysis can be tested deterministically without mocking `input()` or `print()`.

```text
src/liberty_bell/
├── __init__.py    # Package metadata and public exports
├── __main__.py    # Entry point for `python -m liberty_bell`
├── py.typed       # PEP 561 type-hint marker
├── machine.py     # Symbols, explicit 10-stop reel strips, payout table constants
├── engine.py      # spin(), evaluate_payout(), pure game logic (no I/O)
├── analysis.py    # Exact 1,000-stop combinatorics & Monte Carlo simulation
└── cli.py         # argparse flags & interactive terminal UI
```

---

## 3. Implementation Roadmap

### Phase 1: Project Foundation
- [x] Set up `.gitignore`, `pyproject.toml`, `uv` environment, and `src/liberty_bell/` scaffold
- [x] Add `docs/design.md`

### Phase 2: Core Machine & Payout Engine
- [x] Implement explicit 10-stop reel strips and payout rules in `machine.py`
- [x] Implement `spin()` (supporting seeded `random.Random`) and `evaluate_payout(r1, r2, r3)` in `engine.py`
- [x] Add exhaustive `pytest` tests verifying all 1,000 stop combinations match the paytable

### Phase 3: Exact Odds & Simulation Analysis
- [ ] Implement exact combinatorial analysis (`itertools.product`) in `analysis.py`
- [ ] Implement Monte Carlo simulation runner with optional seed for reproducible runs
- [ ] Add `pytest` tests confirming exact RTP ($75.6\%$), hit frequency ($26.4\%$), and payout totals (756 nickels / 3,780¢)

### Phase 4: Command-Line Interface
- [ ] Implement interactive walk-up play (20-nickel stake, 1-nickel bet, Enter/Space to spin, `Q` to quit, session win/loss summary)
- [ ] Add `--analyze` and `--simulate N` (plus optional `--seed`) flags with `argparse`
- [ ] Wire `liberty_bell.__main__` and a `[project.scripts]` console entry point

### Phase 5: Open-Source Polish
- [ ] Add GitHub Actions CI workflow (`.github/workflows/ci.yml`) running `ruff` and `pytest`
- [ ] Update `README.md` *Getting Started* with usage examples
- [ ] Tag `v0.1.0` release
