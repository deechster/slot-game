"""Tests for the Liberty Bell command-line interface."""

import pytest

from liberty_bell.cli import main


def test_cli_analyze_outputs_expected_stats(
    capsys: pytest.CaptureFixture[str],
) -> None:
    """--analyze exits cleanly and prints documented exact figures."""
    exit_code = main(["--analyze"])
    captured = capsys.readouterr()

    assert exit_code == 0
    assert "75.60%" in captured.out
    assert "24.40%" in captured.out
    assert "264" in captured.out
    assert "3,780¢" in captured.out


def test_cli_simulate_is_deterministic_with_seed(
    capsys: pytest.CaptureFixture[str],
) -> None:
    """--simulate with the same seed produces identical output."""
    assert main(["--simulate", "1000", "--seed", "42"]) == 0
    first = capsys.readouterr().out

    assert main(["--simulate", "1000", "--seed", "42"]) == 0
    second = capsys.readouterr().out

    assert first == second
    assert "Delta vs exact RTP:" in first


@pytest.mark.parametrize(
    "bad_args",
    [
        ["--simulate", "0"],
        ["--simulate", "-5"],
        ["--stake", "0"],
        ["--stake", "-10"],
    ],
)
def test_cli_rejects_invalid_numeric_flags(bad_args: list[str]) -> None:
    """Invalid --simulate or --stake values cause argparse to exit non-zero."""
    with pytest.raises(SystemExit) as exc_info:
        main(bad_args)
    assert exc_info.value.code != 0


def test_cli_interactive_spin_and_quit(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Interactive mode handles Enter, Space, and 'q' cleanly without hanging."""
    inputs = iter(["", " ", "q"])
    monkeypatch.setattr("builtins.input", lambda _prompt: next(inputs))

    exit_code = main(["--stake", "10", "--seed", "42", "--no-delay", "--plain"])
    captured = capsys.readouterr()

    assert exit_code == 0
    assert "Spins played:  2" in captured.out
    assert "You chose to walk away." in captured.out
    assert "Reel 1:" in captured.out
    assert "Reel 3:" in captured.out
