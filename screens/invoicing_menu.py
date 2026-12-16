from PySide6.QtWidgets import QWidget, QVBoxLayout, QPushButton, QLabel
from PySide6.QtCore import Qt

class InvoicingMenuScreen(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout()

        title = QLabel("Invoicing Menu")
        font = title.font()
        font.setPointSize(18)
        title.setFont(font)
        title.setAlignment(Qt.AlignmentFlag.AlignHCenter)

        # Buttons
        self.exit_button = QPushButton("Exit to Main Menu")


        layout.addStretch()
        layout.addWidget(title)
        layout.addWidget(self.exit_button)
        layout.addStretch()

        self.setLayout(layout)

        
        