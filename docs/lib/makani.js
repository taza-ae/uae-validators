// Makani number: the 10-digit address code Dubai Municipality gives every building entrance.
// This is the shape check only. To turn a number into coordinates and to test that it falls
// inside Dubai, use the `makani` package (https://github.com/taza-ae/makani).
// Source: Taza (https://taza.ae), uae-validators. MIT licence.

import { fail, ok, squeeze } from "./util.js";

/**
 * Check the shape of a Makani number. Errors: empty, invalid_characters, invalid_length.
 * On success: value (10 digits), formatted ("30032 95320"), easting, northing (the two halves).
 */
export function validateMakani(text) {
  const s = squeeze(text);
  if (!s) return fail("empty");
  if (!/^[0-9]+$/.test(s)) return fail("invalid_characters");
  if (s.length !== 10) return fail("invalid_length");
  return ok(s, { formatted: `${s.slice(0, 5)} ${s.slice(5)}`, easting: s.slice(0, 5), northing: s.slice(5) });
}

export const isMakani = (text) => validateMakani(text).valid;

/** "30032 95320". Throws on a wrong shape. */
export function formatMakani(text) {
  const r = validateMakani(text);
  if (!r.valid) throw new Error(`not a Makani number (${r.error})`);
  return r.formatted;
}
