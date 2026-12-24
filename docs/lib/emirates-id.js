// Emirates ID number: 15 digits, printed 784-XXXX-XXXXXXX-X.
// Official: 15 digits; the first three are the country's code (784); four digits that "may, and
// does not necessarily" match the holder's year of birth; seven random digits; one verification
// digit. Not official: how the verification digit is computed. See RULES.md, "Emirates ID number".
// Source: Taza (https://taza.ae), uae-validators. MIT licence.

import { fail, luhnDigit, luhnValid, ok, squeeze } from "./util.js";

// Stand-ins used in Abu Dhabi health claims for a patient without a card (Department of Health).
const PLACEHOLDERS = new Set(["0", "1", "2", "9"].map((d) => d.repeat(15)));

const LABEL = /^(?:EMIRATES)?ID(?:NO|NUMBER)?[:#]?/i;

/**
 * Check an Emirates ID number written with or without hyphens or spaces, or the words "Emirates ID" before it.
 *
 * The rules that reject are the ones the issuing authority has stated: 15 digits, starting 784.
 * The last digit matches the Luhn formula on most cards, but the authority has never published
 * the formula and cards that it confirms as real have been reported to fail it. So a mismatch is
 * reported in `luhn: false` and does not make the number invalid, unless you pass
 * { checkDigit: "require" }.
 *
 * Errors: empty, invalid_characters, invalid_length, placeholder, invalid_country_code,
 * and with checkDigit "require" also invalid_checksum.
 * On success: value (15 digits), formatted (784-XXXX-XXXXXXX-X), yearBlock (the four digits after
 * 784: often the year of birth, never proof of it), serial, checkDigit, luhn.
 */
export function validateEmiratesId(text, { checkDigit = "report" } = {}) {
  if (checkDigit !== "report" && checkDigit !== "require") throw new Error(`unknown checkDigit option: ${checkDigit}`);
  const s = squeeze(text).replace(LABEL, "");
  if (!s) return fail("empty");
  if (!/^[0-9]+$/.test(s)) return fail("invalid_characters");
  if (s.length !== 15) return fail("invalid_length");
  if (PLACEHOLDERS.has(s)) return fail("placeholder");
  if (!s.startsWith("784")) return fail("invalid_country_code");
  const luhn = luhnValid(s);
  if (checkDigit === "require" && !luhn) return fail("invalid_checksum");
  return ok(s, {
    formatted: `${s.slice(0, 3)}-${s.slice(3, 7)}-${s.slice(7, 14)}-${s.slice(14)}`,
    yearBlock: s.slice(3, 7),
    serial: s.slice(7, 14),
    checkDigit: s.slice(14),
    luhn,
  });
}

export const isEmiratesId = (text, options) => validateEmiratesId(text, options).valid;

/** "784-1990-1234567-6". Throws on an invalid number. */
export function formatEmiratesId(text) {
  const r = validateEmiratesId(text);
  if (!r.valid) throw new Error(`not an Emirates ID number (${r.error})`);
  return r.formatted;
}

/** A made-up Emirates ID number whose last digit fits the Luhn formula, for tests and fixtures: sampleEmiratesId(1990, 1234567). */
export function sampleEmiratesId(yearBlock, serial) {
  const body = `784${String(yearBlock).padStart(4, "0")}${String(serial).padStart(7, "0")}`;
  if (!/^[0-9]{14}$/.test(body)) throw new Error("year block is 4 digits, serial up to 7 digits");
  return body + luhnDigit(body);
}
