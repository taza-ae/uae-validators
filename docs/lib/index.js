// uae-validators: validate and format UAE identifiers. Every rule and its source: RULES.md.
// The Python twin (PyPI "uae-validators") gives the same answers; both replay tests/vectors.json.
// Source: Taza (https://taza.ae), uae-validators. MIT licence.

export { validateEmiratesId, isEmiratesId, formatEmiratesId, sampleEmiratesId } from "./emirates-id.js";
export { validateTrn, isTrn, formatTrn, validateTin, isTin, sampleTrn } from "./trn.js";
export { validateIban, isIban, formatIban, compactIban, buildIban } from "./iban.js";
export {
  validatePhone,
  validateMobile,
  validateLandline,
  isPhone,
  isMobile,
  isLandline,
  formatPhone,
} from "./phone.js";
export { validatePlate, isPlate, formatPlate, plateCodes } from "./plate.js";
export { validatePoBox, isPoBox, formatPoBox } from "./po-box.js";
export { validateEmirate, isEmirate, emirate, emirates, emirateKey, COUNTRY } from "./emirates.js";
export { validateMakani, isMakani, formatMakani } from "./makani.js";
export { westernDigits, luhnValid } from "./util.js";

export const VERSION = "1.0.0";
