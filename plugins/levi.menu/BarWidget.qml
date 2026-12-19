import QtQuick
import qs.Ui
import Quickshell
import Quickshell.Io

BarWidget {
  id: root
  moduleName: "levi.menu"
  property string themeSlug: ""
  readonly property var vectorThemes: ["midgar-mako", "autobot-ark", "decepticon-nemesis", "tmnt-half-shell", "eighties-action"]
  readonly property bool themed: themeSlug.indexOf("minecraft-") === 0 || vectorThemes.indexOf(themeSlug) >= 0
  readonly property bool smoothIcon: themeSlug.indexOf("minecraft-") !== 0
  FileView {
    path: Quickshell.env("HOME") + "/.local/state/omarchy/current/theme.name"
    watchChanges: true
    preload: true
    onLoaded: root.themeSlug = text().trim()
    onFileChanged: reload()
  }

  implicitWidth: button.implicitWidth
  implicitHeight: button.implicitHeight

  WidgetButton {
    id: button
    anchors.fill: parent
    bar: root.bar
    text: root.themed ? "" : "\ue900"
    hasVisualContent: root.themed || text !== ""
    fontFamily: "omarchy"
    horizontalMargin: 7.5
    implicitWidth: root.themed ? 38 : Math.max(30, implicitHeight)
    Image {
      anchors.centerIn: parent
      width: 24; height: 24
      visible: root.themed
      source: root.themed ? "file://" + Quickshell.env("HOME") + "/.local/state/omarchy/current/theme/assets/menu.svg?v=5-" + root.themeSlug : ""
      smooth: root.smoothIcon
      cache: false
    }
    onPressed: function(button) {
      if (!root.bar) return
      if (button === Qt.RightButton) root.bar.run("xdg-terminal-exec")
      else if (!root.bar.shell || typeof root.bar.shell.toggle !== "function"
          || !root.bar.shell.toggle("levi.menu", JSON.stringify({ menu: "root" })))
        root.bar.run("omarchy-shell shell toggle levi.menu '{\"menu\":\"root\"}'")
    }
  }
}
