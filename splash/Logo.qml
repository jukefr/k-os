import QtQuick
import QtQuick.Shapes

// K-OS angular monospace/cyber wordmark in the Dracula Purple & Green palette:
//   K   -> Dracula Green (#50fa7b), 5 horizontal lightness bands
//   -OS -> Dracula Purple (#bd93f9), 5 horizontal lightness bands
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

  function shadeBands(baseColor) {
    const h = baseColor.hslHue < 0 ? 0 : baseColor.hslHue
    const l = baseColor.hslLightness
    const s = baseColor.hslSaturation
    const mid = Math.max(0.45, Math.min(0.72, l))
    return [
      { start: 0, end: 5, color: Qt.hsla(h, s, Math.min(0.92, mid + (1 - mid) * 0.62), 1) },
      { start: 5, end: 7, color: Qt.hsla(h, s, Math.min(0.84, mid + (1 - mid) * 0.30), 1) },
      { start: 7, end: 11, color: Qt.hsla(h, s, mid, 1) },
      { start: 11, end: 14, color: Qt.hsla(h, s * 0.65, Math.max(0.28, mid * 0.66), 1) },
      { start: 14, end: 19, color: Qt.hsla(h, s * 0.50, Math.max(0.18, mid * 0.38), 1) }
    ]
  }

  readonly property var greenBands: shadeBands(Qt.color("#50fa7b"))
  readonly property var purpleBands: shadeBands(Qt.color("#bd93f9"))

  Repeater {
    model: 5

    Item {
      required property int index
      readonly property var gBand: logo.greenBands[index]
      readonly property var pBand: logo.purpleBands[index]

      x: 0
      y: logo.height * gBand.start / 19
      width: logo.width
      height: logo.height * gBand.end / 19 - y
      clip: true

      Shape {
        y: -parent.y
        width: logo.width
        height: logo.height

        ShapePath {
          fillColor: gBand.color
          strokeColor: "transparent"
          fillRule: ShapePath.OddEvenFill
          scale: Qt.size(logo.width / 810, logo.height / 190)

          PathSvg {
            path: logo.kPath
          }
        }

        ShapePath {
          fillColor: pBand.color
          strokeColor: "transparent"
          fillRule: ShapePath.OddEvenFill
          scale: Qt.size(logo.width / 810, logo.height / 190)

          PathSvg {
            path: logo.osPath
          }
        }
      }
    }
  }
}
