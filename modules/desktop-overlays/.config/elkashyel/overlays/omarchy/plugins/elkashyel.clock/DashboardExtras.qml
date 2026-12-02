
import QtQuick
import Quickshell
import Quickshell.Io
import Quickshell.Services.Mpris

Column {
    id: extras

    property bool panelActive: false
    property string textFamily: "sans-serif"
    property var notifications: []

    readonly property color gold: "#D4A94D"
    readonly property color foreground: "#E2E8F5"
    readonly property color muted: "#8293B0"
    readonly property color surface: "#CC17243A"

    spacing: 12

    readonly property var player: {
        var players = Mpris.players.values
        for (var i = 0; i < players.length; i++) {
            if (players[i].isPlaying)
                return players[i]
        }
        return players.length ? players[0] : null
    }

    Process {
        id: notificationReader

        command: [
            "python3",
            Quickshell.env("HOME")
                + "/.config/omarchy/plugins/"
                + "elkashyel.clock/"
                + "dashboard-notifications.py"
        ]

        stdout: StdioCollector {
            onStreamFinished: {
                try {
                    extras.notifications = JSON.parse(text)
                } catch (error) {
                    extras.notifications = []
                }
            }
        }
    }

    Timer {
        interval: 8000
        repeat: true
        running: extras.panelActive
        triggeredOnStart: true

        onTriggered: {
            if (!notificationReader.running)
                notificationReader.running = true
        }
    }

    Text {
        width: parent.width
        text: "PERSONAL DASHBOARD"
        textFormat: Text.PlainText
        color: extras.gold
        font.family: extras.textFamily
        font.pixelSize: 11
        font.letterSpacing: 2
        horizontalAlignment: Text.AlignHCenter
    }

    Rectangle {
        width: parent.width
        height: notificationColumn.implicitHeight + 24
        radius: 14
        color: extras.surface
        border.width: 1
        border.color: "#303C50"

        Column {
            id: notificationColumn
            x: 12
            y: 12
            width: parent.width - 24
            spacing: 10

            Text {
                text: "Notifications"
                color: extras.gold
                font.family: extras.textFamily
                font.pixelSize: 14
                font.bold: true
            }

            Text {
                visible: extras.notifications.length === 0
                width: parent.width
                text: "No recent notifications"
                color: extras.muted
                font.family: extras.textFamily
                font.pixelSize: 12
                wrapMode: Text.WordWrap
            }

            Repeater {
                model: extras.notifications

                Rectangle {
                    required property var modelData

                    width: notificationColumn.width
                    height: messageColumn.implicitHeight + 20
                    radius: 8
                    color: "#802C3C54"

                    Column {
                        id: messageColumn
                        x: 10
                        y: 10
                        width: parent.width - 20
                        spacing: 4

                        Text {
                            width: parent.width
                            text: modelData.app
                            textFormat: Text.PlainText
                            color: extras.gold
                            font.pixelSize: 10
                            font.family: extras.textFamily
                            elide: Text.ElideRight
                        }

                        Text {
                            width: parent.width
                            text: modelData.title
                            textFormat: Text.PlainText
                            color: extras.foreground
                            font.pixelSize: 12
                            font.bold: true
                            font.family: extras.textFamily
                            elide: Text.ElideRight
                        }

                        Text {
                            width: parent.width
                            visible: text.length > 0
                            text: modelData.body
                            textFormat: Text.PlainText
                            color: extras.muted
                            font.pixelSize: 11
                            font.family: extras.textFamily
                            elide: Text.ElideRight
                        }
                    }
                }
            }
        }
    }

    Rectangle {
        width: parent.width
        height: mediaColumn.implicitHeight + 28
        radius: 14
        color: extras.surface
        border.width: 1
        border.color: "#303C50"

        Column {
            id: mediaColumn
            x: 14
            y: 14
            width: parent.width - 28
            spacing: 10

            Text {
                text: "Now playing"
                color: extras.gold
                font.family: extras.textFamily
                font.pixelSize: 14
                font.bold: true
            }

            Text {
                width: parent.width
                text: extras.player
                    ? extras.player.trackTitle || "Unknown track"
                    : "Nothing playing"

                textFormat: Text.PlainText
                color: extras.foreground
                font.family: extras.textFamily
                font.pixelSize: 14
                font.bold: true
                elide: Text.ElideRight
            }

            Text {
                width: parent.width
                text: extras.player
                    ? extras.player.trackArtist || extras.player.identity
                    : "Open a media player"

                textFormat: Text.PlainText
                color: extras.muted
                font.family: extras.textFamily
                font.pixelSize: 11
                elide: Text.ElideRight
            }

            Row {
                anchors.horizontalCenter: parent.horizontalCenter
                spacing: 12

                Repeater {
                    model: 3

                    Rectangle {
                        required property int index

                        readonly property bool available: {
                            if (!extras.player) return false
                            if (index === 0)
                                return extras.player.canGoPrevious
                            if (index === 1)
                                return extras.player.canTogglePlaying
                            return extras.player.canGoNext
                        }

                        width: 38
                        height: 38
                        radius: 10

                        opacity: available ? 1 : 0.35
                        color: index === 1
                            ? extras.gold
                            : "#263852"

                        Canvas {
    id: mediaVectorIcon
    anchors.centerIn: parent

    width: 24
    height: 24

    property int actionIndex: index
    property bool playing: !!extras.player
        && extras.player.isPlaying

    property color ink: index === 1
        ? "#080E1C"
        : "#89B4FA"

    onPlayingChanged: requestPaint()
    onActionIndexChanged: requestPaint()
    onInkChanged: requestPaint()
    Component.onCompleted: requestPaint()

    onPaint: {
        var ctx = getContext("2d")

        ctx.clearRect(0, 0, width, height)
        ctx.fillStyle = ink

        if (actionIndex === 0) {
            // Previous track
            ctx.fillRect(4, 5, 2, 14)

            ctx.beginPath()
            ctx.moveTo(19, 5)
            ctx.lineTo(8, 12)
            ctx.lineTo(19, 19)
            ctx.closePath()
            ctx.fill()

        } else if (actionIndex === 2) {
            // Next track
            ctx.fillRect(18, 5, 2, 14)

            ctx.beginPath()
            ctx.moveTo(5, 5)
            ctx.lineTo(16, 12)
            ctx.lineTo(5, 19)
            ctx.closePath()
            ctx.fill()

        } else if (playing) {
            // Pause
            ctx.fillRect(7, 5, 4, 14)
            ctx.fillRect(14, 5, 4, 14)

        } else {
            // Play
            ctx.beginPath()
            ctx.moveTo(8, 4)
            ctx.lineTo(20, 12)
            ctx.lineTo(8, 20)
            ctx.closePath()
            ctx.fill()
        }
    }
}

                        MouseArea {
                            anchors.fill: parent
                            enabled: parent.available
                            cursorShape: Qt.PointingHandCursor

                            onClicked: {
                                if (!extras.player) return

                                if (index === 0)
                                    extras.player.previous()
                                else if (index === 1)
                                    extras.player.togglePlaying()
                                else
                                    extras.player.next()
                            }
                        }
                    }
                }
            }
        }
    }
}
