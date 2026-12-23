// Replays tests/vectors.json, the test set shared with the Python package.
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";

import * as lib from "../src/index.js";

const vectors = JSON.parse(readFileSync(new URL("../../tests/vectors.json", import.meta.url), "utf8"));

const camel = (s) => s.replace(/_([a-z])/g, (_, c) => c.toUpperCase());
const snake = (s) => s.replace(/[A-Z]/g, (c) => `_${c.toLowerCase()}`);

function snakeKeys(v) {
  if (Array.isArray(v)) return v.map(snakeKeys);
  if (v && typeof v === "object") return Object.fromEntries(Object.entries(v).map(([k, x]) => [snake(k), snakeKeys(x)]));
  return v;
}

function call(c) {
  const fn = lib[camel(c.fn)];
  assert.equal(typeof fn, "function", `missing export ${camel(c.fn)}`);
  const args = [...c.args];
  if (c.options) args.push(Object.fromEntries(Object.entries(c.options).map(([k, v]) => [camel(k), v])));
  return fn(...args);
}

const byFn = new Map();
for (const c of vectors.cases) byFn.set(c.fn, [...(byFn.get(c.fn) ?? []), c]);

for (const [name, cases] of byFn) {
  test(`${name}: ${cases.length} shared cases`, () => {
    for (const c of cases) {
      const label = `${name}(${JSON.stringify(c.args).slice(1, -1)}${c.options ? `, ${JSON.stringify(c.options)}` : ""})`;
      if (c.raises) {
        assert.throws(() => call(c), undefined, label);
      } else {
        assert.deepEqual(snakeKeys(call(c)), c.out, label);
      }
    }
  });
}

test("the vector file is not empty and covers every validator", () => {
  assert.ok(vectors.cases.length > 300);
  for (const fn of ["validate_emirates_id", "validate_trn", "validate_tin", "validate_iban", "validate_phone", "validate_mobile", "validate_landline", "validate_plate", "validate_po_box", "validate_emirate", "validate_makani"]) {
    assert.ok(byFn.has(fn), `no cases for ${fn}`);
  }
});

test("results are plain data and inputs are not changed", () => {
  const r = lib.validatePhone("+971 50 123 4567");
  assert.equal(JSON.stringify(JSON.parse(JSON.stringify(r))), JSON.stringify(r));
  const a = lib.plateCodes("Dubai");
  a.codes.push("??");
  assert.ok(!lib.plateCodes("Dubai").codes.includes("??"));
  const e = lib.emirate("Dubai");
  e.areaCodes.push("0");
  assert.deepEqual(lib.emirate("Dubai").areaCodes, ["4"]);
});

test("null and undefined are empty, numbers are read as text", () => {
  assert.equal(lib.validatePhone(null).error, "empty");
  assert.equal(lib.validateIban(undefined).error, "empty");
  assert.equal(lib.validatePhone(501234567).value, "+971501234567");
});
