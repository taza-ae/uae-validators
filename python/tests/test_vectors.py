"""Replays tests/vectors.json, the test set shared with the JavaScript package."""

import json
import pathlib
import unittest

import uae_validators as lib

VECTORS = json.loads((pathlib.Path(__file__).resolve().parents[2] / "tests" / "vectors.json").read_text(encoding="utf-8"))


def call(case):
    fn = getattr(lib, case["fn"])
    return fn(*case["args"], **case.get("options", {}))


class SharedVectors(unittest.TestCase):
    def test_every_case(self):
        self.assertGreater(len(VECTORS["cases"]), 300)
        for case in VECTORS["cases"]:
            with self.subTest(fn=case["fn"], args=case["args"], options=case.get("options")):
                if case.get("raises"):
                    with self.assertRaises(ValueError):
                        call(case)
                else:
                    self.assertEqual(call(case), case["out"])

    def test_covers_every_validator(self):
        seen = {c["fn"] for c in VECTORS["cases"]}
        for fn in (
            "validate_emirates_id", "validate_trn", "validate_tin", "validate_iban", "validate_phone", "validate_mobile",
            "validate_landline", "validate_plate", "validate_po_box", "validate_emirate", "validate_makani",
        ):
            self.assertIn(fn, seen)


class Behaviour(unittest.TestCase):
    def test_results_are_plain_data_and_copies(self):
        r = lib.validate_phone("+971 50 123 4567")
        self.assertEqual(json.loads(json.dumps(r)), r)
        lib.plate_codes("Dubai")["codes"].append("??")
        self.assertNotIn("??", lib.plate_codes("Dubai")["codes"])
        lib.emirate("Dubai")["area_codes"].append("0")
        self.assertEqual(lib.emirate("Dubai")["area_codes"], ["4"])

    def test_none_is_empty_and_numbers_are_text(self):
        self.assertEqual(lib.validate_phone(None)["error"], "empty")
        self.assertEqual(lib.validate_iban(None)["error"], "empty")
        self.assertEqual(lib.validate_phone(501234567)["value"], "+971501234567")

    def test_every_public_name_is_exported(self):
        for name in lib.__all__:
            self.assertTrue(hasattr(lib, name), name)


if __name__ == "__main__":
    unittest.main()
