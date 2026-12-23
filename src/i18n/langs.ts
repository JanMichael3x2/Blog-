/**
 * The blog's languages, in the order the language menu shows them.
 * English lives at "/", every other language under "/<code>/".
 *   tag      = the language tag written into the page and into Google's language links
 *   dates    = how dates are written (Western digits and the Gregorian calendar everywhere)
 */
export const langs = [
  { code: 'en', name: 'English', dir: 'ltr', tag: 'en', dates: 'en-GB', og: 'en_GB' },
  { code: 'ar', name: 'العربية', dir: 'rtl', tag: 'ar', dates: 'ar-AE-u-nu-latn', og: 'ar_AE' },
  { code: 'hi', name: 'हिन्दी', dir: 'ltr', tag: 'hi', dates: 'hi-IN-u-nu-latn', og: 'hi_IN' },
  { code: 'ur', name: 'اردو', dir: 'rtl', tag: 'ur', dates: 'ur-PK-u-nu-latn', og: 'ur_PK' },
  { code: 'ml', name: 'മലയാളം', dir: 'ltr', tag: 'ml', dates: 'ml-IN-u-nu-latn', og: 'ml_IN' },
  { code: 'bn', name: 'বাংলা', dir: 'ltr', tag: 'bn', dates: 'bn-BD-u-nu-latn', og: 'bn_BD' },
  { code: 'tl', name: 'Filipino', dir: 'ltr', tag: 'tl', dates: 'fil-PH', og: 'tl_PH' },
  { code: 'fa', name: 'فارسی', dir: 'rtl', tag: 'fa', dates: 'fa-IR-u-ca-gregory-nu-latn', og: 'fa_IR' },
  { code: 'ta', name: 'தமிழ்', dir: 'ltr', tag: 'ta', dates: 'ta-IN-u-nu-latn', og: 'ta_IN' },
  { code: 'ne', name: 'नेपाली', dir: 'ltr', tag: 'ne', dates: 'ne-NP-u-nu-latn', og: 'ne_NP' },
  { code: 'ru', name: 'Русский', dir: 'ltr', tag: 'ru', dates: 'ru-RU', og: 'ru_RU' },
  { code: 'zh', name: '中文', dir: 'ltr', tag: 'zh-Hans', dates: 'zh-CN', og: 'zh_CN' },
] as const;

export type Lang = (typeof langs)[number]['code'];
export const codes = langs.map((l) => l.code) as Lang[];
export const langInfo = (code: Lang) => langs.find((l) => l.code === code)!;
