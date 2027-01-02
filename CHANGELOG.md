# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- `pyright` static type checking in development dependencies and GitHub Actions CI.
- `CHANGELOG.md` summarizing releases to date.

### Changed
- Updated `docs/design.md` to reflect `v0.2.0` and the planned `v0.3.0` (SQLite backend) and `v0.4.0` (Textual TUI) roadmap.

## [0.2.0] - 2027-01-01

### Added
- Extended `SlotSession` analytics tracking: `winning_spins`, `peak_balance_nickels`/`peak_balance_spin`, winning/losing streaks, `biggest_win_*`, `balance_history`, `house_take_nickels`, `session_rtp`, `hit_frequency`, and `turnover_multiple`.
- Expanded end-of-session CLI summary showing actual vs. expected RTP, house take, turnover multiple, estimated bankroll lifetime, and a balance sparkline (Unicode blocks with `--plain` ASCII fallback and downsampling past 40 spins).

### Changed
- Switched `liberty_bell.__version__` to read dynamically from package metadata via `importlib.metadata.version("liberty-bell")`.

### Fixed
- Avoided printing both `Exiting game.` and `Out of nickels` on a final-spin `Ctrl+C`.

## [0.1.1] - 2026-12-31

### Added
- GitHub Actions CI workflow running `ruff` and `pytest` across Python `3.12` and `3.14` (merged after `v0.1.0` commit).

### Changed
- Updated `README.md` *Getting Started* and *The Why* sections, and formatted `cli.py`.

## [0.1.0] - 2026-12-31

### Added
- Core 1899 Liberty Bell machine constants and paytable (`machine.py`).
- Pure simulation engine (`engine.py`) with `spin()`, `evaluate_payout()`, and `SlotSession`.
- Exact 1,000-stop combinatorial analysis and Monte Carlo simulation (`analysis.py`).
- Interactive CLI (`cli.py`) with `--analyze`, `--simulate`, `--seed`, `--stake`, `--no-delay`, and strict ASCII `--plain` mode.
- Exhaustive `pytest` test suite and Unicode encoding / `Ctrl+C` safety fixes.
