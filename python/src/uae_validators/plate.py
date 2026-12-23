"""Vehicle plates of private cars: emirate + code + number.

A plate fails only on its shape (the emirate, a code of the right kind, a number 1 to 99999).
The lists of codes are used to RECOGNISE a code (``known_code``), not to reject one: authorities
add codes without notice and none publishes its list. See RULES.md, "Vehicle plate".
Source: Taza (https://taza.ae), uae-validators. MIT licence.
"""

import re

from ._data import PLATES, PLATES_AS_OF
from ._util import WS, fail, ok, squeeze, tidy
from .emirates import emirate as _find_emirate

_CODE_PREFIX = re.compile("^(?:AD|AUH|SHJ|CODE|CATEGORY)[" + WS + "]*(?=[0-9])")
_DIGIT_CODE = re.compile(r"[0-9]{1,2}")
_LETTER_CODE = re.compile(r"[A-Z]{1,2}")
_NUMBER = re.compile(r"[0-9]{1,5}")


def plate_codes(emirate):
    """The codes known for an emirate's private cars, with the date the lists were read. None if the emirate is unknown."""
    e = _find_emirate(emirate)
    if not e:
        return None
    p = PLATES[e["iso"]]
    return {
        "emirate": e["iso"],
        "code_shape": p["code_shape"],
        "codes": list(p["codes"]),
        "seen_once": list(p["seen_once"]),
        "as_of": PLATES_AS_OF,
    }


def validate_plate(emirate, code, number, strict=False):
    """Check a private-car plate given as three parts, e.g. ("Dubai", "AA", "1234") or ("AE-AZ", "5", "12345").

    The code may be empty: older plates carry none.

    Errors: unknown_emirate, invalid_code, invalid_number, and with strict=True also unknown_code.
    On success: value ("Dubai AA 1234"), emirate (ISO code), code, number, known_code (True, False,
    or None when there is no code) and as_of (the date of the code lists).
    """
    e = _find_emirate(emirate)
    if not e:
        return fail("unknown_emirate")
    p = PLATES[e["iso"]]

    c = tidy(code).upper()
    if p["code_shape"] == "digits":
        c = squeeze(_CODE_PREFIX.sub("", c))
        if c and not _DIGIT_CODE.fullmatch(c):
            return fail("invalid_code")
        if c:
            c = str(int(c))
        if c == "0":
            return fail("invalid_code")
    else:
        c = squeeze(c)
        if c and not _LETTER_CODE.fullmatch(c):
            return fail("invalid_code")

    n = squeeze(number)
    if not _NUMBER.fullmatch(n) or int(n) < 1:
        return fail("invalid_number")
    num = str(int(n))

    known = (c in p["codes"] or c in p["seen_once"]) if c else None
    if strict and known is False:
        return fail("unknown_code")
    return ok(
        " ".join(x for x in (e["en"], c, num) if x),
        emirate=e["iso"],
        code=c,
        number=num,
        known_code=known,
        as_of=PLATES_AS_OF,
    )


def is_plate(emirate, code, number, strict=False):
    return validate_plate(emirate, code, number, strict=strict)["valid"]


def format_plate(emirate, code, number, lang="en"):
    """'Dubai AA 1234', or with lang "ar" 'دبي AA 1234'. Raises ValueError on an invalid plate."""
    r = validate_plate(emirate, code, number)
    if not r["valid"]:
        raise ValueError("not a UAE plate (%s)" % r["error"])
    if lang != "ar":
        return r["value"]
    return " ".join(x for x in (_find_emirate(r["emirate"])["ar"], r["code"], r["number"]) if x)
