"""Unit tests for validators."""

import pytest
from utils.validators import (
    validate_delay,
    validate_message,
    validate_phone_number,
    validate_repeat_count,
)


def test_validate_phone_number_valid():
    valid_numbers = [
        ("+923001234567", "923001234567", "+923001234567"),
        ("+1-202-555-0192", "12025550192", "+12025550192"),
        ("+44 7911 123456", "447911123456", "+447911123456"),
        ("923001234567", "923001234567", "+923001234567"),
        ("00923001234567", "923001234567", "+923001234567"),
    ]
    for raw, expected_clean, expected_formatted in valid_numbers:
        is_valid, clean, formatted = validate_phone_number(raw)
        assert is_valid is True
        assert clean == expected_clean
        assert formatted == expected_formatted


def test_validate_phone_number_invalid():
    invalid_numbers = [
        "",
        "   ",
        "123",  # Too short (< 7 digits)
        "12345678901234567890",  # Too long (> 15 digits)
        "+92300abc123",  # Letters
        "++923001234567",  # Multiple plus
    ]
    for raw in invalid_numbers:
        is_valid, clean, err = validate_phone_number(raw)
        assert is_valid is False
        assert len(err) > 0


def test_validate_repeat_count():
    # Valid
    assert validate_repeat_count(1)[0] is True
    assert validate_repeat_count(50)[0] is True
    assert validate_repeat_count(100)[0] is True

    # Invalid
    assert validate_repeat_count(0)[0] is False
    assert validate_repeat_count(-5)[0] is False
    assert validate_repeat_count(101)[0] is False
    assert validate_repeat_count("invalid")[0] is False


def test_validate_delay():
    # Valid
    assert validate_delay(1.0)[0] is True
    assert validate_delay(3.5)[0] is True
    assert validate_delay(100.0)[0] is True

    # Invalid
    assert validate_delay(0.5)[0] is False
    assert validate_delay(0.0)[0] is False
    assert validate_delay(-2.0)[0] is False
    assert validate_delay("abc")[0] is False


def test_validate_message():
    # Valid
    assert validate_message("Hello!")[0] is True
    assert validate_message("Line 1\nLine 2")[0] is True

    # Invalid
    assert validate_message("")[0] is False
    assert validate_message("   \n\t  ")[0] is False
