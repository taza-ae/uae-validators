// Compare this library with libphonenumber-js and ibantools on generated inputs.
//
//   cd tools && npm install && node reference_check.mjs [count]
//
// Any disagreement is printed and the exit code is 1. The two libraries are not needed to use
// uae-validators; this check shows that the small rules here give the same answers.

import { parsePhoneNumberFromString } from "libphonenumber-js/max";
import { extractIBAN, isValidIBAN } from "ibantools";

import { buildIban, formatPhone, validateIban, validatePhone } from "../js/src/index.js";

// A small seeded generator so every run tests the same inputs.
let seed = 971;
const rand = () => {
  seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0;
  return seed / 4294967296;
};
const pick = (a) => a[Math.floor(rand() * a.length)];
const digits = (n) => Array.from({ length: n }, () => Math.floor(rand() * 10)).join("");

const TYPES = {
  MOBILE: ["mobile"],
  FIXED_LINE: ["landline"],
  TOLL_FREE: ["toll_free", "free_access"],
  UAN: ["fixed_cost"],
  SHARED_COST: ["shared_cost"],
  PREMIUM_RATE: ["premium"],
};
const HEADS = ["50", "52", "53", "54", "55", "56", "58", "51", "57", "59", "2", "3", "4", "6", "7", "9", "1", "8",
  "800", "400", "600", "700", "900", "6002", "6005", "7000", "7005", "9000", "9002", "200", "300", "500"];
const LENGTHS = [4, 5, 6, 7, 8, 8, 8, 9, 9, 9, 9, 10, 11, 12, 13];

const count = Number(process.argv[2] ?? 3000);
let bad = 0;
let seen = 0;

for (let i = 0; i < count; i++) {
  const head = pick(HEADS);
  const nsn = head + digits(Math.max(0, pick(LENGTHS) - head.length));
  const texts = [`+971${nsn}`, `00971${nsn}`, `0${nsn}`, nsn, `971${nsn}`, `+9710${nsn}`, `+971 ${nsn.slice(0, 2)} ${nsn.slice(2, 5)}-${nsn.slice(5)}`];
  for (const text of texts) {
    seen++;
    const ours = validatePhone(text);
    const ref = parsePhoneNumberFromString(text, "AE");
    const refValid = Boolean(ref && ref.countryCallingCode === "971" && ref.isValid());
    if (ours.valid !== refValid) {
      bad++;
      console.log("PHONE valid differs:", JSON.stringify(text), "ours", ours.valid, ours.error, "reference", refValid);
      continue;
    }
    if (!refValid) continue;
    if (!(TYPES[ref.getType()] ?? []).includes(ours.type)) {
      bad++;
      console.log("PHONE type differs:", JSON.stringify(text), ours.type, ref.getType());
    }
    // RFC 3966: Google's library prints "tel:+971-50-123-4567" (checked in reference_check.py);
    // libphonenumber-js prints the same number without separators, so that style is compared without them.
    for (const [style, fmt] of [["e164", "E.164"], ["international", "INTERNATIONAL"], ["national", "NATIONAL"], ["rfc3966", "RFC3966"]]) {
      const a = style === "rfc3966" ? formatPhone(text, style).replace(/-/g, "") : formatPhone(text, style);
      const b = ref.format(fmt);
      if (a !== b) {
        bad++;
        console.log("PHONE format differs:", JSON.stringify(text), style, JSON.stringify(a), JSON.stringify(b));
      }
    }
  }
}
console.log(`phone numbers: ${seen} inputs, ${bad} disagreements`);

let ibanBad = 0;
let ibanSeen = 0;
for (let i = 0; i < count; i++) {
  const good = buildIban(digits(3), digits(16));
  const k = 2 + Math.floor(rand() * 21);
  const j = 4 + Math.floor(rand() * 18);
  const variants = [
    good,
    `${good.slice(0, 4)} ${good.slice(4)}`,
    good.slice(0, k) + ((Number(good[k]) + 1 + Math.floor(rand() * 9)) % 10) + good.slice(k + 1),
    good.slice(0, j) + good[j + 1] + good[j] + good.slice(j + 2),
    good.slice(0, -1),
    `${good}0`,
  ];
  for (const text of variants) {
    ibanSeen++;
    const ours = validateIban(text);
    const compact = text.replace(/ /g, "").toUpperCase();
    const ref = isValidIBAN(compact) && compact.startsWith("AE");
    if (ours.valid !== ref) {
      ibanBad++;
      console.log("IBAN differs:", JSON.stringify(text), "ours", ours.valid, ours.error, "ibantools", ref);
    } else if (ours.valid && extractIBAN(compact).bankIdentifier !== ours.bankCode) {
      ibanBad++;
      console.log("IBAN bank code differs:", JSON.stringify(text));
    }
  }
}
// The formula gives check digits 02 to 98. The same account with 97 added or taken away (99, 00, 01) also leaves
// remainder 1, and only a separate test turns it down. One IBAN in 32 or so has such a twin, so they are built here.
let twins = 0;
for (let i = 0; twins < count; i++) {
  const good = buildIban(digits(3), digits(16));
  const twin = { "02": "99", 97: "00", 98: "01" }[good.slice(2, 4)];
  if (!twin) continue;
  twins++;
  for (const text of [good, `AE${twin}${good.slice(4)}`]) {
    ibanSeen++;
    const ours = validateIban(text).valid;
    const ref = isValidIBAN(text);
    if (ours !== ref || ours !== (text === good)) {
      ibanBad++;
      console.log("IBAN check digits differ:", text, "ours", ours, "ibantools", ref);
    }
  }
}
console.log(`IBANs: ${ibanSeen} inputs, ${ibanBad} disagreements`);
process.exit(bad + ibanBad ? 1 : 0);
