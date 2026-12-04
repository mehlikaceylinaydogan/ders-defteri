// Ders Defteri — the rules every frontend shares.
//
// Pure ES5 with no QML or Node APIs, so the same file runs inside the shell's
// QML engine and under `node --test`. Anything that decides a number or a word
// lives here; the QML files only draw what this returns.

var MIN = 60000
var HOUR = 3600000
var DAY = 86400000
var MONTHS = ["Oca", "Şub", "Mar", "Nis", "May", "Haz", "Tem", "Ağu", "Eyl", "Eki", "Kas", "Ara"]
var WEEKDAYS = ["Paz", "Pzt", "Sal", "Çar", "Per", "Cum", "Cmt"]
var MAX_CARDS = 14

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
      bob: settings.bob !== false,
      scale: Math.max(0.7, Math.min(1.6, num(settings.scale, 1)))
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
      error: str(moodle.error, "")
    }
  }
}

// "2 gün kaldı", "40 dk gecikti": the biggest unit that still reads true.
function remaining(ms) {
  var late = ms < 0
  var a = Math.abs(ms)
  var big, unit
  if (a < HOUR) {
    big = Math.max(1, Math.round(a / MIN))
    unit = "dk"
  } else if (a < DAY) {
    big = Math.floor(a / HOUR)
    unit = "sa"
  } else {
    big = Math.floor(a / DAY)
    unit = "gün"
  }
  return {
    late: late,
    big: big,
    unit: unit,
    text: big + " " + unit + (late ? " gecikti" : " kaldı")
  }
}

function level(ms) {
  if (ms < DAY) return "hot"
  if (ms < 3 * DAY) return "warn"
  return ""
}

function formatDue(ms) {
  var d = new Date(num(ms, 0))
  if (!isFinite(d.getTime())) return ""
  return WEEKDAYS[d.getDay()] + " " + d.getDate() + " " + MONTHS[d.getMonth()] + ", " +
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
      done: done[str(item.uid, "")] === true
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
  var seen = {}
  for (var m = 0; m < state.moodle.items.length; m++) {
    var entry = state.moodle.items[m]
    var uid = str(entry.uid, "")
    if (uid === "" || state.moodle.done[uid] === true) continue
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
    seen[uid] = true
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
  for (var m = 0; m < md.length; m++) if (!md[m].done) open++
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
function summary(state, now) {
  var count = badgeCount(state, now)
  var next = deadlines(state, now)
  if (next.length === 0) return "Yaklaşan teslim yok"
  if (count === 0) return next[0].text + " · " + formatDue(next[0].due)
  return count + " teslim yaklaşıyor · " + next[0].text
}

var api = {
  MIN: MIN,
  HOUR: HOUR,
  DAY: DAY,
  MAX_CARDS: MAX_CARDS,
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
