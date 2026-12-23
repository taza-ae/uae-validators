"""uae-validators: validate and format UAE identifiers.

Emirates ID, Tax Registration Number and TIN, IBAN, mobile and landline numbers, vehicle plate codes,
P.O. boxes, emirate codes and Makani numbers. Every rule and its official source: RULES.md in
the repository. The JavaScript twin (npm "uae-validators") gives the same answers; both replay
one shared test file.

Source: Taza (https://taza.ae), uae-validators. MIT licence.
"""

from ._util import luhn_valid, western_digits
from .emirates import COUNTRY, emirate, emirate_key, emirates, is_emirate, validate_emirate
from .emirates_id import format_emirates_id, is_emirates_id, sample_emirates_id, validate_emirates_id
from .iban import build_iban, compact_iban, format_iban, is_iban, validate_iban
from .makani import format_makani, is_makani, validate_makani
from .phone import (
    format_phone,
    is_landline,
    is_mobile,
    is_phone,
    validate_landline,
    validate_mobile,
    validate_phone,
)
from .plate import format_plate, is_plate, plate_codes, validate_plate
from .po_box import format_po_box, is_po_box, validate_po_box
from .trn import format_trn, is_tin, is_trn, sample_trn, validate_tin, validate_trn

__version__ = "1.0.0"

__all__ = [
    "COUNTRY",
    "build_iban",
    "compact_iban",
    "emirate",
    "emirate_key",
    "emirates",
    "format_emirates_id",
    "format_iban",
    "format_makani",
    "format_phone",
    "format_plate",
    "format_po_box",
    "format_trn",
    "is_emirate",
    "is_emirates_id",
    "is_iban",
    "is_landline",
    "is_makani",
    "is_mobile",
    "is_phone",
    "is_plate",
    "is_po_box",
    "is_tin",
    "is_trn",
    "luhn_valid",
    "plate_codes",
    "sample_emirates_id",
    "sample_trn",
    "validate_emirate",
    "validate_emirates_id",
    "validate_iban",
    "validate_landline",
    "validate_makani",
    "validate_mobile",
    "validate_phone",
    "validate_plate",
    "validate_po_box",
    "validate_tin",
    "validate_trn",
    "western_digits",
]
