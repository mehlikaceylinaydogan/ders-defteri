// The notebook itself: pink cover, spiral rings, white label with a heart, a
// bow on the corner, and a badge when deadlines are close. Swayed, not spun.
//
// Pure Qt Quick so the render harness can grab it with no shell around it.
// Everything scales from one `bodyScale`, the way the Rainmeter skin scaled
// from a single unit.
import QtQuick
import QtQuick.Shapes

Item {
  id: root

  property real bodyScale: 1.0
  property bool sway: true
  property bool hovered: false
  property int badge: 0

  property color coverColor: "#f7c6d9"
  property color backColor: "#e58fb1"
  property color inkColor: "#5a2a3e"
  // 24-unit heart drawing units, scaled into the 22 x 20 box on the label.
  readonly property real hx: bodyScale * 22 / 24
  readonly property real hy: bodyScale * 20 / 24
  property color heartColor: "#e58fb1"
  property color badgeColor: "#c2185b"
  property color badgeTextColor: "#ffffff"
  property color shadowColor: "#b0215f"

  // 110 x 130 is the drawing's own unit box (the skin's SVG viewBox).
  implicitWidth: Math.round(110 * bodyScale)
  implicitHeight: Math.round(130 * bodyScale)
  width: implicitWidth
  height: implicitHeight

  Item {
    id: bob
    anchors.fill: parent
    transformOrigin: Item.Center

    // A sway, not a spin: the skin bobbed between -4 and 4 degrees.
    SequentialAnimation {
      running: root.sway && root.visible
      loops: Animation.Infinite
      alwaysRunToEnd: false
      NumberAnimation { target: bob; property: "rotation"; from: -4; to: 4; duration: 1600; easing.type: Easing.InOutSine }
      NumberAnimation { target: bob; property: "rotation"; from: 4; to: -4; duration: 1600; easing.type: Easing.InOutSine }
    }

    // Hovering wiggles it faster and picks it up a little.
    SequentialAnimation {
      running: root.hovered
      loops: Animation.Infinite
      NumberAnimation { target: bob; property: "rotation"; from: -6; to: 6; duration: 300; easing.type: Easing.InOutSine }
      NumberAnimation { target: bob; property: "rotation"; from: 6; to: -6; duration: 300; easing.type: Easing.InOutSine }
    }

    Behavior on scale {
      NumberAnimation { duration: 140; easing.type: Easing.OutCubic }
    }
    scale: root.hovered ? 1.05 : 1.0

    // ------------------------------------------------------------------ pages
    Rectangle {
      x: 18 * root.bodyScale
      y: 12 * root.bodyScale
      width: 84 * root.bodyScale
      height: 110 * root.bodyScale
      radius: 12 * root.bodyScale
      color: root.backColor
    }

    Rectangle {
      x: 14 * root.bodyScale
      y: 8 * root.bodyScale
      width: 84 * root.bodyScale
      height: 110 * root.bodyScale
      radius: 12 * root.bodyScale
      color: root.coverColor
    }

    // The page block peeking out at the bottom edge.
    Rectangle {
      x: 14 * root.bodyScale
      y: 100 * root.bodyScale
      width: 84 * root.bodyScale
      height: 18 * root.bodyScale
      radius: 9 * root.bodyScale
      color: "#ffffff"
      opacity: 0.55
    }

    // ------------------------------------------------------------- spiral rings
    Repeater {
      model: [26, 46, 66, 86]
      Rectangle {
        x: (14 - 4.5) * root.bodyScale
        y: (modelData - 4.5) * root.bodyScale
        width: 9 * root.bodyScale
        height: 9 * root.bodyScale
        radius: 4.5 * root.bodyScale
        color: "#ffffff"
        border.color: root.backColor
        border.width: Math.max(1, 1.5 * root.bodyScale)
      }
    }

    // ------------------------------------------------------------ label + heart
    Rectangle {
      x: 34 * root.bodyScale
      y: 44 * root.bodyScale
      width: 50 * root.bodyScale
      height: 30 * root.bodyScale
      radius: 8 * root.bodyScale
      color: "#ffffff"
    }

    Shape {
      y: 59 * root.bodyScale - height / 2
      width: 22 * root.bodyScale
      height: 20 * root.bodyScale
      // Centered on the label, not the cover.
      x: 59 * root.bodyScale - width / 2
      preferredRendererType: Shape.CurveRenderer
      antialiasing: true

      ShapePath {
        fillColor: root.heartColor
        strokeColor: "transparent"
        // A 24-unit heart, scaled into the 22x20 box on the label.
        startX: 0.500 * 24 * root.hx
        startY: 0.875 * 24 * root.hy
        PathCubic {
          control1X: 0.250 * 24 * root.hx
          control1Y: 0.666 * 24 * root.hy
          control2X: 0.125 * 24 * root.hx
          control2Y: 0.500 * 24 * root.hy
          x: 0.125 * 24 * root.hx
          y: 0.375 * 24 * root.hy
        }
        PathCubic {
          control1X: 0.125 * 24 * root.hx
          control1Y: 0.208 * 24 * root.hy
          control2X: 0.333 * 24 * root.hx
          control2Y: 0.166 * 24 * root.hy
          x: 0.500 * 24 * root.hx
          y: 0.291 * 24 * root.hy
        }
        PathCubic {
          control1X: 0.666 * 24 * root.hx
          control1Y: 0.166 * 24 * root.hy
          control2X: 0.875 * 24 * root.hy
          control2Y: 0.208 * 24 * root.hy
          x: 0.875 * 24 * root.hx
          y: 0.375 * 24 * root.hy
        }
        PathCubic {
          control1X: 0.875 * 24 * root.hx
          control1Y: 0.500 * 24 * root.hy
          control2X: 0.750 * 24 * root.hx
          control2Y: 0.666 * 24 * root.hy
          x: 0.500 * 24 * root.hx
          y: 0.875 * 24 * root.hy
        }
      }
    }

    // -------------------------------------------------------------------- bow
    Item {
      x: 60 * root.bodyScale - width / 2
      y: 20 * root.bodyScale - height / 2
      width: 64 * root.bodyScale
      height: 44 * root.bodyScale

      Shape {
        anchors.fill: parent
        preferredRendererType: Shape.CurveRenderer
        antialiasing: true

        // two loops
        ShapePath {
          fillColor: "#ffffff"
          strokeColor: root.backColor
          strokeWidth: Math.max(1, 2 * root.bodyScale)
          startX: 32 * root.bodyScale
          startY: 18 * root.bodyScale
          PathCubic {
            control1X: 24 * root.bodyScale
            control1Y: 8 * root.bodyScale
            control2X: 10 * root.bodyScale
            control2Y: 4 * root.bodyScale
            x: 8 * root.bodyScale
            y: 14 * root.bodyScale
          }
          PathCubic {
            control1X: 6 * root.bodyScale
            control1Y: 22 * root.bodyScale
            control2X: 20 * root.bodyScale
            control2Y: 24 * root.bodyScale
            x: 32 * root.bodyScale
            y: 18 * root.bodyScale
          }
        }
        ShapePath {
          fillColor: "#ffffff"
          strokeColor: root.backColor
          strokeWidth: Math.max(1, 2 * root.bodyScale)
          startX: 32 * root.bodyScale
          startY: 18 * root.bodyScale
          PathCubic {
            control1X: 40 * root.bodyScale
            control1Y: 8 * root.bodyScale
            control2X: 54 * root.bodyScale
            control2Y: 4 * root.bodyScale
            x: 56 * root.bodyScale
            y: 14 * root.bodyScale
          }
          PathCubic {
            control1X: 58 * root.bodyScale
            control1Y: 22 * root.bodyScale
            control2X: 44 * root.bodyScale
            control2Y: 24 * root.bodyScale
            x: 32 * root.bodyScale
            y: 18 * root.bodyScale
          }
        }
        // ribbon tails
        ShapePath {
          fillColor: "transparent"
          strokeColor: root.backColor
          strokeWidth: Math.max(1.5, 3 * root.bodyScale)
          capStyle: ShapePath.RoundCap
          startX: 30 * root.bodyScale
          startY: 20 * root.bodyScale
          PathLine { x: 23 * root.bodyScale; y: 40 * root.bodyScale }
        }
        ShapePath {
          fillColor: "transparent"
          strokeColor: root.backColor
          strokeWidth: Math.max(1.5, 3 * root.bodyScale)
          capStyle: ShapePath.RoundCap
          startX: 34 * root.bodyScale
          startY: 20 * root.bodyScale
          PathLine { x: 41 * root.bodyScale; y: 40 * root.bodyScale }
        }
      }

      Rectangle {
        x: 32 * root.bodyScale - width / 2
        y: 18 * root.bodyScale - height / 2
        width: 10 * root.bodyScale
        height: 10 * root.bodyScale
        radius: 5 * root.bodyScale
        color: root.backColor
      }
    }
  }

  // ------------------------------------------------------------------- badge
  Rectangle {
    id: badgeBox
    visible: root.badge > 0
    z: 2
    x: root.width - width + 2 * root.bodyScale
    y: -3 * root.bodyScale
    height: Math.round(18 * root.bodyScale)
    width: Math.max(height, badgeText.implicitWidth + 8 * root.bodyScale)
    radius: height / 2
    color: root.badgeColor
    border.color: "#ffffff"
    border.width: Math.max(1, 1.5 * root.bodyScale)

    Text {
      id: badgeText
      anchors.centerIn: parent
      text: root.badge > 99 ? "99+" : String(root.badge)
      textFormat: Text.PlainText
      color: root.badgeTextColor
      font.pixelSize: Math.round(11 * root.bodyScale)
      font.bold: true
    }

    scale: visible ? 1 : 0.9
    Behavior on scale {
      NumberAnimation { duration: 160; easing.type: Easing.OutCubic }
    }
  }
}
