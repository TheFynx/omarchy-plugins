import QtQuick
import Quickshell
import qs.Commons
import qs.Commons as Commons
import qs.Ui

BarWidget {
    id: root
    moduleName: "thefynx.security-center"

    readonly property color barForeground: bar ? bar.barForeground : Commons.Color.foreground
    readonly property bool opened: panelLoader.item ? panelLoader.item.opened === true : false
    readonly property bool popoutSwitchClosing: panelLoader.item ? panelLoader.item.popoutSwitchClosing === true : false

    function open() { if (panelLoader.item) panelLoader.item.open() }
    function close() { if (panelLoader.item) panelLoader.item.close() }
    function toggle() { if (panelLoader.item) panelLoader.item.toggle() }
    function closeForPopoutSwitch() { if (panelLoader.item) panelLoader.item.closeForPopoutSwitch() }

    function injectPanel() {
        var t = panelLoader.item
        if (!t) return
        if ("bar" in t) t.bar = root.bar
        if ("anchorItem" in t) t.anchorItem = button
        if ("hostWidget" in t) t.hostWidget = root
        if ("settings" in t) t.settings = root.settings
        if ("vertical" in t) t.vertical = root.vertical
        if ("fixedEdge" in t) t.fixedEdge = root.fixedEdge
        if ("barSize" in t) t.barSize = root.barSize
        if ("underFullscreen" in t) t.underFullscreen = root.underFullscreen
    }

    implicitWidth: root.vertical ? Math.max(1, root.barSize) : button.implicitWidth
    implicitHeight: root.vertical ? button.implicitHeight : Math.max(1, root.barSize)

    onBarChanged: injectPanel()
    onSettingsChanged: Qt.callLater(root.injectPanel)
    onVerticalChanged: Qt.callLater(root.injectPanel)
    onFixedEdgeChanged: Qt.callLater(root.injectPanel)
    onBarSizeChanged: Qt.callLater(root.injectPanel)
    onUnderFullscreenChanged: Qt.callLater(root.injectPanel)

    Loader {
        id: panelLoader
        active: true
        source: Qt.resolvedUrl("Panel.qml")
        visible: false
        onLoaded: { root.injectPanel(); Qt.callLater(root.injectPanel) }
    }

    readonly property string barGlyph: "󰚊"

    WidgetButton {
        id: button
        anchors.fill: parent
        bar: root.bar
        foreground: root.barForeground
        text: root.barGlyph
        tooltipText: panelLoader.item ? ("Security Center — indice " + panelLoader.item.globalScore + "%") : "Security Center"
        onPressed: function(code) { if (code === Qt.LeftButton) root.toggle() }
    }
}
