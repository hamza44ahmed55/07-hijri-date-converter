/* The same arithmetic as the Python package, in the page.

   A date is a count of days (a Julian day number), and the two calendars are
   two ways of naming that count. Nothing here reads the network, the clock or
   the locale: give it a day and it answers, so the page and the command line
   cannot disagree without a test failing. */
'use strict';

const ISLAMIC_EPOCH_JDN = 1948440; // 1 Muharram 1 AH = 19 July 622 (Gregorian)

const HIJRI_MONTHS_AR = ['محرم', 'صفر', 'ربيع الأول', 'ربيع الآخر', 'جمادى الأولى', 'جمادى الآخرة',
  'رجب', 'شعبان', 'رمضان', 'شوال', 'ذو القعدة', 'ذو الحجة'];
const HIJRI_MONTHS_EN = ['Muharram', 'Safar', 'Rabi al-Awwal', 'Rabi al-Thani', 'Jumada al-Ula',
  'Jumada al-Akhira', 'Rajab', 'Shaban', 'Ramadan', 'Shawwal', 'Dhu al-Qada', 'Dhu al-Hijja'];
const GREGORIAN_MONTHS_AR = ['يناير', 'فبراير', 'مارس', 'أبريل', 'مايو', 'يونيو',
  'يوليو', 'أغسطس', 'سبتمبر', 'أكتوبر', 'نوفمبر', 'ديسمبر'];
const GREGORIAN_MONTHS_EN = ['January', 'February', 'March', 'April', 'May', 'June',
  'July', 'August', 'September', 'October', 'November', 'December'];
const WEEKDAYS_AR = ['الاثنين', 'الثلاثاء', 'الأربعاء', 'الخميس', 'الجمعة', 'السبت', 'الأحد'];
const WEEKDAYS_EN = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'];

function gregorianToJdn(year, month, day) {
  const a = Math.floor((14 - month) / 12);
  const y = year + 4800 - a;
  const m = month + 12 * a - 3;
  return day + Math.floor((153 * m + 2) / 5) + 365 * y + Math.floor(y / 4)
    - Math.floor(y / 100) + Math.floor(y / 400) - 32045;
}

function jdnToGregorian(jdn) {
  const a = jdn + 32044;
  const b = Math.floor((4 * a + 3) / 146097);
  const c = a - Math.floor((146097 * b) / 4);
  const d = Math.floor((4 * c + 3) / 1461);
  const e = c - Math.floor((1461 * d) / 4);
  const m = Math.floor((5 * e + 2) / 153);
  const day = e - Math.floor((153 * m + 2) / 5) + 1;
  const month = m + 3 - 12 * Math.floor(m / 10);
  const year = 100 * b + d - 4800 + Math.floor(m / 10);
  return { year, month, day };
}

function isGregorianLeap(year) {
  return year % 4 === 0 && (year % 100 !== 0 || year % 400 === 0);
}

function isGregorianValid(year, month, day) {
  if (!(month >= 1 && month <= 12) || day < 1) return false;
  if (month === 2) return day <= (isGregorianLeap(year) ? 29 : 28);
  return day <= ([4, 6, 9, 11].includes(month) ? 30 : 31);
}

function isLeap(year) {
  return (11 * year + 14) % 30 < 11;
}

function monthLength(year, month) {
  if (!(month >= 1 && month <= 12)) throw new Error('month');
  if (month === 12) return isLeap(year) ? 30 : 29;
  return month % 2 === 1 ? 30 : 29;
}

function daysBeforeYear(year) {
  return (year - 1) * 354 + Math.floor((3 + 11 * year) / 30);
}

function daysBeforeMonth(year, month) {
  let days = 0;
  for (let earlier = 1; earlier < month; earlier += 1) days += monthLength(year, earlier);
  return days;
}

function isHijriValid(year, month, day) {
  if (year < 1 || !(month >= 1 && month <= 12) || day < 1) return false;
  return day <= monthLength(year, month);
}

function hijriToJdn(year, month, day) {
  if (!isHijriValid(year, month, day)) throw new Error('hijri');
  return ISLAMIC_EPOCH_JDN + daysBeforeYear(year) + daysBeforeMonth(year, month) + day - 1;
}

function jdnToHijri(jdn) {
  const days = jdn - ISLAMIC_EPOCH_JDN;
  if (days < 0) throw new Error('before the epoch');
  let year = Math.max(1, Math.floor((30 * days + 10646) / 10631));
  while (year > 1 && days < daysBeforeYear(year)) year -= 1;
  while (days >= daysBeforeYear(year + 1)) year += 1;
  let remaining = days - daysBeforeYear(year);
  let month = 1;
  while (remaining >= monthLength(year, month)) {
    remaining -= monthLength(year, month);
    month += 1;
  }
  return { year, month, day: remaining + 1 };
}

/* 0 is Monday, the same numbering as the Python side. */
function weekdayIndex(jdn) {
  return ((jdn % 7) + 7) % 7;
}

function pad(number, width) {
  return String(number).padStart(width, '0');
}

function iso(year, month, day) {
  return pad(year, 4) + '-' + pad(month, 2) + '-' + pad(day, 2);
}

const ARABIC_INDIC = '٠١٢٣٤٥٦٧٨٩';
function digits(number, lang) {
  const text = String(number);
  if (lang !== 'ar') return text;
  return text.replace(/[0-9]/g, (d) => ARABIC_INDIC[Number(d)]);
}

function hijriMonthName(month, lang) {
  if (!(month >= 1 && month <= 12)) throw new Error('month');
  return (lang === 'ar' ? HIJRI_MONTHS_AR : HIJRI_MONTHS_EN)[month - 1];
}

function gregorianMonthName(month, lang) {
  if (!(month >= 1 && month <= 12)) throw new Error('month');
  return (lang === 'ar' ? GREGORIAN_MONTHS_AR : GREGORIAN_MONTHS_EN)[month - 1];
}

function weekdayName(index, lang) {
  return (lang === 'ar' ? WEEKDAYS_AR : WEEKDAYS_EN)[index];
}

function day(jdn) {
  return {
    jdn,
    gregorian: jdnToGregorian(jdn),
    // A day before the Hijri calendar began has no Hijri date; it is named as
    // such rather than throwing in the middle of drawing a month.
    hijri: jdn >= ISLAMIC_EPOCH_JDN ? jdnToHijri(jdn) : null,
    weekday: weekdayIndex(jdn),
  };
}

function fromGregorian(year, month, day_) {
  if (!isGregorianValid(year, month, day_)) throw new Error('not a real Gregorian date');
  const jdn = gregorianToJdn(year, month, day_);
  if (jdn < ISLAMIC_EPOCH_JDN) throw new Error('before the Hijri epoch');
  return day(jdn);
}

function fromHijri(year, month, day_) {
  return day(hijriToJdn(year, month, day_));
}

/* The three days a clerk might write: the arithmetic one and its neighbours. */
function candidates(jdn) {
  return [day(jdn - 1), day(jdn), day(jdn + 1)];
}

function gregorianMonthDays(year, month) {
  const first = gregorianToJdn(year, month, 1);
  if (first < ISLAMIC_EPOCH_JDN) throw new Error('before the Hijri epoch');
  let length = 28;
  while (isGregorianValid(year, month, length + 1)) length += 1;
  const days = [];
  for (let offset = 0; offset < length; offset += 1) days.push(day(first + offset));
  return days;
}

function hijriMonthDays(year, month) {
  const first = hijriToJdn(year, month, 1);
  const length = monthLength(year, month);
  const days = [];
  for (let offset = 0; offset < length; offset += 1) days.push(day(first + offset));
  return days;
}

/* One date out of what a person typed: 2026-12-14, 14/12/2026, 14.12.2026.
   A date that could be read either way is read day first and says so. */
function parseInput(text) {
  const value = String(text || '').trim();
  let match = /^(\d{4})[-/.](\d{1,2})[-/.](\d{1,2})$/.exec(value);
  if (match) {
    let year = Number(match[1]);
    let month = Number(match[2]);
    let day_ = Number(match[3]);
    if (month > 12 && day_ <= 12) { const swap = month; month = day_; day_ = swap; }
    return { year, month, day: day_, warning: '' };
  }
  match = /^(\d{1,2})[-/.](\d{1,2})[-/.](\d{4})$/.exec(value);
  if (match) {
    const first = Number(match[1]);
    const second = Number(match[2]);
    const year = Number(match[3]);
    if (first > 12 && second > 12) throw new Error('neither number is a month');
    if (first <= 12 && second <= 12) {
      return { year, month: second, day: first, warning: 'dayfirst' };
    }
    if (first > 12) return { year, month: second, day: first, warning: '' };
    return { year, month: first, day: second, warning: '' };
  }
  throw new Error('format');
}

const hijri = {
  ISLAMIC_EPOCH_JDN, isLeap, monthLength, isHijriValid, isGregorianValid,
  gregorianToJdn, jdnToGregorian, hijriToJdn, jdnToHijri, weekdayIndex,
  iso, digits, pad, day, fromGregorian, fromHijri, candidates,
  gregorianMonthDays, hijriMonthDays, parseInput,
  hijriMonthName, gregorianMonthName, weekdayName,
};

if (typeof module !== 'undefined' && module.exports) {
  module.exports = hijri;
}
