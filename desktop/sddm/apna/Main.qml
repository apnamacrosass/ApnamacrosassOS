import QtQuick
import QtQuick.Controls.Basic
import QtQuick.Layouts

Rectangle {
    id: root
    width: 1280
    height: 720
    color: "#0B0E0D"

    property bool busy: false

    function login() {
        if (busy || user.currentIndex < 0) return
        busy = true
        message.text = ""
        sddm.login(user.currentValue, password.text, session.currentIndex)
    }

    Connections {
        target: sddm
        function onLoginFailed() {
            root.busy = false
            message.text = qsTr("Wrong password. Try again.")
            password.clear()
            password.forceActiveFocus()
        }
    }

    Image {
        anchors.fill: parent
        source: config.background
        fillMode: Image.PreserveAspectCrop
        asynchronous: true
    }

    component Field: TextField {
        color: "#EEF2EF"
        placeholderTextColor: "#B8C1BB"
        font.pixelSize: 16
        leftPadding: 14; rightPadding: 14
        Layout.fillWidth: true
        implicitHeight: 46
        background: Rectangle {
            radius: 6; color: "#1A1F1D"
            border { width: parent.activeFocus ? 2 : 1; color: parent.activeFocus ? "#14A876" : "#6B756F" }
        }
    }
    component Choice: ComboBox {
        id: box
        font.pixelSize: 15
        implicitHeight: 42
        contentItem: Text {
            leftPadding: 14; text: box.displayText; font: box.font; color: "#EEF2EF"
            verticalAlignment: Text.AlignVCenter; elide: Text.ElideRight
        }
        background: Rectangle {
            radius: 6; color: "#1A1F1D"
            border { width: box.activeFocus ? 2 : 1; color: box.activeFocus ? "#14A876" : "#6B756F" }
        }
    }
    component Action: Button {
        id: action
        property bool primary: false
        font.pixelSize: 15
        implicitHeight: 44
        leftPadding: 18; rightPadding: 18
        Keys.onReturnPressed: clicked()
        Accessible.name: text
        contentItem: Text {
            text: action.text; font: action.font; color: "#FFFFFF"
            horizontalAlignment: Text.AlignHCenter; verticalAlignment: Text.AlignVCenter
        }
        background: Rectangle {
            radius: 6
            color: action.primary ? (action.down ? "#0B6B4F" : "#0C7F5C") : (action.hovered ? "#323A36" : "#242A27")
            border { width: action.activeFocus ? 2 : 0; color: "#2FC48E" }
        }
    }

    Column {
        anchors { left: parent.left; top: parent.top; margins: 48 }
        Text {
            id: clock
            color: "#EEF2EF"
            font { pixelSize: 64; weight: Font.Light }
        }
        Text {
            id: date
            color: "#B8C1BB"
            font.pixelSize: 20
        }
        Timer {
            interval: 1000; running: true; repeat: true; triggeredOnStart: true
            onTriggered: {
                const now = new Date()
                clock.text = now.toLocaleTimeString(Qt.locale(), Locale.ShortFormat)
                date.text = now.toLocaleDateString(Qt.locale(), Locale.LongFormat)
            }
        }
    }

    Rectangle {
        anchors.centerIn: parent
        width: 380
        height: form.implicitHeight + 64
        radius: 16
        color: "#E6121614"
        border.color: "#323A36"

        ColumnLayout {
            id: form
            anchors { left: parent.left; right: parent.right; verticalCenter: parent.verticalCenter; margins: 32 }
            spacing: 14

            Image {
                Layout.alignment: Qt.AlignHCenter
                source: "logo.svg"
                sourceSize: Qt.size(64, 64)
            }
            Text {
                Layout.alignment: Qt.AlignHCenter
                text: "APNAMACROSASS"
                color: "#EEF2EF"
                font { pixelSize: 18; weight: Font.DemiBold; letterSpacing: 1 }
            }
            Choice {
                id: user
                Layout.fillWidth: true
                model: userModel
                textRole: "name"
                valueRole: "name"
                currentIndex: userModel.lastIndex
                Accessible.name: qsTr("User")
                KeyNavigation.tab: password
            }
            Field {
                id: password
                focus: true
                echoMode: TextInput.Password
                placeholderText: qsTr("Password")
                enabled: !root.busy
                Accessible.name: placeholderText
                onAccepted: root.login()
                KeyNavigation.tab: enter
            }
            Text {
                id: message
                Layout.fillWidth: true
                visible: text !== ""
                color: "#F0524F"
                font.pixelSize: 15
                wrapMode: Text.Wrap
                Accessible.role: Accessible.AlertMessage
            }
            Text {
                visible: keyboard.capsLock
                color: "#F2B33D"
                font.pixelSize: 15
                text: qsTr("Caps Lock is on")
            }
            Action {
                id: enter
                Layout.fillWidth: true
                primary: true
                enabled: !root.busy
                text: root.busy ? qsTr("Signing in…") : qsTr("Sign in")
                onClicked: root.login()
                KeyNavigation.tab: session
            }
        }
    }

    RowLayout {
        anchors { left: parent.left; right: parent.right; bottom: parent.bottom; margins: 32 }
        spacing: 8
        Choice {
            id: session
            Layout.preferredWidth: 240
            model: sessionModel
            textRole: "name"
            currentIndex: sessionModel.lastIndex
            Accessible.name: qsTr("Desktop session")
        }
        Item { Layout.fillWidth: true }
        Action { text: qsTr("Sleep"); visible: sddm.canSuspend; onClicked: sddm.suspend() }
        Action { text: qsTr("Restart"); visible: sddm.canReboot; onClicked: sddm.reboot() }
        Action { text: qsTr("Shut down"); visible: sddm.canPowerOff; onClicked: sddm.powerOff() }
    }

    Component.onCompleted: password.forceActiveFocus()
}
