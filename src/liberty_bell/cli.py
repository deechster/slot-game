"""Command-line interface for the 1899 Liberty Bell slot machine simulator."""

import argparse
import random
import sys
import time
from collections.abc import Sequence

from liberty_bell.analysis import AnalysisSummary, exact_analysis, simulate_spins
from liberty_bell.engine import SlotSession
from liberty_bell.machine import (
    BET_COST_NICKELS,
    DEFAULT_STARTING_NICKELS,
    NICKEL_VALUE_CENTS,
    SYMBOL_DISPLAY,
    THREE_OF_A_KIND_PAYOUTS,
    Symbol,
)

TITLE_WIDTH = 62
OUTCOME_ORDER = (
    "3 Liberty Bells",
    "3 Hearts",
    "3 Diamonds",
    "3 Spades",
    "2 Horseshoes + 1 Star",
    "2 Horseshoes + Any Other Symbol",
    "No win",
)


def _format_symbol(symbol: Symbol, *, plain: bool) -> str:
    return symbol.value if plain else SYMBOL_DISPLAY[symbol]


def _format_dollars(nickels: int) -> str:
    return f"${(nickels * NICKEL_VALUE_CENTS) / 100:.2f}"


UNICODE_SPARK_CHARS = "▁▂▃▄▅▆▇█"
ASCII_SPARK_CHARS = "._-:=+*#"
SPARKLINE_MAX_WIDTH = 40


def _stdout_supports_unicode() -> bool:
    """Return True if sys.stdout can encode emojis, symbols, and sparklines."""
    encoding = getattr(sys.stdout, "encoding", None)
    if not encoding:
        return True
    sample = "".join(SYMBOL_DISPLAY.values()) + "¢—" + UNICODE_SPARK_CHARS
    try:
        sample.encode(encoding)
    except (LookupError, UnicodeEncodeError):
        return False
    return True


def _format_sparkline(
    values: Sequence[int],
    *,
    plain: bool = False,
    max_width: int = SPARKLINE_MAX_WIDTH,
) -> str:
    """Render a compact single-line balance chart."""
    if not values:
        return ""

    if len(values) > max_width:
        step = (len(values) - 1) / (max_width - 1)
        sampled = [values[round(i * step)] for i in range(max_width)]
    else:
        sampled = list(values)

    chars = ASCII_SPARK_CHARS if plain else UNICODE_SPARK_CHARS
    low = min(sampled)
    high = max(sampled)
    if high == low:
        return chars[len(chars) // 2] * len(sampled)

    span = high - low
    last_idx = len(chars) - 1
    return "".join(chars[round(((v - low) / span) * last_idx)] for v in sampled)


def _positive_int(raw: str) -> int:
    try:
        value = int(raw)
    except ValueError as exc:
        raise argparse.ArgumentTypeError(f"{raw!r} is not a positive integer") from exc
    if value <= 0:
        raise argparse.ArgumentTypeError("must be a positive integer")
    return value


def build_parser() -> argparse.ArgumentParser:
    """Build the command-line argument parser."""
    parser = argparse.ArgumentParser(
        prog="liberty-bell",
        description="Simulate Charles Fey's 1899 Liberty Bell slot machine.",
    )
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument(
        "--analyze",
        action="store_true",
        help="Print exact statistics across all 1,000 reel combinations.",
    )
    mode.add_argument(
        "--simulate",
        type=_positive_int,
        metavar="N",
        help="Run a Monte Carlo simulation of N spins and print statistics.",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=None,
        help="Optional RNG seed for reproducible simulations or gameplay.",
    )
    parser.add_argument(
        "--stake",
        type=_positive_int,
        default=DEFAULT_STARTING_NICKELS,
        metavar="NICKELS",
        help=(
            f"Starting bankroll in nickels for interactive play "
            f"(default: {DEFAULT_STARTING_NICKELS})."
        ),
    )
    parser.add_argument(
        "--no-delay",
        action="store_true",
        help="Disable reel-stop animation delays during interactive play.",
    )
    parser.add_argument(
        "--plain",
        action="store_true",
        help="Use plain ASCII output instead of emojis and Unicode symbols.",
    )
    return parser


def format_summary(
    summary: AnalysisSummary,
    title: str,
    *,
    plain: bool = False,
) -> str:
    """Format an AnalysisSummary as a human-readable report."""
    cent_suffix = " cents" if plain else "¢"
    lines = [
        "=" * TITLE_WIDTH,
        title,
        "=" * TITLE_WIDTH,
        f"Spins:            {summary.total_spins:,}",
        f"Winning spins:    {summary.winning_spins:,} ({summary.hit_frequency:.2%})",
        (
            f"Total wagered:    {summary.total_wagered_nickels:,} nickels "
            f"({summary.total_wagered_cents:,}{cent_suffix})"
        ),
        (
            f"Total won:        {summary.total_won_nickels:,} nickels "
            f"({summary.total_won_cents:,}{cent_suffix})"
        ),
        f"RTP:              {summary.rtp:.2%}",
        f"House edge:       {summary.house_edge:.2%}",
        f"Expected value:   {summary.expected_value_nickels:.4f} nickels / spin",
        f"Std. deviation:   {summary.std_dev_nickels:.4f} nickels / spin",
        "",
        f"{'Outcome':<33} {'Hits':>10} {'Share':>9}",
        "-" * 54,
    ]
    for label in OUTCOME_ORDER:
        hits = summary.outcome_counts.get(label, 0)
        share = hits / summary.total_spins
        lines.append(f"{label:<33} {hits:>10,} {share:>8.2%}")
    return "\n".join(lines)


def _print_session_summary(session: SlotSession, *, plain: bool = False) -> None:
    dash = "--" if plain else "—"
    exact = exact_analysis()

    print()
    print("=" * TITLE_WIDTH)
    print("End-of-Session Analytics")
    print("=" * TITLE_WIDTH)
    print(f"Spins played:  {session.spins_played}")
    print(
        f"Walked in:     {session.starting_nickels} nickels "
        f"({_format_dollars(session.starting_nickels)})"
    )
    turnover_text = (
        f" ({session.turnover_multiple:.1f}x stake)"
        if session.turnover_multiple is not None
        else ""
    )
    print(
        f"Total wagered: {session.total_wagered_nickels} nickels "
        f"({_format_dollars(session.total_wagered_nickels)}){turnover_text}"
    )
    print(
        f"Total won:     {session.total_won_nickels} nickels "
        f"({_format_dollars(session.total_won_nickels)})"
    )
    print(
        f"Final balance: {session.balance_nickels} nickels "
        f"({_format_dollars(session.balance_nickels)})"
    )
    net = session.net_nickels
    if net > 0:
        print(f"Result:        +{net} nickels profit ({_format_dollars(net)})")
    elif net < 0:
        print(f"Result:        {net} nickels loss ({_format_dollars(abs(net))})")
    else:
        print("Result:        Broke even.")

    if session.spins_played > 0:
        print()
        session_rtp = session.session_rtp or 0.0
        rtp_delta = session_rtp - exact.rtp
        print(
            f"Session RTP:   {session_rtp:.1%} "
            f"(expected: {exact.rtp:.1%}, delta: {rtp_delta:+.1%})"
        )
        expected_house_take = session.total_wagered_nickels * exact.house_edge
        print(
            f"House take:    {session.house_take_nickels} nickels "
            f"({_format_dollars(session.house_take_nickels)}) | "
            f"Expected: {expected_house_take:.1f} nickels "
            f"(${(expected_house_take * NICKEL_VALUE_CENTS) / 100:.2f})"
        )
        hit_rate = session.hit_frequency or 0.0
        print(
            f"Winning spins: {session.winning_spins} / {session.spins_played} "
            f"({hit_rate:.1%}, expected: {exact.hit_frequency:.1%})"
        )
        print(
            f"Streaks:       longest win {session.longest_winning_streak} | "
            f"longest loss {session.longest_losing_streak}"
        )
        peak_when = (
            "start"
            if session.peak_balance_spin == 0
            else f"spin #{session.peak_balance_spin}"
        )
        print(
            f"Peak balance:  {session.peak_balance_nickels} nickels "
            f"({_format_dollars(session.peak_balance_nickels)}) at {peak_when} "
            f"{dash} ended at {session.balance_nickels} "
            f"({_format_dollars(session.balance_nickels)})"
        )
        if session.biggest_win_nickels > 0:
            print(
                f"Biggest win:   {session.biggest_win_nickels} nickels "
                f"({session.biggest_win_label}) on spin #{session.biggest_win_spin}"
            )
        else:
            print("Biggest win:   None")
        if session.starting_nickels > 0:
            expected_lifetime = session.starting_nickels / exact.house_edge
            print(
                f"Est. lifetime: ~{expected_lifetime:.0f} spins before broke "
                f"at {exact.house_edge:.1%} house edge"
            )
        sparkline = _format_sparkline(session.balance_history, plain=plain)
        print(f"Balance path:  {sparkline}")

    print("=" * TITLE_WIDTH)


def play_interactive(
    *,
    starting_nickels: int = DEFAULT_STARTING_NICKELS,
    seed: int | None = None,
    no_delay: bool = False,
    plain: bool = False,
) -> int:
    """Run the interactive walk-up CLI slot machine."""
    rng = random.Random(seed)
    session = SlotSession(starting_nickels=starting_nickels)

    cent_suffix = " cents" if plain else "¢"
    dash = "--" if plain else "—"
    jackpot_payout = THREE_OF_A_KIND_PAYOUTS[Symbol.BELL]

    print("*" * TITLE_WIDTH)
    print("Charles Fey's 1899 Liberty Bell Slot Machine")
    print(
        f"Starting stake: {starting_nickels} nickels "
        f"({_format_dollars(starting_nickels)})"
    )
    print(
        f"Bet per spin:   {BET_COST_NICKELS} nickel ({NICKEL_VALUE_CENTS}{cent_suffix})"
    )
    print("*" * TITLE_WIDTH)

    interrupted = False
    while session.can_spin():
        prompt = (
            f"\n[{session.balance_nickels} nickels left] "
            "Press Enter/Space to pull the lever, or 'Q' to quit: "
        )
        try:
            raw = input(prompt)
        except (EOFError, KeyboardInterrupt):
            interrupted = True
            print("\nExiting game.")
            break

        choice = raw.strip().lower()
        if choice == "q":
            print("\nYou chose to walk away.")
            break
        if choice:
            print("Invalid input. Press Enter/Space to spin or 'Q' to quit.")
            continue

        result = session.pull(rng)
        print("\nPulling the lever...")
        for index, symbol in enumerate(result.symbols, start=1):
            if not no_delay and not interrupted:
                try:
                    time.sleep(0.45)
                except KeyboardInterrupt:
                    interrupted = True
            print(f"  Reel {index}: {_format_symbol(symbol, plain=plain)}")

        payout = result.payout
        if payout.nickels == jackpot_payout:
            print(
                f"\n*** JACKPOT! {payout.label} {dash} "
                f"won {payout.nickels} nickels! ***"
            )
        elif payout.nickels > 0:
            print(f"\nWIN: {payout.label} {dash} won {payout.nickels} nickels.")
        else:
            print("\nNo win this spin. Better luck next time.")

        if interrupted:
            print("\nExiting game.")
            break

    if not interrupted and not session.can_spin():
        print(f"\nOut of nickels {dash} game over!")

    _print_session_summary(session, plain=plain)
    return 0


def main(argv: Sequence[str] | None = None) -> int:
    """CLI entry point for ``liberty-bell`` and ``python -m liberty_bell``."""
    parser = build_parser()
    args = parser.parse_args(argv)
    use_plain = args.plain or not _stdout_supports_unicode()

    if args.analyze:
        summary = exact_analysis()
        print(
            format_summary(
                summary,
                "Exact 1899 Liberty Bell Analysis (1,000 stops)",
                plain=use_plain,
            )
        )
        return 0

    if args.simulate is not None:
        summary = simulate_spins(args.simulate, seed=args.seed)
        exact = exact_analysis()
        title = f"Monte Carlo Simulation ({args.simulate:,} spins)"
        print(format_summary(summary, title, plain=use_plain))
        print()
        rtp_delta = summary.rtp - exact.rtp
        hit_delta = summary.hit_frequency - exact.hit_frequency
        print(
            f"Delta vs exact RTP: {rtp_delta:+.2%} | "
            f"Delta vs exact hit rate: {hit_delta:+.2%}"
        )
        return 0

    return play_interactive(
        starting_nickels=args.stake,
        seed=args.seed,
        no_delay=args.no_delay,
        plain=use_plain,
    )
