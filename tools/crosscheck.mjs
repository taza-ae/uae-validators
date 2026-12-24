// Prints one JSON line per generated input with the JavaScript answer.
// Pipe it into tools/crosscheck.py, which asks the Python package the same questions:
//
//   node tools/crosscheck.mjs | python3 tools/crosscheck.py
//
// The inputs are built from a seeded generator: well-formed numbers, the same with one
// character changed, and strings of the odd characters real forms receive (Arabic-Indic digits,
// direction marks, no-break spaces, dashes of every kind).

import * as lib from "../js/src/index.js";

let seed = 20261223;
const rand = () => {
  seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0;
  return seed / 4294967296;
};
const int = (n) => Math.floor(rand() * n);
const pick = (a) => a[int(a.length)];
const digits = (n) => Array.from({ length: n }, () => int(10)).join("");

const ODD = ["\u0660", "\u0665", "\u0669", "\u06f1", "\u06f9", "\uff13", "\u200e", "\u200f", "\u202a", "\u202c", "\u00a0",
  "\u2009", "\u2011", "\u2013", "\u2212", "-", " ", ".", "/", "(", ")", "+", "0", "5", "7", "A", "E", "a", "\u0635",
  "\u0628", "\u0623", "\u0629", "\t", "\n", "\u3000", "\ufeff", "x", "#", ":", "\u0301", "\u0640"];

const snake = (s) => s.replace(/[A-Z]/g, (c) => `_${c.toLowerCase()}`);
function snakeKeys(v) {
  if (Array.isArray(v)) return v.map(snakeKeys);
  if (v && typeof v === "object") return Object.fromEntries(Object.entries(v).map(([k, x]) => [snake(k), snakeKeys(x)]));
  return v;
}

/** Change, drop, double or swap one character, or wrap the text in odd characters. */
function mutate(text) {
  const s = [...text];
  const i = int(s.length || 1);
  switch (int(6)) {
    case 0: s[i] = pick(ODD); break;
    case 1: s.splice(i, 1); break;
    case 2: s.splice(i, 0, pick(ODD)); break;
    case 3: if (i + 1 < s.length) [s[i], s[i + 1]] = [s[i + 1], s[i]]; break;
    case 4: return pick(ODD) + text + pick(ODD);
    default: return text.replace(/[0-9]/g, (d) => (rand() < 0.5 ? String.fromCodePoint(0x0660 + Number(d)) : d));
  }
  return s.join("");
}

const noise = () => Array.from({ length: 1 + int(18) }, () => pick(ODD)).join("");
const EMIRATE_NAMES = ["Dubai", "Abu Dhabi", "Sharjah", "Ajman", "Umm Al Quwain", "Ras Al Khaimah", "Fujairah", "DXB", "AE-AZ",
  "\u062f\u0628\u064a", "\u0627\u0644\u0634\u0627\u0631\u0642\u0629", "\u0623\u0628\u0648\u0638\u0628\u064a", "Oman", "RAK", "uaq"];

const makers = {
  validate_emirates_id: () => [pick(["", "", "ID ", "Emirates ID: "]) + lib.sampleEmiratesId(1900 + int(127), int(1e7))],
  validate_trn: () => [rand() < 0.5 ? lib.sampleTrn(int(1e8)) : pick(["100", "100", "104", "200"]) + digits(12)],
  validate_tin: () => [rand() < 0.5 ? lib.sampleTrn(int(1e8)).slice(0, 10) : pick(["1", "1", "2"]) + digits(9)],
  validate_iban: () => [rand() < 0.8 ? lib.buildIban(digits(3), digits(16)) : `AE${pick(["00", "01", "02", "97", "98", "99"])}033${"0".repeat(13)}${pick(["022", "040", "058"])}`],
  validate_phone: () => [pick(["+971", "00971", "0", "", "971"]) + pick(["50", "52", "53", "54", "55", "56", "58", "51", "2", "3", "4", "6", "7", "9", "800", "600", "700", "900", "400"]) + digits(3 + int(8))],
  validate_mobile: () => [`0${pick(["50", "52", "53", "54", "55", "56", "58", "4"])}${digits(7)}`],
  validate_landline: () => [`0${pick(["2", "3", "4", "6", "7", "9", "50"])}${digits(7)}`],
  validate_po_box: () => [pick(["", "P.O. Box ", "PO Box: ", "\u0635.\u0628 ", "Box "]) + digits(1 + int(7))],
  validate_makani: () => [`${pick(["", "", "Makani ", "\u0645\u0643\u0627\u0646\u064a "])}${digits(5)} ${digits(4 + int(3))}`],
  validate_emirate: () => [pick(EMIRATE_NAMES)],
  validate_plate: () => [pick(EMIRATE_NAMES), pick(["A", "AA", "Z", "5", "17", "50", "", "QQ", "AD 4", "x"]), digits(1 + int(6))],
};

const count = Number(process.argv[2] ?? 600);
const lines = [];
for (const [fn, make] of Object.entries(makers)) {
  const call = lib[fn.replace(/_([a-z])/g, (_, c) => c.toUpperCase())];
  for (let i = 0; i < count; i++) {
    let args = make();
    const roll = rand();
    if (roll < 0.45) args = args.map((a, k) => (k === args.length - 1 || rand() < 0.3 ? mutate(a) : a));
    else if (roll < 0.6) args = args.map(() => noise());
    lines.push(JSON.stringify({ fn, args, out: snakeKeys(call(...args)) }));
  }
}
process.stdout.write(`${lines.join("\n")}\n`);
