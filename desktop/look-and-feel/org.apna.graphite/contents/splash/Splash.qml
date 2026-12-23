import QtQuick

Rectangle {
    id: root
    property int stage
    color: "#0B0E0D"

    Image {
        id: logo
        anchors.centerIn: parent
        source: "images/logo.svg"
        sourceSize: Qt.size(112, 112)
    }
    Rectangle {
        anchors { top: logo.bottom; topMargin: 48; horizontalCenter: parent.horizontalCenter }
        width: 200; height: 4; radius: 2
        color: "#323A36"
        Rectangle {
            height: parent.height; radius: 2
            width: parent.width * Math.min(root.stage, 6) / 6
            color: "#14A876"
            Behavior on width { NumberAnimation { duration: 320; easing.type: Easing.OutCubic } }
        }
    }
}
