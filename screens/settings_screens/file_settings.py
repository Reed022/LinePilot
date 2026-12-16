from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel

class FileSettingsScreen(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout()

        # TODO: Add settings menu to configure where data stored, default options, etc.
        label = QLabel("Hello!")
        layout.addWidget(label)
        self.setLayout(layout)
