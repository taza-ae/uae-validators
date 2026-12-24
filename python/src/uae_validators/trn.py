"""Tax Registration Number (TRN) of the Federal Tax Authority, and the Tax Identification
Number (TIN) inside it.

Official: a TRN has 15 digits; its first 10 digits are the TIN; a TIN starts with 1 and its
tenth digit is a check digit by Luhn's formula; a VAT TRN ends with 03.
Whether a number is registered is a question for the FTA's own verification service.
See RULES.md, "Tax Registration Number".
Source: Taza (https://taza.ae), uae-validators. MIT licence.
"""

import re

from ._util import fail, luhn_digit, luhn_valid, ok, squeeze

_LABEL = re.compile(r"^(?:TRN|TIN)(?:NO|NUMBER)?[:#]?", re.I | re.A)
_DIGITS = re.compile(r"[0-9]+")
_BODY = re.compile(r"[0-9]{9}")


def _option(check_digit):
    if check_digit not in ("report", "require"):
        raise ValueError("unknown check_digit option: %s" % (check_digit,))


def validate_trn(text, check_digit="report", vat_only=False):
    """Check a TRN, with or without spaces or hyphens, with or without a leading "TRN".

    The check digit of the TIN is reported in ``luhn`` and rejects only with
    ``check_digit="require"``: the e-invoicing rules themselves do not test it.
    ``vat_only=True`` also rejects a number that does not end with 03, the ending of a VAT
    registration.

    Errors: empty, invalid_characters, invalid_length, invalid_prefix (does not start with 1),
    not_vat (with vat_only), invalid_checksum (with check_digit "require").
    On success: value (15 digits), tin (the first 10), suffix (the last 5), vat (ends with 03), luhn.
    """
    _option(check_digit)
    s = _LABEL.sub("", squeeze(text))
    if not s:
        return fail("empty")
    if not _DIGITS.fullmatch(s):
        return fail("invalid_characters")
    if len(s) != 15:
        return fail("invalid_length")
    if not s.startswith("1"):
        return fail("invalid_prefix")
    vat = s.endswith("03")
    if vat_only and not vat:
        return fail("not_vat")
    tin = s[:10]
    luhn = luhn_valid(tin)
    if check_digit == "require" and not luhn:
        return fail("invalid_checksum")
    return ok(s, tin=tin, suffix=s[10:], vat=vat, luhn=luhn)


def is_trn(text, check_digit="report", vat_only=False):
    return validate_trn(text, check_digit=check_digit, vat_only=vat_only)["valid"]


def format_trn(text):
    """The 15 digits with nothing between them, the way a TRN is printed on a tax invoice. Raises ValueError on an invalid number."""
    r = validate_trn(text)
    if not r["valid"]:
        raise ValueError("not a TRN (%s)" % r["error"])
    return r["value"]


def validate_tin(text, check_digit="report"):
    """Check a TIN: 10 digits, the first is 1, the last a check digit.

    Errors: empty, invalid_characters, invalid_length, invalid_prefix, invalid_checksum (with
    check_digit "require"). On success: value (10 digits), luhn.
    """
    _option(check_digit)
    s = _LABEL.sub("", squeeze(text))
    if not s:
        return fail("empty")
    if not _DIGITS.fullmatch(s):
        return fail("invalid_characters")
    if len(s) != 10:
        return fail("invalid_length")
    if not s.startswith("1"):
        return fail("invalid_prefix")
    luhn = luhn_valid(s)
    if check_digit == "require" and not luhn:
        return fail("invalid_checksum")
    return ok(s, luhn=luhn)


def is_tin(text, check_digit="report"):
    return validate_tin(text, check_digit=check_digit)["valid"]


def sample_trn(business):
    """A made-up VAT TRN with a correct TIN check digit, for tests and fixtures: sample_trn(12345) gives '100012345300003'."""
    body = "1" + str(business).rjust(8, "0")
    if not _BODY.fullmatch(body):
        raise ValueError("business identifier is up to 8 digits")
    return body + luhn_digit(body) + "00003"
