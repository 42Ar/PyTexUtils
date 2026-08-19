import math
import pytest
from py_tex_utils import format_number


@pytest.mark.parametrize(
    ("x", "expected"),
    [
        (1, "1"),
        (2, "2"),
        (10, "10"),
        (100, "100"),
        (123, "123"),
        (-1, "-1"),
        (-10, "-10"),
        (-100, "-100"),
        (-123, "-123"),
    ],
)
def test_integers(x, expected):
    assert format_number(x) == expected


@pytest.mark.parametrize(
    ("x", "expected"),
    [
        (1.1, "1.1"),
        (1.2, "1.2"),
        (1.23, "1.23"),
        (12.3, "12.3"),
        (12.34, "12.3"),
        (123.4, "123"),
        (0.1, "0.1"),
        (0.12, "0.12"),
        (-1.1, "-1.1"),
        (-1.23, "-1.23"),
        (-0.1, "-0.1"),
        (-0.12, "-0.12"),
    ],
)
def test_default_min_digits_and_decimal_limits(x, expected):
    assert format_number(x) == expected


@pytest.mark.parametrize(
    "x",
    [
        0,
        0.0,
        -0.0,
    ],
)
def test_zero(x):
    assert format_number(x) == "0"


@pytest.mark.parametrize(
    ("x", "max_integer_digits", "expected"),
    [
        (1, 1, "1"),
        (9, 1, "9"),
        (10, 1, r"10^{1}"),
        (99, 2, "99"),
        (100, 2, r"10^{2}"),
        (999, 3, "999"),
        (1000, 3, r"10^{3}"),
        (1234, 3, r"1.23\times 10^{3}"),
    ],
)
def test_max_integer_digits(x, max_integer_digits, expected):
    assert format_number(x, max_integer_digits=max_integer_digits) == expected


@pytest.mark.parametrize(
    ("x", "max_decimal_digits", "expected"),
    [
        (1.234, 0, "1"),
        (1.234, 1, "1.2"),
        (1.234, 2, "1.23"),
        (0.1234, 8, "0.1234"),
    ],
)
def test_max_decimal_digits(x, max_decimal_digits, expected):
    assert format_number(x, max_decimal_digits=max_decimal_digits, min_digits=1 + max_decimal_digits) == expected


@pytest.mark.parametrize(
    ("x", "min_digits", "expected"),
    [
        (1.23456, 1, "1"),
        (1.23456, 2, "1.2"),
        (1.23456, 3, "1.23"),
        (1.23456, 4, "1.235"),
        (12.3456, 1, "12"),
        (12.3456, 2, "12"),
        (12.3456, 3, "12.3"),
        (12.3456, 4, "12.35"),
        (123456, 1, r"10^{5}"),
    ],
)
def test_min_digits(x, min_digits, expected):
    assert format_number(x, min_digits=min_digits) == expected


@pytest.mark.parametrize(
    ("x", "expected"),
    [
        (1.49, "1.5"),
        (1.44, "1.4"),
        (12.49, "12"),
        (12.51, "13"),
        (123.49, "123"),
        (123.51, "124"),
    ],
)
def test_rounding(x, expected):
    assert format_number(x, min_digits=2) == expected


@pytest.mark.parametrize(
    ("x", "expected"),
    [
        (999.4, "999"),
        (999.49, "999"),
        (999.5, r"10^{3}"),
        (999.9, r"10^{3}"),
        (-999.4, "-999"),
        (-999.5, r"-10^{3}"),
        (-999.9, r"-10^{3}"),
    ],
)
def test_rounding_increases_integer_digit_count(x, expected):
    assert format_number(x) == expected


@pytest.mark.parametrize(
    ("x", "expected"),
    [
        (0.099, "0.099"),
        (0.0999, r"9.99\times 10^{-2}"),
        (0.999, "0.999"),
        (0.99949999, "0.999"),
        (0.9999, "1"),
        (9.99, "9.99"),
        (9.999, "10"),
        (9.9999, "10"),
        (99.9, "99.9"),
        (99.99, "100"),
        (999.0, "999"),
        (999.9, r"10^{3}"),
    ],
)
def test_power_of_ten_boundaries(x, expected):
    assert format_number(x) == expected


@pytest.mark.parametrize(
    ("x", "expected"),
    [
        (0.01, "0.01"),
        (0.001, "0.001"),
        (0.001, "0.001"),
        (0.001001, "0.001"),
        (0.0001, r"10^{-4}"),
        (0.00001, r"10^{-5}"),
        (1e-5, r"10^{-5}"),
        (1e-6, r"10^{-6}"),
        (1e4, r"10^{4}"),
        (1e5, r"10^{5}"),
        (1e6, r"10^{6}"),
        (1.23e5, r"1.23\times 10^{5}"),
        (-1.23e5, r"-1.23\times 10^{5}"),
        (1.23e-5, r"1.23\times 10^{-5}"),
        (-1.23e-5, r"-1.23\times 10^{-5}"),
    ],
)
def test_scientific_notation(x, expected):
    assert format_number(x) == expected


@pytest.mark.parametrize(
    ("x", "min_digits", "expected"),
    [
        (1.234e5, 3, r"1.23\times 10^{5}"),
        (1.234e5, 4, r"1.234\times 10^{5}"),
        (5.678e-6, 3, r"5.68\times 10^{-6}"),
        (5.678e-6, 4, r"5.678\times 10^{-6}"),
        (-5.678e-6, 3, r"-5.68\times 10^{-6}"),
    ],
)
def test_scientific_mantissa_min_digits(x, min_digits, expected):
    assert format_number(x, min_digits=min_digits) == expected


@pytest.mark.parametrize(
    ("x", "expected"),
    [
        (1e-10, r"10^{-10}"),
        (1e-5, r"10^{-5}"),
        (1e4, r"10^{4}"),
        (1e10, r"10^{10}"),
        (-1e-10, r"-10^{-10}"),
        (-1e5, r"-10^{5}"),
    ],
)
def test_exact_powers_of_ten(x, expected):
    assert format_number(x) == expected


@pytest.mark.parametrize(
    ("x", "max_integer_digits", "max_decimal_digits", "min_digits"),
    [
        (1234, 4, 2, 2),
        (1234, 3, 2, 2),
        (0.123, 3, 3, 3),
        (0.123, 3, 2, 3),
        (12.345, 2, 2, 3),
    ],
)
def test_custom_limits_do_not_crash(
    x,
    max_integer_digits,
    max_decimal_digits,
    min_digits,
):
    result = format_number(
        x,
        max_integer_digits=max_integer_digits,
        max_decimal_digits=max_decimal_digits,
        min_digits=min_digits,
    )
    assert isinstance(result, str)
    assert result


@pytest.mark.parametrize(
    ("x", "expected"),
    [
        ("1.2345", "1.23"),
        ("10", "10"),
        ("0.1", "0.1"),
    ],
)
def test_supports_float_like_inputs(x, expected):
    assert format_number(x) == expected


class FloatLike:
    def __init__(self, value):
        self.value = value

    def __float__(self):
        return self.value


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        (1.234, "1.23"),
        (123.0, "123"),
        (1e5, r"10^{5}"),
    ],
)
def test_supports_float_protocol(value, expected):
    assert format_number(FloatLike(value)) == expected


@pytest.mark.parametrize(
    "x",
    [
        1e-300,
        -1e-300,
        1e300,
        -1e300,
    ],
)
def test_extreme_finite_values(x):
    result = format_number(x)
    assert isinstance(result, str)
    assert result


@pytest.mark.parametrize(
    ("x", "expected"),
    [
        (math.inf, r"\infty"),
        (-math.inf, r"-\infty"),
        (math.nan, r"\mathrm{NaN}"),
    ],
)
def test_non_finite_values(x, expected):
    assert format_number(x) == expected


def test_rounding_to_exact_power_of_ten_uses_compact_form():
    assert format_number(0) == "0"
    assert format_number(999.9) == r"10^{3}"
    assert format_number(-999.9) == r"-10^{3}"
