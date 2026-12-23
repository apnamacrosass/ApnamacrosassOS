import QtQuick

Rectangle {
    color: "#0B0E0D"
    function onActivate() {}
    function onLeave() {}

    Column {
        anchors.centerIn: parent
        spacing: 24
        width: parent.width - 96
        Image {
            anchors.horizontalCenter: parent.horizontalCenter
            source: "logo.svg"
            sourceSize: Qt.size(96, 96)
        }
        Text {
            width: parent.width
            horizontalAlignment: Text.AlignHCenter
            wrapMode: Text.WordWrap
            color: "#EEF2EF"
            font.pixelSize: 20
            text: "APNAMACROSASS install ho raha hai.\nComputer band na karein."
        }
    }
}
