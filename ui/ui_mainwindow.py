# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'gcs_layout.ui'
##
## Created by: Qt User Interface Compiler version 6.11.0
##
## WARNING! All changes made in this file will be lost when recompiling UI file!
################################################################################

from PySide6.QtCore import (QCoreApplication, QDate, QDateTime, QLocale,
    QMetaObject, QObject, QPoint, QRect,
    QSize, QTime, QUrl, Qt)
from PySide6.QtGui import (QBrush, QColor, QConicalGradient, QCursor,
    QFont, QFontDatabase, QGradient, QIcon,
    QImage, QKeySequence, QLinearGradient, QPainter,
    QPalette, QPixmap, QRadialGradient, QTransform)
from PySide6.QtWidgets import (QAbstractItemView, QApplication, QComboBox, QGroupBox,
    QHBoxLayout, QHeaderView, QLabel, QMainWindow,
    QPushButton, QSizePolicy, QSplitter, QTableWidget,
    QTableWidgetItem, QVBoxLayout, QWidget)

class Ui_MainWindow(object):
    def setupUi(self, MainWindow):
        if not MainWindow.objectName():
            MainWindow.setObjectName(u"MainWindow")
        MainWindow.resize(1280, 800)
        self.centralwidget = QWidget(MainWindow)
        self.centralwidget.setObjectName(u"centralwidget")
        self.horizontalLayout_main = QHBoxLayout(self.centralwidget)
        self.horizontalLayout_main.setObjectName(u"horizontalLayout_main")
        self.splitter_main = QSplitter(self.centralwidget)
        self.splitter_main.setObjectName(u"splitter_main")
        self.splitter_main.setOrientation(Qt.Horizontal)
        self.left_panel_widget = QWidget(self.splitter_main)
        self.left_panel_widget.setObjectName(u"left_panel_widget")
        self.left_panel_widget.setMaximumSize(QSize(400, 16777215))
        self.verticalLayout_left = QVBoxLayout(self.left_panel_widget)
        self.verticalLayout_left.setObjectName(u"verticalLayout_left")
        self.group_connection = QGroupBox(self.left_panel_widget)
        self.group_connection.setObjectName(u"group_connection")
        sizePolicy = QSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Fixed)
        sizePolicy.setHorizontalStretch(0)
        sizePolicy.setVerticalStretch(0)
        sizePolicy.setHeightForWidth(self.group_connection.sizePolicy().hasHeightForWidth())
        self.group_connection.setSizePolicy(sizePolicy)
        self.verticalLayout_conn = QVBoxLayout(self.group_connection)
        self.verticalLayout_conn.setObjectName(u"verticalLayout_conn")
        self.horizontalLayout_ports = QHBoxLayout()
        self.horizontalLayout_ports.setObjectName(u"horizontalLayout_ports")
        self.combo_connection_type = QComboBox(self.group_connection)
        self.combo_connection_type.addItem("")
        self.combo_connection_type.setObjectName(u"combo_connection_type")
        sizePolicy1 = QSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        sizePolicy1.setHorizontalStretch(1)
        sizePolicy1.setVerticalStretch(0)
        sizePolicy1.setHeightForWidth(self.combo_connection_type.sizePolicy().hasHeightForWidth())
        self.combo_connection_type.setSizePolicy(sizePolicy1)

        self.horizontalLayout_ports.addWidget(self.combo_connection_type)

        self.btn_refresh_ports = QPushButton(self.group_connection)
        self.btn_refresh_ports.setObjectName(u"btn_refresh_ports")
        self.btn_refresh_ports.setMaximumSize(QSize(35, 16777215))

        self.horizontalLayout_ports.addWidget(self.btn_refresh_ports)


        self.verticalLayout_conn.addLayout(self.horizontalLayout_ports)

        self.btn_connect = QPushButton(self.group_connection)
        self.btn_connect.setObjectName(u"btn_connect")

        self.verticalLayout_conn.addWidget(self.btn_connect)


        self.verticalLayout_left.addWidget(self.group_connection)

        self.group_video = QGroupBox(self.left_panel_widget)
        self.group_video.setObjectName(u"group_video")
        sizePolicy2 = QSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Preferred)
        sizePolicy2.setHorizontalStretch(0)
        sizePolicy2.setVerticalStretch(0)
        sizePolicy2.setHeightForWidth(self.group_video.sizePolicy().hasHeightForWidth())
        self.group_video.setSizePolicy(sizePolicy2)
        self.verticalLayout_video = QVBoxLayout(self.group_video)
        self.verticalLayout_video.setObjectName(u"verticalLayout_video")
        self.label_video_stream = QLabel(self.group_video)
        self.label_video_stream.setObjectName(u"label_video_stream")
        sizePolicy3 = QSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        sizePolicy3.setHorizontalStretch(0)
        sizePolicy3.setVerticalStretch(0)
        sizePolicy3.setHeightForWidth(self.label_video_stream.sizePolicy().hasHeightForWidth())
        self.label_video_stream.setSizePolicy(sizePolicy3)
        self.label_video_stream.setAlignment(Qt.AlignCenter)

        self.verticalLayout_video.addWidget(self.label_video_stream)


        self.verticalLayout_left.addWidget(self.group_video)

        self.group_telemetry = QGroupBox(self.left_panel_widget)
        self.group_telemetry.setObjectName(u"group_telemetry")
        sizePolicy4 = QSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Expanding)
        sizePolicy4.setHorizontalStretch(0)
        sizePolicy4.setVerticalStretch(1)
        sizePolicy4.setHeightForWidth(self.group_telemetry.sizePolicy().hasHeightForWidth())
        self.group_telemetry.setSizePolicy(sizePolicy4)
        self.verticalLayout_telemetry = QVBoxLayout(self.group_telemetry)
        self.verticalLayout_telemetry.setObjectName(u"verticalLayout_telemetry")

        self.verticalLayout_left.addWidget(self.group_telemetry)

        self.splitter_main.addWidget(self.left_panel_widget)
        self.splitter_right = QSplitter(self.splitter_main)
        self.splitter_right.setObjectName(u"splitter_right")
        self.splitter_right.setOrientation(Qt.Vertical)
        self.widget_map_container = QWidget(self.splitter_right)
        self.widget_map_container.setObjectName(u"widget_map_container")
        self.widget_map_container.setMinimumSize(QSize(600, 300))
        self.verticalLayout_map = QVBoxLayout(self.widget_map_container)
        self.verticalLayout_map.setObjectName(u"verticalLayout_map")
        self.label_map_placeholder = QLabel(self.widget_map_container)
        self.label_map_placeholder.setObjectName(u"label_map_placeholder")

        self.verticalLayout_map.addWidget(self.label_map_placeholder)

        self.splitter_right.addWidget(self.widget_map_container)
        self.widget_waypoints_panel = QWidget(self.splitter_right)
        self.widget_waypoints_panel.setObjectName(u"widget_waypoints_panel")
        self.widget_waypoints_panel.setMinimumSize(QSize(0, 200))
        self.widget_waypoints_panel.setMaximumSize(QSize(16777215, 320))
        self.verticalLayout_waypoints_outer = QVBoxLayout(self.widget_waypoints_panel)
        self.verticalLayout_waypoints_outer.setSpacing(0)
        self.verticalLayout_waypoints_outer.setObjectName(u"verticalLayout_waypoints_outer")
        self.verticalLayout_waypoints_outer.setContentsMargins(4, 4, 4, 4)
        self.group_waypoints = QGroupBox(self.widget_waypoints_panel)
        self.group_waypoints.setObjectName(u"group_waypoints")
        self.verticalLayout_wp = QVBoxLayout(self.group_waypoints)
        self.verticalLayout_wp.setObjectName(u"verticalLayout_wp")
        self.table_waypoints = QTableWidget(self.group_waypoints)
        if (self.table_waypoints.columnCount() < 3):
            self.table_waypoints.setColumnCount(3)
        __qtablewidgetitem = QTableWidgetItem()
        self.table_waypoints.setHorizontalHeaderItem(0, __qtablewidgetitem)
        __qtablewidgetitem1 = QTableWidgetItem()
        self.table_waypoints.setHorizontalHeaderItem(1, __qtablewidgetitem1)
        __qtablewidgetitem2 = QTableWidgetItem()
        self.table_waypoints.setHorizontalHeaderItem(2, __qtablewidgetitem2)
        self.table_waypoints.setObjectName(u"table_waypoints")
        self.table_waypoints.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table_waypoints.setSelectionMode(QAbstractItemView.SingleSelection)
        self.table_waypoints.setDragEnabled(True)
        self.table_waypoints.setDragDropMode(QAbstractItemView.InternalMove)
        self.table_waypoints.setDefaultDropAction(Qt.MoveAction)
        self.table_waypoints.setDragDropOverwriteMode(False)

        self.verticalLayout_wp.addWidget(self.table_waypoints)


        self.verticalLayout_waypoints_outer.addWidget(self.group_waypoints)

        self.splitter_right.addWidget(self.widget_waypoints_panel)
        self.splitter_main.addWidget(self.splitter_right)

        self.horizontalLayout_main.addWidget(self.splitter_main)

        MainWindow.setCentralWidget(self.centralwidget)

        self.retranslateUi(MainWindow)

        QMetaObject.connectSlotsByName(MainWindow)
    # setupUi

    def retranslateUi(self, MainWindow):
        MainWindow.setWindowTitle(QCoreApplication.translate("MainWindow", u"Rover Ground Control Station", None))
        self.group_connection.setTitle(QCoreApplication.translate("MainWindow", u"Connection (MAVLink)", None))
        self.combo_connection_type.setItemText(0, QCoreApplication.translate("MainWindow", u"UDP (Video Link)", None))

        self.btn_refresh_ports.setText(QCoreApplication.translate("MainWindow", u"\U0001f504", None))
#if QT_CONFIG(tooltip)
        self.btn_refresh_ports.setToolTip(QCoreApplication.translate("MainWindow", u"Refresh port list", None))
#endif // QT_CONFIG(tooltip)
        self.btn_connect.setText(QCoreApplication.translate("MainWindow", u"Connect", None))
        self.group_video.setTitle(QCoreApplication.translate("MainWindow", u"Rover Camera", None))
        self.label_video_stream.setStyleSheet(QCoreApplication.translate("MainWindow", u"background-color: black; color: white;", None))
        self.label_video_stream.setText(QCoreApplication.translate("MainWindow", u"No Signal", None))
        self.group_telemetry.setTitle(QCoreApplication.translate("MainWindow", u"Telemetry", None))
        self.label_map_placeholder.setText(QCoreApplication.translate("MainWindow", u"Map Container", None))
        self.group_waypoints.setTitle(QCoreApplication.translate("MainWindow", u"Mission Waypoints", None))
        ___qtablewidgetitem = self.table_waypoints.horizontalHeaderItem(0)
        ___qtablewidgetitem.setText(QCoreApplication.translate("MainWindow", u"Latitude", None))
        ___qtablewidgetitem1 = self.table_waypoints.horizontalHeaderItem(1)
        ___qtablewidgetitem1.setText(QCoreApplication.translate("MainWindow", u"Longitude", None))
    # retranslateUi

