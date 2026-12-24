# Rules and where they come from

Read on 2026-12-23. **Official**: a UAE authority or the body that runs the standard says it. **Secondary**: a vendor,
a library or a press report says it. A secondary rule never makes a number invalid by default.

## Emirates ID

| Rule | Basis | Source |
|---|---|---|
| 15 digits: `784`, four digits, seven random digits, one verification number | Official | Emirates Identity Authority through the state news agency, January 2016: [WAM](https://www.wam.ae/en/article/hszjujia-emirates-id-the-number-may-not-amended-and-does) |
| The four digits may differ from the holder's birth year; the number stays the same for life | Official | same release; [Khaleej Times](https://khaleejtimes.com/uae/emirates-id-number-can-never-be-modified) |
| Written `784-YYYY-NNNNNNN-C` | Official | [UAE design system, Emirates ID input](https://designsystem.gov.ae/docs/patterns/emirates-id-input) |
| Fillers `000…`, `111…`, `222…`, `999…` stand for "no card" in health records and are not card numbers | Official | [Department of Health, Abu Dhabi](https://www.doh.gov.ae/en/Shafafiya/dictionary/type/claim-emirates-id-number) |
| The last digit is a Luhn check digit | Secondary | [Microsoft Purview](https://learn.microsoft.com/en-us/purview/sit-defn-uae-identity-card-number) and other data-loss tools |

**What the library does.** Fails on length, on a prefix other than 784 and on the fillers. Reports `luhn` and rejects
on it only with `checkDigit: "require"`. The design system's own example, `784-1945-1234567-0`, does not pass Luhn, and
a developer reported a real, valid number that does not.

## Tax registration number (TRN) and TIN

| Rule | Basis | Source |
|---|---|---|
| A VAT number has 15 digits, starts with 1 and ends with 03 | Official | PINT AE, the UAE e-invoice specification, [rule IBR-132-AE](https://docs.peppol.eu/poac/ae/pint-ae/trn-invoice/rule/ibr-132-ae/) |
| A TIN has 10 digits and starts with 1 | Official | PINT AE, [rule IBR-148-AE](https://docs.peppol.eu/poac/ae/pint-ae/trn-invoice/rule/ibr-148-ae/) |
| The TIN is the first ten digits of the TRN | Official | Ministry of Finance, [e-invoicing guidelines](https://mof.gov.ae/wp-content/uploads/2026/10/UAE-Electronic-Invoicing-Guidelines_En.pdf) |
| The tenth digit is a check digit by Luhn's algorithm | Official | [Peppol participant identifier schemes 9.8](https://docs.peppol.eu/edelivery/codelists/v9.8/Peppol%20Code%20Lists%20-%20Participant%20identifier%20schemes%20v9.8.json), scheme `AE:TIN`, issuing agency the Federal Tax Authority |
| How a corporate tax or excise number ends | Not published | `vat: false` for anything that does not end in 03; the number still passes |

**Test on real numbers.** The code list describes the last step of the calculation in words that can be read in two
ways. So we collected 41 TRNs that organisations print on their own websites and invoices, and tried both. The standard
Luhn calculation fits 41 of 41. The other reading fits 8, all of them numbers where the two coincide. All 41 end in
`00003`; 38 start with `100` and 3 with `104`, so "a TRN starts with 100" is not a safe rule. The numbers were not
looked up in the authority's register, and the list is not published here.

**What the library does.** Fails on length and first digit. Reports `vat` and `luhn`; `vatOnly` and
`checkDigit: "require"` make them mandatory.

## IBAN

| Rule | Basis | Source |
|---|---|---|
| `AE`, 2 check digits, 3-digit bank code, 16-digit account: 23 characters | Official | [Swift IBAN registry](https://www.swift.com/standards/data-standards/iban-international-bank-account-number) (`AE2!n3!n16!n`); [Central Bank of the UAE](https://centralbank.ae/en/our-operations/payments-and-settlements/regulations-and-standards/iban/) |
| Check digits by ISO 13616 / ISO 7064 MOD 97-10 | Official | Swift IBAN registry |
| Check digits 00, 01 and 99 are refused | Follows from the formula: 98 minus a remainder of 0 to 96 is 02 to 98 | ISO 13616, the calculation of the check digits; Swift IBAN registry |
| Which bank a code belongs to | No official public list found | the code is returned, no bank is named |

## Phone numbers

| Rule | Basis | Source |
|---|---|---|
| `05` + digit + 7 digits is mobile; one-digit area code + 7 digits is a landline; 800, 600 and other service ranges | Official | [National numbering plan 5.3](https://tdra.gov.ae/-/media/About/regulations-and-ruling/EN/National-Number-Plan-pdf.ashx), telecommunications regulator |
| Prefixes in service: 50, 52, 53, 54, 55, 56, 58 | Official for 50, 52, 55, 56 (regulator's notices to the ITU, 2009 and 2012); secondary for 53, 54, 58 | [libphonenumber carrier data](https://raw.githubusercontent.com/google/libphonenumber/master/resources/carrier/en/971.txt) |

`firstOperator` is the operator a prefix was first given to. Numbers move between operators, so it does not prove who
serves the number today.

## Vehicle plates

| Rule | Basis | Source |
|---|---|---|
| Codes are letters in Dubai, Ajman, Umm Al Quwain, Ras Al Khaimah and Fujairah, numbers in Abu Dhabi and Sharjah | Official | the plate lists in the [RTA fines form](https://ums.rta.ae/violations/public-fines/fines-search?lang=en), which covers all seven emirates |
| Codes seen in use | Official list plus the [Salik](https://www.salik.ae/) toll lookup | `data/plates.json`; codes found in only one of the two are marked `seen_once` |
| The number has 1 to 5 digits | Observed | no authority publishes a limit |

**What the library does.** Fails when the code has the wrong shape or the number is outside 1 to 99999. An unknown
code passes with `knownCode: false`: new codes appear without notice. A plate with no code passes, since older plates
have none. Private cars only: taxi, police, diplomatic and classic plates have their own series.

## P.O. Box

No official format is published. The Universal Postal Union's
[sheet for the UAE](https://www.upu.int/UPU/media/upu/PostalEntitiesFiles/addressingUnit/areEn.pdf) shows boxes of three
and five digits. The library accepts 1 to 6 digits, first digit not zero after leading zeros are dropped.

## Emirates

Names and codes of the seven emirates follow ISO 3166-2:AE. The library also reads everyday abbreviations and the
codes other systems use (`AB`, `RA`, `UM`, `ADH`).

## Makani

Ten digits, written `12345 67890`: [Dubai Municipality](https://www.makani.ae/). To turn a number into a place use
[makani](https://github.com/taza-ae/makani).

---

Source: Taza (https://taza.ae), uae-validators. This document is under CC BY 4.0.
