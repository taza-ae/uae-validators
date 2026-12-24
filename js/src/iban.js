// UAE IBAN: AE + 2 check digits + 3-digit bank code + 16-digit account number (23 characters).
// Structure: Swift IBAN Registry, entry AE, and the Central Bank of the UAE. Check: ISO 7064 MOD 97-10.
// The formula 98 - (n mod 97) only gives 02 to 98, so 00, 01 and 99 are never issued although the remainder fits.
// No official list of bank codes is published, so the code is returned and never judged.
// Source: Taza (https://taza.ae), uae-validators. MIT licence.

import { fail, ok, squeeze } from "./util.js";

/** ISO 7064 MOD 97-10 over the rearranged IBAN, digit by digit (no big integers needed). */
function mod97(iban) {
  const moved = iban.slice(4) + iban.slice(0, 4);
  let rem = 0;
  for (const ch of moved) {
    const code = ch.charCodeAt(0);
    const n = code >= 65 ? String(code - 55) : ch; // A = 10 ... Z = 35
    for (const d of n) rem = (rem * 10 + (d.charCodeAt(0) - 48)) % 97;
  }
  return rem;
}

/** The 23 characters with no spaces, upper case; or "" if the text is empty. */
export function compactIban(text) {
  return squeeze(text).toUpperCase().replace(/^IBAN:?/, "");
}

/**
 * Check a UAE IBAN.
 * Errors: empty, invalid_characters, not_uae, invalid_length, invalid_checksum.
 * On success: value (23 characters), formatted (groups of four), bankCode (3 digits), account (16 digits).
 */
export function validateIban(text) {
  const s = compactIban(text);
  if (!s) return fail("empty");
  if (!/^[A-Z0-9]+$/.test(s)) return fail("invalid_characters");
  if (!/^[A-Z]{2}/.test(s)) return fail("invalid_characters");
  if (!s.startsWith("AE")) return fail("not_uae");
  if (s.length !== 23) return fail("invalid_length");
  if (!/^AE[0-9]{21}$/.test(s)) return fail("invalid_characters");
  if (mod97(s) !== 1 || ["00", "01", "99"].includes(s.slice(2, 4))) return fail("invalid_checksum");
  const bankCode = s.slice(4, 7);
  return ok(s, {
    formatted: s.replace(/(.{4})(?=.)/g, "$1 "),
    bankCode,
    account: s.slice(7),
  });
}

export const isIban = (text) => validateIban(text).valid;

/** "AE07 0331 2345 6789 0123 456". Throws on an invalid IBAN. */
export function formatIban(text) {
  const r = validateIban(text);
  if (!r.valid) throw new Error(`not a UAE IBAN (${r.error})`);
  return r.formatted;
}

/** Build a UAE IBAN from a 3-digit bank code and an account number of up to 16 digits. For tests and fixtures. */
export function buildIban(bankCode, account) {
  const bank = squeeze(bankCode);
  const acct = squeeze(account).padStart(16, "0");
  if (!/^[0-9]{3}$/.test(bank) || !/^[0-9]{16}$/.test(acct)) throw new Error("bank code is 3 digits, account up to 16 digits");
  const check = String(98 - mod97(`AE00${bank}${acct}`)).padStart(2, "0");
  return `AE${check}${bank}${acct}`;
}
