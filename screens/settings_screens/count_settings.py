from PySide6.QtWidgets import QWidget, QGridLayout, QLabel, QComboBox, QLineEdit

class CountSettingsScreen(QWidget):
    def __init__(self):
        super().__init__()

        layout = QGridLayout()
        
        # Counting procedure
        procedure_label = QLabel("Count procedure:")
        self.procedure_menu = QComboBox()
        self.procedure_menu.addItem("Characters with spaces")
        self.procedure_menu.addItem("Characters without spaces")
        self.procedure_menu.addItem("Words with spaces")
        self.procedure_menu.addItem("Words without spaces")
        self.procedure_menu.currentTextChanged.connect(lambda: counting_item_label.setText(self.get_count_item() + " per line:"))

        #         
        counting_item_label = QLabel(self.get_count_item() + " per line:")
        counting_item_quantity = QLineEdit()
        counting_item_quantity.setText("63")
        
        # Line rate
        line_rate_label = QLabel("Line rate:")
        line_rate = QLineEdit()
        line_rate.setText("$0.12")

        layout.addWidget(procedure_label, 0, 0)
        layout.addWidget(self.procedure_menu, 0, 1)
        layout.addWidget(counting_item_label, 1, 0)
        layout.addWidget(counting_item_quantity, 1, 1)
        layout.addWidget(line_rate_label, 2, 0)
        layout.addWidget(line_rate, 2, 1)
        layout.setRowStretch(0, 0)
        layout.setRowStretch(1, 0)
        layout.setRowStretch(2, 0)
        layout.setRowStretch(3, 1)

        self.setLayout(layout)

    def get_count_item(self):
        current_procedure = self.procedure_menu.currentText()
        if current_procedure in ["Characters with spaces", "Characters without spaces"]:
            return "Characters"
        else:
            return "Words"