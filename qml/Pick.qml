// CarPlay Full - one of a few: a name, and below it a button for each. `chosen` tells which one, counted from 0.
import QtQuick 2.0
import "Theme.js" as T

Column {
    id: pick
    property string name: ""
    property string label: ""
    property variant names: []
    property int now: 0
    signal chosen(int which)
    spacing: 8
    Text { text: tr(pick.label); color: T.text; font.pixelSize: 28 }
    Row {
        spacing: 12
        Repeater {
            model: pick.names
            Key {
                objectName: pick.name + index
                width: (pick.width - 12 * (pick.names.length - 1)) / pick.names.length; height: 72; size: 26
                on: pick.now === index
                label: modelData
                onTapped: pick.chosen(index)
            }
        }
    }
}
