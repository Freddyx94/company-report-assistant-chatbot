"""The calculator: right results, and nothing but arithmetic."""

import pytest

from analyst.calculate import CalculationError, calculate


@pytest.mark.parametrize("expression, expected", [
    ("(1500 - 1250) / 1250 * 100", 20.0),  # growth
    ("300 / 1500 * 100", 20.0),  # margin
    ("((121 / 100) ** (1 / 2) - 1) * 100", 10.0),  # average yearly growth
    ("-50 - 100", -150),
    ("round(2 / 3, 2)", 0.67),
])
def test_right_results(expression, expected):
    assert calculate(expression) == pytest.approx(expected)


@pytest.mark.parametrize("expression, message", [
    ("1 / 0", "division by zero"),
    ("34,176 / 2", "without thousands separators"),
    ("10 ** 1000", "exponent"),
    ("(-8) ** 0.5", "not a real"),
    ("2 +", "not a valid expression"),
    ("revenue / 2", "not allowed"),
    ("__import__('os').system('ls')", "not allowed"),  # code must never run
    ("(1).__class__", "not allowed"),
    ("'a' * 3", "not allowed"),
])
def test_rejected_with_a_clear_message(expression, message):
    with pytest.raises(CalculationError, match=message):
        calculate(expression)
