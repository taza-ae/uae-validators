"""UAE IBAN: AE + 2 check digits + 3-digit bank code + 16-digit account number (23 characters).

Structure: Swift IBAN Registry, entry AE, and the Central Bank of the UAE. Check: ISO 7064 MOD 97-10.
The formula 98 - (n mod 97) only gives 02 to 98, so 00, 01 and 99 are never issued although the
remainder fits.
No official list of bank codes is published, so the code is returned and never judged.
Source: Taza (https://taza.ae), uae-validators. MIT licence.
"""

import re

from ._util import fail, ok, squeeze

_ALNUM = re.compile(r"^[A-Z0-9]+$")
_TWO_LETTERS = re.compile(r"^[A-Z]{2}")
_SHAPE = re.compile(r"^AE[0-9]{21}$")
_PREFIX = re.compile(r"^IBAN:?")


def _mod97(iban):
    moved = iban[4:] + iban[:4]
    rem = 0
    for ch in moved:
        code = ord(ch)
        n = str(code - 55) if code >= 65 else ch  # A = 10 ... Z = 35
        for d in n:
            rem = (rem * 10 + (ord(d) - 48)) % 97
    return rem


def compact_iban(text):
    """The 23 characters with no spaces, upper case; or "" if the text is empty."""
    return _PREFIX.sub("", squeeze(text).upper())


def validate_iban(text):
    """Check a UAE IBAN.

    Errors: empty, invalid_characters, not_uae, invalid_length, invalid_checksum.
    On success: value (23 characters), formatted (groups of four), bank_code (3 digits), account (16 digits).
    """
    s = compact_iban(text)
    if not s:
        return fail("empty")
    if not _ALNUM.match(s):
        return fail("invalid_characters")
    if not _TWO_LETTERS.match(s):
        return fail("invalid_characters")
    if not s.startswith("AE"):
        return fail("not_uae")
    if len(s) != 23:
        return fail("invalid_length")
    if not _SHAPE.match(s):
        return fail("invalid_characters")
    if _mod97(s) != 1 or s[2:4] in ("00", "01", "99"):
        return fail("invalid_checksum")
    bank_code = s[4:7]
    return ok(
        s,
        formatted=" ".join(s[i:i + 4] for i in range(0, 23, 4)),
        bank_code=bank_code,
        account=s[7:],
    )


def is_iban(text):
    return validate_iban(text)["valid"]


def format_iban(text):
    """'AE07 0331 2345 6789 0123 456'. Raises ValueError on an invalid IBAN."""
    r = validate_iban(text)
    if not r["valid"]:
        raise ValueError("not a UAE IBAN (%s)" % r["error"])
    return r["formatted"]


def build_iban(bank_code, account):
    """Build a UAE IBAN from a 3-digit bank code and an account number of up to 16 digits. For tests and fixtures."""
    bank = squeeze(bank_code)
    acct = squeeze(account).rjust(16, "0")
    if not re.match(r"^[0-9]{3}$", bank) or not re.match(r"^[0-9]{16}$", acct):
        raise ValueError("bank code is 3 digits, account up to 16 digits")
    check = str(98 - _mod97("AE00" + bank + acct)).rjust(2, "0")
    return "AE" + check + bank + acct
