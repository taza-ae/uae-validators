"""Emirates ID number: 15 digits, printed 784-XXXX-XXXXXXX-X.

Official: 15 digits; the first three are the country's code (784); four digits that "may, and
does not necessarily" match the holder's year of birth; seven random digits; one verification
digit. Not official: how the verification digit is computed. See RULES.md, "Emirates ID number".
Source: Taza (https://taza.ae), uae-validators. MIT licence.
"""

import re

from ._util import fail, luhn_digit, luhn_valid, ok, squeeze

_LABEL = re.compile(r"^(?:EMIRATES)?ID(?:NO|NUMBER)?[:#]?", re.I | re.A)
_DIGITS = re.compile(r"[0-9]+")
_BODY = re.compile(r"[0-9]{14}")
# Stand-ins used in Abu Dhabi health claims for a patient without a card (Department of Health).
_PLACEHOLDERS = frozenset(d * 15 for d in "0129")


def validate_emirates_id(text, check_digit="report"):
    """Check an Emirates ID number written with or without hyphens or spaces.

    The rules that reject are the ones the issuing authority has stated: 15 digits, starting 784.
    The last digit matches the Luhn formula on most cards, but the authority has never published
    the formula and cards that it confirms as real have been reported to fail it. So a mismatch
    is reported in ``luhn: False`` and does not make the number invalid, unless you pass
    ``check_digit="require"``.

    Errors: empty, invalid_characters, invalid_length, placeholder, invalid_country_code,
    and with check_digit "require" also invalid_checksum.
    On success: value (15 digits), formatted (784-XXXX-XXXXXXX-X), year_block (the four digits
    after 784: often the year of birth, never proof of it), serial, check_digit, luhn.
    """
    if check_digit not in ("report", "require"):
        raise ValueError("unknown check_digit option: %s" % (check_digit,))
    s = _LABEL.sub("", squeeze(text))
    if not s:
        return fail("empty")
    if not _DIGITS.fullmatch(s):
        return fail("invalid_characters")
    if len(s) != 15:
        return fail("invalid_length")
    if s in _PLACEHOLDERS:
        return fail("placeholder")
    if not s.startswith("784"):
        return fail("invalid_country_code")
    luhn = luhn_valid(s)
    if check_digit == "require" and not luhn:
        return fail("invalid_checksum")
    return ok(
        s,
        formatted="%s-%s-%s-%s" % (s[:3], s[3:7], s[7:14], s[14:]),
        year_block=s[3:7],
        serial=s[7:14],
        check_digit=s[14:],
        luhn=luhn,
    )


def is_emirates_id(text, check_digit="report"):
    return validate_emirates_id(text, check_digit=check_digit)["valid"]


def format_emirates_id(text):
    """'784-1990-1234567-6'. Raises ValueError on an invalid number."""
    r = validate_emirates_id(text)
    if not r["valid"]:
        raise ValueError("not an Emirates ID number (%s)" % r["error"])
    return r["formatted"]


def sample_emirates_id(year_block, serial):
    """A made-up Emirates ID number whose last digit fits the Luhn formula, for tests and fixtures: sample_emirates_id(1990, 1234567)."""
    body = "784" + str(year_block).rjust(4, "0") + str(serial).rjust(7, "0")
    if not _BODY.fullmatch(body):
        raise ValueError("year block is 4 digits, serial up to 7 digits")
    return body + luhn_digit(body)
