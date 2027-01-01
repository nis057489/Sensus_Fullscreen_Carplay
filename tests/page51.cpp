// Shows the page in the unit's own Qt, 5.1.0, for tests/qt51.py: one order in a line of JSON on the standard input, one answer in a line on the
// standard output. With each answer goes what has happened since the last one: the page's signals, and what Qt had to say.
// No foreach here: that of Qt 5.1 goes round only once with a compiler of today.
#define QT_GUI_LIB                                     // else QTest has no mouse
#include <QtCore/QtCore>
#include <QtGui/QtGui>
#include <QtQuick/QtQuick>
#include <QtTest/QtTest>
#include <cstdio>
#include <iostream>
#include <string>

static QJsonArray commands, warnings;
static int full;
static void said(QtMsgType, const QMessageLogContext &, const QString &text) { warnings.append(text); }

class Ears : public QObject {
    Q_OBJECT
public slots:
    void command(int what, int value) { QJsonArray c; c.append(what); c.append(value); commands.append(c); }
    void fullScreenAsked() { full++; }
};

static QHash<QString, QQuickItem *> known;             // the page is never taken apart, so an item stays where it is
static QString id(QQuickItem *item) { QString s = QString::number(quintptr(item), 16); known[s] = item; return s; }

static QQuickItem *find(QQuickItem *among, const QString &name)      // also inside a Repeater, which findChild does not see
{
    if (among->objectName() == name) return among;
    for (QQuickItem *item : among->childItems()) if (QQuickItem *found = find(item, name)) return found;
    return 0;
}

static QJsonValue json(const QVariant &v)
{
    if (v.type() == QVariant::Color) { QColor c = v.value<QColor>(); return QString("#%1").arg(c.rgba(), 8, 16, QChar('0')); }
    return QJsonValue::fromVariant(v);
}

static QJsonObject tree(QQuickItem *item)              // what is to be seen of it
{
    QJsonObject o; QRectF r = item->mapRectToScene(item->boundingRect()); QJsonArray at, children;
    at.append(r.x()); at.append(r.y()); at.append(r.width()); at.append(r.height()); o["rect"] = at;
    for (const char *name : { "text", "label", "size", "contentWidth", "contentHeight", "truncated" }) if (item->property(name).isValid()) o[name] = json(item->property(name));
    for (QQuickItem *child : item->childItems()) if (child->isVisible()) children.append(tree(child));
    o["children"] = children;
    return o;
}

int main(int argc, char **argv)
{
    qInstallMessageHandler(said);
    QGuiApplication app(argc, argv);
    QQuickView view;
    Ears ears;
    view.setResizeMode(QQuickView::SizeRootObjectToView);
    view.resize(768, 1024);
    view.setSource(QUrl::fromLocalFile(argv[1]));
    view.show();
    QQuickItem *root = view.rootObject();
    if (root) {
        QObject::connect(root, SIGNAL(command(int,int)), &ears, SLOT(command(int,int)));
        QObject::connect(root, SIGNAL(fullScreenAsked()), &ears, SLOT(fullScreenAsked()));
    }
    for (std::string line; std::getline(std::cin, line);) {
        QJsonObject in = QJsonDocument::fromJson(QByteArray(line.data(), int(line.size()))).object(), out;
        QString what = in["do"].toString();
        QQuickItem *item = in.contains("item") ? known.value(in["item"].toString()) : root;
        QJsonValue is;
        if (!root || !item) out["error"] = QString(root ? "no such item" : "the page does not open");
        else if (what == "find") { if (QQuickItem *found = find(root, in["name"].toString())) is = id(found); }
        else if (what == "get") is = json(item->property(in["name"].toString().toUtf8()));
        else if (what == "visible") is = item->isVisible();
        else if (what == "tree") is = tree(item);
        else if (what == "set") {
            for (const QJsonValue &pair : in["values"].toArray()) {      // in the order they were given in
                QString name = pair.toArray().at(0).toString();
                if (item->metaObject()->indexOfProperty(name.toUtf8()) < 0 || !item->setProperty(name.toUtf8(), pair.toArray().at(1).toVariant())) out["error"] = "it does not take " + name;
            }
        }
        else if (what == "wait") QTest::qWait(int(in["ms"].toDouble()));
        else if (what == "middle") { QPointF p = item->mapToScene(QPointF(int(item->width() / 2), int(item->height() / 2))); QJsonArray a; a.append(int(p.x())); a.append(int(p.y())); is = a; }
        else if (what == "press" || what == "release" || what == "click") {
            QPoint at(int(in["x"].toDouble()), int(in["y"].toDouble()));
            if (what != "release") QTest::mousePress(&view, Qt::LeftButton, Qt::NoModifier, at);
            if (what != "press") QTest::mouseRelease(&view, Qt::LeftButton, Qt::NoModifier, at);
        }
        else if (what == "grab") is = view.grabWindow().save(in["file"].toString());
        else if (what == "pixel") is = QColor(view.grabWindow().pixel(int(in["x"].toDouble()), int(in["y"].toDouble()))).name();
        else if (what == "behind") view.setColor(QColor(in["color"].toString()));
        else if (what == "version") is = QString(qVersion());
        else out["error"] = "not known: " + what;
        out["is"] = is; out["commands"] = commands; out["full"] = full; out["warnings"] = warnings;
        commands = warnings = QJsonArray(); full = 0;
        std::cout << QJsonDocument(out).toJson(QJsonDocument::Compact).constData() << std::endl;
    }
    return 0;
}

#include "page51.moc"
