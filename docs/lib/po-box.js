// P.O. Box numbers. Mail in the UAE is delivered to boxes at Emirates Post offices, not to street
// addresses, and there are no postal codes. A box number is only unique together with its emirate
// or city, so keep the two together.
// Source: Taza (https://taza.ae), uae-validators. MIT licence.

import { WS, fail, ok, tidy } from "./util.js";

const PREFIX = new RegExp(
  `^(?:p[${WS}.]*o[${WS}.]*b(?:ox)?\\.?|post[${WS}]*office[${WS}]*box|box|` +
    `\u0635[${WS}.]*\u0628\\.?|\u0635\u0646\u062f\u0648\u0642[${WS}]*(?:\u0627\u0644)?\u0628\u0631\u064a\u062f)` +
    `[${WS}]*(?:no\\.?|number|\u0631\u0642\u0645|#|:)?[${WS}]*`,
  "i",
);
const INNER_WS = new RegExp(`[${WS}]`, "g");

/**
 * Check a P.O. Box written as "12345", "P.O. Box 12345", "PO Box: 12345", "ص.ب 12345" or "صندوق بريد ١٢٣٤٥".
 * A shape check (1 to 6 digits, not zero): it cannot tell whether Emirates Post has issued the box.
 *
 * Errors: empty, invalid_characters, invalid_length, invalid_number.
 * On success: value (the digits, no leading zeros), formatted ("P.O. Box 12345"), formattedAr ("ص.ب 12345").
 */
export function validatePoBox(text) {
  const t = tidy(text);
  if (!t) return fail("empty");
  const s = t.replace(PREFIX, "").replace(INNER_WS, "");
  if (!s) return fail("empty");
  if (!/^[0-9]+$/.test(s)) return fail("invalid_characters");
  const n = s.replace(/^0+/, "");
  if (!n) return fail("invalid_number");
  if (n.length > 6) return fail("invalid_length");
  return ok(n, { formatted: `P.O. Box ${n}`, formattedAr: `\u0635.\u0628 ${n}` });
}

export const isPoBox = (text) => validatePoBox(text).valid;

/** "P.O. Box 12345", or with lang "ar" "ص.ب 12345". Throws on an invalid box number. */
export function formatPoBox(text, lang = "en") {
  const r = validatePoBox(text);
  if (!r.valid) throw new Error(`not a P.O. Box number (${r.error})`);
  return lang === "ar" ? r.formattedAr : r.formatted;
}
