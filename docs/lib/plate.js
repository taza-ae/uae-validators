// Vehicle plates of private cars: emirate + code + number.
// A plate fails only on its shape (the emirate, a code of the right kind, a number 1 to 99999).
// The lists of codes are used to RECOGNISE a code (`knownCode`), not to reject one: authorities
// add codes without notice and none publishes its list. See RULES.md, "Vehicle plate".
// Source: Taza (https://taza.ae), uae-validators. MIT licence.

import { PLATES, PLATES_AS_OF } from "./data.js";
import { emirate as findEmirate } from "./emirates.js";
import { WS, fail, ok, squeeze, tidy } from "./util.js";

const CODE_PREFIX = new RegExp(`^(?:AD|AUH|SHJ|CODE|CATEGORY)[${WS}]*(?=[0-9])`);

/** The codes known for an emirate's private cars, with the date the lists were read. Null if the emirate is unknown. */
export function plateCodes(emirate) {
  const e = findEmirate(emirate);
  if (!e) return null;
  const p = PLATES[e.iso];
  return { emirate: e.iso, codeShape: p.codeShape, codes: [...p.codes], seenOnce: [...p.seenOnce], asOf: PLATES_AS_OF };
}

/**
 * Check a private-car plate given as three parts, e.g. ("Dubai", "AA", "1234") or ("AE-AZ", "5", "12345").
 * The code may be empty: older plates carry none.
 *
 * Errors: unknown_emirate, invalid_code, invalid_number, and with { strict: true } also unknown_code.
 * On success: value ("Dubai AA 1234"), emirate (ISO code), code, number, knownCode (true, false,
 * or null when there is no code) and asOf (the date of the code lists).
 */
export function validatePlate(emirate, code, number, { strict = false } = {}) {
  const e = findEmirate(emirate);
  if (!e) return fail("unknown_emirate");
  const p = PLATES[e.iso];

  let c = tidy(code).toUpperCase();
  if (p.codeShape === "digits") {
    c = squeeze(c.replace(CODE_PREFIX, ""));
    if (c && !/^[0-9]{1,2}$/.test(c)) return fail("invalid_code");
    if (c) c = String(Number(c));
    if (c === "0") return fail("invalid_code");
  } else {
    c = squeeze(c);
    if (c && !/^[A-Z]{1,2}$/.test(c)) return fail("invalid_code");
  }

  const n = squeeze(number);
  if (!/^[0-9]{1,5}$/.test(n) || Number(n) < 1) return fail("invalid_number");
  const num = String(Number(n));

  const knownCode = c ? p.codes.includes(c) || p.seenOnce.includes(c) : null;
  if (strict && knownCode === false) return fail("unknown_code");
  return ok([e.en, c, num].filter(Boolean).join(" "), { emirate: e.iso, code: c, number: num, knownCode, asOf: PLATES_AS_OF });
}

export const isPlate = (emirate, code, number, options) => validatePlate(emirate, code, number, options).valid;

/** "Dubai AA 1234", or with lang "ar" "دبي AA 1234". Throws on an invalid plate. */
export function formatPlate(emirate, code, number, lang = "en") {
  const r = validatePlate(emirate, code, number);
  if (!r.valid) throw new Error(`not a UAE plate (${r.error})`);
  if (lang !== "ar") return r.value;
  return [findEmirate(r.emirate).ar, r.code, r.number].filter(Boolean).join(" ");
}
