import QtQuick
import Quickshell
import Quickshell.Hyprland
import Quickshell.Io
import Quickshell.Wayland
import qs.Commons
import qs.Commons as Commons

// K-OS startup cover: matches Omarchy's startup-cover.qml handoff from the boot
// splash to Hyprland while rendering K-OS's Logo.qml so the logo never flashes
// back to Omarchy during session startup.
ShellRoot {
  id: root

  readonly property string splashBar: String(splashProgress.text() || "").trim()
  readonly property bool barShown: !setupPicture && splashBar !== "none"
  readonly property string setupPicture: Quickshell.env("OMARCHY_STARTUP_COVER_IMAGE") || ""
  readonly property real startProgress: Math.min(Math.max(Number(splashBar) || 0, 0), 0.95)
  readonly property real fakeProgress: {
    const t = clock.elapsedTime / 0.5
    return startProgress + (0.95 - startProgress) * (1 - (1 + t) * Math.exp(-t))
  }
  property real finish: 0
  readonly property real progress: fakeProgress + (1 - fakeProgress) * finish
  property real coverOpacity: 1

  readonly property var firmwareSplash: {
    const parts = String(splashScaleFile.text() || "").trim().split(/\s+/)
    if (parts.length !== 3) return null
    const width = Number(parts[0])
    const height = Number(parts[1])
    const scale = Number(parts[2])
    if (!(width > 0) || !(height > 0) || (scale !== 1 && scale !== 2)) return null
    return { width, height, scale }
  }

  function splashScale(monitor) {
    const info = monitor.lastIpcObject
    if (firmwareSplash && info.width === firmwareSplash.width && info.height === firmwareSplash.height) {
      return firmwareSplash.scale
    }
    const mmWidth = info.physicalWidth
    const mmHeight = info.physicalHeight
    const ratios = [[1600, 900], [1600, 1000], [160, 90], [160, 100], [16, 9], [16, 10]]
    if (info.height < 1200 || !mmWidth || !mmHeight || ratios.some(([w, h]) => w === mmWidth && h === mmHeight)) return 1
    return info.width / (mmWidth / 25.4) > 192 && info.height / (mmHeight / 25.4) > 192 ? 2 : 1
  }

  function splashUnitFor(monitor) {
    if (!monitor || !(monitor.lastIpcObject.width > 0) || !(monitor.scale > 0)) return 0
    return splashScale(monitor) / monitor.scale
  }

  FileView {
    id: splashProgress
    path: "/run/omarchy-splash-progress"
    blockLoading: true
    watchChanges: false
    printErrors: false
  }

  FileView {
    id: splashScaleFile
    path: "/run/omarchy-splash-scale"
    blockLoading: true
    watchChanges: false
    printErrors: false
  }

  FrameAnimation {
    id: clock
    running: !Style.reduceMotion
  }

  SequentialAnimation {
    id: reveal

    NumberAnimation {
      target: root
      property: "finish"
      to: 1
      duration: root.barShown ? Style.duration(200) : 0
      easing.type: Easing.OutQuad
    }

    NumberAnimation {
      target: root
      property: "coverOpacity"
      to: 0
      duration: Style.duration(420)
      easing.type: Easing.OutCubic
    }

    ScriptAction {
      script: Qt.quit()
    }
  }

  Variants {
    model: Quickshell.screens

    PanelWindow {
      id: cover

      required property var modelData
      readonly property real splashUnit: root.splashUnitFor(Hyprland.monitorFor(modelData))

      screen: modelData
      visible: splashUnit > 0
      color: "transparent"
      anchors { top: true; bottom: true; left: true; right: true }
      exclusionMode: ExclusionMode.Ignore
      WlrLayershell.layer: WlrLayer.Overlay
      WlrLayershell.keyboardFocus: WlrKeyboardFocus.None
      WlrLayershell.namespace: "omarchy-background"

      MouseArea {
        anchors.fill: parent
        acceptedButtons: Qt.NoButton
        cursorShape: Qt.BlankCursor
      }

      Component.onCompleted: {
        Commons.Color.colorsFile.waitForJob()
        if ("cursorShape" in WlrLayershell) WlrLayershell.cursorShape = Qt.BlankCursor
      }

      Rectangle {
        anchors.fill: parent
        color: Commons.Color.splashBackground
        opacity: root.coverOpacity

        Image {
          anchors.fill: parent
          visible: !!root.setupPicture
          source: root.setupPicture ? Util.fileUrl(root.setupPicture) : ""
          fillMode: Image.PreserveAspectFit
          smooth: false
          cache: false
        }

        Loader {
          id: logo
          active: !root.setupPicture
          anchors.centerIn: parent
          width: Math.min(810, Math.max(0, parent.width / cover.splashUnit - 80)) * cover.splashUnit
          height: width * 19 / 81
          source: Util.fileUrl("/usr/local/share/k-os/splash/Logo.qml")
          onLoaded: item.color = Qt.binding(() => Commons.Color.splashAccent)
        }

        Rectangle {
          visible: root.barShown
          width: 300 * cover.splashUnit
          height: 10 * cover.splashUnit
          x: (parent.width - width) / 2
          y: logo.y + logo.height + (40 + (48 - 10) / 2) * cover.splashUnit
          color: Qt.tint(Commons.Color.splashBackground, Qt.alpha(Commons.Color.splashForeground, 0.1))

          Rectangle {
            width: Math.max(1, Math.round(300 * root.progress)) * cover.splashUnit
            height: parent.height
            color: Commons.Color.splashForeground
          }
        }
      }
    }
  }

  SocketServer {
    active: true
    path: Quickshell.env("XDG_RUNTIME_DIR") + "/hypr/" + Quickshell.env("HYPRLAND_INSTANCE_SIGNATURE") + "/startup-cover.sock"
    handler: Socket {
      parser: SplitParser {
        onRead: data => {
          if (data === "reveal") reveal.start()
        }
      }
    }
  }

  Timer {
    running: true
    interval: 10000
    onTriggered: reveal.start()
  }
}
