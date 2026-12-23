# Sources and terms

[`RULES.md`](RULES.md) links the source of every rule. This page says what was taken from each and on what terms.

| Source | What was taken | Terms |
|---|---|---|
| State news agency WAM, UAE design system, Department of Health Abu Dhabi | The layout of the Emirates ID number and the filler values | Facts, cited; no text copied |
| OpenPeppol: PINT AE rules, participant identifier schemes | The pattern of the VAT number and TIN, the check digit method | Facts, cited |
| Ministry of Finance, e-invoicing guidelines | The TIN is the first ten digits of the TRN | Fact, cited |
| Swift IBAN registry | Structure of the UAE IBAN; the registry's example number is used in tests | Facts, cited |
| Telecommunications regulator, national numbering plan; ITU notices | Number ranges and lengths | Facts, cited |
| Google libphonenumber (Apache 2.0) | First operator of prefixes 53, 54 and 58; used in CI to compare answers | No code copied |
| RTA public fines form, Salik lookup | Which plate codes each form offers on 2026-12-23 | Neither page carries reuse terms, so nothing was copied but the codes themselves, which are facts printed on every plate |
| Universal Postal Union sheet for the UAE | Example box numbers | Described and linked |
| Dubai Municipality, Makani | The number has ten digits | Described and linked; no Makani data is shipped |

Used only for tests and not shipped: `libphonenumber-js` (MIT), `ibantools` (MIT / MPL 2.0), `phonenumbers`
(Apache 2.0), `schwifty` (MIT), `python-stdnum` (LGPL 2.1).

The code, the test cases and the documents were written by Taza.
