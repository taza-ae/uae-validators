# uae-validators

Check and format UAE numbers: Emirates ID, TRN and TIN, IBAN, phone, vehicle plate, P.O. Box, emirate, Makani.
Every rule links to its official source.

```bash
pip install uae-validators
```

```python
from uae_validators import validate_emirates_id, validate_trn, validate_phone

validate_emirates_id("784-1945-1234567-0")["valid"]  # True
validate_trn("100012345300003")["tin"]               # '1000123453'
validate_phone("٠٥٠ ١٢٣ ٤٥٦٧")["value"]              # '+971501234567'
```

A Luhn failure on an Emirates ID is reported and not treated as an error: the issuing authority has not published how
the last digit is made. A check tells you that a number is well formed, not that it exists.

Full documentation, sources and a live demo: https://github.com/taza-ae/uae-validators

JavaScript twin: `npm install uae-validators`. Same functions, same answers, one shared test set. No dependencies.

Source: Taza (https://taza.ae), uae-validators. MIT licence. Taza is a free map of Dubai homes with sale prices and rents:
https://taza.ae/
