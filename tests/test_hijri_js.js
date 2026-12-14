/* The page's engine has to agree with the Python package, day for day.
   Run with:  node tests/test_hijri_js.js */
'use strict';

const assert = require('assert');
const path = require('path');

const hijri = require(path.join(__dirname, '..', 'docs', 'hijri.js'));
const expected = require(path.join(__dirname, 'expected-conversions.json'));

let checks = 0;
function is(actual, want, message) {
  assert.deepStrictEqual(actual, want, message);
  checks += 1;
}

function isoOf(day) {
  return hijri.iso(day.gregorian.year, day.gregorian.month, day.gregorian.day);
}

function hijriIsoOf(day) {
  return hijri.iso(day.hijri.year, day.hijri.month, day.hijri.day);
}

function shape(day) {
  return {
    jdn: day.jdn,
    gregorian: isoOf(day),
    hijri: hijriIsoOf(day),
    weekday: hijri.weekdayName(day.weekday, 'en'),
  };
}

// The epoch: 1 Muharram 1 AH, a Friday.
is(shape(hijri.day(hijri.ISLAMIC_EPOCH_JDN)), expected.epoch, 'the epoch agrees');

// Gregorian dates, their Hijri names, and the two neighbours.
expected.from_gregorian.forEach((item) => {
  const [year, month, day] = item.input.split('-').map(Number);
  const converted = hijri.fromGregorian(year, month, day);
  is(shape(converted), item.day, `from Gregorian ${item.input}`);
  is(hijri.candidates(converted.jdn).map(shape), item.candidates, `neighbours of ${item.input}`);
});

// Hijri dates, the other way round.
expected.from_hijri.forEach((item) => {
  const [year, month, day] = item.input.split('-').map(Number);
  is(shape(hijri.fromHijri(year, month, day)), item.day, `from Hijri ${item.input}`);
});

// Whole months, both calendars, every day of each.
is(hijri.gregorianMonthDays(2026, 12).map(shape), expected.months.gregorian_2026_12, 'Gregorian month of December 2026');
is(hijri.hijriMonthDays(1448, 7).map(shape), expected.months.hijri_1448_07, 'Hijri month of Rajab 1448');

// The rules themselves.
is([1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30]
  .filter((year) => hijri.isLeap(year)), [2, 5, 7, 10, 13, 16, 18, 21, 24, 26, 29], 'leap years of the cycle');
is(hijri.monthLength(1447, 12), 30, 'a leap year ends with thirty days');
is(hijri.monthLength(1448, 12), 29, 'an ordinary year ends with twenty-nine');
is(hijri.isGregorianValid(2024, 2, 29), true, '2024 has a leap day');
is(hijri.isGregorianValid(2026, 2, 29), false, '2026 does not');
is(hijri.isGregorianValid(1900, 2, 29), false, '1900 does not');
is(hijri.isGregorianValid(2000, 2, 29), true, '2000 does');

let refused = null;
try { hijri.fromGregorian(2026, 2, 30); } catch (error) { refused = error.message; }
is(refused, 'not a real Gregorian date', 'an impossible date is refused');

let refusedHijri = null;
try { hijri.fromHijri(1448, 7, 31); } catch (error) { refusedHijri = error.message; }
is(refusedHijri, 'hijri', 'an impossible Hijri date is refused');

// Reading what a person types.
is(hijri.parseInput('2026-12-14'), { year: 2026, month: 12, day: 14, warning: '' }, 'an ISO date');
is(hijri.parseInput('14/12/2026'), { year: 2026, month: 12, day: 14, warning: '' }, 'an unambiguous day-first date');
is(hijri.parseInput('03/04/2026'), { year: 2026, month: 4, day: 3, warning: 'dayfirst' }, 'an ambiguous date is read day first and flagged');
is(hijri.parseInput('2026-14-12'), { year: 2026, month: 12, day: 14, warning: '' }, 'a year-day-month date is swapped');

// The first day of the Hijri calendar has no day before it, and the page says so
// instead of throwing while it draws the row.
is(hijri.day(hijri.ISLAMIC_EPOCH_JDN).hijri.year, 1, 'the epoch itself has a Hijri date');
is(hijri.day(hijri.ISLAMIC_EPOCH_JDN - 1).hijri, null, 'the day before the epoch has none');
is(hijri.candidates(hijri.ISLAMIC_EPOCH_JDN).map((item) => item.hijri === null), [true, false, false],
   'the candidates keep the missing one empty');

let beforeEpoch = null;
try { hijri.fromGregorian(600, 1, 1); } catch (error) { beforeEpoch = error.message; }
is(beforeEpoch, 'before the Hijri epoch', 'a Gregorian day before the epoch is refused');

let earlyMonth = null;
try { hijri.gregorianMonthDays(600, 1); } catch (error) { earlyMonth = error.message; }
is(earlyMonth, 'before the Hijri epoch', 'a month before the epoch is refused');

let badFormat = null;
try { hijri.parseInput('next Tuesday'); } catch (error) { badFormat = error.message; }
is(badFormat, 'format', 'words are refused with a hint');

// Writing: Arabic digits in Arabic, Latin ones in English.
is(hijri.digits(1448, 'ar'), '١٤٤٨', 'Arabic-Indic digits');
is(hijri.digits(1448, 'en'), '1448', 'Latin digits');
is(hijri.hijriMonthName(7, 'ar'), 'رجب', 'Rajab in Arabic');
is(hijri.hijriMonthName(7, 'en'), 'Rajab', 'Rajab in English');
is(hijri.gregorianMonthName(12, 'ar'), 'ديسمبر', 'December in Arabic');
is(hijri.weekdayName(0, 'ar'), 'الاثنين', 'Monday in Arabic');

console.log(`browser engine: ${checks} checks passed`);
