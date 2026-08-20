"""Validation helpers for user inputs in WhatsApp Message Repeater."""

from __future__ import annotations

import re
from typing import Tuple


def validate_phone_number(phone_raw: str) -> Tuple[bool, str, str]:
    """
    Validates and normalizes an international phone number.

    Args:
        phone_raw: Raw phone number string input by user.

    Returns:
        Tuple of (is_valid, cleaned_digits, error_or_formatted_string):
        - is_valid: True if valid, False otherwise.
        - cleaned_digits: Digits-only string (E.164 without leading '+') suitable for WhatsApp Web URL.
        - error_or_formatted_string: Formatted '+<digits>' if valid, or a descriptive error message if invalid.
    """
    if not phone_raw or not phone_raw.strip():
        return False, "", "Phone number cannot be empty. Please enter a valid number with country code."

    stripped = phone_raw.strip()

    # Strip out common formatting characters: spaces, hyphens, parentheses, dots
    cleaned = re.sub(r"[\s\-\(\)\.]", "", stripped)

    # Check if starts with '+'
    has_plus = cleaned.startswith("+")
    if has_plus:
        digits_only = cleaned[1:]
    else:
        # If user did not type '+', check if it's all digits
        digits_only = cleaned

    if not digits_only.isdigit():
        return (
            False,
            "",
            "Invalid characters in phone number. Only digits, '+', spaces, and hyphens are allowed.",
        )

    # ITU-T E.164 standard recommends 7 to 15 digits including country code.
    if len(digits_only) < 7 or len(digits_only) > 15:
        return (
            False,
            "",
            f"Phone number must contain between 7 and 15 digits including country code (currently {len(digits_only)} digits).",
        )

    # WhatsApp phone numbers in international format do not start with '00' in URLs
    if digits_only.startswith("00"):
        digits_only = digits_only[2:]

    formatted = f"+{digits_only}"
    return True, digits_only, formatted


def validate_repeat_count(count: int) -> Tuple[bool, str]:
    """
    Validates that the repeat count is within allowed limits (1 to 100).
    """
    if not isinstance(count, int):
        try:
            count = int(count)
        except (ValueError, TypeError):
            return False, "Repeat count must be an integer."

    if count < 1:
        return False, "Repeat count must be at least 1."
    if count > 100:
        return False, "Repeat count cannot exceed 100."

    return True, ""


def validate_delay(delay: float) -> Tuple[bool, str]:
    """
    Validates that the delay in seconds is at least 1.0 second.
    """
    try:
        delay_val = float(delay)
    except (ValueError, TypeError):
        return False, "Delay must be a numeric value."

    if delay_val < 1.0:
        return False, "Delay must be at least 1.0 second."

    return True, ""


def validate_message(message: str) -> Tuple[bool, str]:
    """
    Validates that the message is not empty.
    """
    if not message or not message.strip():
        return False, "Message content cannot be empty."

    return True, ""
