import { createContext, useContext, useState, useEffect, ReactNode } from 'react';

// Comprehensive list of all world currencies
export type Currency =
  // North America
  | 'USD' | 'CAD' | 'MXN'
  // Central America & Caribbean
  | 'GTQ' | 'BZD' | 'SVC' | 'HNL' | 'NIO' | 'CRC' | 'PAB' | 'CUP' | 'DOP' | 'HTG'
  | 'JMD' | 'BBD' | 'TTD' | 'BSD' | 'XCD' | 'AWG' | 'ANG' | 'KYD' | 'BMD'
  // South America
  | 'BRL' | 'ARS' | 'CLP' | 'COP' | 'PEN' | 'VES' | 'BOB' | 'PYG' | 'UYU' | 'GYD' | 'SRD' | 'FKP'
  // Europe
  | 'EUR' | 'GBP' | 'CHF' | 'NOK' | 'SEK' | 'DKK' | 'ISK' | 'CZK' | 'PLN' | 'HUF'
  | 'RON' | 'BGN' | 'HRK' | 'RSD' | 'BAM' | 'MKD' | 'ALL' | 'RUB' | 'UAH' | 'BYN'
  | 'MDL' | 'GEL' | 'AMD' | 'AZN' | 'TRY' | 'GBP_GG' | 'GBP_JE' | 'GBP_IM' | 'FOK'
  // Africa
  | 'ZAR' | 'EGP' | 'NGN' | 'KES' | 'GHS' | 'TZS' | 'UGX' | 'MAD' | 'ETB' | 'XOF'
  | 'XAF' | 'AOA' | 'MZN' | 'ZMW' | 'BWP' | 'NAD' | 'SZL' | 'LSL' | 'MWK' | 'RWF'
  | 'BIF' | 'DJF' | 'ERN' | 'SOS' | 'SDG' | 'SSP' | 'LYD' | 'TND' | 'DZD' | 'MRU'
  | 'GMD' | 'SLL' | 'LRD' | 'GNF' | 'CVE' | 'STN' | 'MGA' | 'KMF' | 'SCR' | 'MUR'
  // Middle East
  | 'SAR' | 'AED' | 'QAR' | 'KWD' | 'BHD' | 'OMR' | 'JOD' | 'ILS' | 'IQD' | 'IRR'
  | 'SYP' | 'LBP' | 'YER'
  // Asia
  | 'CNY' | 'JPY' | 'INR' | 'KRW' | 'SGD' | 'HKD' | 'TWD' | 'THB' | 'MYR' | 'IDR'
  | 'PHP' | 'VND' | 'BDT' | 'PKR' | 'LKR' | 'MMK' | 'KHR' | 'LAK' | 'BND' | 'NPR'
  | 'BTN' | 'MVR' | 'AFN' | 'KZT' | 'UZS' | 'TJS' | 'KGS' | 'TMT' | 'MNT' | 'KPW'
  // Oceania
  | 'AUD' | 'NZD' | 'FJD' | 'PGK' | 'SBD' | 'VUV' | 'WST' | 'TOP' | 'TVD' | 'KID'
  | 'NRD' | 'MHD' | 'FMD' | 'PWD' | 'AUD_CC' | 'AUD_CX' | 'AUD_NF' | 'NZD_NU' | 'NZD_CK' | 'NZD_PN'
  // Cryptocurrencies
  | 'BTC' | 'ETH' | 'USDT' | 'BNB' | 'SOL' | 'XRP' | 'USDC' | 'ADA' | 'AVAX' | 'DOGE'
  | 'DOT' | 'MATIC' | 'LINK' | 'UNI' | 'LTC' | 'BCH' | 'ATOM' | 'XLM' | 'ALGO' | 'VET';

interface CurrencyContextType {
  currency: Currency;
  setCurrency: (currency: Currency) => void;
  formatAmount: (amount: number, showSymbol?: boolean) => string;
  exchangeRates: Record<Currency, number>;
  currencyInfo: Record<Currency, CurrencyInfo>;
}

interface CurrencyInfo {
  symbol: string;
  name: string;
  flag?: string;
  type: 'fiat' | 'crypto' | 'stablecoin';
  decimals: number;
  region?: string;
}

const CurrencyContext = createContext<CurrencyContextType | undefined>(undefined);

// Exchange rates relative to USD (mock rates - in production, fetch from an API)
const EXCHANGE_RATES: Record<Currency, number> = {
  // North America
  USD: 1,
  CAD: 1.36,
  MXN: 17.12,
  
  // Central America & Caribbean
  GTQ: 7.78,
  BZD: 2.00,
  SVC: 8.75,
  HNL: 24.75,
  NIO: 36.78,
  CRC: 520.50,
  PAB: 1.00,
  CUP: 24.00,
  DOP: 58.45,
  HTG: 132.50,
  JMD: 155.25,
  BBD: 2.00,
  TTD: 6.78,
  BSD: 1.00,
  XCD: 2.70,
  AWG: 1.80,
  ANG: 1.80,
  KYD: 0.83,
  BMD: 1.00,
  
  // South America
  BRL: 4.95,
  ARS: 850.75,
  CLP: 895.50,
  COP: 3925.00,
  PEN: 3.72,
  VES: 36.50,
  BOB: 6.91,
  PYG: 7320.00,
  UYU: 39.25,
  GYD: 209.50,
  SRD: 35.45,
  FKP: 0.79,
  
  // Europe
  EUR: 0.92,
  GBP: 0.79,
  CHF: 0.88,
  NOK: 10.75,
  SEK: 10.45,
  DKK: 6.87,
  ISK: 137.50,
  CZK: 22.85,
  PLN: 4.02,
  HUF: 355.20,
  RON: 4.58,
  BGN: 1.80,
  HRK: 6.93,
  RSD: 108.50,
  BAM: 1.80,
  MKD: 56.75,
  ALL: 93.85,
  RUB: 92.50,
  UAH: 40.15,
  BYN: 3.27,
  MDL: 18.12,
  GEL: 2.68,
  AMD: 387.50,
  AZN: 1.70,
  TRY: 32.15,
  GBP_GG: 0.79,
  GBP_JE: 0.79,
  GBP_IM: 0.79,
  FOK: 6.87,
  
  // Africa
  ZAR: 18.65,
  EGP: 30.85,
  NGN: 1545.00,
  KES: 129.50,
  GHS: 15.45,
  TZS: 2515.00,
  UGX: 3685.00,
  MAD: 10.12,
  ETB: 124.50,
  XOF: 605.50,
  XAF: 605.50,
  AOA: 925.50,
  MZN: 63.85,
  ZMW: 27.45,
  BWP: 13.58,
  NAD: 18.65,
  SZL: 18.65,
  LSL: 18.65,
  MWK: 1732.50,
  RWF: 1325.00,
  BIF: 2875.00,
  DJF: 177.50,
  ERN: 15.00,
  SOS: 571.50,
  SDG: 601.50,
  SSP: 1305.00,
  LYD: 4.85,
  TND: 3.12,
  DZD: 135.75,
  MRU: 39.75,
  GMD: 71.25,
  SLL: 22650.00,
  LRD: 191.50,
  GNF: 8595.00,
  CVE: 101.75,
  STN: 22.60,
  MGA: 4535.00,
  KMF: 453.50,
  SCR: 14.12,
  MUR: 45.85,
  
  // Middle East
  SAR: 3.75,
  AED: 3.67,
  QAR: 3.64,
  KWD: 0.31,
  BHD: 0.38,
  OMR: 0.38,
  JOD: 0.71,
  ILS: 3.65,
  IQD: 1310.00,
  IRR: 42050.00,
  SYP: 13002.00,
  LBP: 89500.00,
  YER: 250.50,
  
  // Asia
  CNY: 7.24,
  JPY: 149.50,
  INR: 83.12,
  KRW: 1320.50,
  SGD: 1.34,
  HKD: 7.82,
  TWD: 31.85,
  THB: 35.20,
  MYR: 4.68,
  IDR: 15680.00,
  PHP: 56.25,
  VND: 24350.00,
  BDT: 109.75,
  PKR: 278.50,
  LKR: 305.50,
  MMK: 2098.00,
  KHR: 4065.00,
  LAK: 21850.00,
  BND: 1.34,
  NPR: 133.00,
  BTN: 83.12,
  MVR: 15.42,
  AFN: 71.25,
  KZT: 471.50,
  UZS: 12750.00,
  TJS: 10.96,
  KGS: 89.25,
  TMT: 3.50,
  MNT: 3395.00,
  KPW: 900.00,
  
  // Oceania
  AUD: 1.52,
  NZD: 1.65,
  FJD: 2.26,
  PGK: 4.02,
  SBD: 8.52,
  VUV: 122.50,
  WST: 2.74,
  TOP: 2.35,
  TVD: 1.52,
  KID: 1.52,
  NRD: 1.52,
  MHD: 1.00,
  FMD: 1.00,
  PWD: 1.00,
  AUD_CC: 1.52,
  AUD_CX: 1.52,
  AUD_NF: 1.52,
  NZD_NU: 1.65,
  NZD_CK: 1.65,
  NZD_PN: 1.65,
  
  // Cryptocurrencies
  BTC: 0.000019,
  ETH: 0.00031,
  USDT: 1.00,
  BNB: 0.0025,
  SOL: 0.0078,
  XRP: 1.85,
  USDC: 1.00,
  ADA: 2.35,
  AVAX: 0.028,
  DOGE: 11.50,
  DOT: 0.145,
  MATIC: 1.42,
  LINK: 0.068,
  UNI: 0.125,
  LTC: 0.012,
  BCH: 0.0035,
  ATOM: 0.105,
  XLM: 8.15,
  ALGO: 4.25,
  VET: 45.50,
};

// Currency information
const CURRENCY_INFO: Record<Currency, CurrencyInfo> = {
  // North America
  USD: { symbol: '$', name: 'US Dollar', flag: '🇺🇸', type: 'fiat', decimals: 2, region: 'North America' },
  CAD: { symbol: 'C$', name: 'Canadian Dollar', flag: '🇨🇦', type: 'fiat', decimals: 2, region: 'North America' },
  MXN: { symbol: 'Mex$', name: 'Mexican Peso', flag: '🇲🇽', type: 'fiat', decimals: 2, region: 'North America' },
  
  // Central America & Caribbean
  GTQ: { symbol: 'Q', name: 'Guatemalan Quetzal', flag: '🇬🇹', type: 'fiat', decimals: 2, region: 'Central America' },
  BZD: { symbol: 'BZ$', name: 'Belize Dollar', flag: '🇧🇿', type: 'fiat', decimals: 2, region: 'Central America' },
  SVC: { symbol: '₡', name: 'Salvadoran Colón', flag: '🇸🇻', type: 'fiat', decimals: 2, region: 'Central America' },
  HNL: { symbol: 'L', name: 'Honduran Lempira', flag: '🇭🇳', type: 'fiat', decimals: 2, region: 'Central America' },
  NIO: { symbol: 'C$', name: 'Nicaraguan Córdoba', flag: '🇳🇮', type: 'fiat', decimals: 2, region: 'Central America' },
  CRC: { symbol: '₡', name: 'Costa Rican Colón', flag: '🇨🇷', type: 'fiat', decimals: 2, region: 'Central America' },
  PAB: { symbol: 'B/.', name: 'Panamanian Balboa', flag: '🇵🇦', type: 'fiat', decimals: 2, region: 'Central America' },
  CUP: { symbol: '₱', name: 'Cuban Peso', flag: '🇨🇺', type: 'fiat', decimals: 2, region: 'Caribbean' },
  DOP: { symbol: 'RD$', name: 'Dominican Peso', flag: '🇩🇴', type: 'fiat', decimals: 2, region: 'Caribbean' },
  HTG: { symbol: 'G', name: 'Haitian Gourde', flag: '🇭🇹', type: 'fiat', decimals: 2, region: 'Caribbean' },
  JMD: { symbol: 'J$', name: 'Jamaican Dollar', flag: '🇯🇲', type: 'fiat', decimals: 2, region: 'Caribbean' },
  BBD: { symbol: 'Bds$', name: 'Barbadian Dollar', flag: '🇧🇧', type: 'fiat', decimals: 2, region: 'Caribbean' },
  TTD: { symbol: 'TT$', name: 'Trinidad & Tobago Dollar', flag: '🇹🇹', type: 'fiat', decimals: 2, region: 'Caribbean' },
  BSD: { symbol: 'B$', name: 'Bahamian Dollar', flag: '🇧🇸', type: 'fiat', decimals: 2, region: 'Caribbean' },
  XCD: { symbol: 'EC$', name: 'East Caribbean Dollar', flag: '🏴', type: 'fiat', decimals: 2, region: 'Caribbean' },
  AWG: { symbol: 'ƒ', name: 'Aruban Florin', flag: '🇦🇼', type: 'fiat', decimals: 2, region: 'Caribbean' },
  ANG: { symbol: 'ƒ', name: 'Netherlands Antillean Guilder', flag: '🇨🇼', type: 'fiat', decimals: 2, region: 'Caribbean' },
  KYD: { symbol: 'CI$', name: 'Cayman Islands Dollar', flag: '🇰🇾', type: 'fiat', decimals: 2, region: 'Caribbean' },
  BMD: { symbol: 'BD$', name: 'Bermudian Dollar', flag: '🇧🇲', type: 'fiat', decimals: 2, region: 'Caribbean' },
  
  // South America
  BRL: { symbol: 'R$', name: 'Brazilian Real', flag: '🇧🇷', type: 'fiat', decimals: 2, region: 'South America' },
  ARS: { symbol: 'AR$', name: 'Argentine Peso', flag: '🇦🇷', type: 'fiat', decimals: 2, region: 'South America' },
  CLP: { symbol: 'CLP$', name: 'Chilean Peso', flag: '🇨🇱', type: 'fiat', decimals: 0, region: 'South America' },
  COP: { symbol: 'COL$', name: 'Colombian Peso', flag: '🇨🇴', type: 'fiat', decimals: 0, region: 'South America' },
  PEN: { symbol: 'S/', name: 'Peruvian Sol', flag: '🇵🇪', type: 'fiat', decimals: 2, region: 'South America' },
  VES: { symbol: 'Bs.S', name: 'Venezuelan Bolívar', flag: '🇻🇪', type: 'fiat', decimals: 2, region: 'South America' },
  BOB: { symbol: 'Bs.', name: 'Bolivian Boliviano', flag: '🇧🇴', type: 'fiat', decimals: 2, region: 'South America' },
  PYG: { symbol: '₲', name: 'Paraguayan Guaraní', flag: '🇵🇾', type: 'fiat', decimals: 0, region: 'South America' },
  UYU: { symbol: '$U', name: 'Uruguayan Peso', flag: '🇺🇾', type: 'fiat', decimals: 2, region: 'South America' },
  GYD: { symbol: 'G$', name: 'Guyanese Dollar', flag: '🇬🇾', type: 'fiat', decimals: 2, region: 'South America' },
  SRD: { symbol: 'Sr$', name: 'Surinamese Dollar', flag: '🇸🇷', type: 'fiat', decimals: 2, region: 'South America' },
  FKP: { symbol: '£', name: 'Falkland Islands Pound', flag: '🇫🇰', type: 'fiat', decimals: 2, region: 'South America' },
  
  // Europe
  EUR: { symbol: '€', name: 'Euro', flag: '🇪🇺', type: 'fiat', decimals: 2, region: 'Europe' },
  GBP: { symbol: '£', name: 'British Pound', flag: '🇬🇧', type: 'fiat', decimals: 2, region: 'Europe' },
  CHF: { symbol: 'Fr', name: 'Swiss Franc', flag: '🇨🇭', type: 'fiat', decimals: 2, region: 'Europe' },
  NOK: { symbol: 'kr', name: 'Norwegian Krone', flag: '🇳🇴', type: 'fiat', decimals: 2, region: 'Europe' },
  SEK: { symbol: 'kr', name: 'Swedish Krona', flag: '🇸🇪', type: 'fiat', decimals: 2, region: 'Europe' },
  DKK: { symbol: 'kr', name: 'Danish Krone', flag: '🇩🇰', type: 'fiat', decimals: 2, region: 'Europe' },
  ISK: { symbol: 'kr', name: 'Icelandic Króna', flag: '🇮🇸', type: 'fiat', decimals: 0, region: 'Europe' },
  CZK: { symbol: 'Kč', name: 'Czech Koruna', flag: '🇨🇿', type: 'fiat', decimals: 2, region: 'Europe' },
  PLN: { symbol: 'zł', name: 'Polish Zloty', flag: '🇵🇱', type: 'fiat', decimals: 2, region: 'Europe' },
  HUF: { symbol: 'Ft', name: 'Hungarian Forint', flag: '🇭🇺', type: 'fiat', decimals: 0, region: 'Europe' },
  RON: { symbol: 'lei', name: 'Romanian Leu', flag: '🇷🇴', type: 'fiat', decimals: 2, region: 'Europe' },
  BGN: { symbol: 'лв', name: 'Bulgarian Lev', flag: '🇧🇬', type: 'fiat', decimals: 2, region: 'Europe' },
  HRK: { symbol: 'kn', name: 'Croatian Kuna', flag: '🇭🇷', type: 'fiat', decimals: 2, region: 'Europe' },
  RSD: { symbol: 'дин', name: 'Serbian Dinar', flag: '🇷🇸', type: 'fiat', decimals: 2, region: 'Europe' },
  BAM: { symbol: 'KM', name: 'Bosnia-Herzegovina Convertible Mark', flag: '🇧🇦', type: 'fiat', decimals: 2, region: 'Europe' },
  MKD: { symbol: 'ден', name: 'Macedonian Denar', flag: '🇲🇰', type: 'fiat', decimals: 2, region: 'Europe' },
  ALL: { symbol: 'L', name: 'Albanian Lek', flag: '🇦🇱', type: 'fiat', decimals: 2, region: 'Europe' },
  RUB: { symbol: '₽', name: 'Russian Ruble', flag: '🇷🇺', type: 'fiat', decimals: 2, region: 'Europe' },
  UAH: { symbol: '₴', name: 'Ukrainian Hryvnia', flag: '🇺🇦', type: 'fiat', decimals: 2, region: 'Europe' },
  BYN: { symbol: 'Br', name: 'Belarusian Ruble', flag: '🇧🇾', type: 'fiat', decimals: 2, region: 'Europe' },
  MDL: { symbol: 'L', name: 'Moldovan Leu', flag: '🇲🇩', type: 'fiat', decimals: 2, region: 'Europe' },
  GEL: { symbol: '₾', name: 'Georgian Lari', flag: '🇬🇪', type: 'fiat', decimals: 2, region: 'Europe' },
  AMD: { symbol: '֏', name: 'Armenian Dram', flag: '🇦🇲', type: 'fiat', decimals: 2, region: 'Europe' },
  AZN: { symbol: '₼', name: 'Azerbaijani Manat', flag: '🇦🇿', type: 'fiat', decimals: 2, region: 'Europe' },
  TRY: { symbol: '₺', name: 'Turkish Lira', flag: '🇹🇷', type: 'fiat', decimals: 2, region: 'Europe' },
  GBP_GG: { symbol: '£', name: 'Guernsey Pound', flag: '🇬🇬', type: 'fiat', decimals: 2, region: 'Europe' },
  GBP_JE: { symbol: '£', name: 'Jersey Pound', flag: '🇯🇪', type: 'fiat', decimals: 2, region: 'Europe' },
  GBP_IM: { symbol: '£', name: 'Manx Pound', flag: '🇮🇲', type: 'fiat', decimals: 2, region: 'Europe' },
  FOK: { symbol: 'kr', name: 'Faroese Króna', flag: '🇫🇴', type: 'fiat', decimals: 2, region: 'Europe' },
  
  // Africa
  ZAR: { symbol: 'R', name: 'South African Rand', flag: '🇿🇦', type: 'fiat', decimals: 2, region: 'Africa' },
  EGP: { symbol: 'E£', name: 'Egyptian Pound', flag: '🇪🇬', type: 'fiat', decimals: 2, region: 'Africa' },
  NGN: { symbol: '₦', name: 'Nigerian Naira', flag: '🇳🇬', type: 'fiat', decimals: 2, region: 'Africa' },
  KES: { symbol: 'KSh', name: 'Kenyan Shilling', flag: '🇰🇪', type: 'fiat', decimals: 2, region: 'Africa' },
  GHS: { symbol: '₵', name: 'Ghanaian Cedi', flag: '🇬🇭', type: 'fiat', decimals: 2, region: 'Africa' },
  TZS: { symbol: 'TSh', name: 'Tanzanian Shilling', flag: '🇹🇿', type: 'fiat', decimals: 2, region: 'Africa' },
  UGX: { symbol: 'USh', name: 'Ugandan Shilling', flag: '🇺🇬', type: 'fiat', decimals: 0, region: 'Africa' },
  MAD: { symbol: 'DH', name: 'Moroccan Dirham', flag: '🇲🇦', type: 'fiat', decimals: 2, region: 'Africa' },
  ETB: { symbol: 'Br', name: 'Ethiopian Birr', flag: '🇪🇹', type: 'fiat', decimals: 2, region: 'Africa' },
  XOF: { symbol: 'CFA', name: 'West African CFA Franc', flag: '🌍', type: 'fiat', decimals: 0, region: 'Africa' },
  XAF: { symbol: 'FCFA', name: 'Central African CFA Franc', flag: '🌍', type: 'fiat', decimals: 0, region: 'Africa' },
  AOA: { symbol: 'Kz', name: 'Angolan Kwanza', flag: '🇦🇴', type: 'fiat', decimals: 2, region: 'Africa' },
  MZN: { symbol: 'MT', name: 'Mozambican Metical', flag: '🇲🇿', type: 'fiat', decimals: 2, region: 'Africa' },
  ZMW: { symbol: 'ZK', name: 'Zambian Kwacha', flag: '🇿🇲', type: 'fiat', decimals: 2, region: 'Africa' },
  BWP: { symbol: 'P', name: 'Botswanan Pula', flag: '🇧🇼', type: 'fiat', decimals: 2, region: 'Africa' },
  NAD: { symbol: 'N$', name: 'Namibian Dollar', flag: '🇳🇦', type: 'fiat', decimals: 2, region: 'Africa' },
  SZL: { symbol: 'L', name: 'Swazi Lilangeni', flag: '🇸🇿', type: 'fiat', decimals: 2, region: 'Africa' },
  LSL: { symbol: 'L', name: 'Lesotho Loti', flag: '🇱🇸', type: 'fiat', decimals: 2, region: 'Africa' },
  MWK: { symbol: 'MK', name: 'Malawian Kwacha', flag: '🇲🇼', type: 'fiat', decimals: 2, region: 'Africa' },
  RWF: { symbol: 'FRw', name: 'Rwandan Franc', flag: '🇷🇼', type: 'fiat', decimals: 0, region: 'Africa' },
  BIF: { symbol: 'FBu', name: 'Burundian Franc', flag: '🇧🇮', type: 'fiat', decimals: 0, region: 'Africa' },
  DJF: { symbol: 'Fdj', name: 'Djiboutian Franc', flag: '🇩🇯', type: 'fiat', decimals: 0, region: 'Africa' },
  ERN: { symbol: 'Nfk', name: 'Eritrean Nakfa', flag: '🇪🇷', type: 'fiat', decimals: 2, region: 'Africa' },
  SOS: { symbol: 'Sh', name: 'Somali Shilling', flag: '🇸🇴', type: 'fiat', decimals: 2, region: 'Africa' },
  SDG: { symbol: '£', name: 'Sudanese Pound', flag: '🇸🇩', type: 'fiat', decimals: 2, region: 'Africa' },
  SSP: { symbol: '£', name: 'South Sudanese Pound', flag: '🇸🇸', type: 'fiat', decimals: 2, region: 'Africa' },
  LYD: { symbol: 'LD', name: 'Libyan Dinar', flag: '🇱🇾', type: 'fiat', decimals: 3, region: 'Africa' },
  TND: { symbol: 'DT', name: 'Tunisian Dinar', flag: '🇹🇳', type: 'fiat', decimals: 3, region: 'Africa' },
  DZD: { symbol: 'DA', name: 'Algerian Dinar', flag: '🇩🇿', type: 'fiat', decimals: 2, region: 'Africa' },
  MRU: { symbol: 'UM', name: 'Mauritanian Ouguiya', flag: '🇲🇷', type: 'fiat', decimals: 2, region: 'Africa' },
  GMD: { symbol: 'D', name: 'Gambian Dalasi', flag: '🇬🇲', type: 'fiat', decimals: 2, region: 'Africa' },
  SLL: { symbol: 'Le', name: 'Sierra Leonean Leone', flag: '🇸🇱', type: 'fiat', decimals: 2, region: 'Africa' },
  LRD: { symbol: 'L$', name: 'Liberian Dollar', flag: '🇱🇷', type: 'fiat', decimals: 2, region: 'Africa' },
  GNF: { symbol: 'FG', name: 'Guinean Franc', flag: '🇬🇳', type: 'fiat', decimals: 0, region: 'Africa' },
  CVE: { symbol: '$', name: 'Cape Verdean Escudo', flag: '🇨🇻', type: 'fiat', decimals: 2, region: 'Africa' },
  STN: { symbol: 'Db', name: 'São Tomé and Príncipe Dobra', flag: '🇸🇹', type: 'fiat', decimals: 2, region: 'Africa' },
  MGA: { symbol: 'Ar', name: 'Malagasy Ariary', flag: '🇲🇬', type: 'fiat', decimals: 2, region: 'Africa' },
  KMF: { symbol: 'CF', name: 'Comorian Franc', flag: '🇰🇲', type: 'fiat', decimals: 0, region: 'Africa' },
  SCR: { symbol: 'SR', name: 'Seychellois Rupee', flag: '🇸🇨', type: 'fiat', decimals: 2, region: 'Africa' },
  MUR: { symbol: '₨', name: 'Mauritian Rupee', flag: '🇲🇺', type: 'fiat', decimals: 2, region: 'Africa' },
  
  // Middle East
  SAR: { symbol: '﷼', name: 'Saudi Riyal', flag: '🇸🇦', type: 'fiat', decimals: 2, region: 'Middle East' },
  AED: { symbol: 'د.إ', name: 'UAE Dirham', flag: '🇦🇪', type: 'fiat', decimals: 2, region: 'Middle East' },
  QAR: { symbol: 'QR', name: 'Qatari Riyal', flag: '🇶🇦', type: 'fiat', decimals: 2, region: 'Middle East' },
  KWD: { symbol: 'KD', name: 'Kuwaiti Dinar', flag: '🇰🇼', type: 'fiat', decimals: 3, region: 'Middle East' },
  BHD: { symbol: 'BD', name: 'Bahraini Dinar', flag: '🇧🇭', type: 'fiat', decimals: 3, region: 'Middle East' },
  OMR: { symbol: 'OMR', name: 'Omani Rial', flag: '🇴🇲', type: 'fiat', decimals: 3, region: 'Middle East' },
  JOD: { symbol: 'JD', name: 'Jordanian Dinar', flag: '🇯🇴', type: 'fiat', decimals: 3, region: 'Middle East' },
  ILS: { symbol: '₪', name: 'Israeli Shekel', flag: '🇮🇱', type: 'fiat', decimals: 2, region: 'Middle East' },
  IQD: { symbol: 'ID', name: 'Iraqi Dinar', flag: '🇮🇶', type: 'fiat', decimals: 3, region: 'Middle East' },
  IRR: { symbol: '﷼', name: 'Iranian Rial', flag: '🇮🇷', type: 'fiat', decimals: 2, region: 'Middle East' },
  SYP: { symbol: '£S', name: 'Syrian Pound', flag: '🇸🇾', type: 'fiat', decimals: 2, region: 'Middle East' },
  LBP: { symbol: 'LL', name: 'Lebanese Pound', flag: '🇱🇧', type: 'fiat', decimals: 2, region: 'Middle East' },
  YER: { symbol: '﷼', name: 'Yemeni Rial', flag: '🇾🇪', type: 'fiat', decimals: 2, region: 'Middle East' },
  
  // Asia
  CNY: { symbol: '¥', name: 'Chinese Yuan', flag: '🇨🇳', type: 'fiat', decimals: 2, region: 'Asia' },
  JPY: { symbol: '¥', name: 'Japanese Yen', flag: '🇯🇵', type: 'fiat', decimals: 0, region: 'Asia' },
  INR: { symbol: '₹', name: 'Indian Rupee', flag: '🇮🇳', type: 'fiat', decimals: 2, region: 'Asia' },
  KRW: { symbol: '₩', name: 'South Korean Won', flag: '🇰🇷', type: 'fiat', decimals: 0, region: 'Asia' },
  SGD: { symbol: 'S$', name: 'Singapore Dollar', flag: '🇸🇬', type: 'fiat', decimals: 2, region: 'Asia' },
  HKD: { symbol: 'HK$', name: 'Hong Kong Dollar', flag: '🇭🇰', type: 'fiat', decimals: 2, region: 'Asia' },
  TWD: { symbol: 'NT$', name: 'Taiwan Dollar', flag: '🇹🇼', type: 'fiat', decimals: 2, region: 'Asia' },
  THB: { symbol: '฿', name: 'Thai Baht', flag: '🇹🇭', type: 'fiat', decimals: 2, region: 'Asia' },
  MYR: { symbol: 'RM', name: 'Malaysian Ringgit', flag: '🇲🇾', type: 'fiat', decimals: 2, region: 'Asia' },
  IDR: { symbol: 'Rp', name: 'Indonesian Rupiah', flag: '🇮🇩', type: 'fiat', decimals: 0, region: 'Asia' },
  PHP: { symbol: '₱', name: 'Philippine Peso', flag: '🇵🇭', type: 'fiat', decimals: 2, region: 'Asia' },
  VND: { symbol: '₫', name: 'Vietnamese Dong', flag: '🇻🇳', type: 'fiat', decimals: 0, region: 'Asia' },
  BDT: { symbol: '৳', name: 'Bangladeshi Taka', flag: '🇧🇩', type: 'fiat', decimals: 2, region: 'Asia' },
  PKR: { symbol: '₨', name: 'Pakistani Rupee', flag: '🇵🇰', type: 'fiat', decimals: 2, region: 'Asia' },
  LKR: { symbol: 'Rs', name: 'Sri Lankan Rupee', flag: '🇱🇰', type: 'fiat', decimals: 2, region: 'Asia' },
  MMK: { symbol: 'K', name: 'Myanmar Kyat', flag: '🇲🇲', type: 'fiat', decimals: 2, region: 'Asia' },
  KHR: { symbol: '៛', name: 'Cambodian Riel', flag: '🇰🇭', type: 'fiat', decimals: 2, region: 'Asia' },
  LAK: { symbol: '₭', name: 'Lao Kip', flag: '🇱🇦', type: 'fiat', decimals: 2, region: 'Asia' },
  BND: { symbol: 'B$', name: 'Brunei Dollar', flag: '🇧🇳', type: 'fiat', decimals: 2, region: 'Asia' },
  NPR: { symbol: 'Rs', name: 'Nepalese Rupee', flag: '🇳🇵', type: 'fiat', decimals: 2, region: 'Asia' },
  BTN: { symbol: 'Nu.', name: 'Bhutanese Ngultrum', flag: '🇧🇹', type: 'fiat', decimals: 2, region: 'Asia' },
  MVR: { symbol: 'Rf', name: 'Maldivian Rufiyaa', flag: '🇲🇻', type: 'fiat', decimals: 2, region: 'Asia' },
  AFN: { symbol: '؋', name: 'Afghan Afghani', flag: '🇦🇫', type: 'fiat', decimals: 2, region: 'Asia' },
  KZT: { symbol: '₸', name: 'Kazakhstani Tenge', flag: '🇰🇿', type: 'fiat', decimals: 2, region: 'Asia' },
  UZS: { symbol: 'UZS', name: 'Uzbekistani Som', flag: '🇺🇿', type: 'fiat', decimals: 2, region: 'Asia' },
  TJS: { symbol: 'ЅМ', name: 'Tajikistani Somoni', flag: '🇹🇯', type: 'fiat', decimals: 2, region: 'Asia' },
  KGS: { symbol: 'с', name: 'Kyrgyzstani Som', flag: '🇰🇬', type: 'fiat', decimals: 2, region: 'Asia' },
  TMT: { symbol: 'm', name: 'Turkmenistani Manat', flag: '🇹🇲', type: 'fiat', decimals: 2, region: 'Asia' },
  MNT: { symbol: '₮', name: 'Mongolian Tugrik', flag: '🇲🇳', type: 'fiat', decimals: 2, region: 'Asia' },
  KPW: { symbol: '₩', name: 'North Korean Won', flag: '🇰🇵', type: 'fiat', decimals: 2, region: 'Asia' },
  
  // Oceania
  AUD: { symbol: 'A$', name: 'Australian Dollar', flag: '🇦🇺', type: 'fiat', decimals: 2, region: 'Oceania' },
  NZD: { symbol: 'NZ$', name: 'New Zealand Dollar', flag: '🇳🇿', type: 'fiat', decimals: 2, region: 'Oceania' },
  FJD: { symbol: 'FJ$', name: 'Fijian Dollar', flag: '🇫🇯', type: 'fiat', decimals: 2, region: 'Oceania' },
  PGK: { symbol: 'K', name: 'Papua New Guinean Kina', flag: '🇵🇬', type: 'fiat', decimals: 2, region: 'Oceania' },
  SBD: { symbol: 'SI$', name: 'Solomon Islands Dollar', flag: '🇸🇧', type: 'fiat', decimals: 2, region: 'Oceania' },
  VUV: { symbol: 'VT', name: 'Vanuatu Vatu', flag: '🇻🇺', type: 'fiat', decimals: 0, region: 'Oceania' },
  WST: { symbol: 'WS$', name: 'Samoan Tala', flag: '🇼🇸', type: 'fiat', decimals: 2, region: 'Oceania' },
  TOP: { symbol: 'T$', name: 'Tongan Paʻanga', flag: '🇹🇴', type: 'fiat', decimals: 2, region: 'Oceania' },
  TVD: { symbol: 'A$', name: 'Tuvaluan Dollar', flag: '🇹🇻', type: 'fiat', decimals: 2, region: 'Oceania' },
  KID: { symbol: 'A$', name: 'Kiribati Dollar', flag: '🇰🇮', type: 'fiat', decimals: 2, region: 'Oceania' },
  NRD: { symbol: 'A$', name: 'Nauruan Dollar', flag: '🇳🇷', type: 'fiat', decimals: 2, region: 'Oceania' },
  MHD: { symbol: '$', name: 'Marshallese Dollar', flag: '🇲🇭', type: 'fiat', decimals: 2, region: 'Oceania' },
  FMD: { symbol: '$', name: 'Micronesian Dollar', flag: '🇫🇲', type: 'fiat', decimals: 2, region: 'Oceania' },
  PWD: { symbol: '$', name: 'Palauan Dollar', flag: '🇵🇼', type: 'fiat', decimals: 2, region: 'Oceania' },
  AUD_CC: { symbol: 'A$', name: 'Cocos Islands Dollar', flag: '🇨🇨', type: 'fiat', decimals: 2, region: 'Oceania' },
  AUD_CX: { symbol: 'A$', name: 'Christmas Island Dollar', flag: '🇨🇽', type: 'fiat', decimals: 2, region: 'Oceania' },
  AUD_NF: { symbol: 'A$', name: 'Norfolk Island Dollar', flag: '🇳🇫', type: 'fiat', decimals: 2, region: 'Oceania' },
  NZD_NU: { symbol: 'NZ$', name: 'Niuean Dollar', flag: '🇳🇺', type: 'fiat', decimals: 2, region: 'Oceania' },
  NZD_CK: { symbol: 'NZ$', name: 'Cook Islands Dollar', flag: '🇨🇰', type: 'fiat', decimals: 2, region: 'Oceania' },
  NZD_PN: { symbol: 'NZ$', name: 'Pitcairn Islands Dollar', flag: '🇵🇳', type: 'fiat', decimals: 2, region: 'Oceania' },
  
  // Cryptocurrencies
  BTC: { symbol: '₿', name: 'Bitcoin', flag: '🟠', type: 'crypto', decimals: 8, region: 'Crypto' },
  ETH: { symbol: 'Ξ', name: 'Ethereum', flag: '⬢', type: 'crypto', decimals: 8, region: 'Crypto' },
  USDT: { symbol: '₮', name: 'Tether', flag: '🟢', type: 'stablecoin', decimals: 2, region: 'Crypto' },
  BNB: { symbol: 'BNB', name: 'Binance Coin', flag: '🟡', type: 'crypto', decimals: 8, region: 'Crypto' },
  SOL: { symbol: 'SOL', name: 'Solana', flag: '🟣', type: 'crypto', decimals: 8, region: 'Crypto' },
  XRP: { symbol: 'XRP', name: 'Ripple', flag: '⚪', type: 'crypto', decimals: 6, region: 'Crypto' },
  USDC: { symbol: 'USDC', name: 'USD Coin', flag: '🔵', type: 'stablecoin', decimals: 2, region: 'Crypto' },
  ADA: { symbol: 'ADA', name: 'Cardano', flag: '🔷', type: 'crypto', decimals: 6, region: 'Crypto' },
  AVAX: { symbol: 'AVAX', name: 'Avalanche', flag: '🔺', type: 'crypto', decimals: 8, region: 'Crypto' },
  DOGE: { symbol: 'DOGE', name: 'Dogecoin', flag: '🐕', type: 'crypto', decimals: 8, region: 'Crypto' },
  DOT: { symbol: 'DOT', name: 'Polkadot', flag: '⚫', type: 'crypto', decimals: 8, region: 'Crypto' },
  MATIC: { symbol: 'MATIC', name: 'Polygon', flag: '🟣', type: 'crypto', decimals: 8, region: 'Crypto' },
  LINK: { symbol: 'LINK', name: 'Chainlink', flag: '🔗', type: 'crypto', decimals: 8, region: 'Crypto' },
  UNI: { symbol: 'UNI', name: 'Uniswap', flag: '🦄', type: 'crypto', decimals: 8, region: 'Crypto' },
  LTC: { symbol: 'LTC', name: 'Litecoin', flag: '⚪', type: 'crypto', decimals: 8, region: 'Crypto' },
  BCH: { symbol: 'BCH', name: 'Bitcoin Cash', flag: '🟢', type: 'crypto', decimals: 8, region: 'Crypto' },
  ATOM: { symbol: 'ATOM', name: 'Cosmos', flag: '⚛️', type: 'crypto', decimals: 6, region: 'Crypto' },
  XLM: { symbol: 'XLM', name: 'Stellar', flag: '⭐', type: 'crypto', decimals: 7, region: 'Crypto' },
  ALGO: { symbol: 'ALGO', name: 'Algorand', flag: '◼️', type: 'crypto', decimals: 6, region: 'Crypto' },
  VET: { symbol: 'VET', name: 'VeChain', flag: '⚡', type: 'crypto', decimals: 8, region: 'Crypto' },
};

export function CurrencyProvider({ children }: { children: ReactNode }) {
  const [currency, setCurrency] = useState<Currency>(() => {
    // Load from localStorage or default to USD
    const saved = localStorage.getItem('preferred-currency');
    return (saved as Currency) || 'USD';
  });

  useEffect(() => {
    localStorage.setItem('preferred-currency', currency);
  }, [currency]);

  const formatAmount = (amount: number, showSymbol: boolean = true): string => {
    const info = CURRENCY_INFO[currency];
    const convertedAmount = amount * EXCHANGE_RATES[currency];
    const symbol = showSymbol ? info.symbol : '';
    
    // Format based on currency decimals and type
    if (info.type === 'crypto' && info.decimals > 2) {
      const formatted = convertedAmount.toFixed(info.decimals);
      // Remove trailing zeros for crypto
      const trimmed = parseFloat(formatted).toString();
      return `${symbol}${trimmed}`;
    } else if (info.decimals === 0) {
      return `${symbol}${Math.round(convertedAmount).toLocaleString()}`;
    } else {
      return `${symbol}${convertedAmount.toLocaleString(undefined, {
        minimumFractionDigits: info.decimals,
        maximumFractionDigits: info.decimals,
      })}`;
    }
  };

  return (
    <CurrencyContext.Provider
      value={{
        currency,
        setCurrency,
        formatAmount,
        exchangeRates: EXCHANGE_RATES,
        currencyInfo: CURRENCY_INFO,
      }}
    >
      {children}
    </CurrencyContext.Provider>
  );
}

export function useCurrency() {
  const context = useContext(CurrencyContext);
  if (!context) {
    throw new Error('useCurrency must be used within CurrencyProvider');
  }
  return context;
}
