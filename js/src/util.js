// Shared helpers. The Python twin is python/src/uae_validators/_util.py.
// Source: Taza (https://taza.ae), uae-validators. MIT licence.

// Arabic-Indic (U+0660..), Extended Arabic-Indic (U+06F0..) and full-width (U+FF10..) digits.
const DIGIT_BASES = [0x0660, 0x06f0, 0xff10];

// Invisible direction marks and the byte-order mark: they arrive with text copied from
// right-to-left pages and bank PDFs.
const INVISIBLE = /[\u200b-\u200f\u202a-\u202e\u2060-\u2069\ufeff\u061c]/g;

// The same whitespace set in both languages (JavaScript's \s and Python's differ on a few control characters).
export const WS = "\\t\\n\\v\\f\\r \\u00a0\\u1680\\u2000-\\u200a\\u2028\\u2029\\u202f\\u205f\\u3000";
const SEPARATORS = new RegExp(`[${WS}\\-\\u2010-\\u2015\\u2212./]`, "g");
const EDGES = new RegExp(`^[${WS}]+|[${WS}]+$`, "g");

/** Replace Arabic-Indic, Persian and full-width digits with 0-9. Other characters stay. */
export function westernDigits(text) {
  let out = "";
  for (const ch of String(text)) {
    const cp = ch.codePointAt(0);
    let mapped = ch;
    for (const base of DIGIT_BASES) {
      if (cp >= base && cp <= base + 9) {
        mapped = String(cp - base);
        break;
      }
    }
    out += mapped;
  }
  return out;
}

/** Western digits, no invisible marks, trimmed. */
export function tidy(text) {
  if (text === null || text === undefined) return "";
  return westernDigits(String(text))
    .replace(INVISIBLE, "")
    .replace(EDGES, "");
}

/** tidy() and then drop spaces, hyphens (all kinds), dots and slashes used as separators. */
export function squeeze(text) {
  return tidy(text).replace(SEPARATORS, "");
}

/** Luhn check (ISO/IEC 7812-1, annex B) over a string of digits. */
export function luhnValid(digits) {
  let sum = 0;
  let double = false;
  for (let i = digits.length - 1; i >= 0; i--) {
    let d = digits.charCodeAt(i) - 48;
    if (double) {
      d *= 2;
      if (d > 9) d -= 9;
    }
    sum += d;
    double = !double;
  }
  return sum % 10 === 0;
}

/** The Luhn check digit for a string of digits that has no check digit yet. */
export function luhnDigit(body) {
  for (let d = 0; d <= 9; d++) if (luhnValid(body + d)) return String(d);
  /* c8 ignore next */
  return "";
}

export const ok = (value, extra) => ({ valid: true, error: null, value, ...extra });
export const fail = (error, extra) => ({ valid: false, error, value: null, ...extra });
