// The notebook window. Everything she can change goes through core/dd.py, so
// the same state file can be read by the macOS and Windows builds later; this
// file only reads the JSON and asks the CLI to write it.
import QtQuick
import Quickshell
import Quickshell.Io
import qs.Commons
import qs.Ui
import "Model.js" as Model

Panel {
  id: root
  moduleName: "semihmutlu.ders-defteri"
  ipcTarget: "semihmutlu.ders-defteri.panel"

  property var anchorItem: null
  property var hostWidget: null
  readonly property var barIdentity: hostWidget || root
  readonly property string home: Quickshell.env("HOME") || ""
  readonly property string cli: String(Qt.resolvedUrl("dd.py")).replace(/^file:\/\//, "")

  property string statePath: ""
  property string stateText: ""
  property string busy: ""      // "" | "sync" | "save" | "edit"
  property string message: ""
  property string view: "home"  // home | course | settings
  property string courseId: ""
  property double nowMs: Date.now()

  property var book: Model.parseState(parse(stateText))
  readonly property string lang: book.settings.lang
  readonly property var texts: Model.t(lang)

  function parse(raw) {
    var text = String(raw || "").replace(/^\s+|\s+$/g, "")
    if (text === "") return ({})
    try {
      var value = JSON.parse(text)
      return value && typeof value === "object" ? value : ({})
    } catch (e) {
      return ({})
    }
  }

  function close() {
    controller.hide()
  }

  // ------------------------------------------------------------ the CLI
  Process {
    id: pathProcess
    command: ["python3", root.cli, "path"]
    stdout: StdioCollector {
      onStreamFinished: {
        var value = String(text || "").replace(/\s+$/, "")
        if (value !== "") root.statePath = value
        stateFile.reload()
      }
    }
  }

  Process {
    id: action
    stdout: StdioCollector {
      id: actionOut
      onStreamFinished: root.readResult(text)
    }
    onExited: {
      root.busy = ""
      syncGuard.stop()
      stateFile.reload()
    }
  }

  // Arguments stay an array: no shell, no quoting, no surprises from a course
  // name that happens to contain a quote or a semicolon.
  property var pendingArgs: []

  function run(args, note) {
    pendingArgs = args
    if (note !== "") root.message = note
    action.command = ["python3", root.cli].concat(args)
    action.running = true
  }

  function readResult(raw) {
    var result = parse(raw)
    if (result.error) root.message = Model.errorText(result.error, root.lang)
    else if (result.ok === false) root.message = root.texts.retry
    else root.message = ""
  }

  FileView {
    id: stateFile
    path: root.statePath
    watchChanges: true
    printErrors: false
    onLoaded: root.stateText = text()
    onFileChanged: reload()
    onLoadFailed: root.stateText = ""
  }

  // The cards count down; a slow tick keeps the numbers honest without waking
  // the shell for every second.
  Timer {
    interval: 30000
    running: true
    repeat: true
    triggeredOnStart: true
    onTriggered: root.nowMs = Date.now()
  }

  // A sync that hangs must not leave the panel saying "eşitleniyor…" forever.
  Timer {
    id: syncGuard
    interval: 25000
    onTriggered: {
      root.busy = ""
      root.message = root.texts.syncTimeout
    }
  }

  Component.onCompleted: pathProcess.running = true

  // ------------------------------------------------------------- content
  KeyboardPanel {
    id: keyboardPanel
    anchorItem: root.anchorItem
    owner: root.barIdentity
    bar: root.bar
    open: root.opened
    centerOnBar: false
    focusTarget: keyCatcher
    contentWidth: keyboardPanel.fittedContentWidth(Style.space(400))
        // Never a sliver: before the page has measured itself, open at a
    // readable size.
    contentHeight: keyboardPanel.fittedContentHeight(Math.max(Style.space(240), page.implicitHeight))

    PanelKeyCatcher {
      id: keyCatcher
      anchors.fill: parent
      onCloseRequested: root.close()

      NotebookPage {
        id: page
        anchors.fill: parent
        state: root.book
        nowMs: root.nowMs
        busy: root.busy
        message: root.message
        view: root.view
        courseId: root.courseId

        onOpenCourse: function(id) {
          root.courseId = id
          root.view = "course"
        }
        onGoHome: {
          root.view = "home"
          root.courseId = ""
        }
        onGoSettings: root.view = "settings"
        onClosePanel: root.close()

        onToggleMoodle: function(uid) {
          root.run(["md", "toggle", "--uid", uid], "")
        }

        onAddItem: function(course, kind, text) {
          root.run(["item", "add", "--course", course, "--kind", kind, "--text", text], "")
        }

        onToggleItem: function(course, itemId) {
          root.run(["item", "toggle", "--course", course, "--item", itemId], "")
        }

        onDeleteItem: function(course, itemId) {
          root.run(["item", "delete", "--course", course, "--item", itemId], "")
        }

        onAddCourse: function(name) {
          root.run(["course", "add", "--name", name], "")
        }

        onDeleteCourse: function(id) {
          root.view = "home"
          root.courseId = ""
          root.run(["course", "remove", "--id", id], "")
        }

        onSaveMoodle: function(url) {
          root.busy = "save"
          root.run(["set", "moodleUrl", String(url || "").replace(/\s+/g, "")], "")
        }

        onSaveKey: function(key) {
          root.busy = "save"
          root.run(["set", "moodleKey", String(key || "")], "")
        }

        onSetTheme: function(name) {
          root.run(["set", "theme", name], "")
        }

        onSetLang: function(name) {
          root.run(["set", "lang", name], "")
        }

        onSync: {
          root.busy = "sync"
          root.message = ""
          syncGuard.restart()
          root.run(["sync"], "")
        }

        onSetBob: function(on) {
          root.run(["set", "bob", on ? "true" : "false"], "")
        }
      }
    }
  }
}
