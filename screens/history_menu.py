from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QGroupBox, QListWidget, QAbstractItemView

class HistoryMenuScreen(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout()

        # History menu controls
        buttons = QHBoxLayout()
        self.exit_button = QPushButton("Exit to Main Menu")

        buttons.addStretch()
        buttons.addWidget(self.exit_button)
        buttons.addStretch()

        # History list

        history_group = QGroupBox("File Selection")
        history_list_layout = QVBoxLayout()
        list_options_layout = QHBoxLayout()

        history_list = QListWidget()
        history_list.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
        history_list.addItem("Old Count - 01/01/2026")
        # TODO: Later implement full count history and retreive data to populate list

        ## History option buttons
        open_button = QPushButton("Open Count")
        open_button.setStatusTip("View details of the selected count")
        filter_button = QPushButton("Filter...")
        filter_button.setStatusTip("Filter count history by specified parameters")
        delete_button = QPushButton("Delete Count")
        delete_button.setStatusTip("Permanently delete selected count(s) from history")

        list_options_layout.addWidget(open_button)
        list_options_layout.addWidget(filter_button)
        list_options_layout.addWidget(delete_button)

        history_list_layout.addWidget(history_list)
        history_list_layout.addLayout(list_options_layout)
        history_group.setLayout(history_list_layout)

        layout.addLayout(buttons)
        layout.addWidget(history_group)
        self.setLayout(layout)