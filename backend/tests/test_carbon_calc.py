from decimal import Decimal

import pytest

from app.api.v1.points import level_of
from app.services.carbon_calc import calculate_points, calculate_reduction


@pytest.mark.parametrize(
    ("amount", "factor", "expected"),
    [
        ("1", "0.1710", "0.171"),
        ("2.50", "0.1710", "0.428"),
        ("0.01", "0.5810", "0.006"),
        ("100", "0.0003", "0.030"),
        ("3.333", "0.2600", "0.867"),
        ("0.0001", "1", "0.000"),
    ],
)
def test_reduction_uses_decimal_and_three_places(amount, factor, expected):
    assert calculate_reduction(Decimal(amount), Decimal(factor)) == Decimal(expected)


@pytest.mark.parametrize("amount", ["0", "-0.01"])
def test_non_positive_amount_has_zero_reduction(amount):
    assert calculate_reduction(Decimal(amount), Decimal("0.5")) == Decimal("0.000")


@pytest.mark.parametrize(
    ("reduction", "expected"),
    [("0", 0), ("0.004", 0), ("0.005", 0), ("0.006", 1), ("1.234", 123), ("-1", 0)],
)
def test_points_are_non_negative_integer_hundredths(reduction, expected):
    assert calculate_points(Decimal(reduction)) == expected


@pytest.mark.parametrize(
    ("points", "expected"),
    [(0, "低碳新人"), (49, "低碳新人"), (50, "绿色新星"), (299, "绿色新星"), (300, "低碳达人"), (999, "低碳达人"), (1000, "碳中和先锋")],
)
def test_level_thresholds(points, expected):
    assert level_of(points) == expected
