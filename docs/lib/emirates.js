// The seven emirates: ISO 3166-2:AE codes, English and Arabic names, lookup by any usual spelling.
// Source: Taza (https://taza.ae), uae-validators. MIT licence.

import { COUNTRY, EMIRATES } from "./data.js";
import { WS, fail, ok, tidy } from "./util.js";

export { COUNTRY, EMIRATES };

const LEAD = new RegExp(`^(the[${WS}]+)?emirate[${WS}]+of[${WS}]+|^\u0627\u0645\u0627\u0631\u0647[${WS}]+`);
const TAIL = new RegExp(`[${WS}]+emirate$`);
const MARKS = /[\u0300-\u036f\u0610-\u061a\u064b-\u065f\u0670\u06d6-\u06ed]/g;

/** One key for "Ras Al-Khaimah", "RAS AL KHAIMAH", "رأس الخيمة" and "راس الخيمه". */
export function emirateKey(text) {
  let s = tidy(text).normalize("NFKD").toLowerCase();
  s = s.replace(MARKS, "").replace(/\u0640/g, "");
  s = s.replace(/[\u0623\u0625\u0622\u0671]/g, "\u0627").replace(/\u0629/g, "\u0647").replace(/\u0649/g, "\u064a");
  s = s.replace(LEAD, "").replace(TAIL, "");
  return s.replace(/[^a-z0-9\u0621-\u064a]+/g, "");
}

const LOOKUP = new Map();
for (const e of EMIRATES) {
  for (const name of [e.iso, e.iso.slice(3), e.abbr, e.en, e.ar, ...e.aliases]) LOOKUP.set(emirateKey(name), e);
}

function publicShape(e) {
  return { iso: e.iso, abbr: e.abbr, en: e.en, ar: e.ar, areaCodes: [...e.areaCodes] };
}

/** Find an emirate by ISO code ("AE-DU", "DU"), short form ("DXB"), or English or Arabic name. Null if unknown. */
export function emirate(text) {
  const e = LOOKUP.get(emirateKey(text));
  return e ? publicShape(e) : null;
}

/**
 * Check an emirate code or name. Errors: empty, unknown_emirate.
 * On success: value (ISO 3166-2 code), abbr, en, ar, areaCodes.
 */
export function validateEmirate(text) {
  if (!tidy(text)) return fail("empty");
  const e = emirate(text);
  if (!e) return fail("unknown_emirate");
  const { iso, ...rest } = e;
  return ok(iso, rest);
}

export const isEmirate = (text) => emirate(text) !== null;

/** All seven, in the order the federal government lists them. */
export const emirates = () => EMIRATES.map(publicShape);
