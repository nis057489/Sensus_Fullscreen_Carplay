// CarPlay Full - something that can be turned on or off, and what there is to say about it
import QtQuick 2.0
import "Theme.js" as T

Column {
    id: choice
    property string name: ""
    property string label: ""
    property string says: ""
    property bool on: false
    signal chosen(bool yes)
    spacing: 8
    Item {                                         // all of it can be tapped, as a switch alone is small for a finger in a moving car
        objectName: choice.name + "Switch"
        property bool on: choice.on
        width: parent.width; height: 72
        Text { anchors.verticalCenter: parent.verticalCenter; text: tr(choice.label); color: T.text; font.pixelSize: 28 }
        Rectangle {
            anchors.right: parent.right; anchors.verticalCenter: parent.verticalCenter
            width: 112; height: 60; radius: 30
            color: press.pressed ? T.primaryDown : choice.on ? T.primary : T.quiet
            Rectangle {
                x: choice.on ? parent.width - width - 6 : 6; anchors.verticalCenter: parent.verticalCenter
                width: 48; height: 48; radius: 24
                color: choice.on ? T.onPrimary : T.text2
                Behavior on x { NumberAnimation { duration: 120 } }
            }
        }
        MouseArea { id: press; anchors.fill: parent; onClicked: choice.chosen(!choice.on) }
    }
    Text {
        objectName: choice.name + "Says"
        width: parent.width; height: 60
        text: tr(choice.says); color: T.text2; font.pixelSize: 24; wrapMode: Text.WordWrap
    }
}
