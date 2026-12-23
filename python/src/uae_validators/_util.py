"""Shared helpers. The JavaScript twin is js/src/util.js.

Source: Taza (https://taza.ae), uae-validators. MIT licence.
"""

import re

# Arabic-Indic (U+0660..), Extended Arabic-Indic (U+06F0..) and full-width (U+FF10..) digits.
_DIGITS = {}
for _base in (0x0660, 0x06F0, 0xFF10):
    for _i in range(10):
        _DIGITS[_base + _i] = str(_i)

# Invisible direction marks and the byte-order mark: they arrive with text copied from
# right-to-left pages and bank PDFs.
_INVISIBLE = re.compile("[\u200b-\u200f\u202a-\u202e\u2060-\u2069\ufeff\u061c]")
# The same whitespace set in both languages (JavaScript's \s and Python's differ on a few control characters).
WS = "\t\n\x0b\x0c\r \u00a0\u1680\u2000-\u200a\u2028\u2029\u202f\u205f\u3000"
_SEPARATORS = re.compile("[" + WS + "\\-\u2010-\u2015\u2212./]")
_EDGES = re.compile("^[" + WS + "]+|[" + WS + "]+$")


def western_digits(text):
    """Replace Arabic-Indic, Persian and full-width digits with 0-9. Other characters stay."""
    return str(text).translate(_DIGITS)


def tidy(text):
    """Western digits, no invisible marks, trimmed."""
    if text is None:
        return ""
    s = western_digits(text)
    s = _INVISIBLE.sub("", s)
    return _EDGES.sub("", s)


def squeeze(text):
    """tidy() and then drop spaces, hyphens (all kinds), dots and slashes used as separators."""
    return _SEPARATORS.sub("", tidy(text))


def luhn_valid(digits):
    """Luhn check (ISO/IEC 7812-1, annex B) over a string of digits."""
    total = 0
    double = False
    for ch in reversed(digits):
        d = ord(ch) - 48
        if double:
            d *= 2
            if d > 9:
                d -= 9
        total += d
        double = not double
    return total % 10 == 0


def luhn_digit(body):
    """The Luhn check digit for a string of digits that has no check digit yet."""
    for d in range(10):
        if luhn_valid(body + str(d)):
            return str(d)
    return ""  # pragma: no cover


def ok(value, **extra):
    out = {"valid": True, "error": None, "value": value}
    out.update(extra)
    return out


def fail(error, **extra):
    out = {"valid": False, "error": error, "value": None}
    out.update(extra)
    return out
