// Ders Defteri — the rules every frontend shares.
//
// Pure ES5 with no QML or Node APIs, so the same file runs inside the shell's
// QML engine and under `node --test`. Anything that decides a number, a colour
// or a word lives here; the QML files only draw what this returns.

var MIN = 60000
var HOUR = 3600000
var DAY = 86400000
var MAX_CARDS = 14

// The skin's five palettes, in the skin's order. `pembe` is the notebook she
// already knows, so it is also what a missing or unknown name falls back to.
var THEMES = {
  pembe: { cover: "#f7c6d9", back: "#e58fb1", pink: "#f7c6d9", pink2: "#e58fb1",
           berry: "#b9557f", red: "#c2185b", ink: "#5a2a3e", soft: "#fff1f6", line: "#f6dce7" },
  mavi:  { cover: "#c4dcf5", back: "#8cb6e4", pink: "#c4dcf5", pink2: "#8cb6e4",
           berry: "#4a78b2", red: "#c83e52", ink: "#283a58", soft: "#eff6ff", line: "#dce8f6" },
  yesil: { cover: "#c8e8d0", back: "#8ec69e", pink: "#c8e8d0", pink2: "#8ec69e",
           berry: "#4a8c60", red: "#c44848", ink: "#2c4834", soft: "#f0faf2", line: "#def0e2" },
  sari:  { cover: "#fae6aa", back: "#ecc86e", pink: "#fae6aa", pink2: "#ecc86e",
           berry: "#b0841e", red: "#c84830", ink: "#54421c", soft: "#fffae8", line: "#f6ecce" },
  lila:  { cover: "#e0d0f4", back: "#b89ce0", pink: "#e0d0f4", pink2: "#b89ce0",
           berry: "#805cb4", red: "#c4286e", ink: "#46305c", soft: "#f7f2ff", line: "#ece4f8" }
}
var THEME_NAMES = ["pembe", "mavi", "yesil", "sari", "lila"]
var LANGS = ["tr", "en"]

// Every word this frontend shows. The Moodle error texts are the ones the
// Rainmeter skin prints; core/dd.py only ships their codes.
var STRINGS = {
  tr: {
    title: "Defterim", back: "Geri", settings: "Ayarlar", close: "Kapat",
    banner: "Moodle ödevlerin buraya gelsin mi?", connect: "Bağla",
    upcoming: "Yaklaşan", overdueCount: " gecikmiş",
    nothingDue: "Yaklaşan teslim yok. Bir derse gir, not ya da görev ekle.",
    myCourses: "Derslerim", cancel: "Vazgeç", addCourse: "+ Ders ekle",
    courseName: "Ders adı", add: "Ekle",
    deleteCourse: "Dersi sil", deleteConfirm: "Emin misin?",
    notesEmpty: "Henüz not yok. Aşağıya yaz, Enter'a bas.",
    note: "Not", task: "Görev", addNote: "Not ekle…", addTask: "Görev ekle…",
    kindToggle: "Not ile görev arasında geç",
    moodleCalendar: "Moodle takvimi",
    calendarHowTo: "Moodle > Takvim > Takvimi dışa aktar > Takvim URL'sini al. Bağlantı kişisel bir anahtar taşır, kimseyle paylaşma.",
    save: "Kaydet", saving: "Kaydediliyor…", syncNow: "Şimdi eşitle", syncing: "Eşitleniyor…",
    notebook: "Defter", swayOn: "Sallanma: açık", swayOff: "Sallanma: kapalı",
    swayHint: "Köşedeki defter sallanır.",
    theme: "Tema", language: "Dil",
    keyTitle: "Teslim ettiklerin kendiliğinden kalksın",
    keyHow: "Moodle > Tercihler > Güvenlik anahtarları > Moodle mobile web service anahtarını yapıştır. Şifre gibidir, kimseyle paylaşma.",
    keyPlaceholder: "Moodle anahtarı (isteğe bağlı)",
    keyWorks: "Anahtar çalışıyor: teslim ettiklerin kalkıyor.",
    keyPending: "Anahtar kaydedildi, bir sonraki eşitlemede denenecek.",
    sent: "teslim edildi ✓",
    syncBusy: "Moodle eşitleniyor…", syncJustNow: "Moodle az önce güncellendi",
    syncMinutes: "Moodle %1 dk önce güncellendi", syncAt: "Moodle %1 güncellendi",
    syncNever: "Moodle henüz eşitlenmedi",
    retry: "Olmadı, tekrar dene", syncTimeout: "Moodle yanıt vermedi, sonra tekrar dene",
    countSoon: " teslim yaklaşıyor", none: "Yaklaşan teslim yok",
    barNone: "Ders defteri · yaklaşan teslim yok",
    barMany: "Ders defteri · %1 yaklaşan · %2 (%3)",
    themeNames: { pembe: "Pembe", mavi: "Mavi", yesil: "Yeşil", sari: "Sarı", lila: "Lila" },
    error: {
      noUrl: "Moodle takvim bağlantını eklemek için Ayarlar'a dokun.",
      badLink: "Bu bir takvim bağlantısı değil. Okulunun takviminden (Moodle: Takvim › Takvimi dışa aktar) iCal bağlantısını yapıştır.",
      oldLink: "Moodle takvim yerine giriş sayfası döndü: bağlantı eski ya da eksik. Moodle'dan yeni takvim bağlantısı al.",
      noAnswer: "Moodle cevap vermiyor. Biraz sonra Yenile'ye bas.",
      error: "Moodle'a ulaşılamadı. İnternetini kontrol et, sonra Yenile'ye bas.",
      keyRejected: "Moodle bu anahtarı kabul etmedi. Güvenlik anahtarları sayfasından yeniden kopyala."
    }
  },
  en: {
    title: "My notebook", back: "Back", settings: "Settings", close: "Close",
    banner: "Bring your Moodle homework here?", connect: "Connect",
    upcoming: "Upcoming", overdueCount: " overdue",
    nothingDue: "Nothing due soon. Open a course and add a note or task.",
    myCourses: "My courses", cancel: "Cancel", addCourse: "+ Add course",
    courseName: "Course name", add: "Add",
    deleteCourse: "Delete course", deleteConfirm: "Are you sure?",
    notesEmpty: "No notes yet. Write below and press Enter.",
    note: "Note", task: "Task", addNote: "Add a note…", addTask: "Add a task…",
    kindToggle: "Switch between note and task",
    moodleCalendar: "Moodle calendar",
    calendarHowTo: "Moodle > Calendar > Export calendar > Get calendar URL. The link carries a personal key, don't share it.",
    save: "Save", saving: "Saving…", syncNow: "Sync now", syncing: "Syncing…",
    notebook: "Notebook", swayOn: "Sway: on", swayOff: "Sway: off",
    swayHint: "The notebook in the corner sways.",
    theme: "Theme", language: "Language",
    keyTitle: "Hide what you hand in automatically",
    keyHow: "Moodle > Preferences > Security keys > paste the Moodle mobile web service key. It works like a password, don't share it.",
    keyPlaceholder: "Moodle key (optional)",
    keyWorks: "Key works: handed-in homework disappears.",
    keyPending: "Key saved, it will be tried on the next sync.",
    sent: "handed in ✓",
    syncBusy: "Syncing Moodle…", syncJustNow: "Moodle updated just now",
    syncMinutes: "Moodle updated %1 min ago", syncAt: "Moodle updated at %1",
    syncNever: "Moodle hasn't synced yet",
    retry: "Didn't work, try again", syncTimeout: "Moodle didn't answer, try again later",
    countSoon: " due soon", none: "Nothing due soon",
    barNone: "Notebook · nothing due soon",
    barMany: "Notebook · %1 due soon · %2 (%3)",
    themeNames: { pembe: "Pink", mavi: "Blue", yesil: "Green", sari: "Yellow", lila: "Lilac" },
    error: {
      noUrl: "Tap Settings to add your Moodle calendar link.",
      badLink: "This isn't a calendar link. Paste the iCal link from your school's calendar (Moodle: Calendar › Export calendar).",
      oldLink: "Moodle sent a login page instead of the calendar: the link is old or incomplete. Get a new calendar link from Moodle.",
      noAnswer: "Moodle isn't answering. Tap Refresh in a little while.",
      error: "Couldn't reach Moodle. Check your internet, then tap Refresh.",
      keyRejected: "Moodle didn't accept this key. Copy it again from the Security keys page."
    }
  }
}

var MONTHS = {
  tr: ["Oca", "Şub", "Mar", "Nis", "May", "Haz", "Tem", "Ağu", "Eyl", "Eki", "Kas", "Ara"],
  en: ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
}
var WEEKDAYS = {
  tr: ["Paz", "Pzt", "Sal", "Çar", "Per", "Cum", "Cmt"],
  en: ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"]
}

function langName(value) {
  return value === "en" ? "en" : "tr"
}

function t(lang) {
  return STRINGS[langName(lang)]
}

function themeName(value) {
  for (var i = 0; i < THEME_NAMES.length; i++) if (THEME_NAMES[i] === value) return value
  return "pembe"
}

function theme(value) {
  return THEMES[themeName(value)]
}

function themeLabel(name, lang) {
  return t(lang).themeNames[themeName(name)]
}

// "Moodle %1 dk önce güncellendi" with values already formatted.
function fill(text, values) {
  var out = String(text)
  for (var i = 0; i < values.length; i++)
    out = out.split("%" + (i + 1)).join(String(values[i]))
  return out
}

function errorText(code, lang) {
  var table = t(lang).error
  return table[String(code)] || String(code || "")
}

function num(value, fallback) {
  var n = Number(value)
  return isFinite(n) ? n : fallback
}

function str(value, fallback) {
  return typeof value === "string" ? value : (fallback || "")
}

function pad(n) {
  return (n < 10 ? "0" : "") + n
}

// A state file that a hand edit or an older version broke still has to render.
function parseState(raw) {
  var parsed = raw
  if (typeof raw === "string") {
    try { parsed = JSON.parse(raw) } catch (e) { parsed = null }
  }
  if (!parsed || typeof parsed !== "object") parsed = {}
  var settings = parsed.settings && typeof parsed.settings === "object" ? parsed.settings : {}
  var moodle = parsed.moodle && typeof parsed.moodle === "object" ? parsed.moodle : {}
  return {
    version: num(parsed.version, 2),
    updatedAt: num(parsed.updatedAt, 0),
    settings: {
      moodleUrl: str(settings.moodleUrl, ""),
      moodleKey: str(settings.moodleKey, ""),
      bob: settings.bob !== false,
      scale: Math.max(0.7, Math.min(1.6, num(settings.scale, 1))),
      theme: themeName(settings.theme),
      lang: langName(settings.lang)
    },
    courses: Array.isArray(parsed.courses) ? parsed.courses.filter(function(course) {
      return course && typeof course === "object"
    }) : [],
    moodle: {
      items: Array.isArray(moodle.items) ? moodle.items.filter(function(item) {
        return item && typeof item === "object" && isFinite(Number(item.due))
      }) : [],
      done: moodle.done && typeof moodle.done === "object" ? moodle.done : {},
      syncedAt: num(moodle.syncedAt, 0),
      error: str(moodle.error, ""),
      act: Array.isArray(moodle.act) ? moodle.act : null,
      actFrom: num(moodle.actFrom, 0),
      actTo: num(moodle.actTo, 0),
      seen: moodle.seen && typeof moodle.seen === "object" ? moodle.seen : {},
      keyError: str(moodle.keyError, "")
    }
  }
}

// "2 gün kaldı", "40 dk gecikti": the biggest unit that still reads true.
function remaining(ms, lang) {
  var L = langName(lang)
  var late = ms < 0
  var a = Math.abs(ms)
  var big, unit
  if (a < HOUR) {
    big = Math.max(1, Math.round(a / MIN))
    unit = L === "en" ? "min" : "dk"
  } else if (a < DAY) {
    big = Math.floor(a / HOUR)
    unit = L === "en" ? "h" : "sa"
  } else {
    big = Math.floor(a / DAY)
    unit = L === "en" ? "d" : "gün"
  }
  var tail
  if (late) tail = L === "en" ? " overdue" : " gecikti"
  else tail = L === "en" ? " left" : " kaldı"
  return {
    late: late,
    big: big,
    unit: unit,
    text: big + " " + unit + tail
  }
}

function level(ms) {
  if (ms < DAY) return "hot"
  if (ms < 3 * DAY) return "warn"
  return ""
}

function formatDue(ms, lang) {
  var L = langName(lang)
  var d = new Date(num(ms, 0))
  if (!isFinite(d.getTime())) return ""
  return WEEKDAYS[L][d.getDay()] + " " + d.getDate() + " " + MONTHS[L][d.getMonth()] + ", " +
    pad(d.getHours()) + ":" + pad(d.getMinutes())
}

function colorFor(course, fallback) {
  var color = course && typeof course.color === "string" ? course.color : ""
  return color === "" ? (fallback || "#e58fb1") : color
}

function courseById(state, id) {
  var courses = state && state.courses ? state.courses : []
  for (var i = 0; i < courses.length; i++)
    if (courses[i].id === id) return courses[i]
  return null
}

function courseLabel(course) {
  if (!course) return ""
  return str(course.code, "") !== "" ? course.code : str(course.name, "")
}

function courseCode(course) {
  if (!course) return ""
  return str(course.code, str(course.name, ""))
}

function itemsOf(course) {
  var out = []
  var topics = course && Array.isArray(course.topics) ? course.topics : []
  for (var t = 0; t < topics.length; t++) {
    var items = Array.isArray(topics[t].items) ? topics[t].items : []
    for (var i = 0; i < items.length; i++)
      if (items[i] && typeof items[i] === "object")
        out.push({ topicId: topics[t].id, item: items[i] })
  }
  return out
}

// Moodle deadlines for one course. `sent` items stay on the page (so she can
// see them handed in) but never count as open work.
function moodleOf(state, course, now) {
  if (!state || !course) return []
  var code = courseCode(course)
  var done = state.moodle.done || {}
  var out = []
  for (var i = 0; i < state.moodle.items.length; i++) {
    var item = state.moodle.items[i]
    if (code !== "" && str(item.code, "") !== code) continue
    if (num(item.due, 0) < now - 2 * DAY) continue
    out.push({
      uid: str(item.uid, ""),
      title: str(item.title, ""),
      due: num(item.due, 0),
      done: done[str(item.uid, "")] === true,
      sent: item.sent === true
    })
  }
  out.sort(function(a, b) { return a.due - b.due })
  return out
}

// Everything with a date that is still ahead of her, own tasks included.
function deadlines(state, now) {
  if (!state) return []
  var out = []
  for (var c = 0; c < state.courses.length; c++) {
    var course = state.courses[c]
    var entries = itemsOf(course)
    for (var i = 0; i < entries.length; i++) {
      var item = entries[i].item
      if (item.kind !== "task" || item.done === true || !isFinite(Number(item.due))) continue
      var own = Number(item.due)
      if (own === 0) continue
      out.push({
        text: str(item.text, ""),
        code: courseLabel(course),
        color: colorFor(course),
        courseId: course.id,
        due: own,
        ms: own - now,
        kind: "own",
        id: str(item.id, "")
      })
    }
  }
  for (var m = 0; m < state.moodle.items.length; m++) {
    var entry = state.moodle.items[m]
    var uid = str(entry.uid, "")
    if (uid === "" || state.moodle.done[uid] === true || entry.sent === true) continue
    var due = Number(entry.due)
    if (!isFinite(due) || due < now - 7 * DAY) continue
    var match = null
    for (var k = 0; k < state.courses.length; k++)
      if (courseCode(state.courses[k]) === str(entry.code, "")) { match = state.courses[k]; break }
    out.push({
      text: str(entry.title, ""),
      code: courseLabel(match) || str(entry.code, ""),
      color: colorFor(match),
      courseId: match ? match.id : "",
      due: due,
      ms: due - now,
      kind: "moodle",
      id: uid
    })
  }
  out.sort(function(a, b) { return a.ms - b.ms })
  return out
}

function badgeCount(state, now) {
  var list = deadlines(state, now)
  var count = 0
  for (var i = 0; i < list.length; i++) if (list[i].ms < 3 * DAY) count++
  return count
}

function openCount(state, course, now) {
  var open = 0
  var entries = itemsOf(course)
  for (var i = 0; i < entries.length; i++)
    if (entries[i].item.kind === "task" && entries[i].item.done !== true) open++
  var md = moodleOf(state, course, now)
  for (var m = 0; m < md.length; m++) if (!md[m].done && !md[m].sent) open++
  return open
}

// True when every course page would be empty, so the panel can say so once.
function isEmpty(state) {
  if (!state) return true
  if (state.moodle.items.length > 0) return false
  for (var i = 0; i < state.courses.length; i++)
    if (itemsOf(state.courses[i]).length > 0) return false
  return true
}

function cardCount(list) {
  return Math.min(MAX_CARDS, list.length)
}

// Hover/press text for the bar face and the notebook.
function summary(state, now, lang) {
  var L = langName(lang)
  var strings = t(L)
  var count = badgeCount(state, now)
  var next = deadlines(state, now)
  if (next.length === 0) return strings.none
  if (count === 0) return next[0].text + " · " + formatDue(next[0].due, L)
  return count + strings.countSoon + " · " + next[0].text
}

var api = {
  MIN: MIN,
  HOUR: HOUR,
  DAY: DAY,
  MAX_CARDS: MAX_CARDS,
  THEMES: THEMES,
  THEME_NAMES: THEME_NAMES,
  LANGS: LANGS,
  STRINGS: STRINGS,
  langName: langName,
  t: t,
  fill: fill,
  theme: theme,
  themeName: themeName,
  themeLabel: themeLabel,
  errorText: errorText,
  parseState: parseState,
  remaining: remaining,
  level: level,
  formatDue: formatDue,
  courseById: courseById,
  courseLabel: courseLabel,
  courseCode: courseCode,
  colorFor: colorFor,
  itemsOf: itemsOf,
  moodleOf: moodleOf,
  deadlines: deadlines,
  badgeCount: badgeCount,
  openCount: openCount,
  isEmpty: isEmpty,
  cardCount: cardCount,
  summary: summary
}

// QML sees the bare globals; Node's require() gets the same surface.
if (typeof module !== "undefined" && module.exports) {
  module.exports = api
}
