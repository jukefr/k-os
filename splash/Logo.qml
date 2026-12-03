import QtQuick
import QtQuick.Shapes

// K-OS angular monospace/cyber wordmark in solid Dracula Green & Purple:
//   K   -> Dracula Green (#50fa7b)
//   -OS -> Dracula Purple (#bd93f9)
// Keeps Omarchy's 810x190 (81:19) geometry for boot splash, LUKS unlock,
// login screen, and desktop startup cover.
Item {
  id: logo

  // Accepted for API compatibility with Splash.qml and startup-cover.qml.
  property color color: "#bd93f9"

  width: 810
  height: 190

  readonly property string kPath: "M78 12L88 12L88 178L54 178L54 36Z M178 12L222 12L144 95L222 178L178 178L100 109L100 81Z"
  readonly property string osPath: "M262 81L338 81L324 109L248 109Z M410 12L522 12L550 40L550 150L522 178L410 178L382 150L382 40Z M429.92 46L416 59.92L416 130.08L429.92 144L502.08 144L516 130.08L516 59.92L502.08 46Z M620 12L760 12L760 46L639.92 46L626 59.92L626 68.08L635.92 78L736 78L760 102L760 150L732 178L592 178L592 144L712.08 144L726 130.08L726 121.92L716.08 112L616 112L592 88L592 40Z"

  Shape {
    anchors.fill: parent

    ShapePath {
      fillColor: "#50fa7b"
      strokeColor: "transparent"
      fillRule: ShapePath.OddEvenFill
      scale: Qt.size(logo.width / 810, logo.height / 190)

      PathSvg {
        path: logo.kPath
      }
    }

    ShapePath {
      fillColor: "#bd93f9"
      strokeColor: "transparent"
      fillRule: ShapePath.OddEvenFill
      scale: Qt.size(logo.width / 810, logo.height / 190)

      PathSvg {
        path: logo.osPath
      }
    }
  }
}
