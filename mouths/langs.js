// The app's 50 languages (translation_app_front lib/l10n/translation_languages.dart), in on-screen order.
// [code, name on the poster, Farsi name, length in pulses (one pulse = 0.2 s = 6 frames)]
(function () {
  const NB = '\u00a0';
  const L = [
    // four bars, two languages each
    ['en', 'ENGLISH', 'انگلیسی', 4], ['tr', 'TÜRKÇE', 'ترکی', 4], ['ar', 'العربية', 'عربی', 4], ['de', 'DEUTSCH', 'آلمانی', 4],
    ['fr', 'FRANÇAIS', 'فرانسوی', 4], ['es', 'ESPAÑOL', 'اسپانیایی', 4], ['it', 'ITALIANO', 'ایتالیایی', 4], ['zh', '中文', 'چینی', 4],
    // two bars of 3+3+2
    ['ru', 'РУССКИЙ', 'روسی', 3], ['ja', '日本語', 'ژاپنی', 3], ['sv', 'SVENSKA', 'سوئدی', 2],
    ['hi', 'हिन्दी', 'هندی', 3], ['ko', '한국어', 'کره' + NB + 'ای', 3], ['pt', 'PORTUGUÊS', 'پرتغالی', 2],
    // three bars, four each
    ['el', 'ΕΛΛΗΝΙΚΑ', 'یونانی', 2], ['nl', 'NEDERLANDS', 'هلندی', 2], ['ur', 'اردو', 'اردو', 2], ['pl', 'POLSKI', 'لهستانی', 2],
    ['th', 'ไทย', 'تایلندی', 2], ['uk', 'УКРАЇНСЬКА', 'اوکراینی', 2], ['no', 'NORSK', 'نروژی', 2], ['he', 'עברית', 'عبری', 2],
    ['ro', 'ROMÂNĂ', 'رومانیایی', 2], ['vi', 'TIẾNG VIỆT', 'ویتنامی', 2], ['az', 'AZƏRBAYCANCA', 'آذربایجانی', 2], ['da', 'DANSK', 'دانمارکی', 2],
    // three bars, one on every pulse
    ['hu', 'MAGYAR', 'مجاری', 1], ['bn', 'বাংলা', 'بنگالی', 1], ['cs', 'ČEŠTINA', 'چکی', 1], ['id', 'BAHASA INDONESIA', 'اندونزیایی', 1],
    ['ta', 'தமிழ்', 'تامیلی', 1], ['fi', 'SUOMI', 'فنلاندی', 1], ['bg', 'БЪЛГАРСКИ', 'بلغاری', 1], ['pa', 'ਪੰਜਾਬੀ', 'پنجابی', 1],
    ['sk', 'SLOVENČINA', 'اسلواکی', 1], ['kk', 'ҚАЗАҚША', 'قزاقی', 1], ['sq', 'SHQIP', 'آلبانیایی', 1], ['gu', 'ગુજરાતી', 'گجراتی', 1],
    ['hr', 'HRVATSKI', 'کرواتی', 1], ['ml', 'മലയാളം', 'مالایالم', 1], ['ca', 'CATALÀ', 'کاتالان', 1], ['te', 'తెలుగు', 'تلوگو', 1],
    ['sr', 'СРПСКИ', 'صربی', 1], ['lt', 'LIETUVIŲ', 'لیتوانیایی', 1], ['mr', 'मराठी', 'مراتی', 1], ['sw', 'KISWAHILI', 'سواحیلی', 1],
    ['kn', 'ಕನ್ನಡ', 'کانارا', 1], ['ms', 'BAHASA MELAYU', 'مالایی', 1], ['tl', 'TAGALOG', 'فیلیپینی', 1], ['af', 'AFRIKAANS', 'آفریکانس', 1],
  ];
  const P = 0.2, HOOK = 3.2;
  let at = HOOK;
  const LANGS = L.map(([code, name, fa, n]) => { const o = { code, name, fa, at: +at.toFixed(3), dur: n * P, n }; at += n * P; return o; });
  const T = { hook: HOOK, wall: +at.toFixed(3), hush: +(at + 1.3).toFixed(3), tongue: +(at + 1.6).toFixed(3), end: +(at + 4.8).toFixed(3), total: +(at + 8.9).toFixed(3) };
  if (typeof window !== 'undefined') { window.LANGS = LANGS; window.T = T; }
  if (typeof module !== 'undefined') module.exports = { LANGS, T };
})();
