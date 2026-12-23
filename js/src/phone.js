// UAE phone numbers (+971): mobile, landline and the service ranges.
// Ranges: TDRA National Numbering Plan, Annex 1; TRA communications to the ITU (2009, 2012).
// The patterns equal Google libphonenumber's metadata for AE; tools/reference_check.* proves it on every run.
// Source: Taza (https://taza.ae), uae-validators. MIT licence.

import { LANDLINE_AREAS, MOBILE_PREFIXES, PHONE_TYPES } from "./data.js";
import { WS, fail, ok, tidy } from "./util.js";

const TYPES = PHONE_TYPES.map((t) => ({ type: t.type, re: new RegExp(`^(?:${t.pattern.replace(/\\d/g, "[0-9]")})$`) }));
const PUNCT = new RegExp(`[${WS}\\-\\u2010-\\u2015\\u2212.()/]`, "g");

function typeOf(nsn) {
  for (const t of TYPES) if (t.re.test(nsn)) return t.type;
  return null;
}

/** Is the length right for the range the leading digits point to? Decides invalid_length against invalid_prefix. */
function lengthFits(nsn) {
  const n = nsn.length;
  if (nsn.startsWith("800")) return n >= 5 && n <= 12;
  if (/^[4679]00/.test(nsn)) return n === 9;
  if (nsn.startsWith("5")) return n === 9;
  if (/^[234679]/.test(nsn)) return n === 8;
  return n >= 5 && n <= 12;
}

/** Split a national significant number the way the UAE writes it. */
function groups(nsn, type) {
  if (type === "mobile") return [nsn.slice(0, 2), nsn.slice(2, 5), nsn.slice(5)];
  if (type === "landline") return [nsn.slice(0, 1), nsn.slice(1, 4), nsn.slice(4)];
  if (type === "toll_free" || type === "fixed_cost") return [nsn.slice(0, 3), nsn.slice(3)];
  return [nsn.slice(0, 3), nsn.slice(3, 4), nsn.slice(4)];
}

/**
 * Check a UAE phone number written in any usual way: +971 50 123 4567, 00971501234567,
 * 050-123-4567, 501234567, +971 (0)4 123 4567, with Arabic-Indic digits too.
 *
 * Errors: empty, invalid_characters, not_uae (another country code), invalid_length, invalid_prefix.
 * On success: value (E.164), type, national, international, and for a mobile `prefix` and
 * `firstOperator`, for a landline `areaCode`, `area` and `emirates`.
 */
export function validatePhone(text) {
  let s = tidy(text);
  if (!s) return fail("empty");
  s = s.replace(/^tel:/i, "").replace(/\(0\)/g, "").replace(PUNCT, "");
  if (!/^\+?[0-9]+$/.test(s)) return fail("invalid_characters");

  let nsn;
  if (s.startsWith("+") || s.startsWith("00")) {
    const intl = s.replace(/^(\+|00)/, "");
    if (!intl.startsWith("971")) return fail("not_uae");
    nsn = intl.slice(3);
    // "+971 050 ..." is a common slip: the trunk zero is dropped when what is left fits.
    if (!typeOf(nsn) && nsn.startsWith("0") && typeOf(nsn.slice(1))) nsn = nsn.slice(1);
  } else if (s.startsWith("0")) {
    nsn = s.slice(1);
  } else {
    nsn = s;
    // "971501234567" with no plus sign: read 971 as the country code only if the digits
    // are not a valid national number as they stand (a Fujairah landline can start 9 71x).
    if (!typeOf(nsn) && nsn.startsWith("971")) {
      nsn = nsn.slice(3);
      if (!typeOf(nsn) && nsn.startsWith("0") && typeOf(nsn.slice(1))) nsn = nsn.slice(1);
    }
  }

  const type = typeOf(nsn);
  if (!type) return fail(lengthFits(nsn) ? "invalid_prefix" : "invalid_length");

  const g = groups(nsn, type);
  const trunk = type === "mobile" || type === "landline" ? "0" : "";
  const extra = {
    type,
    national: trunk + g.join(" "),
    international: `+971 ${g.join(" ")}`,
  };
  if (type === "mobile") {
    const p = MOBILE_PREFIXES.find((m) => m.prefix === g[0]);
    extra.prefix = `0${g[0]}`;
    extra.firstOperator = p.firstOperator;
  } else if (type === "landline") {
    const a = LANDLINE_AREAS.find((x) => x.code === g[0]);
    extra.areaCode = `0${g[0]}`;
    extra.area = a.en;
    extra.emirates = [...a.emirates];
  }
  return ok(`+971${nsn}`, extra);
}

function only(text, type, error) {
  const r = validatePhone(text);
  return r.valid && r.type !== type ? fail(error, { type: r.type }) : r;
}

/** A UAE mobile number (05Z). Adds the error `not_mobile` for a valid number of another type. */
export const validateMobile = (text) => only(text, "mobile", "not_mobile");

/** A UAE landline (02, 03, 04, 06, 07, 09). Adds the error `not_landline`. */
export const validateLandline = (text) => only(text, "landline", "not_landline");

export const isPhone = (text) => validatePhone(text).valid;
export const isMobile = (text) => validateMobile(text).valid;
export const isLandline = (text) => validateLandline(text).valid;

/**
 * Format a UAE number. style: "e164" (+971501234567), "international" (+971 50 123 4567),
 * "national" (050 123 4567) or "rfc3966" (tel:+971-50-123-4567). Throws on an invalid number.
 */
export function formatPhone(text, style = "international") {
  const r = validatePhone(text);
  if (!r.valid) throw new Error(`not a UAE phone number (${r.error})`);
  if (style === "e164") return r.value;
  if (style === "national") return r.national;
  if (style === "rfc3966") return `tel:${r.international.replace(/ /g, "-")}`;
  if (style === "international") return r.international;
  throw new Error(`unknown style: ${style}`);
}
