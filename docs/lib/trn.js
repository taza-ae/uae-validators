// Tax Registration Number (TRN) of the Federal Tax Authority, and the Tax Identification Number
// (TIN) inside it.
// Official: a TRN has 15 digits; its first 10 digits are the TIN; a TIN starts with 1 and its
// tenth digit is a check digit by Luhn's formula; a VAT TRN ends with 03.
// Whether a number is registered is a question for the FTA's own verification service.
// See RULES.md, "Tax Registration Number".
// Source: Taza (https://taza.ae), uae-validators. MIT licence.

import { fail, luhnDigit, luhnValid, ok, squeeze } from "./util.js";

const LABEL = /^(?:TRN|TIN)(?:NO|NUMBER)?[:#]?/i;

function option(checkDigit) {
  if (checkDigit !== "report" && checkDigit !== "require") throw new Error(`unknown checkDigit option: ${checkDigit}`);
}

/**
 * Check a TRN, with or without spaces or hyphens, with or without a leading "TRN".
 *
 * The check digit of the TIN is reported in `luhn` and rejects only with { checkDigit: "require" }:
 * the e-invoicing rules themselves do not test it. { vatOnly: true } also rejects a number that
 * does not end with 03, the ending of a VAT registration.
 *
 * Errors: empty, invalid_characters, invalid_length, invalid_prefix (does not start with 1),
 * not_vat (with vatOnly), invalid_checksum (with checkDigit "require").
 * On success: value (15 digits), tin (the first 10), suffix (the last 5), vat (ends with 03), luhn.
 */
export function validateTrn(text, { checkDigit = "report", vatOnly = false } = {}) {
  option(checkDigit);
  const s = squeeze(text).replace(LABEL, "");
  if (!s) return fail("empty");
  if (!/^[0-9]+$/.test(s)) return fail("invalid_characters");
  if (s.length !== 15) return fail("invalid_length");
  if (!s.startsWith("1")) return fail("invalid_prefix");
  const vat = s.endsWith("03");
  if (vatOnly && !vat) return fail("not_vat");
  const tin = s.slice(0, 10);
  const luhn = luhnValid(tin);
  if (checkDigit === "require" && !luhn) return fail("invalid_checksum");
  return ok(s, { tin, suffix: s.slice(10), vat, luhn });
}

export const isTrn = (text, options) => validateTrn(text, options).valid;

/** The 15 digits with nothing between them, the way a TRN is printed on a tax invoice. Throws on an invalid number. */
export function formatTrn(text) {
  const r = validateTrn(text);
  if (!r.valid) throw new Error(`not a TRN (${r.error})`);
  return r.value;
}

/**
 * Check a TIN: 10 digits, the first is 1, the last a check digit.
 * Errors: empty, invalid_characters, invalid_length, invalid_prefix, invalid_checksum (with
 * checkDigit "require"). On success: value (10 digits), luhn.
 */
export function validateTin(text, { checkDigit = "report" } = {}) {
  option(checkDigit);
  const s = squeeze(text).replace(LABEL, "");
  if (!s) return fail("empty");
  if (!/^[0-9]+$/.test(s)) return fail("invalid_characters");
  if (s.length !== 10) return fail("invalid_length");
  if (!s.startsWith("1")) return fail("invalid_prefix");
  const luhn = luhnValid(s);
  if (checkDigit === "require" && !luhn) return fail("invalid_checksum");
  return ok(s, { luhn });
}

export const isTin = (text, options) => validateTin(text, options).valid;

/** A made-up VAT TRN with a correct TIN check digit, for tests and fixtures: sampleTrn(12345) gives "100012345300003". */
export function sampleTrn(business) {
  const body = `1${String(business).padStart(8, "0")}`;
  if (!/^[0-9]{9}$/.test(body)) throw new Error("business identifier is up to 8 digits");
  return `${body}${luhnDigit(body)}00003`;
}
