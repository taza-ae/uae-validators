#!/usr/bin/env python3
"""Build tests/vectors.json, the test set both packages replay.

    python3 tools/make_vectors.py          rewrite tests/vectors.json
    python3 tools/make_vectors.py --check  exit 1 if the file is out of date (run in CI)

Every case below is written by hand with the answer we expect: valid with a value, or the error
code. The script runs the Python package on each input, stops if any answer differs from the
hand-written one, and stores the full result. The JavaScript tests then have to produce exactly
the same result, field for field.

All identifiers here are made up. Emirates ID numbers come from sample_emirates_id(), tax
numbers from sample_trn(); IBANs
from build_iban() with invented account numbers; phone numbers use the ranges of the numbering
plan with filler digits. Do not add a real person's number to this file.
"""

import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "python" / "src"))

import uae_validators as uv  # noqa: E402

OUT = ROOT / "tests" / "vectors.json"
CASES = []


def ok(fn, args, value, **options):
    CASES.append((fn, list(args) if isinstance(args, (list, tuple)) else [args], options, ("ok", value)))


def bad(fn, args, error, **options):
    CASES.append((fn, list(args) if isinstance(args, (list, tuple)) else [args], options, ("bad", error)))


def gives(fn, args, result, **options):
    CASES.append((fn, list(args) if isinstance(args, (list, tuple)) else [args], options, ("gives", result)))


def raises(fn, args, **options):
    CASES.append((fn, list(args) if isinstance(args, (list, tuple)) else [args], options, ("raises", None)))


# ---------------------------------------------------------------- Emirates ID
EID = uv.sample_emirates_id(1990, 1234567)  # 784199012345676
ok("validate_emirates_id", EID, EID)
ok("validate_emirates_id", "784-1990-1234567-6", EID)
ok("validate_emirates_id", "784 1990 1234567 6", EID)
ok("validate_emirates_id", " 784-1990-1234567-6 ", EID)
ok("validate_emirates_id", "٧٨٤-١٩٩٠-١٢٣٤٥٦٧-٦", EID)
ok("validate_emirates_id", "۷۸۴۱۹۹۰۱۲۳۴۵۶۷۶", EID)
ok("validate_emirates_id", "\u200f784-1990-1234567-6\u200e", EID)
ok("validate_emirates_id", "784\u20111990\u20111234567\u20116", EID)
for year, serial in ((1950, 1), (1971, 9999999), (2000, 0), (2015, 7654321), (2024, 5550123), (1900, 42)):
    n = uv.sample_emirates_id(year, serial)
    ok("validate_emirates_id", n, n)
    ok("validate_emirates_id", n, n, check_digit="require")
# a wrong last digit: valid by default (reported in "luhn"), an error only on request
ok("validate_emirates_id", "784-1990-1234567-5", "784199012345675")
bad("validate_emirates_id", "784-1990-1234567-5", "invalid_checksum", check_digit="require")
bad("validate_emirates_id", "784-1990-1234576-6", "invalid_checksum", check_digit="require")
# the four digits after 784 are not checked: the authority says they need not be a birth year
ok("validate_emirates_id", "784-0000-1234567-6", "784000012345676")
ok("validate_emirates_id", "784-2990-1234567-6", "784299012345676")
# the placeholder printed in the federal design system's own pattern page: fails the Luhn formula, still a valid shape
ok("validate_emirates_id", "784-1945-1234567-0", "784194512345670")
bad("validate_emirates_id", "", "empty")
bad("validate_emirates_id", "   ", "empty")
bad("validate_emirates_id", "784-1990-1234567", "invalid_length")
bad("validate_emirates_id", "784-1990-1234567-61", "invalid_length")
bad("validate_emirates_id", "7841990123456", "invalid_length")
bad("validate_emirates_id", "784-1990-12345A7-6", "invalid_characters")
bad("validate_emirates_id", "784_1990_1234567_6", "invalid_characters")
ok("validate_emirates_id", "ID 784199012345676", EID)
ok("validate_emirates_id", "Emirates ID: 784-1990-1234567-6", EID)
ok("validate_emirates_id", "EMIRATES ID NO. 784-1990-1234567-6", EID)
bad("validate_emirates_id", "Emirates ID", "empty")
bad("validate_emirates_id", "Passport 784199012345676", "invalid_characters")
bad("validate_emirates_id", "682-1990-1234567-6", "invalid_country_code")
bad("validate_emirates_id", "971-1990-1234567-6", "invalid_country_code")
# stand-ins used in health claims for a patient without a card
bad("validate_emirates_id", "000-0000-0000000-0", "placeholder")
bad("validate_emirates_id", "111-1111-1111111-1", "placeholder")
bad("validate_emirates_id", "222222222222222", "placeholder")
bad("validate_emirates_id", "999-9999-9999999-9", "placeholder")
bad("validate_emirates_id", "333-3333-3333333-3", "invalid_country_code")
gives("is_emirates_id", EID, True)
gives("is_emirates_id", "784-1990-1234567-5", True)
gives("is_emirates_id", "784-1990-1234567-5", False, check_digit="require")
gives("is_emirates_id", "12345", False)
gives("format_emirates_id", EID, "784-1990-1234567-6")
gives("format_emirates_id", "784 1990 1234567 6", "784-1990-1234567-6")
raises("format_emirates_id", "784-1990")
raises("validate_emirates_id", EID, check_digit="strict")
gives("sample_emirates_id", [1990, 1234567], EID)
gives("sample_emirates_id", [2001, 7], "784200100000072")
raises("sample_emirates_id", [19900, 1])

# ------------------------------------------------------------------------ TRN
TRN = uv.sample_trn(12345)  # 100012345300003: made up, with a correct TIN check digit
ok("validate_trn", TRN, TRN)
ok("validate_trn", "1000-1234-5300-003", TRN)
ok("validate_trn", "100 012 345 300 003", TRN)
ok("validate_trn", "TRN " + TRN, TRN)
ok("validate_trn", "TRN: " + TRN, TRN)
ok("validate_trn", "TRN No. " + TRN, TRN)
ok("validate_trn", "trn" + TRN, TRN)
ok("validate_trn", "١٠٠٠١٢٣٤٥٣٠٠٠٠٣", TRN)
ok("validate_trn", TRN, TRN, check_digit="require")
ok("validate_trn", TRN, TRN, vat_only=True)
for business in (1, 99999999, 2762020, 40000000, 87654321):
    n = uv.sample_trn(business)
    ok("validate_trn", n, n, check_digit="require", vat_only=True)
# a wrong check digit in the TIN: valid by default (reported in "luhn"), an error on request
ok("validate_trn", "100012345400003", "100012345400003")
bad("validate_trn", "100012345400003", "invalid_checksum", check_digit="require")
ok("validate_trn", "100000000000003", "100000000000003")
bad("validate_trn", "100000000000003", "invalid_checksum", check_digit="require")
# not ending with 03: another tax type; an error only when a VAT number is asked for
ok("validate_trn", "100012345300001", "100012345300001")
bad("validate_trn", "100012345300001", "not_vat", vat_only=True)
bad("validate_trn", "100012345300030", "not_vat", vat_only=True)
# the second and third digits are not required to be 00
ok("validate_trn", "104987654300003", "104987654300003")
bad("validate_trn", "", "empty")
bad("validate_trn", "TRN", "empty")
bad("validate_trn", "10001234530000", "invalid_length")
bad("validate_trn", "1000123453000033", "invalid_length")
bad("validate_trn", "1000123453", "invalid_length")
bad("validate_trn", "10001234530000A", "invalid_characters")
bad("validate_trn", "AE100012345300003", "invalid_characters")
bad("validate_trn", "200012345300003", "invalid_prefix")
bad("validate_trn", "000012345300003", "invalid_prefix")
bad("validate_trn", "784199012345676", "invalid_prefix")
gives("is_trn", TRN, True)
gives("is_trn", "100-1234", False)
gives("is_trn", "100012345400003", False, check_digit="require")
gives("format_trn", "TRN: 1000 1234 5300 003", TRN)
raises("format_trn", "12345")
raises("validate_trn", TRN, check_digit="yes")
gives("sample_trn", [12345], "100012345300003")
gives("sample_trn", ["00000001"], "100000001600003")
raises("sample_trn", [123456789])
ok("validate_tin", "1000123453", "1000123453")
ok("validate_tin", "TIN 1000123453", "1000123453")
ok("validate_tin", "1000123453", "1000123453", check_digit="require")
ok("validate_tin", "1000123454", "1000123454")
bad("validate_tin", "1000123454", "invalid_checksum", check_digit="require")
bad("validate_tin", "", "empty")
bad("validate_tin", "100012345", "invalid_length")
bad("validate_tin", TRN, "invalid_length")
bad("validate_tin", "2000123453", "invalid_prefix")
bad("validate_tin", "10001234S3", "invalid_characters")
gives("is_tin", "1000123453", True)
gives("is_tin", "1000123454", False, check_digit="require")

# ----------------------------------------------------------------------- IBAN
IBAN = uv.build_iban("033", "1234567890123456")  # AE070331234567890123456
ok("validate_iban", IBAN, IBAN)
ok("validate_iban", "AE07 0331 2345 6789 0123 456", IBAN)
ok("validate_iban", "ae07 0331 2345 6789 0123 456", IBAN)
ok("validate_iban", "AE07-0331-2345-6789-0123-456", IBAN)
ok("validate_iban", "IBAN AE07 0331 2345 6789 0123 456", IBAN)
ok("validate_iban", "IBAN: AE070331234567890123456", IBAN)
ok("validate_iban", "AE٠٧٠٣٣١٢٣٤٥٦٧٨٩٠١٢٣٤٥٦", IBAN)
ok("validate_iban", "\u202aAE07 0331 2345 6789 0123 456\u202c", IBAN)
ok("validate_iban", "AE07\u00a00331\u00a02345\u00a06789\u00a00123\u00a0456", IBAN)
for bank, account in (("026", "0000001234567890"), ("035", "9999999999999999"), ("003", "0000000000000001"),
                      ("046", "0123456789012345"), ("000", "0000000000000000"), ("999", "1111222233334444")):
    n = uv.build_iban(bank, account)
    ok("validate_iban", n, n)
bad("validate_iban", "", "empty")
bad("validate_iban", "IBAN", "empty")
bad("validate_iban", "AE08 0331 2345 6789 0123 456", "invalid_checksum")
bad("validate_iban", "AE07 0331 2345 6789 0123 465", "invalid_checksum")
bad("validate_iban", "AE07 0332 2345 6789 0123 456", "invalid_checksum")
bad("validate_iban", "AE00 0331 2345 6789 0123 456", "invalid_checksum")
bad("validate_iban", "AE07 0331 2345 6789 0123 45", "invalid_length")
bad("validate_iban", "AE07 0331 2345 6789 0123 4567", "invalid_length")
bad("validate_iban", "AE07", "invalid_length")
bad("validate_iban", "AE07 0331 2345 6789 0123 45X", "invalid_characters")
bad("validate_iban", "AE07 0331 2345 6789 0123 45é", "invalid_characters")
bad("validate_iban", "0331234567890123456", "invalid_characters")
bad("validate_iban", "A1070331234567890123456", "invalid_characters")
bad("validate_iban", "GB82 WEST 1234 5698 7654 32", "not_uae")
bad("validate_iban", "SA03 8000 0000 6080 1016 7519", "not_uae")
bad("validate_iban", "DE89 3704 0044 0532 0130 00", "not_uae")
# check digits 00, 01 and 99: MOD 97 leaves 1, but the formula never gives them
for never, real in (("AE990330000000000000022", "AE020330000000000000022"), ("AE010330000000000000040", "AE980330000000000000040"),
                    ("AE000330000000000000058", "AE970330000000000000058")):
    bad("validate_iban", never, "invalid_checksum")
    ok("validate_iban", real, real)
gives("is_iban", "AE99 0330 0000 0000 0000 022", False)
raises("format_iban", "AE990330000000000000022")
gives("is_iban", IBAN, True)
gives("is_iban", "AE08 0331 2345 6789 0123 456", False)
gives("format_iban", IBAN, "AE07 0331 2345 6789 0123 456")
gives("format_iban", "ae070331234567890123456", "AE07 0331 2345 6789 0123 456")
raises("format_iban", "AE07")
gives("compact_iban", "iban ae07 0331 2345 6789 0123 456", IBAN)
gives("build_iban", ["033", "1234567890123456"], IBAN)
gives("build_iban", ["026", "1234567890"], uv.build_iban("026", "0000001234567890"))
raises("build_iban", ["33", "1234567890123456"])
raises("build_iban", ["033", "12345678901234567"])

# ---------------------------------------------------------------------- phone
MOBILE = "+971501234567"
for text in ("+971 50 123 4567", "+971501234567", "00971501234567", "00 971 50 123 4567", "0501234567",
             "050 123 4567", "050-123-4567", "050.123.4567", "(050) 123 4567", "501234567", "50 123 4567",
             "971501234567", "971 50 123 4567", "+971 (0)50 123 4567", "+971 (0) 50 123 4567", "+9710501234567",
             "9710501234567", "tel:+971-50-123-4567", "TEL:+971501234567", "٠٥٠ ١٢٣ ٤٥٦٧", "+٩٧١ ٥٠ ١٢٣ ٤٥٦٧",
             "۰۵۰۱۲۳۴۵۶۷", "\u200e+971 50 123 4567\u200e", "+971\u00a050\u00a0123\u00a04567", "  0501234567  ",
             "050/1234567"):
    ok("validate_phone", text, MOBILE)
    ok("validate_mobile", text, MOBILE)
for prefix in ("50", "52", "53", "54", "55", "56", "58"):
    ok("validate_phone", "0%s 765 4321" % prefix, "+971%s7654321" % prefix)
    ok("validate_mobile", "+971 %s 000 0000" % prefix, "+971%s0000000" % prefix)
for prefix in ("51", "57", "59"):
    bad("validate_phone", "0%s 765 4321" % prefix, "invalid_prefix")
    bad("validate_mobile", "+971 %s 765 4321" % prefix, "invalid_prefix")
# landlines: area code + ABC XXXX, A from 2 to 8
for area in ("2", "3", "4", "6", "7", "9"):
    ok("validate_phone", "0%s 234 5678" % area, "+971%s2345678" % area)
    ok("validate_landline", "+971 %s 876 5432" % area, "+971%s8765432" % area)
    bad("validate_phone", "0%s 123 4567" % area, "invalid_prefix")
    bad("validate_phone", "0%s 923 4567" % area, "invalid_prefix")
    bad("validate_phone", "0%s 023 4567" % area, "invalid_prefix")
ok("validate_phone", "04 234 5678", "+97142345678")
ok("validate_phone", "+971 4 234 5678", "+97142345678")
ok("validate_phone", "+971 (0)4 234 5678", "+97142345678")
ok("validate_phone", "0097142345678", "+97142345678")
ok("validate_phone", "42345678", "+97142345678")
ok("validate_phone", "97142345678", "+97142345678")
ok("validate_phone", "+971 04 234 5678", "+97142345678")
# eight digits that start 971 are a Fujairah landline, not a country code with five digits
ok("validate_phone", "97122345", "+97197122345")
ok("validate_landline", "09 712 2345", "+97197122345")
bad("validate_phone", "01 234 5678", "invalid_prefix")
bad("validate_phone", "05 234 5678", "invalid_length")
bad("validate_phone", "08 234 5678", "invalid_prefix")
# service ranges
ok("validate_phone", "800 12345", "+97180012345")
ok("validate_phone", "80012", "+97180012")
ok("validate_phone", "800 123456789", "+971800123456789")
ok("validate_phone", "+971 800 4567", "+9718004567")
ok("validate_phone", "0800 12345", "+97180012345")
bad("validate_phone", "8001", "invalid_length")
bad("validate_phone", "800 1234567890", "invalid_length")
ok("validate_phone", "600 212345", "+971600212345")
ok("validate_phone", "600 5 12345", "+971600512345")
bad("validate_phone", "600 312345", "invalid_prefix")
bad("validate_phone", "600 21234", "invalid_length")
ok("validate_phone", "400 212345", "+971400212345")
ok("validate_phone", "700 012345", "+971700012345")
ok("validate_phone", "700 512345", "+971700512345")
bad("validate_phone", "700 112345", "invalid_prefix")
ok("validate_phone", "900 012345", "+971900012345")
ok("validate_phone", "900 212345", "+971900212345")
bad("validate_phone", "900 112345", "invalid_prefix")
bad("validate_phone", "200 012345", "invalid_length")
# 500 is a reserved service range in the plan, but the same nine digits are the mobile number 050 001 2345
ok("validate_phone", "500 012345", "+971500012345")
# wrong country, wrong characters, wrong length
bad("validate_phone", "+44 20 7946 0958", "not_uae")
bad("validate_phone", "+966 50 123 4567", "not_uae")
bad("validate_phone", "+1 212 555 0123", "not_uae")
bad("validate_phone", "0044 20 7946 0958", "not_uae")
bad("validate_phone", "+97", "not_uae")
bad("validate_phone", "", "empty")
bad("validate_phone", "   ", "empty")
bad("validate_phone", "050 123 456", "invalid_length")
bad("validate_phone", "050 123 45678", "invalid_length")
bad("validate_phone", "+971 50 123 456", "invalid_length")
bad("validate_phone", "+971", "invalid_length")
bad("validate_phone", "04 234 567", "invalid_length")
bad("validate_phone", "04 234 56789", "invalid_length")
bad("validate_phone", "050 123 4567 ext 12", "invalid_characters")
bad("validate_phone", "050-123-456O", "invalid_characters")
bad("validate_phone", "call me", "invalid_characters")
bad("validate_phone", "+971+501234567", "invalid_characters")
bad("validate_phone", "050 123 4567;ext=1", "invalid_characters")
bad("validate_phone", "123", "invalid_length")
bad("validate_phone", "999", "invalid_length")
bad("validate_mobile", "04 234 5678", "not_mobile")
bad("validate_mobile", "800 12345", "not_mobile")
bad("validate_mobile", "", "empty")
bad("validate_landline", "050 123 4567", "not_landline")
bad("validate_landline", "600 512345", "not_landline")
bad("validate_landline", "04 123 4567", "invalid_prefix")
gives("is_phone", "050 123 4567", True)
gives("is_phone", "051 123 4567", False)
gives("is_mobile", "050 123 4567", True)
gives("is_mobile", "04 234 5678", False)
gives("is_landline", "04 234 5678", True)
gives("is_landline", "050 123 4567", False)
gives("format_phone", "0501234567", "+971 50 123 4567")
gives("format_phone", ["0501234567", "international"], "+971 50 123 4567")
gives("format_phone", ["0501234567", "e164"], "+971501234567")
gives("format_phone", ["+971501234567", "national"], "050 123 4567")
gives("format_phone", ["+971501234567", "rfc3966"], "tel:+971-50-123-4567")
gives("format_phone", ["042345678", "international"], "+971 4 234 5678")
gives("format_phone", ["+97142345678", "national"], "04 234 5678")
gives("format_phone", ["80012345", "national"], "800 12345")
gives("format_phone", ["80012345", "international"], "+971 800 12345")
gives("format_phone", ["600512345", "national"], "600 512345")
gives("format_phone", ["700012345", "national"], "700 0 12345")
gives("format_phone", ["900212345", "international"], "+971 900 2 12345")
raises("format_phone", "051 123 4567")
raises("format_phone", ["0501234567", "pretty"])

# ---------------------------------------------------------------------- plate
ok("validate_plate", ["Dubai", "A", "12345"], "Dubai A 12345")
ok("validate_plate", ["Dubai", "AA", "1234"], "Dubai AA 1234")
ok("validate_plate", ["DXB", "aa", "1"], "Dubai AA 1")
ok("validate_plate", ["AE-DU", "Z", "99999"], "Dubai Z 99999")
ok("validate_plate", ["دبي", "B", "١٢٣"], "Dubai B 123")
ok("validate_plate", ["Dubai", "", "12345"], "Dubai 12345")
ok("validate_plate", ["Dubai", None, "12345"], "Dubai 12345")
ok("validate_plate", ["Dubai", "A", "00123"], "Dubai A 123")
ok("validate_plate", ["Dubai", "A", 123], "Dubai A 123")
ok("validate_plate", ["Dubai", "QQ", "77"], "Dubai QQ 77")  # shape is right, code is not in the lists
bad("validate_plate", ["Dubai", "QQ", "77"], "unknown_code", strict=True)
ok("validate_plate", ["Dubai", "AA", "77"], "Dubai AA 77", strict=True)
ok("validate_plate", ["Dubai", "", "77"], "Dubai 77", strict=True)
ok("validate_plate", ["Abu Dhabi", "5", "12345"], "Abu Dhabi 5 12345")
ok("validate_plate", ["AUH", "17", "1"], "Abu Dhabi 17 1")
ok("validate_plate", ["أبوظبي", "50", "50"], "Abu Dhabi 50 50")
ok("validate_plate", ["Abu Dhabi", "AD 5", "12345"], "Abu Dhabi 5 12345")
ok("validate_plate", ["Abu Dhabi", "05", "12345"], "Abu Dhabi 5 12345")
ok("validate_plate", ["Abu Dhabi", "Category 11", "999"], "Abu Dhabi 11 999")
ok("validate_plate", ["Abu Dhabi", "", "12345"], "Abu Dhabi 12345")
ok("validate_plate", ["Abu Dhabi", "99", "1"], "Abu Dhabi 99 1")
bad("validate_plate", ["Abu Dhabi", "99", "1"], "unknown_code", strict=True)
ok("validate_plate", ["Sharjah", "3", "45678"], "Sharjah 3 45678")
ok("validate_plate", ["SHJ", "SHJ 2", "100"], "Sharjah 2 100")
ok("validate_plate", ["Sharjah", "", "45678"], "Sharjah 45678")
ok("validate_plate", ["Ajman", "H", "5555"], "Ajman H 5555")
ok("validate_plate", ["Umm Al Quwain", "X", "10"], "Umm Al Quwain X 10")
ok("validate_plate", ["UAQ", "a", "12"], "Umm Al Quwain A 12")
ok("validate_plate", ["Ras Al Khaimah", "V", "7"], "Ras Al Khaimah V 7")
ok("validate_plate", ["RAK", "", "7000"], "Ras Al Khaimah 7000")
ok("validate_plate", ["Fujairah", "M", "31313"], "Fujairah M 31313")
ok("validate_plate", ["الفجيرة", "K", "9"], "Fujairah K 9")
bad("validate_plate", ["Bahrain", "A", "1"], "unknown_emirate")
bad("validate_plate", ["", "A", "1"], "unknown_emirate")
bad("validate_plate", ["Dubai", "7", "12345"], "invalid_code")
bad("validate_plate", ["Dubai", "AAA", "12345"], "invalid_code")
bad("validate_plate", ["Dubai", "A1", "12345"], "invalid_code")
bad("validate_plate", ["Dubai", "أ", "12345"], "invalid_code")
bad("validate_plate", ["Abu Dhabi", "A", "12345"], "invalid_code")
bad("validate_plate", ["Abu Dhabi", "123", "12345"], "invalid_code")
bad("validate_plate", ["Abu Dhabi", "0", "12345"], "invalid_code")
bad("validate_plate", ["Sharjah", "B", "1"], "invalid_code")
bad("validate_plate", ["Dubai", "A", "123456"], "invalid_number")
bad("validate_plate", ["Dubai", "A", "0"], "invalid_number")
bad("validate_plate", ["Dubai", "A", "00000"], "invalid_number")
bad("validate_plate", ["Dubai", "A", ""], "invalid_number")
bad("validate_plate", ["Dubai", "A", "12A"], "invalid_number")
gives("is_plate", ["Dubai", "A", "12345"], True)
gives("is_plate", ["Dubai", "A", "123456"], False)
gives("is_plate", ["Ajman", "Z", "5"], True)
gives("is_plate", ["Ajman", "Z", "5"], False, strict=True)
gives("format_plate", ["dxb", "aa", "0012"], "Dubai AA 12")
gives("format_plate", ["Dubai", "AA", "12", "ar"], "دبي AA 12")
gives("format_plate", ["Abu Dhabi", "5", "12345", "ar"], "أبوظبي 5 12345")
raises("format_plate", ["Dubai", "A", "123456"])
gives("plate_codes", "Sharjah", {"emirate": "AE-SH", "code_shape": "digits", "codes": ["1", "2", "3", "4", "5"],
                                 "seen_once": ["7"], "as_of": "2026-12-23"})
gives("plate_codes", "Ajman", {"emirate": "AE-AJ", "code_shape": "letters",
                               "codes": ["A", "B", "C", "D", "E", "F", "H", "K"], "seen_once": [],
                               "as_of": "2026-12-23"})
gives("plate_codes", "Oman", None)

# --------------------------------------------------------------------- PO box
for text in ("12345", "P.O. Box 12345", "PO Box 12345", "P.O.Box 12345", "PO Box: 12345", "P O Box 12345",
             "POB 12345", "P.O.B. 12345", "Post Office Box 12345", "Box 12345", "po box no. 12345",
             "P.O. Box No 12345", "P.O. Box #12345", "ص.ب 12345", "ص. ب. 12345", "ص ب ١٢٣٤٥", "صندوق بريد 12345",
             "صندوق البريد رقم ١٢٣٤٥", "012345", "12 345", " 12345 "):
    ok("validate_po_box", text, "12345")
ok("validate_po_box", "1", "1")
ok("validate_po_box", "P.O. Box 999999", "999999")
ok("validate_po_box", "P.O. Box 500001", "500001")
bad("validate_po_box", "", "empty")
bad("validate_po_box", "P.O. Box", "empty")
bad("validate_po_box", "ص.ب", "empty")
bad("validate_po_box", "0", "invalid_number")
bad("validate_po_box", "P.O. Box 0000", "invalid_number")
bad("validate_po_box", "1234567", "invalid_length")
bad("validate_po_box", "P.O. Box 12345678", "invalid_length")
bad("validate_po_box", "12345 Dubai", "invalid_characters")
bad("validate_po_box", "P.O. Box 12A45", "invalid_characters")
bad("validate_po_box", "Flat 12", "invalid_characters")
bad("validate_po_box", "12-345", "invalid_characters")
gives("is_po_box", "P.O. Box 12345", True)
gives("is_po_box", "Flat 12", False)
gives("format_po_box", "12345", "P.O. Box 12345")
gives("format_po_box", ["po box 012345", "en"], "P.O. Box 12345")
gives("format_po_box", ["P.O. Box 12345", "ar"], "ص.ب 12345")
raises("format_po_box", "Flat 12")

# -------------------------------------------------------------------- emirate
SPELLINGS = {
    "AE-AZ": ["Abu Dhabi", "abu dhabi", "ABU DHABI", "Abu-Dhabi", "AbuDhabi", "AE-AZ", "ae-az", "AZ", "AUH", "auh",
              "Abu Zaby", "Abū Z̧aby", "أبوظبي", "أبو ظبي", "ابوظبي", "ابو ظبي", "إمارة أبوظبي", "Emirate of Abu Dhabi",
              "Abu Dhabi Emirate"],
    "AE-DU": ["Dubai", "dubai", "DUBAI", " Dubai ", "AE-DU", "DU", "DXB", "Dubayy", "دبي", "دبى", "إمارة دبي",
              "Emirate of Dubai", "The Emirate of Dubai"],
    "AE-SH": ["Sharjah", "SHJ", "AE-SH", "SH", "Ash Shariqah", "Ash Shāriqah", "Al Shariqah", "الشارقة", "الشارقه",
              "شارقة", "إمارة الشارقة"],
    "AE-AJ": ["Ajman", "AJM", "AE-AJ", "AJ", "‘Ajmān", "Ujman", "عجمان", "إمارة عجمان"],
    "AE-UQ": ["Umm Al Quwain", "Umm al Quwain", "Umm Al-Quwain", "Umm al Qaiwain", "Umm al Qaywayn", "Umm Al Quwwain",
              "UAQ", "AE-UQ", "UQ", "أم القيوين", "ام القيوين", "أمّ القيوين"],
    "AE-RK": ["Ras Al Khaimah", "Ras al-Khaimah", "Ras Al-Khaimah", "RAS AL KHAIMAH", "Ras al Khaymah",
              "Ra’s al Khaymah", "RAK", "AE-RK", "RK", "رأس الخيمة", "راس الخيمة", "راس الخيمه"],
    "AE-FU": ["Fujairah", "Al Fujairah", "Al Fujayrah", "Fujeirah", "FUJ", "AE-FU", "FU", "الفجيرة", "الفجيره",
              "فجيرة", "إمارة الفجيرة"],
}
for iso, names in SPELLINGS.items():
    for name in names:
        ok("validate_emirate", name, iso)
for text in ("Al Ain", "Khor Fakkan", "UAE", "AE", "Oman", "Dubai Marina", "AE-XX", "Abu", "العين", "Sharjah, UAE"):
    bad("validate_emirate", text, "unknown_emirate")
bad("validate_emirate", "", "empty")
bad("validate_emirate", "  ", "empty")
gives("is_emirate", "RAK", True)
gives("is_emirate", "Al Ain", False)
gives("emirate", "dxb", {"iso": "AE-DU", "abbr": "DXB", "en": "Dubai", "ar": "دبي", "area_codes": ["4"]})
gives("emirate", "أبوظبي", {"iso": "AE-AZ", "abbr": "AUH", "en": "Abu Dhabi", "ar": "أبوظبي", "area_codes": ["2", "3"]})
gives("emirate", "Muscat", None)
gives("emirates", [], [uv.emirate(c) for c in ("AE-AZ", "AE-DU", "AE-SH", "AE-AJ", "AE-UQ", "AE-RK", "AE-FU")])

# --------------------------------------------------------------------- makani
ok("validate_makani", "30032 95320", "3003295320")
ok("validate_makani", "3003295320", "3003295320")
ok("validate_makani", "30032-95320", "3003295320")
ok("validate_makani", "٣٠٠٣٢ ٩٥٣٢٠", "3003295320")
ok("validate_makani", " 30032  95320 ", "3003295320")
ok("validate_makani", "00000 00001", "0000000001")
bad("validate_makani", "", "empty")
bad("validate_makani", "30032 9532", "invalid_length")
bad("validate_makani", "30032 953201", "invalid_length")
bad("validate_makani", "30032 9532O", "invalid_characters")
ok("validate_makani", "Makani 30032 95320", "3003295320")
ok("validate_makani", "Makani No: 30032 95320", "3003295320")
ok("validate_makani", "مكاني ٣٠٠٣٢ ٩٥٣٢٠", "3003295320")
bad("validate_makani", "Makani", "empty")
bad("validate_makani", "Building 30032 95320", "invalid_characters")
gives("is_makani", "30032 95320", True)
gives("is_makani", "30032", False)
gives("format_makani", "3003295320", "30032 95320")
raises("format_makani", "30032")

# -------------------------------------------------------------------- helpers
gives("western_digits", "٠١٢٣٤٥٦٧٨٩", "0123456789")
gives("western_digits", "۰۱۲۳۴۵۶۷۸۹", "0123456789")
gives("western_digits", "０１２３", "0123")
gives("western_digits", "ص.ب ١٢٣", "ص.ب 123")
gives("luhn_valid", "79927398713", True)
gives("luhn_valid", "79927398710", False)


def build():
    out = []
    for fn, args, options, (kind, want) in CASES:
        func = getattr(uv, fn)
        label = "%s(%s%s)" % (fn, json.dumps(args, ensure_ascii=False)[1:-1], ", %r" % options if options else "")
        case = {"fn": fn, "args": args}
        if options:
            case["options"] = options
        if kind == "raises":
            try:
                func(*args, **options)
            except ValueError:
                case["raises"] = True
            else:
                sys.exit("expected an error from " + label)
        else:
            got = func(*args, **options)
            if kind == "ok" and not (got["valid"] and got["value"] == want):
                sys.exit("expected %r from %s, got %r" % (want, label, got))
            if kind == "bad" and not (got["valid"] is False and got["error"] == want):
                sys.exit("expected error %r from %s, got %r" % (want, label, got))
            if kind == "gives" and got != want:
                sys.exit("expected %r from %s, got %r" % (want, label, got))
            case["out"] = got
        out.append(case)
    doc = {
        "about": "Shared test vectors of uae-validators (https://github.com/taza-ae/uae-validators). "
                 "Built by tools/make_vectors.py; replayed by js/test and python/tests. "
                 "Every identifier is made up. Field names are in snake_case; the JavaScript package "
                 "returns the same fields in camelCase.",
        "cases": out,
    }
    return json.dumps(doc, ensure_ascii=False, indent=1) + "\n"


def main():
    text = build()
    if "--check" in sys.argv:
        if not OUT.exists() or OUT.read_text(encoding="utf-8") != text:
            print("tests/vectors.json is out of date, run tools/make_vectors.py")
            return 1
        print("tests/vectors.json is current (%d cases)" % len(CASES))
        return 0
    OUT.write_text(text, encoding="utf-8")
    print("wrote tests/vectors.json: %d cases" % len(CASES))
    return 0


if __name__ == "__main__":
    sys.exit(main())
