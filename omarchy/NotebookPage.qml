// The open notebook: what is due, her courses, one course's page, settings.
//
// Presentation only. The Panel that hosts this owns the state file and the
// dd.py process; this file renders what it is given and emits what she asks
// for, so the render harness can draw it with a fake state and no shell.
import QtQuick
import QtQuick.Controls
import qs.Commons
import qs.Commons as Commons
import qs.Ui
import "Model.js" as Model

Item {
  id: root

  property var state: ({})
  property double nowMs: Date.now()
  property string busy: ""          // "" | "sync" | "save" | "add"
  property string message: ""       // one line under the header, already local
  property string view: "home"      // home | course | settings
  property string courseId: ""
  property string draft: ""
  property string newCourse: ""
  property bool addingCourse: false
  property string itemKind: "note"  // what the quick-add row creates

  signal openCourse(string id)
  signal goHome()
  signal goSettings()
  signal toggleMoodle(string uid)
  signal addItem(string courseId, string kind, string text)
  signal toggleItem(string courseId, string itemId)
  signal deleteItem(string courseId, string itemId)
  signal addCourse(string name)
  signal saveMoodle(string url)
  signal sync()
  signal setBob(bool on)
  signal closePanel()

  readonly property var book: Model.parseState(root.state)
  readonly property var deadlines: Model.deadlines(book, nowMs)
  readonly property var currentCourse: Model.courseById(book, courseId)
  readonly property var currentMoodle: Model.moodleOf(book, currentCourse, nowMs)
  readonly property var currentItems: Model.itemsOf(currentCourse)
  // Bindings run even while the course page is hidden, so every read of the
  // open course goes through this empty stand-in instead of null.
  readonly property var course: currentCourse !== null ? currentCourse
    : ({ id: "", name: "", code: "", color: "", topics: [] })

  readonly property color ink: Commons.Color.popups.text
  readonly property color dim: Util.alpha(Commons.Color.popups.text, 0.55)
  readonly property color line: Util.alpha(Commons.Color.popups.text, 0.14)
  readonly property color soft: Util.alpha("#e58fb1", 0.12)
  readonly property color pink: "#f7c6d9"
  readonly property color pink2: "#e58fb1"
  readonly property color berry: "#b9557f"
  readonly property color hot: Commons.Color.urgent
  readonly property string family: Style.font.family
  readonly property int pad: Style.spacing.xl
  readonly property int gap: Style.spacing.md

  // Cards share the strip: three visible at 420, two at 320, never a sliver.
  readonly property real cardWidth: Math.max(Style.space(104), Math.min(Style.space(148),
    (width - pad * 2 - gap * 2) / 2.7))

  implicitHeight: content.implicitHeight

  function syncLine() {
    if (busy === "sync") return "Moodle eşitleniyor…"
    if (book.moodle.error !== "") return book.moodle.error
    if (book.moodle.syncedAt > 0) {
      var minutes = Math.round((nowMs - book.moodle.syncedAt) / 60000)
      if (minutes < 1) return "Moodle az önce güncellendi"
      if (minutes < 60) return "Moodle " + minutes + " dk önce güncellendi"
      return "Moodle " + Model.formatDue(book.moodle.syncedAt) + " güncellendi"
    }
    return "Moodle henüz eşitlenmedi"
  }

  Flickable {
    id: scroll
    anchors.fill: parent
    // The panel host gives the page a bare rectangle; breathing room is ours.
    anchors.leftMargin: root.pad
    anchors.rightMargin: root.pad
    anchors.topMargin: Style.space(12)
    anchors.bottomMargin: Style.space(8)
    contentWidth: width
    contentHeight: content.implicitHeight
    clip: true
    boundsBehavior: Flickable.StopAtBounds
    interactive: contentHeight > height
    ScrollBar.vertical: ScrollBar { policy: ScrollBar.AsNeeded }

    Column {
      id: content
      width: scroll.width
      spacing: gap

      // ------------------------------------------------------------- header
      Row {
        width: parent.width
        spacing: gap

        NotebookBody {
          id: crest
          bodyScale: 0.4
          sway: false
          badge: 0
          anchors.verticalCenter: parent.verticalCenter
        }

        Column {
          width: parent.width - crest.width - gap - buttons.width - gap
          spacing: Style.space(2)
          anchors.verticalCenter: parent.verticalCenter

          Text {
            width: parent.width
            textFormat: Text.PlainText
            text: "Defterim"
            color: root.berry
            font.family: root.family
            font.pixelSize: Style.font.heading
            font.bold: true
            elide: Text.ElideRight
          }

          Text {
            width: parent.width
            textFormat: Text.PlainText
            text: root.message !== "" ? root.message : root.syncLine()
            color: root.dim
            font.family: root.family
            font.pixelSize: Style.font.bodySmall
            elide: Text.ElideRight
          }
        }

        Row {
          id: buttons
          spacing: Style.spacing.xs
          anchors.verticalCenter: parent.verticalCenter

          Button {
            visible: root.view !== "home"
            text: "Geri"
            fontSize: Style.font.bodySmall
            onClicked: root.goHome()
          }
          Button {
            visible: root.view !== "settings"
            text: "Ayarlar"
            fontSize: Style.font.bodySmall
            onClicked: root.goSettings()
          }
          Button {
            text: "Kapat"
            fontSize: Style.font.bodySmall
            onClicked: root.closePanel()
          }
        }
      }

      Rectangle {
        width: parent.width
        height: 1
        color: root.line
      }

      // --------------------------------------------------------------- home
      Column {
        width: parent.width
        spacing: root.gap
        visible: root.view === "home"

        Rectangle {
          width: parent.width
          visible: root.book.settings.moodleUrl === ""
          radius: Style.space(12)
          color: root.soft
          border.color: root.pink
          border.width: 2
          implicitHeight: banner.implicitHeight + Style.space(20)

          Row {
            id: banner
            anchors.centerIn: parent
            width: parent.width - Style.space(24)
            spacing: Style.spacing.md

            Text {
              width: parent.width - connectButton.width - Style.spacing.md
              textFormat: Text.PlainText
              text: "Moodle ödevlerin buraya gelsin mi?"
              wrapMode: Text.WordWrap
              color: root.ink
              font.family: root.family
              font.pixelSize: Style.font.body
            }

            Button {
              id: connectButton
              text: "Bağla"
              fontSize: Style.font.bodySmall
              onClicked: root.goSettings()
            }
          }
        }

        Text {
          width: parent.width
          textFormat: Text.PlainText
          text: {
            var late = 0
            for (var i = 0; i < root.deadlines.length; i++) if (root.deadlines[i].ms < 0) late++
            return "Yaklaşan" + (late > 0 ? " · " + late + " gecikmiş" : "")
          }
          color: root.dim
          font.family: root.family
          font.pixelSize: Style.font.bodySmall
          font.bold: true
          font.letterSpacing: 1
        }

        // Countdown cards, the skin's one moving part. Gone entirely when
        // there is nothing to count down to.
        Flickable {
          width: parent.width
          visible: root.deadlines.length > 0
          height: visible ? Math.round(root.cardWidth * 0.82) : 0
          contentWidth: strip.width
          contentHeight: height
          clip: true
          flickableDirection: Flickable.HorizontalFlick
          boundsBehavior: Flickable.StopAtBounds

          Row {
            id: strip
            height: parent.height
            spacing: Style.space(8)

            Repeater {
              model: Model.cardCount(root.deadlines)

              Rectangle {
                id: card
                readonly property var entry: root.deadlines[index]
                readonly property var time: Model.remaining(entry.ms)

                width: root.cardWidth
                height: strip.height
                radius: Style.space(14)
                color: entry.ms < 0 ? Util.alpha(root.berry, 0.14) : (entry.ms < Model.DAY ? root.soft : "transparent")
                border.color: entry.ms < 0 ? root.berry : root.line
                border.width: entry.ms < 3 * Model.DAY ? 2 : 1

                Column {
                  anchors.fill: parent
                  anchors.margins: Style.space(10)
                  spacing: Style.space(3)

                  Row {
                    spacing: Style.space(3)
                    Text {
                      textFormat: Text.PlainText
                      text: String(card.time.big)
                      color: parent.parent.parent.entry.ms < 0 ? root.hot : root.berry
                      font.family: root.family
                      font.pixelSize: Style.font.display
                      font.bold: true
                    }
                    Text {
                      textFormat: Text.PlainText
                      text: card.time.unit
                      color: root.dim
                      font.family: root.family
                      font.pixelSize: Style.font.bodySmall
                      anchors.bottom: parent.bottom
                      anchors.bottomMargin: Style.space(4)
                    }
                  }

                  Text {
                    width: parent.width
                    textFormat: Text.PlainText
                    text: card.entry.text
                    color: root.ink
                    font.family: root.family
                    font.pixelSize: Style.font.bodySmall
                    font.bold: true
                    elide: Text.ElideRight
                    maximumLineCount: 2
                    wrapMode: Text.Wrap
                  }

                  Item { width: 1; height: 1 }

                  Text {
                    width: parent.width
                    textFormat: Text.PlainText
                    text: card.entry.code
                    color: root.berry
                    font.family: root.family
                    font.pixelSize: Style.font.caption
                    font.bold: true
                    elide: Text.ElideRight
                  }
                }

                MouseArea {
                  anchors.fill: parent
                  cursorShape: Qt.PointingHandCursor
                  onClicked: {
                    if (entry.courseId === "") return
                    root.openCourse(entry.courseId)
                  }
                }
              }
            }
          }
        }

        Text {
          width: parent.width
          visible: root.deadlines.length === 0
          textFormat: Text.PlainText
          text: "Yaklaşan teslim yok. Bir derse gir, not ya da görev ekle."
          color: root.dim
          font.family: root.family
          font.pixelSize: Style.font.body
          wrapMode: Text.WordWrap
        }

        Text {
          width: parent.width
          textFormat: Text.PlainText
          text: "Derslerim"
          color: root.dim
          font.family: root.family
          font.pixelSize: Style.font.bodySmall
          font.bold: true
          font.letterSpacing: 1
        }

        Column {
          width: parent.width
          spacing: 0

          Repeater {
            model: root.book.courses

            Item {
              required property var modelData
              width: content.width
              height: Math.round(Style.font.body * 2.6)

              readonly property int open: Model.openCount(root.book, modelData, root.nowMs)

              Rectangle {
                anchors.fill: parent
                color: courseMouse.containsMouse ? root.soft : "transparent"
                radius: Style.space(8)
              }

              Rectangle {
                id: dot
                x: Style.space(6)
                width: Style.space(10)
                height: Style.space(10)
                radius: width / 2
                color: Model.colorFor(modelData, root.pink2)
                anchors.verticalCenter: parent.verticalCenter
              }

              Text {
                id: codeText
                anchors.left: dot.right
                anchors.leftMargin: Style.spacing.controlGap
                anchors.verticalCenter: parent.verticalCenter
                textFormat: Text.PlainText
                text: Model.courseCode(modelData)
                color: root.berry
                font.family: root.family
                font.pixelSize: Style.font.bodySmall
                font.bold: true
                visible: text !== ""
              }

              Text {
                anchors.left: codeText.visible ? codeText.right : dot.right
                anchors.leftMargin: codeText.visible ? Style.spacing.controlGap : Style.spacing.controlGap
                anchors.right: countText.left
                anchors.rightMargin: Style.spacing.controlGap
                anchors.verticalCenter: parent.verticalCenter
                textFormat: Text.PlainText
                text: modelData.name
                color: root.ink
                font.family: root.family
                font.pixelSize: Style.font.body
                font.bold: true
                elide: Text.ElideRight
              }

              Text {
                id: countText
                anchors.right: parent.right
                anchors.rightMargin: Style.space(8)
                anchors.verticalCenter: parent.verticalCenter
                textFormat: Text.PlainText
                text: parent.open > 0 ? String(parent.open) : ""
                color: root.berry
                font.family: root.family
                font.pixelSize: Style.font.bodySmall
                font.bold: true
              }

              MouseArea {
                id: courseMouse
                anchors.fill: parent
                hoverEnabled: true
                cursorShape: Qt.PointingHandCursor
                onClicked: root.openCourse(modelData.id)
              }
            }
          }
        }

        Row {
          id: courseRow
          spacing: Style.spacing.controlGap

          Button {
            id: courseButton
            text: root.addingCourse ? "Vazgeç" : "+ Ders ekle"
            bordered: true
            fontSize: Style.font.bodySmall
            onClicked: {
              root.addingCourse = !root.addingCourse
              root.newCourse = ""
            }
          }

          TextField {
            id: courseField
            width: Math.max(Style.space(140), content.width - courseButton.width - Style.space(70) - Style.spacing.controlGap * 2)
            visible: root.addingCourse
            placeholderText: "Ders adı"
            text: root.newCourse
            onTextChanged: root.newCourse = text
            onAccepted: root.submitCourse()
            Keys.onEscapePressed: {
              root.addingCourse = false
              root.newCourse = ""
            }
            Connections {
              target: root
              function onAddingCourseChanged() {
                if (root.addingCourse) courseField.forceActiveFocus()
              }
            }
          }

          Button {
            visible: root.addingCourse
            text: "Ekle"
            fontSize: Style.font.bodySmall
            onClicked: root.submitCourse()
          }
        }
      }

      // ------------------------------------------------------------- course
      Column {
        width: parent.width
        spacing: root.gap
        visible: root.view === "course" && root.currentCourse !== null

        Row {
          width: parent.width
          spacing: Style.spacing.controlGap

          Rectangle {
            id: courseChip
            radius: Style.space(20)
            color: root.soft
            border.color: root.line
            border.width: 1
            implicitWidth: codeLabel.implicitWidth + Style.space(16)
            implicitHeight: codeLabel.implicitHeight + Style.space(6)

            Text {
              id: codeLabel
              anchors.centerIn: parent
              textFormat: Text.PlainText
              text: Model.courseCode(root.course)
              color: root.berry
              font.family: root.family
              font.pixelSize: Style.font.caption
              font.bold: true
            }
          }

          Text {
            width: parent.width - courseChip.width - Style.spacing.controlGap
            anchors.verticalCenter: parent.verticalCenter
            textFormat: Text.PlainText
            text: root.course.name
            color: root.ink
            font.family: root.family
            font.pixelSize: Style.font.title
            font.bold: true
            elide: Text.ElideRight
          }
        }

        // Moodle's own deadlines for this course.
        Column {
          width: parent.width
          spacing: Style.spacing.xxs
          visible: root.currentMoodle.length > 0

          Text {
            width: parent.width
            textFormat: Text.PlainText
            text: "Moodle"
            color: root.dim
            font.family: root.family
            font.pixelSize: Style.font.caption
            font.bold: true
            font.letterSpacing: 1
          }

          Repeater {
            model: root.currentMoodle

            Item {
              required property var modelData
              width: content.width
              height: Math.round(Style.font.body * 2.4)

              Row {
                anchors.fill: parent
                spacing: Style.spacing.controlGap

                Rectangle {
                  width: Style.space(16)
                  height: width
                  radius: Style.space(4)
                  anchors.verticalCenter: parent.verticalCenter
                  color: modelData.done ? root.berry : "transparent"
                  border.color: modelData.done ? root.berry : root.line
                  border.width: 2

                  Text {
                    anchors.centerIn: parent
                    textFormat: Text.PlainText
                    text: "✓"
                    color: "#ffffff"
                    visible: modelData.done
                    font.pixelSize: Style.font.caption
                    font.bold: true
                  }

                  MouseArea {
                    anchors.fill: parent
                    cursorShape: Qt.PointingHandCursor
                    onClicked: root.toggleMoodle(modelData.uid)
                  }
                }

                Column {
                  width: parent.width - Style.space(16) - dueText.width - Style.spacing.controlGap * 2
                  anchors.verticalCenter: parent.verticalCenter
                  spacing: Style.space(1)

                  Text {
                    width: parent.width
                    textFormat: Text.PlainText
                    text: modelData.title
                    color: modelData.done ? root.dim : root.ink
                    font.family: root.family
                    font.pixelSize: Style.font.body
                    font.strikeout: modelData.done
                    elide: Text.ElideRight
                  }
                }

                Text {
                  id: dueText
                  anchors.verticalCenter: parent.verticalCenter
                  textFormat: Text.PlainText
                  text: Model.formatDue(modelData.due)
                  color: modelData.due - root.nowMs < Model.DAY ? root.hot : root.dim
                  font.family: root.family
                  font.pixelSize: Style.font.caption
                  font.bold: true
                }
              }
            }
          }
        }

        // Her own notes and tasks.
        Column {
          id: papers
          width: parent.width
          spacing: Style.space(2)

          Repeater {
            model: root.currentItems

            Item {
              required property var modelData
              width: papers.width
              height: Math.round(Style.font.body * 2.1)

              Rectangle {
                anchors.fill: parent
                radius: Style.space(6)
                color: rowMouse.containsMouse ? root.soft : "transparent"
              }

              Item {
                id: mark
                x: Style.space(4)
                width: Style.space(16)
                height: width
                anchors.verticalCenter: parent.verticalCenter

                Rectangle {
                  anchors.fill: parent
                  radius: Style.space(4)
                  visible: modelData.item.kind === "task"
                  color: modelData.item.done ? root.berry : "transparent"
                  border.color: modelData.item.done ? root.berry : root.line
                  border.width: 2
                }

                Text {
                  anchors.centerIn: parent
                  textFormat: Text.PlainText
                  text: modelData.item.kind === "task" ? "✓" : "✎"
                  visible: modelData.item.kind === "task" ? modelData.item.done : true
                  color: modelData.item.kind === "task" ? "#ffffff" : root.pink2
                  font.pixelSize: Style.font.caption
                  font.bold: true
                }

                MouseArea {
                  anchors.fill: parent
                  cursorShape: Qt.PointingHandCursor
                  onClicked: {
                    if (modelData.item.kind === "task") root.toggleItem(root.course.id, modelData.item.id)
                  }
                }
              }

              Text {
                anchors.left: mark.right
                anchors.leftMargin: Style.spacing.controlGap
                anchors.right: removeButton.left
                anchors.rightMargin: Style.spacing.xs
                anchors.verticalCenter: parent.verticalCenter
                textFormat: Text.PlainText
                text: modelData.item.text
                color: modelData.item.done ? root.dim : root.ink
                font.family: root.family
                font.pixelSize: Style.font.body
                font.strikeout: modelData.item.done === true
                elide: Text.ElideRight
              }

              Button {
                id: removeButton
                anchors.right: parent.right
                anchors.verticalCenter: parent.verticalCenter
                width: Style.space(26)
                height: Style.space(24)
                text: "✕"
                fontSize: Style.font.caption
                foreground: root.dim
                onClicked: root.deleteItem(root.course.id, modelData.item.id)
              }

              MouseArea {
                id: rowMouse
                anchors.fill: parent
                anchors.rightMargin: removeButton.width
                hoverEnabled: true
                acceptedButtons: Qt.NoButton
              }
            }
            }
          }

        Text {
          width: parent.width
          visible: root.currentItems.length === 0
          textFormat: Text.PlainText
          text: "Henüz not yok. Aşağıya yaz, Enter'a bas."
          color: root.dim
          font.family: root.family
          font.pixelSize: Style.font.body
          wrapMode: Text.WordWrap
        }

        // Quick add: what she types lands at the top of the page.
        Row {
          width: parent.width
          spacing: Style.spacing.controlGap

          Button {
            id: kindButton
            text: root.itemKind === "note" ? "Not" : "Görev"
            fontSize: Style.font.caption
            onClicked: root.itemKind = root.itemKind === "note" ? "task" : "note"
            tooltipText: "Not ile görev arasında geç"
          }

          TextField {
            id: addField
            width: parent.width - kindButton.width - addButton.width - Style.spacing.controlGap * 2
            placeholderText: root.itemKind === "note" ? "Not ekle…" : "Görev ekle…"
            text: root.draft
            onTextChanged: root.draft = text
            onAccepted: root.submitDraft()
          }

          Button {
            id: addButton
            text: "Ekle"
            bordered: true
            fontSize: Style.font.bodySmall
            onClicked: root.submitDraft()
          }
        }
      }

      // ----------------------------------------------------------- settings
      Column {
        width: parent.width
        spacing: root.gap
        visible: root.view === "settings"

        Text {
          width: parent.width
          textFormat: Text.PlainText
          text: "Moodle takvimi"
          color: root.ink
          font.family: root.family
          font.pixelSize: Style.font.title
          font.bold: true
        }

        Text {
          width: parent.width
          textFormat: Text.PlainText
          text: "Moodle > Takvim > Takvimi dışa aktar > Takvim URL'sini al. Bağlantı kişisel bir anahtar taşır, kimseyle paylaşma."
          color: root.dim
          font.family: root.family
          font.pixelSize: Style.font.bodySmall
          wrapMode: Text.WordWrap
        }

        TextField {
          id: urlField
          width: parent.width
          text: root.book.settings.moodleUrl
          placeholderText: "https://moodle…/calendar/export_execute.php?…"
          onAccepted: root.saveMoodle(text)
        }

        Row {
          spacing: Style.spacing.controlGap

          Button {
            text: root.busy === "save" ? "Kaydediliyor…" : "Kaydet"
            bordered: true
            fontSize: Style.font.bodySmall
            onClicked: root.saveMoodle(urlField.text)
          }

          Button {
            text: root.busy === "sync" ? "Eşitleniyor…" : "Şimdi eşitle"
            bordered: true
            fontSize: Style.font.bodySmall
            onClicked: {
              root.saveMoodle(urlField.text)
              root.sync()
            }
          }
        }

        Text {
          width: parent.width
          textFormat: Text.PlainText
          text: root.message !== "" ? root.message : root.syncLine()
          color: root.book.moodle.error !== "" ? root.hot : root.dim
          font.family: root.family
          font.pixelSize: Style.font.bodySmall
          wrapMode: Text.WordWrap
        }

        Rectangle {
          width: parent.width
          height: 1
          color: root.line
        }

        Text {
          width: parent.width
          textFormat: Text.PlainText
          text: "Defter"
          color: root.ink
          font.family: root.family
          font.pixelSize: Style.font.title
          font.bold: true
        }

        Row {
          spacing: Style.spacing.controlGap

          Button {
            text: root.book.settings.bob ? "Sallanma: açık" : "Sallanma: kapalı"
            bordered: true
            fontSize: Style.font.bodySmall
            onClicked: root.setBob(!root.book.settings.bob)
          }

          Text {
            anchors.verticalCenter: parent.verticalCenter
            textFormat: Text.PlainText
            text: "Köşedeki defter sallanır."
            color: root.dim
            font.family: root.family
            font.pixelSize: Style.font.bodySmall
          }
        }

        Text {
          width: parent.width
          textFormat: Text.PlainText
          text: "Dosyalar: ~/.local/state/omarchy/ders-defteri/state.json"
          color: root.dim
          font.family: root.family
          font.pixelSize: Style.font.caption
          wrapMode: Text.WrapAnywhere
        }
      }
    }
  }

  function submitDraft() {
    var text = String(draft || "").replace(/\s+/g, " ").replace(/^\s+|\s+$/g, "")
    if (text === "" || root.courseId === "") return
    root.addItem(root.courseId, root.itemKind, text)
    root.draft = ""
    addField.text = ""
  }

  function submitCourse() {
    var name = String(newCourse || "").replace(/\s+/g, " ").replace(/^\s+|\s+$/g, "")
    if (name === "") return
    root.addCourse(name)
    root.newCourse = ""
    root.addingCourse = false
  }
}
