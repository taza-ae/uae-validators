"""Makani number: the 10-digit address code Dubai Municipality gives every building entrance.

This is the shape check only. To turn a number into coordinates and to test that it falls
inside Dubai, use the ``makani`` package (https://github.com/taza-ae/makani).
Source: Taza (https://taza.ae), uae-validators. MIT licence.
"""

import re

from ._util import fail, ok, squeeze

_LABEL = re.compile(r"^(?:MAKANI|\u0645\u0643\u0627\u0646\u064a)(?:NO|NUMBER)?[:#]?", re.I | re.A)
_DIGITS = re.compile(r"^[0-9]+$")


def validate_makani(text):
    """Check the shape of a Makani number. Errors: empty, invalid_characters, invalid_length.

    On success: value (10 digits), formatted ("30032 95320"), easting, northing (the two halves).
    """
    s = _LABEL.sub("", squeeze(text))
    if not s:
        return fail("empty")
    if not _DIGITS.match(s):
        return fail("invalid_characters")
    if len(s) != 10:
        return fail("invalid_length")
    return ok(s, formatted=s[:5] + " " + s[5:], easting=s[:5], northing=s[5:])


def is_makani(text):
    return validate_makani(text)["valid"]


def format_makani(text):
    """'30032 95320'. Raises ValueError on a wrong shape."""
    r = validate_makani(text)
    if not r["valid"]:
        raise ValueError("not a Makani number (%s)" % r["error"])
    return r["formatted"]
