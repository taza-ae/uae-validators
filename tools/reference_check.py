#!/usr/bin/env python3
"""Compare this library with the established open libraries on generated inputs.

    pip install phonenumbers schwifty python-stdnum
    python3 tools/reference_check.py [count]

Phone numbers are compared with `phonenumbers` (the Python port of Google's libphonenumber):
valid or not, type, and the three formats. IBANs with `schwifty` and `python-stdnum`. The Luhn
digit with `python-stdnum`. Any disagreement is printed and the exit code is 1.

These libraries are not needed to use uae-validators; this check is how we show that the small
rules here give the same answers as the big general-purpose libraries.
"""

import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "python" / "src"))

import phonenumbers  # noqa: E402
import schwifty  # noqa: E402
from stdnum import iban as stdnum_iban  # noqa: E402
from stdnum import luhn as stdnum_luhn  # noqa: E402

import uae_validators as uv  # noqa: E402

TYPES = {
    phonenumbers.PhoneNumberType.MOBILE: {"mobile"},
    phonenumbers.PhoneNumberType.FIXED_LINE: {"landline"},
    phonenumbers.PhoneNumberType.TOLL_FREE: {"toll_free", "free_access"},
    phonenumbers.PhoneNumberType.UAN: {"fixed_cost"},
    phonenumbers.PhoneNumberType.SHARED_COST: {"shared_cost"},
    phonenumbers.PhoneNumberType.PREMIUM_RATE: {"premium"},
}

HEADS = ["50", "52", "53", "54", "55", "56", "58", "51", "57", "59", "2", "3", "4", "6", "7", "9", "1", "8",
         "800", "400", "600", "700", "900", "6002", "6005", "7000", "7005", "9000", "9002", "200", "300", "500"]


def random_nsn(rng):
    head = rng.choice(HEADS)
    length = rng.choice([4, 5, 6, 7, 8, 8, 8, 9, 9, 9, 9, 10, 11, 12, 13])
    body = "".join(rng.choice("0123456789") for _ in range(max(0, length - len(head))))
    return head + body


def spellings(nsn, rng):
    return [
        "+971" + nsn,
        "00971" + nsn,
        "0" + nsn,
        nsn,
        "971" + nsn,
        "+9710" + nsn,
        "+971 " + nsn[:2] + " " + nsn[2:5] + "-" + nsn[5:],
    ]


def check_phones(count, rng):
    bad = 0
    seen = 0
    for _ in range(count):
        nsn = random_nsn(rng)
        for text in spellings(nsn, rng):
            seen += 1
            ours = uv.validate_phone(text)
            try:
                ref = phonenumbers.parse(text, "AE")
                ref_valid = ref.country_code == 971 and phonenumbers.is_valid_number(ref)
            except phonenumbers.NumberParseException:
                ref, ref_valid = None, False
            if ours["valid"] != ref_valid:
                bad += 1
                print("PHONE valid differs:", repr(text), "ours", ours["valid"], ours["error"], "reference", ref_valid)
                continue
            if not ref_valid:
                continue
            kind = phonenumbers.number_type(ref)
            if ours["type"] not in TYPES.get(kind, set()):
                bad += 1
                print("PHONE type differs:", repr(text), ours["type"], kind)
            for style, fmt in (
                ("e164", phonenumbers.PhoneNumberFormat.E164),
                ("international", phonenumbers.PhoneNumberFormat.INTERNATIONAL),
                ("national", phonenumbers.PhoneNumberFormat.NATIONAL),
                ("rfc3966", phonenumbers.PhoneNumberFormat.RFC3966),
            ):
                a, b = uv.format_phone(text, style), phonenumbers.format_number(ref, fmt)
                if a != b:
                    bad += 1
                    print("PHONE format differs:", repr(text), style, repr(a), repr(b))
    return seen, bad


def check_ibans(count, rng):
    bad = 0
    seen = 0
    for _ in range(count):
        bank = "".join(rng.choice("0123456789") for _ in range(3))
        account = "".join(rng.choice("0123456789") for _ in range(16))
        good = uv.build_iban(bank, account)
        variants = [good, good[:4] + " " + good[4:], good.lower()]
        # one changed digit, two swapped digits, wrong length, wrong country
        i = rng.randrange(2, 23)
        variants.append(good[:i] + str((int(good[i]) + rng.randrange(1, 10)) % 10) + good[i + 1:])
        j = rng.randrange(4, 22)
        variants.append(good[:j] + good[j + 1] + good[j] + good[j + 2:])
        variants.append(good[:-1])
        variants.append(good + "0")
        for text in variants:
            seen += 1
            ours = uv.validate_iban(text)
            compact = text.replace(" ", "").upper()
            try:
                schwifty.IBAN(compact, validate_bban=False)
                ref_a = compact.startswith("AE")
            except Exception:
                ref_a = False
            ref_b = stdnum_iban.is_valid(compact) and compact.startswith("AE")
            if not (ours["valid"] == ref_a == ref_b):
                bad += 1
                print("IBAN differs:", repr(text), "ours", ours["valid"], ours["error"], "schwifty", ref_a, "stdnum", ref_b)
            elif ours["valid"] and ours["bank_code"] != schwifty.IBAN(compact, validate_bban=False).bank_code:
                bad += 1
                print("IBAN bank code differs:", repr(text))
    # The formula gives check digits 02 to 98. The same account with 97 added or taken away (99, 00, 01)
    # also leaves remainder 1. schwifty turns such a twin down; python-stdnum 2.2 lets it pass, so it is
    # not asked here.
    twins = 0
    while twins < count:
        good = uv.build_iban("%03d" % rng.randrange(1000), "%016d" % rng.randrange(10 ** 16))
        twin = {"02": "99", "97": "00", "98": "01"}.get(good[2:4])
        if not twin:
            continue
        twins += 1
        for text in (good, "AE" + twin + good[4:]):
            seen += 1
            ours = uv.validate_iban(text)["valid"]
            try:
                schwifty.IBAN(text, validate_bban=False)
                ref = True
            except Exception:
                ref = False
            if ours != ref or ours != (text == good):
                bad += 1
                print("IBAN check digits differ:", text, "ours", ours, "schwifty", ref)
    return seen, bad


def check_luhn(count, rng):
    bad = 0
    for _ in range(count):
        year = rng.randrange(1900, 2027)
        serial = rng.randrange(0, 10 ** 7)
        number = uv.sample_emirates_id(year, serial)
        if not stdnum_luhn.is_valid(number) or stdnum_luhn.calc_check_digit(number[:-1]) != number[-1]:
            bad += 1
            print("LUHN differs:", number)
        wrong = number[:-1] + str((int(number[-1]) + 1) % 10)
        if uv.validate_emirates_id(wrong)["luhn"] or stdnum_luhn.is_valid(wrong):
            bad += 1
            print("LUHN differs on a wrong digit:", wrong)
    return count * 2, bad


def main():
    count = int(sys.argv[1]) if len(sys.argv) > 1 else 3000
    rng = random.Random(971)
    total_bad = 0
    for name, fn in (("phone numbers", check_phones), ("IBANs", check_ibans), ("Luhn digits", check_luhn)):
        seen, bad = fn(count, rng)
        total_bad += bad
        print("%s: %d inputs, %d disagreements" % (name, seen, bad))
    print("phonenumbers", phonenumbers.__version__, "| schwifty", schwifty.__version__)
    return 1 if total_bad else 0


if __name__ == "__main__":
    sys.exit(main())
