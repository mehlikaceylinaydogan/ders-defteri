// Model.js contract. Run: node --test omarchy/test/model.test.js

const assert = require("node:assert/strict")
const { test } = require("node:test")

const Model = require("../Model.js")

const NOW = new Date("2026-12-05T12:00:00").getTime()
const H = Model.HOUR
const D = Model.DAY

function state(overrides) {
  return Model.parseState(Object.assign({
    version: 2,
    settings: { moodleUrl: "", bob: true, scale: 1 },
    courses: [{
      id: "c1", name: "Technical Translation", code: "TR 215.01", color: "#b9557f",
      topics: [{ id: "t1", name: "Notlar", items: [] }]
    }],
    moodle: { items: [], done: {}, syncedAt: 0, error: "" }
  }, overrides || {}))
}

test("remaining picks the biggest honest unit", () => {
  assert.equal(Model.remaining(40 * 60000).text, "40 dk kaldı")
  assert.equal(Model.remaining(2 * H + 5 * 60000).text, "2 sa kaldı")
  assert.equal(Model.remaining(2 * D + 4 * H).text, "2 gün kaldı")
  assert.equal(Model.remaining(-3 * H).text, "3 sa gecikti")
  assert.equal(Model.remaining(-30 * 60000).late, true)
})

test("a deadline under a minute still says one minute, never zero", () => {
  assert.equal(Model.remaining(0).big, 1)
  assert.equal(Model.remaining(5000).big, 1)
})

test("level colours only the next three days", () => {
  assert.equal(Model.level(2 * H), "hot")
  assert.equal(Model.level(2 * D), "warn")
  assert.equal(Model.level(9 * D), "")
})

test("deadlines merge Moodle and own tasks, nearest first", () => {
  const s = state({
    courses: [{
      id: "c1", name: "Technical Translation", code: "TR 215.01", color: "#b9557f",
      topics: [{ id: "t1", name: "Notlar", items: [
        { id: "i1", kind: "task", text: "Kendi görevim", due: NOW + 5 * D, done: false },
        { id: "i2", kind: "note", text: "Sadece not", due: null, done: false },
        { id: "i3", kind: "task", text: "Bitmiş", due: NOW + D, done: true }
      ] }]
    }],
    moodle: {
      items: [
        { uid: "m1", title: "Moodle ödevi", due: NOW + 3 * H, code: "TR 215.01" },
        { uid: "m2", title: "Eski", due: NOW - 20 * D, code: "TR 215.01" }
      ],
      done: {},
      syncedAt: 0,
      error: ""
    }
  })
  const list = Model.deadlines(s, NOW)
  assert.deepEqual(list.map((entry) => entry.text), ["Moodle ödevi", "Kendi görevim"])
  assert.equal(list[0].code, "TR 215.01")
  assert.equal(list[0].kind, "moodle")
  assert.equal(list[1].kind, "own")
})

test("done Moodle items and past ones stay out of the strip", () => {
  const s = state({
    moodle: {
      items: [
        { uid: "m1", title: "Tamam", due: NOW + H, code: "TR 215.01" },
        { uid: "m2", title: "Yakın", due: NOW + H, code: "TR 215.01" }
      ],
      done: { m1: true }, syncedAt: 0, error: ""
    }
  })
  assert.deepEqual(Model.deadlines(s, NOW).map((entry) => entry.text), ["Yakın"])
})

test("badge counts only what is inside three days", () => {
  const s = state({
    moodle: {
      items: [
        { uid: "a", title: "1", due: NOW + H, code: "TR 215.01" },
        { uid: "b", title: "2", due: NOW + 2 * D, code: "TR 215.01" },
        { uid: "c", title: "3", due: NOW + 6 * D, code: "TR 215.01" }
      ],
      done: {}, syncedAt: 0, error: ""
    }
  })
  assert.equal(Model.badgeCount(s, NOW), 2)
})

test("parseState survives a hand-edited file", () => {
  assert.equal(Model.parseState("{oops").courses.length, 0)
  assert.equal(Model.parseState("null").settings.scale, 1)
  const weird = Model.parseState({ courses: [null, {}, { id: "x" }], settings: { scale: "99" }, moodle: { items: [{ due: "nope" }] } })
  assert.equal(weird.courses.length, 2)
  assert.equal(weird.settings.scale, 1.6)
  assert.equal(weird.moodle.items.length, 0)
  assert.equal(Model.parseState({ settings: { bob: false } }).settings.bob, false)
})

test("a course with no items reports zero and an empty notebook reports empty", () => {
  const s = state()
  assert.equal(Model.openCount(s, s.courses[0], NOW), 0)
  assert.equal(Model.isEmpty(s), true)
  assert.equal(Model.isEmpty(state({ moodle: { items: [{ uid: "x", title: "t", due: NOW, code: "TR 215.01" }], done: {}, syncedAt: 0, error: "" } })), false)
})

test("formatDue is Turkish and pads the clock", () => {
  const ms = new Date("2026-12-06T09:05:00").getTime()
  assert.equal(Model.formatDue(ms), "Paz 6 Ara, 09:05")
})

test("summary names the next deadline or says there is none", () => {
  assert.equal(Model.summary(state(), NOW), "Yaklaşan teslim yok")
  const s = state({
    moodle: {
      items: [{ uid: "a", title: "Essay", due: NOW + 5 * H, code: "TR 215.01" }],
      done: {}, syncedAt: 0, error: ""
    }
  })
  assert.match(Model.summary(s, NOW), /^1 teslim yaklaşıyor · Essay/)
})

test("cards never exceed the strip budget", () => {
  assert.equal(Model.cardCount(new Array(40)), Model.MAX_CARDS)
  assert.equal(Model.cardCount([]), 0)
})

test("handed-in homework leaves the strip, the badge and the count", () => {
  const s = state({
    settings: { moodleUrl: "", bob: true, scale: 1, moodleKey: "k" },
    moodle: {
      items: [
        { uid: "m1", id: "1", title: "Teslim edilen", due: NOW + H, code: "TR 215.01", sent: true },
        { uid: "m2", id: "2", title: "Bekleyen", due: NOW + H, code: "TR 215.01", sent: false }
      ],
      done: {}, syncedAt: 0, error: ""
    }
  })
  assert.deepEqual(Model.deadlines(s, NOW).map((entry) => entry.text), ["Bekleyen"])
  assert.equal(Model.badgeCount(s, NOW), 1)
  assert.equal(Model.openCount(s, s.courses[0], NOW), 1)
  // The course page still shows it, marked as handed in.
  const rows = Model.moodleOf(s, s.courses[0], NOW)
  assert.deepEqual(rows.map((row) => [row.title, row.sent]), [["Teslim edilen", true], ["Bekleyen", false]])
})

test("a theme name that means nothing falls back to pink", () => {
  assert.equal(Model.themeName("lila"), "lila")
  assert.equal(Model.themeName("turkuaz"), "pembe")
  assert.equal(Model.themeName(undefined), "pembe")
  assert.equal(Model.theme("mavi").berry, "#4a78b2")
  assert.equal(Model.themeLabel("sari", "en"), "Yellow")
  assert.equal(Model.themeLabel("sari", "tr"), "Sarı")
  assert.equal(Model.THEME_NAMES.length, 5)
})

test("the same rules speak English when asked", () => {
  assert.equal(Model.remaining(40 * 60000, "en").text, "40 min left")
  assert.equal(Model.remaining(2 * D + 4 * H, "en").text, "2 d left")
  assert.equal(Model.remaining(-3 * H, "en").text, "3 h overdue")
  assert.equal(Model.formatDue(new Date("2026-12-06T09:05:00").getTime(), "en"), "Sun 6 Dec, 09:05")
  assert.equal(Model.summary(state(), NOW, "en"), "Nothing due soon")
  assert.equal(Model.summary(state(), NOW), "Yaklaşan teslim yok")
  assert.equal(Model.t("en").title, "My notebook")
  assert.equal(Model.t("xx").title, "Defterim")
})

test("Moodle errors are codes the frontend words itself", () => {
  assert.match(Model.errorText("oldLink", "tr"), /giriş sayfası/)
  assert.match(Model.errorText("oldLink", "en"), /login page/)
  assert.equal(Model.errorText("", "en"), "")
  assert.equal(Model.errorText("tanimsiz", "en"), "tanimsiz")
  assert.equal(Model.fill("Moodle %1 · %2", [3, "x"]), "Moodle 3 · x")
})

test("parseState keeps the new settings and the timeline fields", () => {
  const s = Model.parseState({
    settings: { theme: "yesil", lang: "en", moodleKey: "abc" },
    moodle: { act: ["1", "2"], actFrom: 5, actTo: 9, seen: { "1": 7 }, keyError: "" }
  })
  assert.equal(s.settings.theme, "yesil")
  assert.equal(s.settings.lang, "en")
  assert.equal(s.settings.moodleKey, "abc")
  assert.deepEqual(s.moodle.act, ["1", "2"])
  assert.equal(s.moodle.actTo, 9)
  assert.equal(s.moodle.seen["1"], 7)
  const broken = Model.parseState({ settings: { theme: 9, lang: "de" }, moodle: { act: "x" } })
  assert.equal(broken.settings.theme, "pembe")
  assert.equal(broken.settings.lang, "tr")
  assert.equal(broken.moodle.act, null)
})
