from PySide6.QtWidgets import QWidget, QStackedWidget, QVBoxLayout, QHBoxLayout, QPushButton, QButtonGroup
from screens.settings_screens.count_settings import CountSettingsScreen
from screens.settings_screens.file_settings import FileSettingsScreen

class SettingsMenuScreen(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout()

        # Settings menu control buttons
        buttons = QHBoxLayout()
        save_button = QPushButton("Save")
        self.exit_button = QPushButton("Exit to Main Menu")
        reset_button = QPushButton("Reset Changes")
        reset_button.setStatusTip("Reset to previously saved settings")

        buttons.addStretch()
        buttons.addWidget(save_button)
        buttons.addWidget(self.exit_button)
        buttons.addWidget(reset_button)
        buttons.addStretch()

        ### Tabular settings menu
        #
        #       buttons
        #   tabs        screens
        #
        self.settings_screens = QStackedWidget() # settings screens
        settings_layout = QHBoxLayout() # settings tabs + screens
        self.tab_group = QButtonGroup() # group to control button press
        self.tab_group.setExclusive(True)
        settings_tabs = QVBoxLayout()

        # Settings tabs
        count_settings_button = QPushButton("Count Details")
        count_settings_button.setCheckable(True)
        file_mgmt_button = QPushButton("File Management")
        file_mgmt_button.setCheckable(True)

        self.tab_group.addButton(count_settings_button, 0)
        self.tab_group.addButton(file_mgmt_button, 1)
        self.tab_group.idClicked.connect(self.switch_settings_tab)
        settings_tabs.addWidget(count_settings_button)
        settings_tabs.addWidget(file_mgmt_button)
        settings_tabs.addStretch()

        # Full settings panel (tabs + screens)
        settings_layout.addStretch()
        settings_layout.addLayout(settings_tabs)
        settings_layout.addWidget(self.settings_screens)
        settings_layout.addStretch()

        # Configure tabs
        count_settings = CountSettingsScreen()
        self.settings_screens.addWidget(count_settings)
        file_settings = FileSettingsScreen()
        self.settings_screens.addWidget(file_settings)
        self.settings_screens.setCurrentWidget(count_settings)
        count_settings_button.setChecked(True)

        # Main screen layout
        layout.addLayout(buttons)
        layout.addLayout(settings_layout)

        self.setLayout(layout)

    def switch_settings_tab(self, index):
        self.settings_screens.setCurrentIndex(index)

        for button in self.tab_group.buttons():
            button.setChecked(self.tab_group.id(button) == index)