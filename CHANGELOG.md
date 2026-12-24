# Changelog

## 1.0.2

No change to the data, the tables or the code: the release that is archived on Zenodo, so that this work can be cited
by DOI.

## 1.0.1

- IBAN: the check digits 00, 01 and 99 are refused. The formula gives 02 to 98 only, but the remainder of such a number
  also comes to 1, so 1.0.0 let it pass. `ibantools` and `schwifty` refuse them too, and are now asked about 3,000 of
  them in every run.
- A label before the number is dropped for Emirates ID ("Emirates ID: 784-...") and Makani ("Makani 30032 95320"), as it
  already was for TRN, IBAN and P.O. Box.
- The npm and PyPI pages hold the whole documentation: examples, every function, sources and answers.
- 567 shared test cases.

## 1.0.0

First release.

- JavaScript and Python packages with the same functions for Emirates ID, TRN, TIN, IBAN, phone, vehicle plate,
  P.O. Box, emirate and Makani.
- 551 shared test cases; comparison with libphonenumber, ibantools, schwifty and python-stdnum in CI.
- Rules with the official source of each in `RULES.md`.
