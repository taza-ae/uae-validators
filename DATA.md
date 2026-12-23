# Data dictionary

The rule data is in [`data/`](data/). `tools/build_data.py` turns it into the modules both packages import
(`js/src/data.js`, `python/src/uae_validators/_data.py`); edit the data, never those two files.

## `data/emirates.json`

`country`: code and names. `emirates[]`: `iso` (ISO 3166-2), `abbr` (everyday abbreviation), `en`, `ar`, `area_codes`
(landline), `aliases` (other spellings and other systems' codes).

## `data/phone.json`

| Key | Meaning |
|---|---|
| `calling_code`, `trunk_prefix`, `international_prefix` | `971`, `0`, `00` |
| `mobile_prefixes[]` | `prefix`; `first_operator`; `basis` (`official` or `secondary`); `source` |
| `landline_areas[]` | `code`; area in English and Arabic; the emirates it serves |
| `types[]` | `type`; `pattern` and `length` of the number without the country code; the line of the plan it follows |

## `data/plates.json`

| Key | Meaning |
|---|---|
| `as_of` | The day the lists were read |
| `number` | Smallest and largest plate number accepted |
| `emirates.<iso>.code_shape` | `letters` or `digits` |
| `emirates.<iso>.code_optional` | Whether plates without a code exist |
| `emirates.<iso>.codes` | Codes found in both lookups (for Dubai: in the issuing authority's own) |
| `emirates.<iso>.seen_once` | Codes found in one lookup only |

## `tests/vectors.json`

`cases[]`: `fn` (function in snake_case), `args`, `options`, and `out`, the whole expected result.
