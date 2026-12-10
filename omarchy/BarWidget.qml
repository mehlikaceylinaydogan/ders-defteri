// The bar face: a thumbnail of the notebook and how many deadlines are close.
// Clicking opens the notebook. State is the same JSON file the CLI writes, so
// a missing or half-written file just means an empty notebook, never an error.
import QtQuick
import Quickshell
import Quickshell.Io
import qs.Commons
import qs.Commons as Commons
import qs.Ui
import "Model.js" as Model

BarWidget {
  id: root
  moduleName: "semihmutlu.ders-defteri"

  property string statePath: ""
  property string stateText: ""
  property double nowMs: Date.now()
  property bool hovered: false

  // dd.py owns where the state lives; ask it once instead of guessing.
  readonly property string cli: String(Qt.resolvedUrl("dd.py")).replace(/^file:\/\//, "")

  readonly property var book: Model.parseState(parse(stateText))
  readonly property var strings: Model.t(book.settings.lang)
  readonly property var pal: Model.theme(book.settings.theme)
  readonly property var deadlines: Model.deadlines(book, nowMs)
  readonly property int badge: Model.badgeCount(book, nowMs)

  readonly property color ink: bar ? bar.barForeground : Commons.Color.foreground
  readonly property real notebookHeight: Math.max(Style.space(14), (bar ? bar.barSize : Style.bar.sizeHorizontal) * 0.82)
  // NotebookBody draws at 130 units tall; the bar wants it small and exact.
  readonly property real bodyScale: notebookHeight / 130

  readonly property string tooltipText: {
    if (deadlines.length === 0) return root.strings.barNone
    var first = deadlines[0]
    var left = Model.remaining(first.ms, book.settings.lang)
    return Model.fill(root.strings.barMany, [badge, first.text, left.big + " " + left.unit])
  }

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

  implicitWidth: row.width
  implicitHeight: row.height

  FileView {
    id: stateFile
    path: root.statePath
    watchChanges: true
    printErrors: false
    onLoaded: root.stateText = text()
    onFileChanged: reload()
    onLoadFailed: root.stateText = ""
  }

  Timer {
    interval: 30000
    running: true
    repeat: true
    triggeredOnStart: true
    onTriggered: root.nowMs = Date.now()
  }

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

  Component.onCompleted: pathProcess.running = true

  // ------------------------------------------------------------- panel hook
  readonly property bool opened: panelLoader.item ? panelLoader.item.opened === true : false

  function injectPanel() {
    var target = panelLoader.item
    if (!target) return
    if ("bar" in target) target.bar = root.bar
    if ("settings" in target) target.settings = root.settings
    if ("anchorItem" in target) target.anchorItem = notebook
    if ("hostWidget" in target) target.hostWidget = root
  }

  function open() {
    if (panelLoader.item) panelLoader.item.open()
  }
  function close() {
    if (panelLoader.item) panelLoader.item.close()
  }
  function togglePanel() {
    if (panelLoader.item) panelLoader.item.toggle()
  }
  readonly property bool popoutSwitchClosing: panelLoader.item ? panelLoader.item.popoutSwitchClosing === true : false
  function closeForPopoutSwitch() {
    if (panelLoader.item) panelLoader.item.closeForPopoutSwitch()
  }

  onBarChanged: injectPanel()
  onSettingsChanged: injectPanel()

  Loader {
    id: panelLoader
    active: true
    source: Qt.resolvedUrl("Panel.qml")
    // The panel owns its own layer-shell window; hiding this item stops that
    // window from ever mapping on this shell build.
    visible: true
    onLoaded: {
      root.injectPanel()
      Qt.callLater(root.injectPanel)
    }
  }

  Item {
    id: row
    width: notebook.width + Style.space(6)
    height: root.notebookHeight

    Loader {
      id: notebook
      anchors.centerIn: parent
      width: root.notebookHeight * 110 / 130
      height: root.notebookHeight
      source: Qt.resolvedUrl("NotebookBody.qml")
      onLoaded: {
        item.bodyScale = root.bodyScale
        item.badge = root.badge
        item.sway = true
        item.coverColor = Qt.binding(function() { return root.pal.cover })
        item.backColor = Qt.binding(function() { return root.pal.back })
        item.heartColor = Qt.binding(function() { return root.pal.pink2 })
        item.badgeColor = Qt.binding(function() { return root.pal.red })
        item.shadowColor = Qt.binding(function() { return root.pal.berry })
        // A live binding, so the notebook wiggles while the pointer is on it.
        item.hovered = Qt.binding(function() { return root.hovered })
      }
    }

    MouseArea {
      anchors.fill: parent
      hoverEnabled: true
      cursorShape: Qt.PointingHandCursor
      onEntered: root.hovered = true
      onExited: root.hovered = false
      onClicked: root.togglePanel()
    }
  }
}
