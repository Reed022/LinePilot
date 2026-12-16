from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QLabel, QPushButton
from PySide6.QtGui import QPixmap
from PySide6.QtCore import Qt, QSize

from pathlib import Path

basedir = Path(__file__).resolve().parent

class WindowButton(QPushButton):
    def __init__(self, icon, text, tip=""):
        super().__init__()
        button_layout = QHBoxLayout()
        button_layout.setContentsMargins(10, 10, 5, 5)
        button_layout.setSpacing(10)
        button_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        # Icon
        icon_label = QLabel()
        icon_label.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        pixmap = QPixmap(str(basedir.parent / "resources" / icon))
        icon_label.setPixmap(pixmap)
        icon_label.setFixedSize(QSize(32, 32))
        icon_label.setScaledContents(True)

        # Text label
        text = QLabel(text)
        text.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        text.setStyleSheet("font-size: 14px;")
        text.setAlignment(Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft)

        button_layout.addWidget(icon_label)
        button_layout.addWidget(text)
        self.setLayout(button_layout)
        self.setMinimumSize(QSize(200, 50))
        self.setToolTip(tip)

class MainMenuScreen(QWidget):
        def __init__(self):
            super().__init__()

            ### Define layout
            ### Structure: Text on top, two buttons below horizontally arranged (pyramid style)
            v_layout = QVBoxLayout()
            g_layout = QGridLayout()


            # Title text
            title_text = QLabel("Welcome to LinePilot 0.1", self)
            title_text.setAlignment(Qt.AlignHCenter)
            title_text.setScaledContents(True)
            font = title_text.font()
            font.setPointSize(18)
            title_text.setFont(font)
            v_layout.addWidget(title_text)

            # Home menu buttons
            self.new_button = WindowButton("new.png", "New Count", "Create new line count")
            
            self.history_button = WindowButton("history.png", "Count History", "View past line counts")

            self.invoicing_button = WindowButton("invoice.png", "Invoicing", "Generate and manage invoices")

            self.settings_button = WindowButton("settings.png", "Settings", "Configure line counting settings")

            # Add buttons to grid layout
            g_layout.addWidget(self.new_button, 0, 1)
            g_layout.addWidget(self.invoicing_button, 0, 2)
            g_layout.addWidget(self.history_button, 1, 1)
            g_layout.addWidget(self.settings_button, 1, 2)

            # Spacing for grid layout
            g_layout.setColumnStretch(0, 1)
            g_layout.setColumnStretch(1, 0)
            g_layout.setColumnStretch(2, 0)
            g_layout.setColumnStretch(3, 1)
            

            # Add grid layout to vertical layout
            v_layout.addLayout(g_layout)
            v_layout.setAlignment(Qt.AlignVCenter)

            self.setLayout(v_layout)