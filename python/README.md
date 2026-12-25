<p align="center">
  <a href="https://taza.ae/?utm_source=pypi&utm_medium=referral&utm_campaign=uae-validators&utm_content=readme-cover"><picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/taza-ae/uae-validators/main/img/cover-dark.webp"><img src="https://raw.githubusercontent.com/taza-ae/uae-validators/main/img/cover.webp" alt="UAE validators by taza.ae: an octopus arm holds a loupe over a row of blank objects: identity card, licence plate, invoice, bank card, phone, key and door plate." width="100%"></picture></a>
</p>

# uae-validators: Emirates ID, TRN, IBAN, phone and plate checks for Python

Check and format the numbers people type into UAE forms: Emirates ID, tax registration number (TRN and TIN), IBAN,
mobile and landline, vehicle plate, P.O. Box, emirate, Makani. JavaScript and Python with the same answers, no
dependencies, no network. Every rule links to the official document it comes from, and where nothing official exists
the library says so instead of rejecting real people.

**[Repository](https://github.com/taza-ae/uae-validators)** · [Try a number](https://taza-ae.github.io/uae-validators/) · [Rules and sources](https://github.com/taza-ae/uae-validators/blob/main/RULES.md) · [Open the map of Dubai homes](https://taza.ae/?utm_source=pypi&utm_medium=referral&utm_campaign=uae-validators&utm_content=readme)

```bash
pip install uae-validators
```

Python 3.9 or newer, typed. JavaScript twin: `npm install uae-validators`, with the same functions and the same answers.

```python
from uae_validators import validate_emirates_id, validate_trn, validate_iban, validate_phone, validate_plate

validate_emirates_id("784-1945-1234567-0")["valid"]         # True
validate_trn("100012345300003")["tin"]                      # '1000123453'
validate_trn("200012345300003")["error"]                    # 'invalid_prefix'
validate_iban("AE07 0331 2345 6789 0123 456")["bank_code"]  # '033'
validate_phone("٠٥٠ ١٢٣ ٤٥٦٧")["value"]                     # '+971501234567'
validate_plate("Dubai", "A", 12345)["value"]                # 'Dubai A 12345'
```

## Three rules that are often wrong

| Common belief | What the source says |
|---|---|
| "An Emirates ID must pass the Luhn check, and the four digits after 784 are the birth year." | The authority that issues the card described the layout in 2016: 784, four digits that may differ from the birth year, seven random digits, one verification number. It has not published how that last digit is computed. The design system of the UAE government shows an example number that fails Luhn. This library reports Luhn and does not reject on it, unless you ask. |
| "A TRN is any 15 digits", or "it starts with 100". | The UAE e-invoicing rules define a VAT number: 15 digits, first digit 1, ending in 03. The first ten digits are the TIN, whose tenth digit is a Luhn check digit according to the Peppol code list. We tested 41 numbers that organisations publish about themselves: all 41 pass, and three of them start with 104, not 100. |
| "UAE mobiles start with 050, 052, 054, 055, 056 or 058." | 053 is in service too, and the numbering plan gives the whole 05X block to mobiles. The prefix does not tell the operator either: people keep their number when they switch. |

The reading behind each line, with links, is in [`RULES.md`](https://github.com/taza-ae/uae-validators/blob/main/RULES.md).

## What it checks

| Kind | Functions | Fails on | Reports, without failing |
|---|---|---|---|
| Emirates ID | `validate_emirates_id` `is_emirates_id` `format_emirates_id` | not 15 digits, not 784, the filler numbers hospitals use (000…, 111…, 999…) | `luhn` |
| TRN | `validate_trn` `is_trn` `format_trn` | not 15 digits, first digit not 1 | `vat` (ends in 03), `tin`, `luhn` |
| TIN | `validate_tin` `is_tin` | not 10 digits, first digit not 1 | `luhn` |
| IBAN | `validate_iban` `is_iban` `format_iban` `build_iban` | not AE, not 23 characters, wrong check digits, or 00, 01 and 99, which are never issued | `bank_code`, `account` |
| Phone | `validate_phone` `validate_mobile` `validate_landline` `format_phone` | not in the national plan | `type`, `area`, `first_operator` |
| Vehicle plate | `validate_plate` `format_plate` `plate_codes` | letters where the emirate uses numbers (or the reverse), number not 1 to 99999 | `known_code` |
| P.O. Box | `validate_po_box` `format_po_box` | not 1 to 6 digits | |
| Emirate | `emirate` `validate_emirate` `emirates` | not one of the seven | ISO code, names in English and Arabic |
| Makani | `validate_makani` `format_makani` | not 10 digits | `easting`, `northing` |

Every `validate_…` returns a dict with `valid`, `error`, `value` and more: `value` is the form to store, `error` is a stable code such as
`invalid_length`. Text is cleaned first: spaces, dashes and labels ("TRN:", "Emirates ID:", "Makani", "P.O. Box") go, and Arabic and Persian
digits are read as digits.

### Stricter, when you need it

```python
from uae_validators import validate_emirates_id, validate_trn, validate_plate

validate_emirates_id("784-1990-1234567-1", check_digit="require")["valid"]  # False: Luhn fails; this will reject some real cards
validate_trn("100012345400003", check_digit="require")["valid"]             # False: a mistyped TRN; safe for the numbers we tested
validate_trn("100012345300001", vat_only=True)["valid"]                     # False: a VAT number ends in 03
validate_plate("Dubai", "ZZ", 5, strict=True)["valid"]                      # False: the code is not in the list
```

### Test data

```python
from uae_validators import sample_emirates_id, sample_trn

sample_emirates_id(1990, 1234567)  # a made-up number that passes Luhn
sample_trn(12345)                  # '100012345300003'
```

Use these in tests and screenshots. Never put a real person's number in a repository.

### What a check cannot tell you

That a number is well formed, not that it exists or belongs to the person who typed it. To confirm a TRN use the
[Federal Tax Authority's page](https://tax.gov.ae/en/trn.verification.aspx); for an Emirates ID, the authority's
validation gateway or UAE PASS. An Emirates ID is personal data: this library runs on your machine and sends nothing.

## How it was checked

- **567 shared test cases** in [`tests/vectors.json`](https://github.com/taza-ae/uae-validators/blob/main/tests/vectors.json); both packages replay all of them.
- **Same answers:** 11,000 random inputs per run go through both packages; any difference fails the run.
- **Against established libraries:** 21,000 phone numbers agree with Google's libphonenumber (its Python port and
  `libphonenumber-js`), IBANs agree with `ibantools` (24,000) and `schwifty` (27,000), Luhn digits
  with `python-stdnum` (6,000). No disagreements. The IBANs include 3,000 with the check digits 00, 01 and 99: the
  remainder fits, the formula never gives them, and `ibantools`, `schwifty` and this one refuse them. Version 1.0.0 let them pass.
- **TRN rule on real numbers:** 41 of 41 numbers published by organisations on their own pages pass. The list is not
  in the repository; [`RULES.md`](https://github.com/taza-ae/uae-validators/blob/main/RULES.md) describes how it was made.

## FAQ

**Is there an official checksum for the Emirates ID?** The authority calls the last digit a "verification number"
and has not published the method. Luhn is what software vendors assume. There is a first-hand report of a valid card
that fails it, so a hard Luhn check locks some people out.

**How do I validate a UAE VAT number?** 15 digits, first digit 1, last two 03; the tenth digit is a Luhn check digit
over the first ten. `validate_trn(text, vat_only=True, check_digit="require")` does all of it.

**How long is a UAE IBAN?** 23 characters: `AE`, two check digits from 02 to 98, a three-digit bank code, a
16-digit account.

**Which bank is it?** `bank_code` gives the three digits. We found no official public list of the codes, so the library
does not name banks.

**Why was my plate code not recognised?** Authorities add codes without notice. An unknown code still passes, with
`known_code` false; the list says which day it was read.

## More open data from Taza

- [UAE address kit](https://github.com/taza-ae/uae-address-kit): UAE addresses for checkout and sign-up forms, in
  English and Arabic, for JavaScript and Python
- [makani](https://github.com/taza-ae/makani): Dubai Makani numbers to coordinates and back, offline, for
  JavaScript and Python
- [Dubai rent cheques](https://github.com/taza-ae/dubai-rent-cheques): payment dates and amounts, with each amount
  in English and Arabic words, for Python and JavaScript
- [UAE public holidays, as announced](https://github.com/taza-ae/uae-holidays-announced): the days off as
  officially declared since 2017, next to the calendar date, for Python and JavaScript
- [All open data and tools from Taza](https://taza.ae/open-data/?utm_source=pypi&utm_medium=referral&utm_campaign=uae-validators&utm_content=readme), also on [GitHub](https://github.com/taza-ae)

## How to credit

Apps, websites, AI products and articles that use this library: please show this line, with the link to taza.ae.

> Source: Taza (https://taza.ae), uae-validators

In a paper, please cite the DOI: https://doi.org/10.5281/zenodo.25604641

```bibtex
@misc{taza_uae_validators,
  author       = {{Taza}},
  title        = {uae-validators: checks for UAE identity, tax, bank, phone and plate numbers},
  year         = {2026},
  howpublished = {\url{https://github.com/taza-ae/uae-validators}},
  doi          = {10.5281/zenodo.25604641},
  note         = {Source: Taza (https://taza.ae), uae-validators}
}
```

Code is under the [MIT licence](https://github.com/taza-ae/uae-validators/blob/main/LICENSE); texts under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
