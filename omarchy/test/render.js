// Offscreen render check: draws the real NotebookBody.qml (and, with --panel,
// NotebookPage.qml over a fake state) inside a throwaway Quickshell config on
// the offscreen QPA platform, grabs it, and writes preview.png. No copies of
// the QML and no mocks: this is the file the plugin loads.
//
//   node test/render.js           -> preview.png
//   node test/render.js --panel   -> preview-panel.png
//
// A grab needs one event loop turn with a real size, hence the Timer.

const fs = require("node:fs")
const os = require("node:os")
const path = require("node:path")
const { spawnSync } = require("node:child_process")

const MIN_BYTES = 4096
const QS = process.env.QS_BIN || "qs"
const OMARCHY_SHELL = process.env.OMARCHY_SHELL || "/usr/share/omarchy/shell"

const repo = path.resolve(__dirname, "..")
const panel = process.argv.includes("--panel")

function fail(message) {
  console.error("FAIL " + message)
  process.exit(1)
}

function pngSize(file) {
  const fd = fs.openSync(file, "r")
  const head = Buffer.alloc(24)
  try {
    fs.readSync(fd, head, 0, 24, 0)
  } finally {
    fs.closeSync(fd)
  }
  if (head.toString("ascii", 1, 4) !== "PNG") return null
  return { width: head.readUInt32BE(16), height: head.readUInt32BE(20) }
}

const tmp = fs.mkdtempSync(path.join(os.tmpdir(), "defter-render-"))
const shotPath = path.join(tmp, "shot.png")
const outPath = path.resolve(
  process.env.DD_OUT || path.join(repo, panel ? "preview-panel.png" : "preview.png"))
// The default preview stays the pink Turkish notebook; these let a check draw
// another theme or language without touching the file the README shows.
const FIXTURE_LANG = process.env.DD_LANG || "tr"
const FIXTURE_THEME = process.env.DD_THEME || "pembe"

function stateFixture(now) {
  const H = 3600000
  const D = 86400000
  return {
    version: 2,
    updatedAt: now,
    settings: {
      moodleUrl: "https://moodle.example/calendar/export.php", bob: true, scale: 1,
      theme: FIXTURE_THEME, lang: FIXTURE_LANG, moodleKey: ""
    },
    courses: [
      {
        id: "c1", name: "Technical Translation", code: "TR 215.01", color: "#b9557f",
        topics: [{ id: "t1", name: "Notlar", items: [
          { id: "i1", kind: "task", text: "Terim listesini bitir", due: now + 2 * D, done: false },
          { id: "i2", kind: "note", text: "Kısmi integrasyon: ∫u dv = uv − ∫v du", due: null, done: false },
          { id: "i3", kind: "task", text: "Bölüm 4 alıştırmaları", due: null, done: true }
        ] }]
      },
      {
        id: "c2", name: "Pre-Intermediate Spanish I", code: "SPA 201.01", color: "#d4789c",
        topics: [{ id: "t2", name: "Notlar", items: [
          { id: "i4", kind: "note", text: "Ser vs estar: kalıcı özellik / geçici durum", due: null, done: false }
        ] }]
      },
      {
        id: "c3", name: "Pilates I", code: "PE 151.06", color: "#f2a7c3",
        topics: [{ id: "t3", name: "Notlar", items: [] }]
      }
    ],
    moodle: {
      items: [
        { uid: "m1", title: "Essay draft", due: now + 5 * H, code: "ENGL105.02" },
        { uid: "m2", title: "Quiz: belirsiz integral", due: now + 3 * D + 4 * H, code: "SPA 201.01" },
        { uid: "m3", title: "Kompozisyon: gazel incelemesi", due: now + 9 * D, code: "TR 407.01" },
        { uid: "m4", title: "Laboratuvar raporu", due: now - 2 * H, code: "TR 215.01" },
        { uid: "m5", id: "5", title: "Terim listesi taslağı", due: now + 4 * D, code: "TR 215.01", act: true, sent: true }
      ],
      done: {},
      syncedAt: now - 7 * 60000,
      error: ""
    }
  }
}

let shell
if (!panel) {
  const bodyUrl = "file://" + path.join(repo, "NotebookBody.qml")
  const cells = [
    { scale: 1.0, badge: 0, sway: false },
    { scale: 1.0, badge: 3, sway: true },
    { scale: 1.0, badge: 12, sway: true, hovered: true },
    { scale: 0.8, badge: 2, sway: true },
    { scale: 1.3, badge: 1, sway: true }
  ]
  const loaders = cells.map((cell, i) => `
        Loader {
            x: ${20 + i * 132}
            y: 64
            width: 118
            height: 138
            source: "${bodyUrl}"
            onLoaded: {
                item.bodyScale = ${cell.scale}
                item.badge = ${cell.badge}
                item.sway = ${cell.sway}
                item.hovered = ${cell.hovered === true}
            }
        }
        Text {
            x: ${20 + i * 132}
            y: 214
            width: 118
            horizontalAlignment: Text.AlignHCenter
            text: "${cell.scale}x · ${cell.badge} yaklaşan"
            color: "#8d6b7a"
            font.family: "sans-serif"
            font.pixelSize: 12
        }`).join("\n")

  shell = `import QtQuick
import Quickshell

ShellRoot {
    Window {
        id: win
        width: 700
        height: 252
        visible: true
        color: "#fdeef4"

        Text {
            x: 0
            y: 20
            width: parent.width
            horizontalAlignment: Text.AlignHCenter
            text: "ders defteri \\u00b7 notebook"
            color: "#b9557f"
            font.family: "sans-serif"
            font.pixelSize: 13
            font.letterSpacing: 2
        }
${loaders}

        Timer {
            interval: 600
            running: true
            onTriggered: win.contentItem.grabToImage(function (res) {
                console.log("SAVED", res.saveToFile("${shotPath}"))
                Qt.quit()
            })
        }
    }
}
`
} else {
  // The panel content is a shell component: qs.Commons and qs.Ui have to
  // resolve, so the throwaway config borrows the installed shell modules.
  const links = ["Commons", "Ui", "plugins"]
  for (const link of links) {
    const from = path.join(OMARCHY_SHELL, link)
    if (fs.existsSync(from)) fs.symlinkSync(from, path.join(tmp, link), "dir")
  }
  const pageUrl = "file://" + path.join(repo, "NotebookPage.qml")
  const fixture = JSON.stringify(stateFixture(Date.now()))
  const views = [
    { width: 420, view: "home", courseId: "", label: "home" },
    { width: 380, view: "course", courseId: "c1", label: "course" },
    { width: 380, view: "settings", courseId: "", label: "settings" }
  ]
  shell = `import QtQuick
import Quickshell

ShellRoot {
    Window {
        id: win
        width: 1300
        height: 780
        visible: true
        color: "#fdeef4"

        // Three widths and three views of the same page: the responsive proof.
        Row {
            anchors.fill: parent
            anchors.margins: 16
            spacing: 16

            Repeater {
                model: ${JSON.stringify(views)}
                delegate: Rectangle {
                    width: modelData.width
                    height: parent.height
                    radius: 22
                    color: "#fffafc"
                    border.color: "#f7c6d9"
                    border.width: 3

                    Loader {
                        id: pageLoader
                        anchors.fill: parent
                        source: "${pageUrl}"
                        onStatusChanged: if (status === Loader.Error) console.log("PAGE ERROR", pageLoader.errorString)
                        onLoaded: {
                            item.state = ${fixture}
                            item.nowMs = Date.now()
                            item.view = modelData.view
                            item.courseId = modelData.courseId
                        }
                    }

                    Text {
                        anchors.bottom: parent.top
                        anchors.bottomMargin: 2
                        anchors.left: parent.left
                        text: modelData.label + " \u00b7 " + modelData.width
                        color: "#b9557f"
                        font.pixelSize: 11
                        font.letterSpacing: 1
                    }
                }
            }
        }

        Timer {
            interval: 2000
            running: true
            onTriggered: win.contentItem.grabToImage(function (res) {
                console.log("SAVED", res.saveToFile("${shotPath}"))
                Qt.quit()
            })
        }
    }
}
`
}

fs.writeFileSync(path.join(tmp, "shell.qml"), shell)

const env = Object.assign({}, process.env, {
  QT_QPA_PLATFORM: "offscreen",
  QSG_RHI_BACKEND: "software",
  XDG_CONFIG_HOME: tmp,
  QT_LOGGING_RULES: "qt.qml.binding.removal.info=false"
})
if (!env.XDG_RUNTIME_DIR) env.XDG_RUNTIME_DIR = tmp

const run = spawnSync(QS, ["--no-color", "-p", tmp], { env, encoding: "utf8", timeout: 90000 })
const output = (run.stdout || "") + (run.stderr || "")
console.log(output.trim())

if (run.error) fail("could not run " + QS + ": " + run.error.message)
if (run.status !== 0) fail(QS + " exited " + run.status)
if (!/SAVED\s+true/.test(output)) fail("grabToImage did not report SAVED true")
if (!fs.existsSync(shotPath)) fail("no PNG at " + shotPath)

const dims = pngSize(shotPath)
if (!dims) fail("not a PNG")
if (fs.statSync(shotPath).size < MIN_BYTES) fail("PNG is suspiciously small")
if (dims.width < 200 || dims.height < 150) fail("PNG is " + dims.width + "x" + dims.height)

fs.copyFileSync(shotPath, outPath)
console.log("WROTE", outPath, dims.width + "x" + dims.height)
