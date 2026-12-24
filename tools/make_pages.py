#!/usr/bin/env python3
"""Write js/README.md and python/README.md, the pages npm and PyPI show, from README.md.

    python3 tools/make_pages.py          rewrite both pages
    python3 tools/make_pages.py --check  exit 1 if a page is out of date (run in CI)

Those sites show the page away from the repository, so every address is made absolute, and each page
keeps the examples and the function names of its own language.
"""

import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
HOME = "https://github.com/taza-ae/uae-validators"
RAW = "https://raw.githubusercontent.com/taza-ae/uae-validators/main/"

EXAMPLES = {
    "js": """```js
import { validateEmiratesId, validateTrn, validateIban, validatePhone, validatePlate } from "uae-validators";

validateEmiratesId("784-1945-1234567-0").valid;       // true
validateTrn("100012345300003").tin;                   // "1000123453"
validateTrn("200012345300003").error;                 // "invalid_prefix"
validateIban("AE07 0331 2345 6789 0123 456").bankCode; // "033"
validatePhone("٠٥٠ ١٢٣ ٤٥٦٧").value;                  // "+971501234567"
validatePlate("Dubai", "A", 12345).value;             // "Dubai A 12345"
```""",
    "python": """```python
from uae_validators import validate_emirates_id, validate_trn, validate_iban, validate_phone, validate_plate

validate_emirates_id("784-1945-1234567-0")["valid"]         # True
validate_trn("100012345300003")["tin"]                      # '1000123453'
validate_trn("200012345300003")["error"]                    # 'invalid_prefix'
validate_iban("AE07 0331 2345 6789 0123 456")["bank_code"]  # '033'
validate_phone("٠٥٠ ١٢٣ ٤٥٦٧")["value"]                     # '+971501234567'
validate_plate("Dubai", "A", 12345)["value"]                # 'Dubai A 12345'
```""",
}
PYTHON_CALLS = [  # the short pieces of code inside the text, as Python writes them
    ("```js\n", "```python\n"),
    ('import { validateEmiratesId, validateTrn, validatePlate } from "uae-validators";', 'from uae_validators import validate_emirates_id, validate_trn, validate_plate'),
    ('import { sampleEmiratesId, sampleTrn } from "uae-validators";', 'from uae_validators import sample_emirates_id, sample_trn'),
    ('validateEmiratesId("784-1990-1234567-1", { checkDigit: "require" }).valid;  // false', 'validate_emirates_id("784-1990-1234567-1", check_digit="require")["valid"]  # False'),
    ('validateTrn("100012345400003", { checkDigit: "require" }).valid;            // false', 'validate_trn("100012345400003", check_digit="require")["valid"]             # False'),
    ('validateTrn("100012345300001", { vatOnly: true }).valid;                    // false', 'validate_trn("100012345300001", vat_only=True)["valid"]                     # False'),
    ('validatePlate("Dubai", "ZZ", 5, { strict: true }).valid;                    // false', 'validate_plate("Dubai", "ZZ", 5, strict=True)["valid"]                      # False'),
    ("sampleEmiratesId(1990, 1234567);  //", "sample_emirates_id(1990, 1234567)  #"),
    ('sampleTrn(12345);                 // "100012345300003"', "sample_trn(12345)                  # '100012345300003'"),
    ('`validateTrn(text, { vatOnly: true, checkDigit: "require" })`', '`validate_trn(text, vat_only=True, check_digit="require")`'),
    ("`knownCode: false`", "`known_code` false"),
    ("Functions (JavaScript)", "Functions"),
    ("Every `validate…` returns `{ valid, error, value, … }`:", "Every `validate_…` returns a dict with `valid`, `error`, `value` and more:"),
]


def section(text, title):
    found = re.search(r"(?ms)^## %s\n(.*?)(?=^## |\Z)" % re.escape(title), text)
    if not found:
        sys.exit("README.md has no section %r" % title)
    return "## %s\n%s" % (title, found.group(1).rstrip() + "\n")


def absolute(text):
    text = re.sub(r'(src|srcset)="(?!https?:)([^"]+)"', lambda m: '%s="%s%s"' % (m.group(1), RAW, m.group(2)), text)
    text = re.sub(r"\]\(#([^)]+)\)", r"](%s#\1)" % HOME, text)
    return re.sub(r"\]\((?!https?:|mailto:)([^)]+)\)",
                  lambda m: "](%s/%s/main/%s)" % (HOME, "tree" if m.group(1).endswith("/") else "blob", m.group(1).rstrip("/")), text)


def snake(name):
    return re.sub(r"[A-Z]", lambda m: "_" + m.group(0).lower(), name)


def page(language):
    full = (ROOT / "README.md").read_text(encoding="utf-8")
    cover = full[:full.index("# uae-validators")]
    intro = re.search(r"(?ms)^# uae-validators.*?\n\n(?:\[!\[DOI\][^\n]*\n\n)?(.*?)\n\n", full).group(1)
    npm = language == "js"
    install = "```bash\n%s install uae-validators\n```" % ("npm" if npm else "pip")
    needs = "Node 18 or newer, or any modern browser. TypeScript types included." if npm else "Python 3.9 or newer, typed."
    twin = ("Python twin: `pip install uae-validators`" if npm else "JavaScript twin: `npm install uae-validators`")
    checks = section(full, "What it checks").replace("Python has the same functions in `snake_case`.\n\n", "")
    parts = [cover.rstrip(), "",
             "# uae-validators: Emirates ID, TRN, IBAN, phone and plate checks for %s" % ("JavaScript" if npm else "Python"), "",
             intro, "",
             "**[Repository](%s)** · [Try a number](https://taza-ae.github.io/uae-validators/) · [Rules and sources](RULES.md) · [Open the map of Dubai homes](https://taza.ae/?utm_source=github&utm_medium=referral&utm_campaign=uae-validators&utm_content=readme)" % HOME,
             "", install, "", needs + " " + twin + ", with the same functions and the same answers.", "", EXAMPLES[language], "",
             section(full, "Three rules that are often wrong"), checks, section(full, "How it was checked"), section(full, "FAQ"),
             section(full, "More open data from Taza"), section(full, "How to credit")]
    text = "\n".join(parts)
    if not npm:
        for a, b in PYTHON_CALLS:
            if a not in text:
                sys.exit("README.md no longer has %r: update tools/make_pages.py" % a)
            text = text.replace(a, b)
        text = re.sub(r"`([a-z]+(?:[A-Z][a-z]*)+)`", lambda m: "`%s`" % snake(m.group(1)), text)
    return absolute(text).replace(
        "utm_source=github&", "utm_source=%s&" % ("npm" if npm else "pypi")).rstrip() + "\n"


def problems():
    """What the page and the repository disagree about."""
    out = []
    full = (ROOT / "README.md").read_text(encoding="utf-8")
    count = len(json.loads((ROOT / "tests" / "vectors.json").read_text(encoding="utf-8"))["cases"])
    for name in ("README.md", "CHANGELOG.md"):
        said = re.search(r"(\d+) shared test cases", (ROOT / name).read_text(encoding="utf-8")).group(1)
        if int(said) != count:
            out.append("%s says %s shared test cases, there are %d" % (name, said, count))
    versions = {name: re.search(pattern, (ROOT / name).read_text(encoding="utf-8")).group(1) for name, pattern in {
        "js/package.json": r'"version": "([^"]+)"', "js/src/index.js": r'VERSION = "([^"]+)"',
        "python/pyproject.toml": r'(?m)^version = "([^"]+)"', "python/src/uae_validators/__init__.py": r'__version__ = "([^"]+)"',
        "CITATION.cff": r'(?m)^version: "([^"]+)"', "CHANGELOG.md": r"(?m)^## ([\d.]+)"}.items()}
    if len(set(versions.values())) != 1:
        out.append("version numbers differ: %s" % versions)
    for path in re.findall(r"\]\((?!https?:|mailto:|#)([^)]+)\)", full):
        if not (ROOT / path).exists():
            out.append("README.md links to %s, which is not here" % path)
    return out


def main():
    want = {ROOT / "js" / "README.md": page("js"), ROOT / "python" / "README.md": page("python")}
    if "--check" in sys.argv:
        bad = problems() + ["%s is out of date, run tools/make_pages.py" % p.relative_to(ROOT) for p, t in want.items()
                            if p.read_text(encoding="utf-8") != t]
        print("\n".join(bad) or "the npm and PyPI pages are current")
        return 1 if bad else 0
    for p, t in want.items():
        p.write_text(t, encoding="utf-8")
        print("wrote", p.relative_to(ROOT), len(t))
    return 0


if __name__ == "__main__":
    sys.exit(main())
