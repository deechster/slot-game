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


def test_cli_plain_mode_outputs_strict_ascii(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """--plain produces pure ASCII across --analyze and interactive modes."""
    assert main(["--analyze", "--plain"]) == 0
    analyze_out = capsys.readouterr().out
    assert analyze_out.isascii()
    assert "3,780 cents" in analyze_out

    inputs = iter(["", "", "", "", "", "q"])
    monkeypatch.setattr("builtins.input", lambda _prompt: next(inputs))
    assert main(["--stake", "5", "--seed", "42", "--no-delay", "--plain"]) == 0
    play_out = capsys.readouterr().out
    assert play_out.isascii()


def test_cli_non_integer_positive_flag_gives_clean_error(
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Non-integer --simulate/--stake values report a clear error without internals."""
    with pytest.raises(SystemExit) as exc_info:
        main(["--simulate", "abc"])
    assert exc_info.value.code != 0
    err = capsys.readouterr().err
    assert "_positive_int" not in err
    assert "not a positive integer" in err


def test_cli_ctrl_c_during_reel_delay_prints_summary(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """KeyboardInterrupt during reel sleep exits cleanly and prints final summary."""
    inputs = iter([""])
    monkeypatch.setattr("builtins.input", lambda _prompt: next(inputs))

    def interrupt_sleep(_seconds: float) -> None:
        raise KeyboardInterrupt

    monkeypatch.setattr("liberty_bell.cli.time.sleep", interrupt_sleep)
    exit_code = main(["--stake", "5", "--seed", "42", "--plain"])
    out = capsys.readouterr().out

    assert exit_code == 0
    assert "Reel 3:" in out
    assert "Exiting game." in out
    assert "Spins played:  1" in out
    assert "Final balance:" in out


def test_cli_falls_back_to_ascii_when_stdout_encoding_is_ascii(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """When stdout cannot encode Unicode, CLI falls back to ASCII automatically."""
    monkeypatch.setattr("liberty_bell.cli._stdout_supports_unicode", lambda: False)
    assert main(["--analyze"]) == 0
    out = capsys.readouterr().out
    assert out.isascii()
    assert "3,780 cents" in out


def test_cli_end_of_session_analytics_output(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Interactive summary displays house-edge analytics and ASCII sparkline."""
    inputs = iter([""] * 10 + ["q"])
    monkeypatch.setattr("builtins.input", lambda _prompt: next(inputs))

    exit_code = main(["--stake", "20", "--seed", "42", "--no-delay", "--plain"])
    out = capsys.readouterr().out

    assert exit_code == 0
    assert out.isascii()
    assert "End-of-Session Analytics" in out
    assert "Session RTP:" in out
    assert "House take:" in out
    assert "Winning spins:" in out
    assert "Streaks:" in out
    assert "Peak balance:" in out
    assert "Biggest win:" in out
    assert "Est. lifetime:" in out
    assert "Balance path:" in out


def test_format_sparkline_handles_unicode_ascii_flat_and_downsampling() -> None:
    """_format_sparkline handles plain, Unicode, flat, and long histories."""
    from liberty_bell.cli import _format_sparkline

    unicode_chart = _format_sparkline([10, 20, 15, 0], plain=False)
    ascii_chart = _format_sparkline([10, 20, 15, 0], plain=True)
    assert len(unicode_chart) == 4
    assert ascii_chart.isascii()
    assert len(ascii_chart) == 4

    assert len(_format_sparkline([20, 20, 20], plain=True)) == 3
    assert len(_format_sparkline(list(range(100)), plain=True, max_width=40)) == 40
    assert _format_sparkline([], plain=True) == ""
