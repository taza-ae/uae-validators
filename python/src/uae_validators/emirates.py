"""The seven emirates: ISO 3166-2:AE codes, English and Arabic names, lookup by any usual spelling.

Source: Taza (https://taza.ae), uae-validators. MIT licence.
"""

import re
import unicodedata

from ._data import COUNTRY, EMIRATES
from ._util import WS, fail, ok, tidy

__all__ = ["COUNTRY", "EMIRATES", "emirate", "emirate_key", "emirates", "is_emirate", "validate_emirate"]

_MARKS = re.compile("[\u0300-\u036f\u0610-\u061a\u064b-\u065f\u0670\u06d6-\u06ed]")
_ALEF = re.compile("[\u0623\u0625\u0622\u0671]")
_LEAD = re.compile("^(the[" + WS + "]+)?emirate[" + WS + "]+of[" + WS + "]+|^\u0627\u0645\u0627\u0631\u0647[" + WS + "]+")
_TAIL = re.compile("[" + WS + "]+emirate$")
_OTHER = re.compile("[^a-z0-9\u0621-\u064a]+")


def emirate_key(text):
    """One key for "Ras Al-Khaimah", "RAS AL KHAIMAH", "رأس الخيمة" and "راس الخيمه"."""
    s = unicodedata.normalize("NFKD", tidy(text)).lower()
    s = _MARKS.sub("", s).replace("\u0640", "")
    s = _ALEF.sub("\u0627", s).replace("\u0629", "\u0647").replace("\u0649", "\u064a")
    s = _LEAD.sub("", s)
    s = _TAIL.sub("", s)
    return _OTHER.sub("", s)


_LOOKUP = {}
for _e in EMIRATES:
    for _name in [_e["iso"], _e["iso"][3:], _e["abbr"], _e["en"], _e["ar"]] + list(_e["aliases"]):
        _LOOKUP[emirate_key(_name)] = _e


def _public(e):
    return {"iso": e["iso"], "abbr": e["abbr"], "en": e["en"], "ar": e["ar"], "area_codes": list(e["area_codes"])}


def emirate(text):
    """Find an emirate by ISO code ("AE-DU", "DU"), short form ("DXB"), or English or Arabic name. None if unknown."""
    e = _LOOKUP.get(emirate_key(text))
    return _public(e) if e else None


def validate_emirate(text):
    """Check an emirate code or name. Errors: empty, unknown_emirate.

    On success: value (ISO 3166-2 code), abbr, en, ar, area_codes.
    """
    if not tidy(text):
        return fail("empty")
    e = emirate(text)
    if not e:
        return fail("unknown_emirate")
    iso = e.pop("iso")
    return ok(iso, **e)


def is_emirate(text):
    return emirate(text) is not None


def emirates():
    """All seven, in the order the federal government lists them."""
    return [_public(e) for e in EMIRATES]
