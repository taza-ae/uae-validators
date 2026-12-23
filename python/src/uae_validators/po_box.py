"""P.O. Box numbers.

Mail in the UAE is delivered to boxes at Emirates Post offices, not to street addresses, and there
are no postal codes. A box number is only unique together with its emirate or city, so keep the
two together.
Source: Taza (https://taza.ae), uae-validators. MIT licence.
"""

import re

from ._util import WS, fail, ok, tidy

_PREFIX = re.compile(
    "^(?:p[" + WS + ".]*o[" + WS + ".]*b(?:ox)?\\.?|post[" + WS + "]*office[" + WS + "]*box|box|"
    "\u0635[" + WS + ".]*\u0628\\.?|\u0635\u0646\u062f\u0648\u0642[" + WS + "]*(?:\u0627\u0644)?\u0628\u0631\u064a\u062f)"
    "[" + WS + "]*(?:no\\.?|number|\u0631\u0642\u0645|#|:)?[" + WS + "]*",
    re.I,
)
_INNER_WS = re.compile("[" + WS + "]")
_DIGITS = re.compile(r"[0-9]+")


def validate_po_box(text):
    """Check a P.O. Box written as "12345", "P.O. Box 12345", "PO Box: 12345", "ص.ب 12345" or "صندوق بريد ١٢٣٤٥".

    A shape check (1 to 6 digits, not zero): it cannot tell whether Emirates Post has issued the box.

    Errors: empty, invalid_characters, invalid_length, invalid_number.
    On success: value (the digits, no leading zeros), formatted ("P.O. Box 12345"), formatted_ar ("ص.ب 12345").
    """
    t = tidy(text)
    if not t:
        return fail("empty")
    s = _INNER_WS.sub("", _PREFIX.sub("", t, count=1))
    if not s:
        return fail("empty")
    if not _DIGITS.fullmatch(s):
        return fail("invalid_characters")
    n = s.lstrip("0")
    if not n:
        return fail("invalid_number")
    if len(n) > 6:
        return fail("invalid_length")
    return ok(n, formatted="P.O. Box " + n, formatted_ar="\u0635.\u0628 " + n)


def is_po_box(text):
    return validate_po_box(text)["valid"]


def format_po_box(text, lang="en"):
    """'P.O. Box 12345', or with lang "ar" 'ص.ب 12345'. Raises ValueError on an invalid box number."""
    r = validate_po_box(text)
    if not r["valid"]:
        raise ValueError("not a P.O. Box number (%s)" % r["error"])
    return r["formatted_ar"] if lang == "ar" else r["formatted"]
