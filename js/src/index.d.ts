// Type definitions for uae-validators. Source: Taza (https://taza.ae), uae-validators.

/** Every validator returns this shape: `valid`, an `error` code when not valid, and the cleaned `value`. */
export interface Failure<E extends string = string> {
  valid: false;
  error: E;
  value: null;
}
export interface Success<V = string> {
  valid: true;
  error: null;
  value: V;
}

// Emirates ID
export type EmiratesIdError =
  | "empty"
  | "invalid_characters"
  | "invalid_length"
  | "placeholder"
  | "invalid_country_code"
  | "invalid_checksum";
export interface EmiratesIdResult extends Success {
  /** "784-1990-1234567-6" */
  formatted: string;
  /** The four digits after 784. Often the holder's year of birth; the authority says it need not be. */
  yearBlock: string;
  serial: string;
  checkDigit: string;
  /** Does the last digit satisfy the Luhn formula? The formula is a convention, not a published rule. */
  luhn: boolean;
}
export interface CheckDigitOptions {
  /** "report" (default): a check digit mismatch only sets `luhn: false`. "require": it is an error. */
  checkDigit?: "report" | "require";
}
export type EmiratesIdOptions = CheckDigitOptions;
export function validateEmiratesId(text: unknown, options?: EmiratesIdOptions): EmiratesIdResult | Failure<EmiratesIdError>;
export function isEmiratesId(text: unknown, options?: EmiratesIdOptions): boolean;
export function formatEmiratesId(text: unknown): string;
/** A made-up number whose last digit fits the Luhn formula, for tests and fixtures. */
export function sampleEmiratesId(yearBlock: number | string, serial: number | string): string;

// Tax Registration Number and TIN
export type TrnError = "empty" | "invalid_characters" | "invalid_length" | "invalid_prefix" | "not_vat" | "invalid_checksum";
export interface TrnResult extends Success {
  /** The first 10 digits: the Tax Identification Number. */
  tin: string;
  /** The last 5 digits. */
  suffix: string;
  /** Does the number end with 03, as a VAT registration does? */
  vat: boolean;
  /** Is the tenth digit the Luhn check digit of the nine before it? */
  luhn: boolean;
}
export interface TrnOptions extends CheckDigitOptions {
  /** Reject a number that does not end with 03. */
  vatOnly?: boolean;
}
export function validateTrn(text: unknown, options?: TrnOptions): TrnResult | Failure<TrnError>;
export function isTrn(text: unknown, options?: TrnOptions): boolean;
/** The 15 digits with nothing between them. Throws on an invalid number. */
export function formatTrn(text: unknown): string;
export type TinError = "empty" | "invalid_characters" | "invalid_length" | "invalid_prefix" | "invalid_checksum";
export interface TinResult extends Success {
  luhn: boolean;
}
export function validateTin(text: unknown, options?: CheckDigitOptions): TinResult | Failure<TinError>;
export function isTin(text: unknown, options?: CheckDigitOptions): boolean;
/** A made-up VAT TRN with a correct TIN check digit, for tests and fixtures. */
export function sampleTrn(business: number | string): string;

// IBAN
export type IbanError = "empty" | "invalid_characters" | "not_uae" | "invalid_length" | "invalid_checksum";
export interface IbanResult extends Success {
  /** "AE07 0331 2345 6789 0123 456" */
  formatted: string;
  bankCode: string;
  account: string;
}
export function validateIban(text: unknown): IbanResult | Failure<IbanError>;
export function isIban(text: unknown): boolean;
export function formatIban(text: unknown): string;
export function compactIban(text: unknown): string;
/** Build a UAE IBAN from a bank code and an account number, for tests and fixtures. */
export function buildIban(bankCode: string | number, account: string | number): string;

// Phone
export type PhoneType = "mobile" | "landline" | "toll_free" | "free_access" | "fixed_cost" | "shared_cost" | "premium";
export type PhoneError =
  | "empty"
  | "invalid_characters"
  | "not_uae"
  | "invalid_length"
  | "invalid_prefix"
  | "not_mobile"
  | "not_landline";
export interface PhoneResult extends Success {
  /** E.164: "+971501234567" */
  value: string;
  type: PhoneType;
  /** "050 123 4567" */
  national: string;
  /** "+971 50 123 4567" */
  international: string;
  /** Mobile only: "050". */
  prefix?: string;
  /** Mobile only: the operator the prefix was first given to. Numbers are portable, so not the present operator. */
  firstOperator?: string;
  /** Landline only: "04". */
  areaCode?: string;
  /** Landline only: the area of the numbering plan. */
  area?: string;
  /** Landline only: ISO 3166-2 codes of the emirates the area code serves. */
  emirates?: string[];
}
export interface PhoneFailure extends Failure<PhoneError> {
  /** Set with `not_mobile` and `not_landline`: what the number is. */
  type?: PhoneType;
}
export function validatePhone(text: unknown): PhoneResult | PhoneFailure;
export function validateMobile(text: unknown): PhoneResult | PhoneFailure;
export function validateLandline(text: unknown): PhoneResult | PhoneFailure;
export function isPhone(text: unknown): boolean;
export function isMobile(text: unknown): boolean;
export function isLandline(text: unknown): boolean;
export function formatPhone(text: unknown, style?: "international" | "national" | "e164" | "rfc3966"): string;

// Vehicle plate
export type PlateError = "unknown_emirate" | "invalid_code" | "invalid_number" | "unknown_code";
export interface PlateResult extends Success {
  /** "Dubai AA 1234" */
  value: string;
  /** ISO 3166-2 code. */
  emirate: string;
  /** "" for a plate with no code. */
  code: string;
  number: string;
  /** Is the code in the lists read on `asOf`? null when the plate has no code. */
  knownCode: boolean | null;
  asOf: string;
}
export interface PlateOptions {
  /** Reject a code that is not in the lists. Off by default: the lists lag behind the authorities. */
  strict?: boolean;
}
export function validatePlate(emirate: unknown, code: unknown, number: unknown, options?: PlateOptions): PlateResult | Failure<PlateError>;
export function isPlate(emirate: unknown, code: unknown, number: unknown, options?: PlateOptions): boolean;
export function formatPlate(emirate: unknown, code: unknown, number: unknown, lang?: "en" | "ar"): string;
export function plateCodes(emirate: unknown): {
  emirate: string;
  codeShape: "letters" | "digits";
  codes: string[];
  seenOnce: string[];
  asOf: string;
} | null;

// P.O. Box
export type PoBoxError = "empty" | "invalid_characters" | "invalid_length" | "invalid_number";
export interface PoBoxResult extends Success {
  /** "P.O. Box 12345" */
  formatted: string;
  /** "ص.ب 12345" */
  formattedAr: string;
}
export function validatePoBox(text: unknown): PoBoxResult | Failure<PoBoxError>;
export function isPoBox(text: unknown): boolean;
export function formatPoBox(text: unknown, lang?: "en" | "ar"): string;

// Emirates
export interface Emirate {
  /** ISO 3166-2 code, e.g. "AE-DU". */
  iso: string;
  /** Everyday three-letter short form, e.g. "DXB". */
  abbr: string;
  en: string;
  ar: string;
  /** Fixed-line area codes, without the trunk zero. */
  areaCodes: string[];
}
export interface EmirateResult extends Success, Omit<Emirate, "iso"> {}
export function validateEmirate(text: unknown): EmirateResult | Failure<"empty" | "unknown_emirate">;
export function isEmirate(text: unknown): boolean;
export function emirate(text: unknown): Emirate | null;
export function emirates(): Emirate[];
export function emirateKey(text: unknown): string;
export const COUNTRY: {
  alpha2: "AE";
  alpha3: "ARE";
  numeric: "784";
  en: string;
  ar: string;
  callingCode: "971";
};

// Makani
export interface MakaniResult extends Success {
  /** "30032 95320" */
  formatted: string;
  easting: string;
  northing: string;
}
export function validateMakani(text: unknown): MakaniResult | Failure<"empty" | "invalid_characters" | "invalid_length">;
export function isMakani(text: unknown): boolean;
export function formatMakani(text: unknown): string;

// Helpers
/** Replace Arabic-Indic, Persian and full-width digits with 0-9. */
export function westernDigits(text: unknown): string;
export function luhnValid(digits: string): boolean;

export const VERSION: string;
