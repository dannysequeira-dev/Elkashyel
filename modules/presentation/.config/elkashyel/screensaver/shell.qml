import QtQuick
import Quickshell
import Quickshell.Wayland

ShellRoot {
    Variants {
        model: Quickshell.screens

        PanelWindow {
            id: saver

            required property var modelData
            screen: modelData

            anchors {
                top: true
                bottom: true
                left: true
                right: true
            }

            color: "#080E1C"
            exclusionMode: ExclusionMode.Ignore

            WlrLayershell.namespace: "custom-screensaver"
            WlrLayershell.layer: WlrLayer.Overlay
            WlrLayershell.keyboardFocus: WlrKeyboardFocus.Exclusive

            Item {
                id: scene
                anchors.fill: parent

                focus: true
                Component.onCompleted: forceActiveFocus()
                Keys.onPressed: function(event) {
                    event.accepted = true
                    Qt.quit()
                }

                property real driftX: 0
                property real driftY: 0

                opacity: 0

                NumberAnimation on opacity {
                    from: 0
                    to: 1
                    duration: 1600
                    easing.type: Easing.OutCubic
                }

                SequentialAnimation on driftX {
                    loops: Animation.Infinite

                    NumberAnimation {
                        to: 28
                        duration: 18000
                        easing.type: Easing.InOutSine
                    }

                    NumberAnimation {
                        to: -28
                        duration: 36000
                        easing.type: Easing.InOutSine
                    }

                    NumberAnimation {
                        to: 0
                        duration: 18000
                        easing.type: Easing.InOutSine
                    }
                }

                SequentialAnimation on driftY {
                    loops: Animation.Infinite

                    NumberAnimation {
                        to: -18
                        duration: 22000
                        easing.type: Easing.InOutSine
                    }

                    NumberAnimation {
                        to: 18
                        duration: 44000
                        easing.type: Easing.InOutSine
                    }

                    NumberAnimation {
                        to: 0
                        duration: 22000
                        easing.type: Easing.InOutSine
                    }
                }

                Item {
                    id: emblem

                    width: Math.min(
                        scene.height * 0.55,
                        scene.width * 0.60,
                        640
                    )

                    height: width

                    anchors.centerIn: parent
                    anchors.horizontalCenterOffset: scene.driftX
                    anchors.verticalCenterOffset: scene.driftY

                    Image {
                        id: halo

                        anchors.centerIn: parent
                        width: parent.width * 1.06
                        height: width

                        source: logo.source
                        fillMode: Image.PreserveAspectFit
                        smooth: true
                        opacity: 0.12

                        SequentialAnimation on opacity {
                            loops: Animation.Infinite

                            NumberAnimation {
                                to: 0.30
                                duration: 4000
                                easing.type: Easing.InOutSine
                            }

                            NumberAnimation {
                                to: 0.12
                                duration: 4000
                                easing.type: Easing.InOutSine
                            }
                        }
                    }

                    Image {
                        id: logo

                        anchors.fill: parent

                        source: "file://" +
                            Quickshell.env("HOME") +
                            "/.config/elkashyel/fastfetch/logo.png"

                        fillMode: Image.PreserveAspectFit
                        smooth: true
                        mipmap: true
                        asynchronous: true

                        onStatusChanged: {
                            if (status === Image.Error)
                                Qt.quit()
                        }
                    }
                }

                MouseArea {
                    anchors.fill: parent
                    hoverEnabled: true
                    acceptedButtons: Qt.AllButtons
                    cursorShape: Qt.BlankCursor

                    property real lastX: -1
                    property real lastY: -1

                    onPressed: Qt.quit()
                    onWheel: Qt.quit()

                    onPositionChanged: function(mouse) {
                        if (lastX >= 0 && lastY >= 0) {
                            if (Math.abs(mouse.x - lastX) > 1 ||
                                Math.abs(mouse.y - lastY) > 1) {
                                Qt.quit()
                            }
                        }

                        lastX = mouse.x
                        lastY = mouse.y
                    }
                }
            }
        }
    }
}
