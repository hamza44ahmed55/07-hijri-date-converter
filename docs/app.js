/* The page: today, one date, and a whole month, in both calendars.

   The engine does the arithmetic; this file only decides what to show and in
   which language. Nothing is fetched, nothing is stored, and the only thing it
   reads from the device is today's date. */
'use strict';

const TEXT = {
  ar: {
    title: 'التقويم الهجري والميلادي',
    lede: 'الورق في مصر بيخلط التاريخين: البنك بيكتب هجري، والعقد بيكتب ميلادي. هنا الاتنين مع بعض، ومعاهم اليوم اللي قبله واللي بعده، لأن التقويم المعلن ممكن يبدأ الشهر يوم مختلف.',
    today: 'النهاردة',
    convert: 'حوّل تاريخ',
    gregorianToHijri: 'من ميلادي إلى هجري',
    hijriToGregorian: 'من هجري إلى ميلادي',
    inputHint: 'اكتب التاريخ زي 2026-12-14 أو 14/12/2026',
    convertButton: 'حوّل',
    month: 'شهر كامل بالتقويمين',
    showGregorian: 'شهر ميلادي',
    showHijri: 'شهر هجري',
    earlier: 'اليوم السابق',
    later: 'اليوم التالي',
    arithmetic: 'الحساب الفلكي',
    beforeEpoch: 'قبل بداية التقويم الهجري',
    note: 'التقويم الحسابي مش التقويم المعلن: لو البلد أعلن بداية الشهر يوم قبله أو بعده، التاريخ اللي على الورق هيختلف يوم واحد. راجع الورقة قبل ما تكتب.',
    weekday: 'اليوم',
    hijri: 'هجري',
    gregorian: 'ميلادي',
    dayfirst: 'التاريخ ده ممكن يتقري الاتجاهين، اتقري يوم/شهر.',
    badDate: 'التاريخ ده مش يوم حقيقي.',
    badFormat: 'اكتب التاريخ زي 2026-12-14 أو 14/12/2026.',
    noMonth: 'الشهر ده مش موجود.',
    prev: 'الشهر اللي فات',
    next: 'الشهر الجاي',
    footer: 'مفيش أي حاجة بتتبعت من الصفحة: كل الحساب جوه المتصفح.',
  },
  en: {
    title: 'Hijri and Gregorian dates',
    lede: 'Paperwork in Egypt mixes the two: the bank prints Hijri, the contract prints Gregorian. Here they are together, with the day before and the day after, because an announced calendar can begin the month a day apart.',
    today: 'Today',
    convert: 'Convert a date',
    gregorianToHijri: 'From Gregorian',
    hijriToGregorian: 'From Hijri',
    inputHint: 'Type a date like 2026-12-14 or 14/12/2026',
    convertButton: 'Convert',
    month: 'A whole month, both calendars',
    showGregorian: 'Gregorian month',
    showHijri: 'Hijri month',
    earlier: 'The day before',
    later: 'The day after',
    arithmetic: 'Arithmetic calendar',
    beforeEpoch: 'before the Hijri calendar began',
    note: 'The arithmetic calendar is not the announced one: if the country began the month a day either side, the date on the paper differs by one day. Check the paper before you write.',
    weekday: 'Weekday',
    hijri: 'Hijri',
    gregorian: 'Gregorian',
    dayfirst: 'That date reads both ways; it was read day first.',
    badDate: 'That is not a real day.',
    badFormat: 'Type a date like 2026-12-14 or 14/12/2026.',
    noMonth: 'There is no such month.',
    prev: 'Previous month',
    next: 'Next month',
    footer: 'Nothing is sent from this page: all of the work happens in the browser.',
  },
};

const state = {
  lang: 'ar',
  direction: 'gregorian', // which calendar the typed date is in
  monthCalendar: 'gregorian',
  monthYear: 0,
  monthMonth: 0,
};

function text() {
  return TEXT[state.lang];
}

function el(id) {
  return document.getElementById(id);
}

function isoOf(day) {
  return hijri.iso(day.gregorian.year, day.gregorian.month, day.gregorian.day);
}

function hijriIsoOf(day) {
  return hijri.iso(day.hijri.year, day.hijri.month, day.hijri.day);
}

function gregorianLine(day) {
  return hijri.digits(day.gregorian.day, state.lang) + ' '
    + hijri.gregorianMonthName(day.gregorian.month, state.lang) + ' '
    + hijri.digits(day.gregorian.year, state.lang);
}

function hijriLineOr(day) {
  return day.hijri ? hijriLine(day) : text().beforeEpoch;
}

function hijriLine(day) {
  return hijri.digits(day.hijri.day, state.lang) + ' '
    + hijri.hijriMonthName(day.hijri.month, state.lang) + ' '
    + hijri.digits(day.hijri.year, state.lang);
}

function renderToday() {
  const now = new Date();
  const day = hijri.fromGregorian(now.getFullYear(), now.getMonth() + 1, now.getDate());
  el('today-hijri').textContent = hijriLine(day);
  el('today-gregorian').textContent = gregorianLine(day) + ' · ' + hijri.weekdayName(day.weekday, state.lang);
  el('today-neighbours').textContent = hijriLine(hijri.day(day.jdn - 1))
    + ' — ' + hijriLine(day) + ' — ' + hijriLine(hijri.day(day.jdn + 1));
}

function renderCandidates(day) {
  const rows = [
    [text().earlier, hijriLineOr(hijri.day(day.jdn - 1)), isoOf(hijri.day(day.jdn - 1))],
    [text().arithmetic, hijriLine(day), isoOf(day)],
    [text().later, hijriLineOr(hijri.day(day.jdn + 1)), isoOf(hijri.day(day.jdn + 1))],
  ];
  const body = rows.map((row) => '<tr><td>' + row[0] + '</td><td>' + row[1] + '</td><td dir="ltr">' + row[2] + '</td></tr>').join('');
  el('candidates').innerHTML = '<table><thead><tr><th></th><th>' + text().hijri + '</th><th>'
    + text().gregorian + '</th></tr></thead><tbody>' + body + '</tbody></table>';
}

function showConverted(day, warning) {
  el('result').classList.remove('hidden');
  el('result-hijri').textContent = hijriLine(day);
  el('result-gregorian').textContent = gregorianLine(day) + ' · ' + hijri.weekdayName(day.weekday, state.lang);
  el('result-warning').textContent = warning || '';
  el('result-warning').classList.toggle('hidden', !warning);
  renderCandidates(day);
}

function convertTyped() {
  const raw = el('date-input').value;
  el('error').classList.add('hidden');
  try {
    const parsed = hijri.parseInput(raw);
    const day = state.direction === 'gregorian'
      ? hijri.fromGregorian(parsed.year, parsed.month, parsed.day)
      : hijri.fromHijri(parsed.year, parsed.month, parsed.day);
    showConverted(day, parsed.warning === 'dayfirst' ? text().dayfirst : '');
  } catch (error) {
    el('result').classList.add('hidden');
    el('error').classList.remove('hidden');
    el('error').textContent = error.message === 'format' ? text().badFormat : text().badDate;
  }
}

function renderMonth() {
  const isGregorian = state.monthCalendar === 'gregorian';
  let days;
  try {
    days = isGregorian
      ? hijri.gregorianMonthDays(state.monthYear, state.monthMonth)
      : hijri.hijriMonthDays(state.monthYear, state.monthMonth);
  } catch (error) {
    el('month-title').textContent = text().noMonth;
    el('month-grid').innerHTML = '';
    return;
  }
  const title = isGregorian
    ? hijri.gregorianMonthName(state.monthMonth, state.lang) + ' ' + hijri.digits(state.monthYear, state.lang)
    : hijri.hijriMonthName(state.monthMonth, state.lang) + ' ' + hijri.digits(state.monthYear, state.lang);
  el('month-title').textContent = title;

  const heads = state.lang === 'ar'
    ? ['إث', 'ثل', 'أر', 'خم', 'جم', 'سب', 'أح']
    : ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'];
  let html = '<div class="grid">' + heads.map((name) => '<div class="head">' + name + '</div>').join('');
  const firstWeekday = days[0].weekday;
  for (let blank = 0; blank < firstWeekday; blank += 1) html += '<div class="cell empty"></div>';
  days.forEach((day) => {
    const big = isGregorian ? day.gregorian.day : day.hijri.day;
    const small = isGregorian ? hijri.digits(day.hijri.day, state.lang) : hijri.digits(day.gregorian.day, state.lang);
    html += '<div class="cell"><b>' + hijri.digits(big, state.lang) + '</b><span>' + small + '</span></div>';
  });
  html += '</div>';
  el('month-grid').innerHTML = html;
}

function stepMonth(step) {
  if (state.monthCalendar === 'gregorian') {
    let month = state.monthMonth + step;
    let year = state.monthYear;
    if (month < 1) { month = 12; year -= 1; }
    if (month > 12) { month = 1; year += 1; }
    state.monthMonth = month;
    state.monthYear = year;
  } else {
    let month = state.monthMonth + step;
    let year = state.monthYear;
    if (month < 1) { month = 12; year -= 1; }
    if (month > 12) { month = 1; year += 1; }
    state.monthMonth = month;
    state.monthYear = year;
  }
  renderMonth();
}

function applyLanguage() {
  const t = text();
  document.documentElement.lang = state.lang;
  document.documentElement.dir = state.lang === 'ar' ? 'rtl' : 'ltr';
  el('lang-button').textContent = state.lang === 'ar' ? 'EN' : 'ع';
  el('title').textContent = t.title;
  el('lede').textContent = t.lede;
  el('today-heading').textContent = t.today;
  el('convert-heading').textContent = t.convert;
  el('dir-gregorian').textContent = t.gregorianToHijri;
  el('dir-hijri').textContent = t.hijriToGregorian;
  el('date-input').placeholder = t.inputHint;
  el('convert-button').textContent = t.convertButton;
  el('month-heading').textContent = t.month;
  el('show-gregorian').textContent = t.showGregorian;
  el('show-hijri').textContent = t.showHijri;
  el('note').textContent = t.note;
  el('footer').textContent = t.footer;
  el('prev').setAttribute('aria-label', t.prev);
  el('next').setAttribute('aria-label', t.next);
  // The arrows follow the writing direction, or they point the wrong way.
  el('prev').textContent = state.lang === 'ar' ? '>' : '<';
  el('next').textContent = state.lang === 'ar' ? '<' : '>';
  renderToday();
  renderMonth();
  if (!el('result').classList.contains('hidden')) convertTyped();
}

function start() {
  const now = new Date();
  const params = new URLSearchParams(window.location.search);
  const asked = params.get('lang');
  if (asked === 'ar' || asked === 'en') state.lang = asked;
  state.monthYear = now.getFullYear();
  state.monthMonth = now.getMonth() + 1;

  el('lang-button').addEventListener('click', () => {
    state.lang = state.lang === 'ar' ? 'en' : 'ar';
    applyLanguage();
  });
  el('dir-gregorian').addEventListener('click', () => {
    state.direction = 'gregorian';
    el('dir-gregorian').classList.add('active');
    el('dir-hijri').classList.remove('active');
  });
  el('dir-hijri').addEventListener('click', () => {
    state.direction = 'hijri';
    el('dir-hijri').classList.add('active');
    el('dir-gregorian').classList.remove('active');
  });
  el('convert-button').addEventListener('click', convertTyped);
  el('date-input').addEventListener('keydown', (event) => {
    if (event.key === 'Enter') convertTyped();
  });
  el('prev').addEventListener('click', () => stepMonth(-1));
  el('next').addEventListener('click', () => stepMonth(1));
  el('show-gregorian').addEventListener('click', () => {
    state.monthCalendar = 'gregorian';
    el('show-gregorian').classList.add('active');
    el('show-hijri').classList.remove('active');
    renderMonth();
  });
  el('show-hijri').addEventListener('click', () => {
    state.monthCalendar = 'hijri';
    el('show-hijri').classList.add('active');
    el('show-gregorian').classList.remove('active');
    renderMonth();
  });
  el('dir-gregorian').classList.add('active');
  el('show-gregorian').classList.add('active');
  applyLanguage();

  // ?date=2026-12-14 fills the converter, so a link can carry the date.
  const date = params.get('date');
  if (date) {
    el('date-input').value = date;
    convertTyped();
  }
}

if (typeof document !== 'undefined') {
  document.addEventListener('DOMContentLoaded', start);
}

if (typeof module !== 'undefined' && module.exports) {
  module.exports = { TEXT, state, isoOf, hijriLine, gregorianLine };
}
