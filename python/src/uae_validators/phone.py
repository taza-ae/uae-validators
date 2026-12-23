"""UAE phone numbers (+971): mobile, landline and the service ranges.

Ranges: TDRA National Numbering Plan, Annex 1; TRA communications to the ITU (2009, 2012).
The patterns equal Google libphonenumber's metadata for AE; tools/reference_check.py proves it on every run.
Source: Taza (https://taza.ae), uae-validators. MIT licence.
"""

import re

from ._data import LANDLINE_AREAS, MOBILE_PREFIXES, PHONE_TYPES
from ._util import WS, fail, ok, tidy

_TYPES = [(t["type"], re.compile("(?:" + t["pattern"].replace("\\d", "[0-9]") + ")")) for t in PHONE_TYPES]
_TEL = re.compile(r"^tel:", re.I)
_PUNCT = re.compile("[" + WS + "\\-\u2010-\u2015\u2212.()/]")
_PLAIN = re.compile(r"\+?[0-9]+")
_SERVICE = re.compile(r"[4679]00")
_GEO = re.compile(r"[234679]")


def _type_of(nsn):
    for name, pattern in _TYPES:
        if pattern.fullmatch(nsn):
            return name
    return None


def _length_fits(nsn):
    """Is the length right for the range the leading digits point to? Decides invalid_length against invalid_prefix."""
    n = len(nsn)
    if nsn.startswith("800"):
        return 5 <= n <= 12
    if _SERVICE.match(nsn):
        return n == 9
    if nsn.startswith("5"):
        return n == 9
    if _GEO.match(nsn):
        return n == 8
    return 5 <= n <= 12


def _groups(nsn, kind):
    """Split a national significant number the way the UAE writes it."""
    if kind == "mobile":
        return [nsn[:2], nsn[2:5], nsn[5:]]
    if kind == "landline":
        return [nsn[:1], nsn[1:4], nsn[4:]]
    if kind in ("toll_free", "fixed_cost"):
        return [nsn[:3], nsn[3:]]
    return [nsn[:3], nsn[3:4], nsn[4:]]


def _drop_trunk_zero(nsn):
    if not _type_of(nsn) and nsn.startswith("0") and _type_of(nsn[1:]):
        return nsn[1:]
    return nsn


def validate_phone(text):
    """Check a UAE phone number written in any usual way.

    Accepts +971 50 123 4567, 00971501234567, 050-123-4567, 501234567, +971 (0)4 123 4567,
    with Arabic-Indic digits too.

    Errors: empty, invalid_characters, not_uae (another country code), invalid_length, invalid_prefix.
    On success: value (E.164), type, national, international, and for a mobile ``prefix`` and
    ``first_operator``, for a landline ``area_code``, ``area`` and ``emirates``.
    """
    s = tidy(text)
    if not s:
        return fail("empty")
    s = _TEL.sub("", s).replace("(0)", "")
    s = _PUNCT.sub("", s)
    if not _PLAIN.fullmatch(s):
        return fail("invalid_characters")

    if s.startswith("+") or s.startswith("00"):
        intl = s[1:] if s.startswith("+") else s[2:]
        if not intl.startswith("971"):
            return fail("not_uae")
        # "+971 050 ..." is a common slip: the trunk zero is dropped when what is left fits.
        nsn = _drop_trunk_zero(intl[3:])
    elif s.startswith("0"):
        nsn = s[1:]
    else:
        nsn = s
        # "971501234567" with no plus sign: read 971 as the country code only if the digits
        # are not a valid national number as they stand (a Fujairah landline can start 9 71x).
        if not _type_of(nsn) and nsn.startswith("971"):
            nsn = _drop_trunk_zero(nsn[3:])

    kind = _type_of(nsn)
    if not kind:
        return fail("invalid_prefix" if _length_fits(nsn) else "invalid_length")

    g = _groups(nsn, kind)
    trunk = "0" if kind in ("mobile", "landline") else ""
    extra = {
        "type": kind,
        "national": trunk + " ".join(g),
        "international": "+971 " + " ".join(g),
    }
    if kind == "mobile":
        p = next(m for m in MOBILE_PREFIXES if m["prefix"] == g[0])
        extra["prefix"] = "0" + g[0]
        extra["first_operator"] = p["first_operator"]
    elif kind == "landline":
        a = next(x for x in LANDLINE_AREAS if x["code"] == g[0])
        extra["area_code"] = "0" + g[0]
        extra["area"] = a["en"]
        extra["emirates"] = list(a["emirates"])
    return ok("+971" + nsn, **extra)


def _only(text, kind, error):
    r = validate_phone(text)
    if r["valid"] and r["type"] != kind:
        return fail(error, type=r["type"])
    return r


def validate_mobile(text):
    """A UAE mobile number (05Z). Adds the error ``not_mobile`` for a valid number of another type."""
    return _only(text, "mobile", "not_mobile")


def validate_landline(text):
    """A UAE landline (02, 03, 04, 06, 07, 09). Adds the error ``not_landline``."""
    return _only(text, "landline", "not_landline")


def is_phone(text):
    return validate_phone(text)["valid"]


def is_mobile(text):
    return validate_mobile(text)["valid"]


def is_landline(text):
    return validate_landline(text)["valid"]


def format_phone(text, style="international"):
    """Format a UAE number.

    style: "e164" (+971501234567), "international" (+971 50 123 4567), "national" (050 123 4567)
    or "rfc3966" (tel:+971-50-123-4567). Raises ValueError on an invalid number.
    """
    r = validate_phone(text)
    if not r["valid"]:
        raise ValueError("not a UAE phone number (%s)" % r["error"])
    if style == "e164":
        return r["value"]
    if style == "national":
        return r["national"]
    if style == "rfc3966":
        return "tel:" + r["international"].replace(" ", "-")
    if style == "international":
        return r["international"]
    raise ValueError("unknown style: %s" % style)
